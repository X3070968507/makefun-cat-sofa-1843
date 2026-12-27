#!/usr/bin/env python3
"""One image: the cat who definitely didn't touch the sofa.

A stdlib-only rasterizer draws a single 960x960 PNG: a big orange tabby
sitting beside a teal sofa, wearing its most innocent face, while the
sofa tells the truth -- claw marks down the armrest, a cat-shaped dent
pressed into the seat cushion, fur everywhere and a toppled cushion.
No text, no collage, no panels: one scene, readable at thumbnail size.
"""
import math
import os
import struct
import zlib

W = H = 960
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(max(0, int(cx - dx)), min(W, int(cx + dx) + 1)):
            blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    r = width / 2
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    steps = 90
    prev = None
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


# palette
WALL_TOP, WALL_BOT = (246, 226, 196), (238, 205, 168)
FLOOR = (176, 124, 82)
FLOOR_D = (150, 102, 64)
SOFA = (38, 128, 134)
SOFA_D = (27, 98, 105)
SOFA_L = (62, 156, 160)
CUSHION = (238, 150, 74)
CAT = (244, 158, 62)
CAT_D = (214, 116, 36)
CAT_L = (252, 196, 120)
CREAM = (255, 244, 222)
INK = (52, 38, 30)
WHITE = (255, 252, 246)


def room():
    for y in range(H):
        if y < 700:
            t = y / 700
            c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        else:
            t = (y - 700) / 260
            c = tuple(int(FLOOR[i] + (FLOOR_D[i] - FLOOR[i]) * t)
                      for i in range(3))
        rect(0, y, W, y + 1, c)
    rect(0, 692, W, 706, (214, 180, 140))          # skirting board
    for i in range(6):                              # floorboards
        line(0, 736 + i * 40, W, 736 + i * 40, 3, FLOOR_D, 0.55)
    ellipse(500, 872, 430, 66, (198, 84, 72))       # rug
    ellipse(500, 872, 392, 54, (214, 104, 88))
    ellipse(500, 872, 330, 40, (226, 128, 104))
    # tilted picture frame: even the wall art got nudged
    polygon([(96, 96), (300, 72), (318, 244), (112, 268)], (120, 82, 52))
    polygon([(116, 112), (284, 92), (298, 228), (128, 250)], (190, 220, 226))
    ellipse(206, 150, 34, 34, (250, 208, 92))
    polygon([(128, 250), (196, 176), (252, 250)], (110, 160, 110))
    polygon([(210, 250), (262, 192), (298, 228), (296, 250)], (88, 140, 96))


def sofa():
    ellipse(620, 806, 360, 34, (90, 60, 40), 0.35)   # shadow
    rrect(392, 330, 928, 640, 46, SOFA_D)            # back
    rrect(412, 350, 908, 560, 38, SOFA)
    rrect(428, 368, 640, 548, 30, SOFA_L)            # back cushions
    rrect(656, 368, 892, 548, 30, SOFA_L)
    line(648, 372, 648, 546, 6, SOFA_D, 0.8)
    rrect(380, 540, 940, 700, 34, SOFA)              # seat base
    rrect(404, 548, 648, 648, 26, (74, 170, 172))   # seat cushions
    rrect(656, 548, 916, 648, 26, (74, 170, 172))
    rrect(352, 452, 452, 712, 40, SOFA_D)            # left armrest
    rrect(362, 462, 442, 560, 34, SOFA)
    rrect(856, 452, 950, 712, 40, SOFA_D)            # right armrest
    rrect(866, 462, 940, 560, 34, SOFA)
    rect(410, 700, 438, 762, (96, 64, 40))           # legs
    rect(872, 700, 900, 762, (96, 64, 40))
    # the cat-shaped dent pressed into the right seat cushion
    ellipse(786, 606, 96, 34, SOFA_D, 0.85)
    ellipse(716, 592, 40, 30, SOFA_D, 0.85)          # dent "head"
    polygon([(688, 574), (700, 540), (716, 570)], SOFA_D, 0.85)
    polygon([(724, 570), (742, 542), (748, 576)], SOFA_D, 0.85)
    arc(872, 618, 44, 20, -30, 190, 13, SOFA_D, 0.85)  # dent "tail" curl
    ellipse(786, 600, 80, 24, (46, 140, 146), 0.7)


