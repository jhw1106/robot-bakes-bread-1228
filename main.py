#!/usr/bin/env python3
"""Flour-Powered Sourdough: a friendly robot tries to bake bread.

Pure-stdlib drawing of a flour-covered household robot proudly presenting a
lopsided sourdough loaf in a warm kitchen. Writes entry.png (1024x1024).
"""
import math
import os
import random
import struct
import zlib
from pathlib import Path

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                px[i + c] = int(px[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, alpha)


def heart(cx, cy, s, color, alpha=1.0):
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.5, color, alpha)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.5, color, alpha)
    poly([(cx - s * 0.9, cy), (cx + s * 0.9, cy), (cx, cy + s * 1.1)], color, alpha)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)
    return len(png)


def loaf(cx, cy, s, crust=(214, 140, 72), dark=(168, 96, 44)):
    """A cheerfully lopsided sourdough loaf with scored slashes."""
    ellipse(cx, cy, 118 * s, 66 * s, crust)
    ellipse(cx - 34 * s, cy - 26 * s, 76 * s, 44 * s, (232, 168, 96))
    rect(int(cx - 118 * s), int(cy + 34 * s), int(cx + 118 * s), int(cy + 66 * s),
         (0, 0, 0), 0.0)
    for dx, dy in ((-62, -34), (-6, -46), (52, -36)):
        line(cx + dx * s, cy + dy * s, cx + (dx + 34) * s, cy + (dy + 16) * s,
             11 * s, (250, 228, 180))
        line(cx + dx * s, cy + (dy + 7) * s, cx + (dx + 34) * s, cy + (dy + 23) * s,
             5 * s, dark, 0.6)
    # a tiny hopeful face in the crust
    circle(cx - 22 * s, cy + 12 * s, 6 * s, dark)
    circle(cx + 26 * s, cy + 10 * s, 6 * s, dark)
    line(cx - 12 * s, cy + 30 * s, cx + 14 * s, cy + 28 * s, 6 * s, dark)


