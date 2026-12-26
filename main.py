#!/usr/bin/env python3
"""Caught red-pawed: a guilty dog beside a ruined Christmas dinner.

Pure-stdlib flat illustration rendered scanline by scanline to a
1024x1024 PNG at /output/entry.png (falls back to ./entry.png).
"""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def put(x, y, w, c):
    x0, x1 = max(0, x), min(W, x + w)
    if 0 <= y < H and x1 > x0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

def rect(x, y, w, h, c):
    for yy in range(max(0, y), min(H, y + h)):
        put(x, yy, w, c)

def ell(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) <= 1:
            dx = int(rx * math.sqrt(1 - t * t))
            put(int(cx - dx), yy, 2 * dx + 1, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        hits = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                hits.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for a, b in zip(hits[::2], hits[1::2]):
            put(int(a), yy, int(b - a) + 1, c)

def stroke(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(n + 1):
        ell(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, w / 2, w / 2, c)

def arc(cx, cy, r, a0, a1, w, c):
    steps = 40
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            stroke(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

# palette
INK = (43, 30, 28); WALL = (116, 42, 48); WALL2 = (88, 30, 38)
FLOOR = (94, 58, 38); FLOOR2 = (76, 44, 29)
GREEN = (35, 102, 62); GREEN2 = (24, 78, 48); GOLD = (240, 190, 70)
RED = (198, 40, 44); CREAM = (250, 238, 214); WHITE = (255, 252, 244)
BROWN = (146, 94, 52); BROWN2 = (112, 68, 36); TAN = (226, 188, 140)
SAUCE = (168, 30, 34); GREY = (205, 208, 212)

# room: wall gradient, floor boards, rug
for y in range(700):
    t = y / 700
    rect(0, y, W, 1, tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3)))
rect(0, 700, W, 324, FLOOR)
for i in range(7):
    rect(0, 706 + i * 46, W, 5, FLOOR2)
ell(512, 905, 470, 105, (122, 36, 42))
ell(512, 905, 420, 86, (146, 48, 50))

# garland across the top with baubles
for x in range(20, 1024, 26):
    y = 46 + int(34 * math.sin(x / 150.0))
    ell(x, y, 17, 15, GREEN if (x // 26) % 2 else GREEN2)
for i, x in enumerate(range(70, 1000, 92)):
    y = 62 + int(34 * math.sin(x / 150.0))
    ell(x, y, 13, 13, [RED, GOLD, (90, 170, 220)][i % 3])
    ell(x - 4, y - 4, 4, 4, WHITE)

# Christmas tree, left, slightly leaning after the raid
poly([(150, 120), (58, 330), (242, 330)], GREEN2)
poly([(150, 230), (38, 470), (262, 470)], GREEN)
poly([(150, 360), (26, 620), (278, 620)], GREEN2)
rect(132, 612, 38, 62, BROWN2)
# star
star = []
for i in range(10):
    a = -math.pi / 2 + i * math.pi / 5
    r = 42 if i % 2 == 0 else 18
    star.append((150 + r * math.cos(a), 104 + r * math.sin(a)))
poly(star, GOLD)
for i, (x, y) in enumerate([(120, 260), (185, 300), (95, 400), (205, 430),
                             (140, 500), (70, 545), (225, 560), (160, 390)]):
    ell(x, y, 15, 15, [RED, GOLD, (240, 130, 170), (110, 200, 230)][i % 4])
    ell(x - 5, y - 5, 4, 4, WHITE)
# fallen baubles and a tipped gift by the tree
for x, y, c in [(300, 700, RED), (255, 735, GOLD), (340, 742, (110, 200, 230))]:
    ell(x, y, 17, 17, c); ell(x - 5, y - 6, 5, 5, WHITE)
poly([(52, 668), (150, 640), (168, 716), (70, 744)], (52, 120, 140))
stroke(60, 690, 160, 664, 12, GOLD)

# ruined dinner table, right: cloth askew, everything toppled
rect(560, 618, 26, 210, BROWN2); rect(940, 618, 26, 210, BROWN2)
poly([(520, 560), (1000, 536), (1000, 640), (520, 664)], CREAM)
poly([(520, 560), (1000, 536), (1000, 572), (520, 598)], (236, 218, 188))
# big sauce spill running off the cloth
ell(760, 585, 190, 34, SAUCE)
poly([(700, 600), (726, 600), (720, 676), (706, 676)], SAUCE)
ell(713, 686, 22, 10, SAUCE)
# turkey carcass: body, exposed bone, one drumstick on the floor
ell(800, 528, 132, 72, (168, 96, 44))
ell(800, 516, 112, 56, (190, 114, 54))
ell(742, 500, 44, 30, CREAM)                      # carved-away patch
stroke(858, 492, 930, 446, 20, WHITE)             # drumstick bone
ell(936, 440, 20, 20, WHITE); ell(916, 428, 17, 17, WHITE)
ell(845, 500, 42, 34, (150, 80, 36))
# toppled goblet + wine pool, fallen candle, scattered peas & sprouts
ell(612, 556, 52, 17, (150, 24, 40))
poly([(600, 528), (648, 540), (640, 566), (596, 554)], (210, 225, 232))
stroke(640, 548, 682, 536, 8, GREY)
poly([(880, 566), (964, 590), (958, 610), (874, 586)], WHITE)   # candle
ell(972, 600, 12, 16, (250, 170, 60))
for x, y in [(580, 610), (660, 628), (905, 622), (950, 560), (700, 548)]:
    ell(x, y, 12, 12, (86, 160, 70))
# broken plate shards on the floor
poly([(600, 858), (676, 838), (668, 884)], WHITE)
poly([(700, 896), (758, 876), (750, 916)], GREY)
stroke(612, 856, 660, 850, 5, GREY)
ell(806, 838, 44, 28, (168, 96, 44))              # escaped drumstick
stroke(840, 824, 888, 800, 15, WHITE); ell(894, 796, 15, 15, WHITE)

# ---- the dog: huge, centre-left, sitting, caught mid-innocence ----
# tail thumping guiltily behind
stroke(238, 850, 128, 770, 44, BROWN2)
ell(122, 762, 30, 30, TAN)
# haunches and body
ell(392, 790, 196, 178, INK)
ell(392, 782, 186, 168, BROWN)
ell(392, 812, 118, 128, TAN)                      # chest
ell(262, 880, 92, 62, BROWN2); ell(522, 880, 92, 62, BROWN2)
# front legs, paws planted in the evidence
rect(318, 800, 52, 150, BROWN); rect(420, 800, 52, 150, BROWN)
ell(344, 956, 56, 30, TAN); ell(446, 956, 56, 30, TAN)
ell(330, 948, 26, 16, SAUCE); ell(462, 950, 24, 15, SAUCE)   # red paws!
for x in (318, 344, 370, 420, 446, 472):
    stroke(x, 940, x, 966, 5, BROWN2)
# red paw prints trailing away from the table
for x, y, s in [(560, 940, 1.0), (640, 972, 0.9), (724, 938, 0.8), (800, 968, 0.7)]:
    ell(x, y, int(20 * s), int(15 * s), SAUCE)
    for dx in (-20, 0, 20):
        ell(x + dx * s, y - 22 * s, int(8 * s), int(10 * s), SAUCE)
# floppy ears
ell(238, 500, 62, 140, BROWN2); ell(548, 500, 62, 140, BROWN2)
ell(246, 520, 36, 104, (88, 52, 28)); ell(540, 520, 36, 104, (88, 52, 28))
# head
ell(393, 478, 178, 162, INK)
ell(393, 470, 168, 152, BROWN)
ell(393, 402, 120, 62, (164, 110, 64))            # forehead light
# Santa hat, knocked sideways by the crime
poly([(300, 340), (470, 302), (560, 196), (614, 240), (512, 376), (340, 392)], RED)
rect(288, 330, 232, 38, WHITE)
ell(606, 262, 34, 34, WHITE)
# muzzle with gravy all over it
ell(393, 566, 104, 74, TAN)
ell(336, 606, 30, 15, SAUCE); ell(452, 600, 26, 13, SAUCE)
ell(393, 622, 30, 13, SAUCE); ell(376, 638, 9, 14, SAUCE)
ell(393, 524, 40, 29, INK)                        # nose
ell(379, 514, 13, 9, (120, 110, 110))
arc(393, 576, 46, 0.25 * math.pi, 0.75 * math.pi, 7, INK)   # tiny guilty mouth
# wide innocent eyes, pupils slid sideways toward the turkey
for cx in (318, 468):
    ell(cx, 452, 42, 48, WHITE)
    ell(cx + 17, 458, 19, 23, INK)
    ell(cx + 23, 448, 7, 7, WHITE)
# raised, pleading eyebrows
arc(318, 420, 44, 1.15 * math.pi, 1.85 * math.pi, 12, BROWN2)
arc(468, 420, 44, 1.15 * math.pi, 1.85 * math.pi, 12, BROWN2)
# a sprout stuck to one cheek, for the road
ell(512, 560, 20, 20, (86, 160, 70)); ell(506, 552, 7, 7, (130, 200, 110))

def save(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    try:
        save("/output/entry.png")
    except OSError:
        save("entry.png")