def evidence():
    # claw marks raked down the left armrest: pale stuffing showing
    for i, (x, y, ln) in enumerate([(382, 500, 150), (402, 492, 176),
                                    (422, 500, 158)]):
        line(x, y, x - 14, y + ln, 13, (24, 80, 86))
        line(x, y, x - 14, y + ln, 7, CREAM)
    for i, (x, y) in enumerate([(596, 420), (622, 446), (574, 458)]):
        line(x, y, x + 52, y + 66, 9, CREAM, 0.95)   # scratches on back
        line(x + 16, y - 6, x + 66, y + 56, 9, CREAM, 0.95)
    # toppled cushion on the floor, corner chewed open
    polygon([(600, 742), (806, 716), (848, 800), (646, 838)], (214, 118, 52))
    polygon([(618, 750), (796, 726), (828, 792), (654, 824)], CUSHION)
    ellipse(812, 742, 30, 20, CREAM)
    ellipse(836, 762, 24, 17, WHITE)
    ellipse(792, 724, 20, 14, WHITE)


def fur_and_clues():
    """Revision: the evidence piles up -- fur, stuffing, paw prints."""
    import random
    rng = random.Random(1843)
    # orange fur tufts shed across both seat cushions and the rug
    for _ in range(90):
        x = rng.uniform(420, 905)
        y = rng.uniform(560, 640)
        a = rng.uniform(0, 6.28)
        line(x, y, x + 16 * math.cos(a), y + 7 * math.sin(a), 4,
             CAT_L if rng.random() < 0.6 else CAT, 0.9)
    for _ in range(46):
        x = rng.uniform(120, 880)
        y = rng.uniform(812, 912)
        a = rng.uniform(0, 6.28)
        line(x, y, x + 15 * math.cos(a), y + 6 * math.sin(a), 4, CAT, 0.85)
    # stuffing puffs bursting from the armrest claw marks
    for x, y, r in ((388, 540, 17), (406, 596, 20), (394, 646, 15),
                    (640, 486, 13), (606, 512, 11)):
        ellipse(x, y, r, int(r * 0.72), WHITE)
        ellipse(x - r // 3, y - 4, r // 2, r // 3, CREAM)
    # paw-print dents trailing across the left seat cushion
    for x, y in ((470, 618), (528, 596), (584, 620)):
        ellipse(x, y, 17, 13, SOFA_D, 0.75)
        for dx in (-16, -6, 5, 15):
            ellipse(x + dx, y - 17, 6, 8, SOFA_D, 0.75)
    # a ball of yarn, strand leading suspiciously to the cat
    ellipse(520, 852, 40, 38, (198, 84, 72))
    for a0 in (200, 250, 300):
        arc(520, 852, 34, 31, a0, a0 + 130, 6, (164, 62, 54))
    arc(520, 852, 22, 20, 20, 210, 6, (226, 128, 104))
    line(486, 872, 402, 888, 6, (198, 84, 72))
    line(402, 888, 338, 872, 6, (198, 84, 72))
    # cushion piping and a button on the toppled cushion
    polygon([(618, 750), (796, 726), (828, 792), (654, 824)],
            (246, 176, 104))
    ellipse(724, 774, 12, 10, (214, 118, 52))


def cat():
    ellipse(232, 856, 168, 30, (90, 60, 40), 0.35)   # shadow
    # tail curled around the front, tip twitching up
    arc(238, 806, 168, 58, 8, 196, 44, CAT)
    arc(238, 806, 168, 58, 8, 196, 44, CAT_D, 0.0)
    for a in (30, 62, 96, 132):
        r = math.radians(a)
        x, y = 238 + 168 * math.cos(r), 806 + 58 * math.sin(r)
        line(x - 12, y - 16, x + 12, y + 16, 13, CAT_D)
    ellipse(404, 824, 30, 26, CAT_L)                 # tail tip
    # sitting body: a polite triangle of innocence
    polygon([(128, 842), (176, 560), (300, 560), (348, 842)], CAT)
    ellipse(238, 712, 118, 150, CAT)
    ellipse(238, 742, 74, 104, CREAM)                # chest bib
    for i, y in enumerate((640, 688, 736)):          # flank stripes
        line(132, y, 168, y + 22, 12, CAT_D, 0.8)
        line(344, y, 308, y + 22, 12, CAT_D, 0.8)
    # front legs straight down, paws neatly together
    rrect(192, 690, 232, 842, 18, CAT)
    rrect(244, 690, 284, 842, 18, CAT)
    ellipse(212, 846, 34, 18, CAT_L)
    ellipse(264, 846, 34, 18, CAT_L)
    for x in (200, 212, 224, 252, 264, 276):
        line(x, 838, x, 852, 4, CAT_D)
    ellipse(140, 828, 52, 30, CAT)                   # haunches
    ellipse(336, 828, 52, 30, CAT)
    # head, tilted up and away from the sofa
    polygon([(146, 452), (128, 322), (232, 392)], CAT)   # ears
    polygon([(330, 452), (352, 322), (246, 392)], CAT)
    polygon([(158, 428), (148, 352), (214, 398)], (248, 168, 168))
    polygon([(318, 428), (332, 352), (264, 398)], (248, 168, 168))
    ellipse(238, 486, 122, 106, CAT)
    ellipse(238, 528, 78, 58, CAT_L)                 # muzzle
    for x in (206, 238, 270):                        # forehead stripes
        line(x, 392, x, 432, 11, CAT_D)
    # enormous innocent eyes, gazing up-left, away from the evidence
    for cx in (186, 290):
        ellipse(cx, 478, 34, 40, WHITE)
        ellipse(cx - 10, 462, 19, 24, (64, 140, 84))
        ellipse(cx - 11, 460, 10, 15, INK)
        ellipse(cx - 17, 450, 6, 8, WHITE)
        arc(cx, 474, 36, 42, 180, 360, 7, INK)
    polygon([(226, 522), (250, 522), (238, 538)], (232, 110, 120))  # nose
    arc(222, 540, 17, 13, 15, 165, 6, INK)           # tiny "o" of virtue
    arc(254, 540, 17, 13, 15, 165, 6, INK)
    # revision: maximum innocence -- lashes, blush, whiskers, halo
    for cx, sgn in ((186, -1), (290, 1)):
        for dx, dy in ((-30, -26), (-16, -36), (0, -40)):
            line(cx + sgn * abs(dx) * (1 if dx else 0) + dx * 0,
                 478 + dy, cx + dx + sgn * 8, 478 + dy - 14, 6, INK)
        ellipse(cx + sgn * 62, 532, 26, 15, (248, 150, 140), 0.55)
        for dy in (-12, 2, 16):                      # whiskers
            line(cx + sgn * 52, 522 + dy,
                 cx + sgn * 112, 512 + dy * 2, 4, WHITE, 0.9)
    arc(186, 428, 30, 16, 200, 330, 7, CAT_D)        # raised brows
    arc(290, 428, 30, 16, 210, 340, 7, CAT_D)
    arc(238, 300, 86, 24, 0, 360, 13, (250, 208, 92))  # halo, slightly askew
    arc(238, 300, 86, 24, 0, 360, 5, (255, 232, 150))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    room()
    sofa()
    evidence()
    fur_and_clues()
    cat()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