def draw():
    rng = random.Random(2812)
    # warm kitchen wall + floor
    for y in range(760):
        t = y / 760
        rect(0, y, W, y + 1, (int(252 - 14 * t), int(226 - 22 * t), int(190 - 30 * t)))
    rect(0, 760, W, H, (176, 118, 78))
    for x in range(-200, W, 170):
        line(x, 760, x - 90, H, 7, (146, 92, 58), 0.7)
    line(0, 760, W, 760, 10, (146, 92, 58))
    # checkered rug
    for i in range(8):
        for j in range(2):
            c = (216, 96, 84) if (i + j) % 2 == 0 else (252, 240, 220)
            poly([(120 + i * 98, 906 + j * 56), (218 + i * 98, 906 + j * 56),
                  (238 + i * 98, 962 + j * 56), (100 + i * 98, 962 + j * 56)], c, 0.9)
    # window with morning sun + curtains
    rrect(64, 84, 330, 400, 18, (120, 82, 56))
    rrect(82, 102, 312, 382, 12, (174, 222, 244))
    circle(252, 168, 40, (255, 214, 96))
    for a in range(0, 360, 45):
        line(252 + 50 * math.cos(math.radians(a)), 168 + 50 * math.sin(math.radians(a)),
             252 + 68 * math.cos(math.radians(a)), 168 + 68 * math.sin(math.radians(a)),
             7, (255, 196, 84))
    ellipse(150, 300, 74, 30, (120, 188, 110))
    ellipse(262, 322, 82, 34, (96, 170, 96))
    line(197, 102, 197, 382, 10, (120, 82, 56))
    line(82, 242, 312, 242, 10, (120, 82, 56))
    poly([(64, 84), (128, 84), (108, 300), (64, 360)], (232, 120, 104), 0.95)
    poly([(330, 84), (266, 84), (286, 300), (330, 360)], (232, 120, 104), 0.95)
    # shelf with jars (right)
    rect(700, 176, 986, 196, (140, 94, 60))
    rect(700, 330, 986, 350, (140, 94, 60))
    for i, (jx, jc) in enumerate(((724, (246, 196, 110)), (806, (196, 120, 90)),
                                   (888, (150, 190, 150)))):
        rrect(jx, 96, jx + 62, 176, 12, jc)
        rect(jx + 4, 84, jx + 58, 100, (120, 82, 56))
        circle(jx + 31, 140, 15, (255, 244, 220), 0.85)
    for i, jc in enumerate(((232, 120, 104), (120, 170, 210), (246, 196, 110))):
        jx = 724 + i * 84
        rrect(jx, 262, jx + 58, 330, 10, jc)
        rect(jx + 4, 250, jx + 54, 264, (120, 82, 56))
    # hanging utensils
    line(676, 110, 676, 210, 9, (150, 150, 160))
    ellipse(676, 238, 26, 34, (190, 196, 206))
    line(640, 110, 640, 196, 9, (150, 150, 160))
    for dx in (-16, 0, 16):
        line(640, 196, 640 + dx, 248, 7, (190, 196, 206))
    # bunting
    line(330, 70, 700, 46, 5, (160, 110, 80))
    for i in range(6):
        x = 356 + i * 56
        y = 68 - i * 3
        poly([(x, y), (x + 42, y - 2), (x + 21, y + 44)],
             [(232, 120, 104), (246, 196, 110), (120, 190, 160)][i % 3])

    # oven (right, glowing, second loaf inside)
    rrect(736, 500, 990, 880, 22, (88, 96, 112))
    rrect(762, 590, 964, 806, 16, (52, 44, 52))
    rrect(776, 604, 950, 792, 12, (255, 150, 66))
    rrect(788, 616, 938, 780, 10, (255, 186, 96))
    loaf(863, 724, 0.62)
    rect(762, 548, 964, 566, (190, 196, 206))
    for i in range(4):
        circle(796 + i * 52, 532, 15, (52, 58, 72))
        line(796 + i * 52, 532, 796 + i * 52 + 10, 522, 5, (255, 214, 120))
    circle(940, 532, 11, (255, 96, 84))
    # heat shimmer
    for dx in (-60, 0, 60):
        line(863 + dx, 486, 848 + dx, 448, 8, (255, 170, 110), 0.75)
        line(848 + dx, 448, 866 + dx, 414, 8, (255, 170, 110), 0.55)

    # counter (left) with mixing bowl, eggs, cookbook
    rect(40, 640, 372, 676, (150, 100, 64))
    rect(58, 676, 354, 880, (196, 140, 96))
    for x in (92, 206):
        rrect(x, 700, x + 92, 796, 10, (176, 118, 78))
        circle(x + 46, 748, 9, (120, 82, 56))
    # bowl of dough rising over the rim
    poly([(96, 584), (268, 584), (238, 648), (126, 648)], (96, 160, 190))
    ellipse(182, 584, 88, 20, (70, 130, 162))
    ellipse(182, 566, 72, 34, (252, 238, 208))
    circle(150, 548, 9, (240, 220, 190))
    circle(208, 542, 7, (240, 220, 190))
    line(236, 560, 292, 492, 16, (150, 100, 64))  # wooden spoon
    ellipse(300, 480, 20, 28, (176, 122, 78))
    # eggs
    for ex, ey in ((312, 626), (340, 634), (326, 610)):
        ellipse(ex, ey, 17, 22, (255, 246, 230))
    # open cookbook on a stand
    poly([(66, 486), (158, 466), (158, 548), (66, 566)], (255, 250, 238))
    poly([(158, 466), (250, 486), (250, 566), (158, 548)], (255, 244, 224))
    loaf(112, 512, 0.26)
    for i in range(4):
        line(172, 492 + i * 16, 236, 500 + i * 16, 5, (170, 160, 150))
    heart(204, 478, 11, (232, 110, 110))

    # ---- the robot, center stage ----
    ellipse(512, 946, 170, 30, (120, 76, 48), 0.5)
    # stubby legs + shoes dusted with flour
    rect(446, 852, 492, 916, (110, 122, 140))
    rect(532, 852, 578, 916, (110, 122, 140))
    ellipse(462, 928, 52, 22, (216, 96, 84))
    ellipse(562, 928, 52, 22, (216, 96, 84))
    ellipse(448, 918, 30, 12, (255, 252, 246), 0.9)
    ellipse(580, 920, 26, 11, (255, 252, 246), 0.9)
    # rounded body with apron
    rrect(396, 540, 628, 872, 86, (150, 196, 214))
    rrect(396, 540, 628, 872, 86, (255, 255, 255), 0.0)
    poly([(446, 610), (578, 610), (600, 856), (424, 856)], (252, 248, 238))
    rect(446, 600, 578, 626, (232, 120, 104))
    rrect(472, 742, 552, 816, 14, (255, 240, 220))
    rect(472, 742, 552, 762, (232, 120, 104), 0.55)
    heart(512, 712, 26, (232, 110, 110))
    # chest gauge half-hidden by apron strap
    circle(430, 580, 20, (255, 246, 220))
    line(430, 580, 442, 568, 5, (216, 96, 84))
    # arms reaching forward to present the tray (drawn with the loaf below)
    line(410, 640, 300, 612, 46, (110, 150, 172))
    line(614, 640, 724, 612, 46, (110, 150, 172))
    circle(410, 640, 34, (96, 134, 156))
    circle(614, 640, 34, (96, 134, 156))
    # neck + head
    rect(486, 500, 538, 548, (110, 122, 140))
    rrect(402, 300, 622, 522, 78, (206, 228, 238))
    rrect(428, 330, 596, 492, 58, (52, 62, 84))
    # happy closed-arc eyes + open smile
    for cx in (478, 546):
        for a in range(200, 341, 10):
            circle(cx + 26 * math.cos(math.radians(a)),
                   420 + 26 * math.sin(math.radians(a)), 7, (140, 240, 220))
    ellipse(512, 452, 30, 20, (140, 240, 220))
    ellipse(512, 444, 30, 14, (52, 62, 84))
    circle(448, 448, 17, (255, 150, 150), 0.9)
    circle(576, 448, 17, (255, 150, 150), 0.9)
    # ears / side dials + antenna with heart light
    circle(396, 414, 26, (232, 120, 104))
    circle(628, 414, 26, (232, 120, 104))
    line(512, 300, 512, 238, 10, (110, 122, 140))
    heart(512, 214, 26, (255, 110, 130))
    heart(512, 214, 40, (255, 110, 130), 0.22)
    # chef hat, askew, dusted with flour
    ellipse(470, 268, 96, 62, (255, 252, 246))
    ellipse(548, 246, 84, 58, (255, 252, 246))
    ellipse(512, 292, 118, 46, (255, 252, 246))
    rrect(420, 292, 604, 340, 18, (246, 240, 230))
    for x in range(448, 596, 36):
        line(x, 300, x, 332, 6, (226, 216, 200))
    # tray presented in front, proud lopsided loaf on top, steam hearts
    ellipse(512, 622, 258, 34, (120, 128, 144))
    ellipse(512, 612, 258, 34, (176, 186, 200))
    loaf(512, 544, 1.18)
    for dx, s in ((-120, 15), (124, 14)):
        heart(512 + dx, 452, s, (255, 150, 150), 0.9)
        line(512 + dx, 500, 502 + dx, 476, 7, (255, 255, 255), 0.75)
    # oven mitts gripping the tray ends
    circle(282, 600, 42, (232, 120, 104))
    circle(742, 600, 42, (232, 120, 104))
    circle(258, 574, 22, (232, 120, 104))
    circle(766, 574, 22, (232, 120, 104))
    for cx in (282, 742):
        for dx in (-20, 0, 20):
            line(cx + dx, 570, cx + dx, 630, 5, (255, 220, 200), 0.7)
    # flour everywhere: on hat, face, body, arms, in the air
    for _ in range(130):
        x = rng.gauss(512, 190)
        y = rng.gauss(560, 250)
        if 60 < x < 964 and 120 < y < 940:
            circle(x, y, rng.choice((2, 3, 4, 6)), (255, 252, 246),
                   rng.uniform(0.35, 0.95))
    for cx, cy, r in ((452, 262, 26), (566, 238, 20), (440, 470, 16), (592, 356, 14),
                      (470, 640, 30), (560, 790, 24), (350, 548, 15), (676, 552, 15)):
        ellipse(cx, cy, r, r * 0.6, (255, 252, 246), 0.92)
    # spilled flour sack at its feet + rolling pin
    poly([(268, 880), (372, 880), (392, 962), (248, 962)], (238, 214, 172))
    rect(282, 852, 358, 888, (222, 192, 146))
    ellipse(320, 856, 40, 14, (255, 252, 246))
    heart(320, 922, 20, (196, 140, 92))
    ellipse(420, 966, 96, 18, (255, 252, 246), 0.95)
    line(596, 958, 748, 928, 34, (222, 176, 122))
    line(748, 928, 792, 918, 16, (176, 122, 78))
    line(596, 958, 552, 968, 16, (176, 122, 78))
    # scattered wheat stalks
    for bx, ang in ((150, -18), (182, 6), (862, 14)):
        line(bx, 968, bx + ang, 884, 6, (222, 176, 92))
        for i in range(4):
            yy = 884 + i * 18
            ellipse(bx + ang - 12, yy, 13, 7, (238, 196, 110))
            ellipse(bx + ang + 12, yy, 13, 7, (238, 196, 110))


def main() -> None:
    draw()
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    size = save_png(out_dir / "entry.png")
    assert size <= 1_048_576, size
    print(f"wrote {out_dir / 'entry.png'} ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
