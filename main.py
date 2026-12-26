#!/usr/bin/env python3
"""The Rolling-Pin Getaway Cart.

A wordless kitchen-counter rescue drawn from scratch with the Python
standard library only: a tiny hamster, rope over one shoulder, hauls a
giant croissant that he has rigged onto a cracker-wheeled cart with a
rolling-pin axle, away from its empty plate. Renders at 2x with its own
scanline rasterizer, box-downsamples for anti-aliasing, and writes a
1024x1024 PNG with a hand-rolled encoder. No text anywhere.
"""
import math
import os
import struct
import zlib

S = 2
W = 1024 * S
H = 1024 * S
px = bytearray(W * H * 3)


def span(y, x0, x1, color, alpha=255):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    base = (y * W + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        px[base:base + n * 3] = bytes(color) * n
    else:
        r, g, b = color
        ia = 255 - alpha
        for i in range(base, base + n * 3, 3):
            px[i] = (r * alpha + px[i] * ia) // 255
            px[i + 1] = (g * alpha + px[i + 1] * ia) // 255
            px[i + 2] = (b * alpha + px[i + 2] * ia) // 255


def rect(x, y, w, h, color, alpha=255):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, int(cx - dx), int(cx + dx), color, alpha)


def polygon(points, color, alpha=255):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i]), int(nodes[i + 1]), color, alpha)


def rot_ellipse(cx, cy, rx, ry, deg, color, alpha=255):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    polygon(pts, color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, r, color, alpha=255):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], r, color, alpha)
        prev = p


def vgrad(x, y, w, h, top, bottom):
    for yy in range(int(y), int(y + h)):
        t = (yy - y) / max(1, h)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        rect(x, yy, w, 1.2, c)


# ---------- palette ----------
INK = (74, 44, 28)
WALL_T = (252, 226, 188)
WALL_B = (244, 196, 148)
TILE = (250, 214, 172)
TILE_LINE = (226, 176, 128)
WOOD_T = (186, 124, 74)
WOOD_B = (138, 82, 46)
WOOD_LINE = (112, 62, 34)
SKY_T = (168, 216, 240)
SKY_B = (253, 236, 190)
CROIS = (222, 144, 62)
CROIS_L = (246, 184, 96)
CROIS_D = (176, 98, 38)
CROIS_XD = (138, 68, 26)
HAM = (240, 178, 110)
HAM_L = (252, 226, 190)
HAM_D = (196, 126, 66)
CREAM = (255, 248, 232)
ROPE = (150, 108, 62)
RED = (198, 74, 60)
TEAL = (74, 138, 132)

# ---------- kitchen ----------
vgrad(0, 0, 1024, 640, WALL_T, WALL_B)
# backsplash tiles
for row in range(4):
    y = 470 + row * 44
    rect(0, y, 1024, 3, TILE_LINE, 160)
    for col in range(9):
        x = col * 128 + (64 if row % 2 else 0)
        rect(x, y, 3, 44, TILE_LINE, 140)
rect(0, 640, 1024, 8, WOOD_LINE)
vgrad(0, 648, 1024, 376, WOOD_T, WOOD_B)
for i, y in enumerate((716, 796, 884, 972)):
    rect(0, y, 1024, 4, WOOD_LINE, 150)
for x, y, ln in ((90, 760, 210), (560, 756, 260), (180, 845, 300),
                 (700, 848, 220), (60, 930, 340), (620, 935, 300)):
    capsule(x, y, x + ln, y, 2.2, WOOD_LINE, 90)
# warm light wash from window
polygon([(120, 120), (380, 120), (760, 760), (240, 760)], (255, 240, 190), 46)

# window, top left
rect(64, 56, 330, 356, (255, 250, 238))
vgrad(84, 76, 290, 316, SKY_T, SKY_B)
ellipse(300, 150, 46, 46, (255, 214, 92))
ellipse(300, 150, 62, 62, (255, 224, 130), 70)
ellipse(160, 140, 58, 24, CREAM, 235)
ellipse(205, 126, 44, 20, CREAM, 235)
ellipse(172, 384, 88, 40, (150, 196, 140), 200)
ellipse(308, 392, 66, 34, (128, 182, 124), 200)
rect(220, 76, 14, 316, (255, 250, 238))
rect(84, 224, 290, 14, (255, 250, 238))
rect(64, 56, 330, 356, INK, 0)
for x, y, w, h in ((64, 56, 330, 10), (64, 402, 330, 10),
                   (64, 56, 10, 356), (384, 56, 10, 356)):
    rect(x, y, w, h, (146, 96, 58))
# curtains
polygon([(64, 56), (150, 56), (128, 250), (96, 330), (64, 300)], RED)
polygon([(394, 56), (308, 56), (330, 250), (362, 330), (394, 300)], RED)
for i in range(4):
    capsule(84 + i * 16, 70, 80 + i * 13, 290, 3, (160, 52, 44), 160)
    capsule(374 - i * 16, 70, 378 - i * 13, 290, 3, (160, 52, 44), 160)
rect(48, 412, 362, 16, (146, 96, 58))
# little plant on sill
polygon([(150, 412), (196, 412), (188, 448), (158, 448)], (186, 96, 62))
for dx, dy in ((-26, -34), (0, -46), (26, -34), (-13, -52), (14, -54)):
    capsule(173, 414, 173 + dx, 414 + dy, 5, (84, 150, 84))
    ellipse(173 + dx, 414 + dy, 13, 9, (104, 172, 96))

# shelf + jars, top right; cat witness peeks behind the flour jar
rect(600, 252, 384, 16, (146, 96, 58))
rect(624, 268, 14, 34, (120, 76, 44))
rect(940, 268, 14, 34, (120, 76, 44))
# cat ears + eyes behind jar (witness)
polygon([(838, 108), (850, 58), (876, 98)], (96, 96, 110))
polygon([(896, 98), (920, 58), (934, 110)], (96, 96, 110))
polygon([(846, 100), (854, 74), (868, 96)], (244, 170, 170))
polygon([(904, 96), (916, 74), (926, 102)], (244, 170, 170))
ellipse(886, 112, 56, 46, (110, 110, 126))
ellipse(864, 108, 11, 13, (255, 214, 92))
ellipse(908, 108, 11, 13, (255, 214, 92))
ellipse(864, 108, 4, 10, INK)
ellipse(908, 108, 4, 10, INK)
ellipse(886, 126, 7, 5, (216, 110, 110))
# jars
for x, w, h, fill, lid in ((620, 74, 104, (248, 236, 210), TEAL),
                           (712, 62, 82, (240, 196, 120), RED),
                           (824, 124, 118, (255, 250, 240), (146, 96, 58))):
    rect(x, 252 - h, w, h, fill)
    rect(x - 4, 252 - h - 16, w + 8, 18, lid)
    rect(x + 8, 252 - h + 12, 12, h - 28, CREAM, 120)
ellipse(886, 196, 40, 26, CREAM)  # flour mound in front jar top
# hanging pan
capsule(520, 60, 520, 108, 5, INK)
ellipse(520, 168, 58, 58, (70, 74, 84))
ellipse(520, 168, 44, 44, (96, 102, 114))
ellipse(504, 150, 16, 10, (170, 178, 190), 160)

# ---------- empty plate + crumb trail (where it came from) ----------
ellipse(168, 742, 128, 34, (90, 52, 30), 90)
ellipse(168, 730, 132, 36, CREAM)
ellipse(168, 728, 104, 27, (238, 226, 204))
ellipse(168, 727, 72, 18, (250, 242, 224))
arc(168, 728, 118, 31, 15, 165, 3, (196, 170, 140))
for x, y, r in ((150, 724, 7), (186, 730, 5), (168, 718, 4),
                (262, 762, 6), (300, 778, 5), (248, 790, 4),
                (330, 800, 4), (214, 776, 5)):
    ellipse(x, y, r, r * 0.7, CROIS_D)

# ---------- cart: plank, cracker wheels, rolling-pin axle ----------
ellipse(505, 880, 300, 34, (80, 44, 24), 110)
# rolling-pin axle behind wheels
capsule(352, 806, 668, 806, 17, (232, 196, 150))
capsule(288, 806, 356, 806, 11, (196, 140, 92))   # rolling-pin handles
capsule(664, 806, 726, 806, 11, (196, 140, 92))
ellipse(284, 806, 14, 14, (168, 110, 64))
ellipse(730, 806, 14, 14, (168, 110, 64))
# wheels (round crackers)
for cx in (392, 628):
    ellipse(cx, 806, 74, 74, (206, 150, 84))
    ellipse(cx, 806, 74, 74, CROIS_XD, 0)
    arc(cx, 806, 68, 68, 0, 360, 5, (160, 104, 50))
    ellipse(cx, 806, 56, 56, (224, 172, 104))
    for dx, dy in ((-30, -22), (0, -34), (30, -22), (-36, 8), (36, 8),
                   (-22, 30), (8, 34), (30, 26), (0, 0)):
        ellipse(cx + dx, 806 + dy, 6, 6, (170, 112, 56))
    ellipse(cx, 806, 15, 15, (146, 96, 58))
    ellipse(cx, 806, 6, 6, INK)
# plank + side rails + support struts
polygon([(268, 724), (742, 724), (726, 762), (284, 762)], (168, 110, 64))
rect(268, 716, 474, 12, (196, 138, 84))
for x in (330, 470, 610):
    capsule(x, 760, x - 6, 800, 7, (120, 76, 44))
capsule(742, 730, 792, 700, 8, (146, 96, 58))  # cart handle stub

# ---------- giant croissant on the cart ----------
# true crescent band: outer arc over the top, concave underside, pointed
# tips curling down to the plank; rolled segments shrink toward the tips
body = []
for i in range(41):  # outer arc, left tip -> right tip
    a = math.pi - math.pi * i / 40
    body.append((500 + 312 * math.cos(a), 718 - 218 * math.sin(a)))
for i in range(41):  # concave underside back, right tip -> left tip
    a = math.pi * i / 40
    body.append((500 + 312 * math.cos(a), 718 - 92 * math.sin(a)))
polygon([(x + 4, y + 10) for x, y in body], CROIS_XD, 120)
polygon(body, CROIS)
segs = [  # cx, cy, rx, ry, angle along the crescent spine
    (240, 696, 46, 30, 48), (322, 634, 70, 52, 32), (416, 590, 92, 70, 16),
    (508, 576, 100, 78, 0), (600, 590, 92, 70, -16), (692, 634, 70, 52, -32),
    (768, 696, 44, 30, -48),
]
for cx, cy, rx, ry, a in segs:
    rot_ellipse(cx, cy, rx, ry, a, CROIS)
for cx, cy, rx, ry, a in segs:  # soft baked sheen per roll
    rot_ellipse(cx - rx * 0.12, cy - ry * 0.36, rx * 0.54, ry * 0.32, a,
                CROIS_L, 110)
for cx, cy, rx, ry, a in segs[1:-1]:  # seams across the band between rolls
    rad = math.radians(a + 90)
    capsule(cx - math.cos(rad) * rx * 0.30, cy - math.sin(rad) * ry * 0.82,
            cx + math.cos(rad) * rx * 0.30, cy + math.sin(rad) * ry * 0.82,
            4, CROIS_D, 140)
for x, y, r in ((492, 518, 6), (566, 532, 5), (416, 556, 5), (644, 562, 4)):
    ellipse(x, y, r, r * 0.7, CROIS_L)
# wooden chocks wedged at both tips so the croissant cannot roll off

# ---------- hamster hauling, front right ----------
ellipse(858, 884, 118, 24, (80, 44, 24), 110)
# braced feet + legs
rot_ellipse(806, 856, 42, 17, -14, HAM_D)
rot_ellipse(902, 862, 46, 17, 8, HAM_D)
for x in (778, 796, 884, 904):
    capsule(x, 862, x - 4, 874, 4, INK, 170)
capsule(822, 800, 808, 850, 21, HAM)
capsule(884, 806, 900, 854, 21, HAM)
# body leaning into the pull
rot_ellipse(852, 742, 92, 104, -24, HAM)
rot_ellipse(876, 762, 62, 78, -24, HAM_L)
arc(852, 742, 92, 104, 96, 268, 5, HAM_D, 170)
# back patch
rot_ellipse(806, 700, 44, 58, -30, HAM_D, 210)
# tail nub
ellipse(776, 792, 20, 16, HAM_L)
# head, cheeks stuffed, determined
ellipse(916, 632, 74, 68, HAM)
ellipse(878, 576, 27, 27, HAM)          # ear
ellipse(878, 576, 14, 14, (244, 170, 170))
ellipse(946, 678, 46, 38, HAM_L)        # cheek pouch
ellipse(890, 686, 40, 34, HAM_L)
ellipse(942, 646, 30, 24, HAM_L)        # muzzle
ellipse(966, 634, 11, 9, (216, 110, 110))  # nose
# squeezed-shut determined eye (chevron) + angled brow above it
capsule(908, 606, 928, 618, 5.5, INK)
capsule(928, 618, 908, 632, 5.5, INK)
capsule(902, 588, 938, 600, 6, INK)
# two buck teeth under the muzzle
rect(946, 664, 13, 22, CREAM)
rect(961, 664, 13, 22, CREAM)
# blush + sweat
ellipse(902, 652, 15, 10, (244, 150, 130), 170)
for x, y in ((1002, 560), (976, 516), (1010, 626)):
    polygon([(x, y - 20), (x + 11, y + 8), (x - 11, y + 8)], (120, 196, 232))
    ellipse(x, y + 8, 11, 10, (120, 196, 232))
# arms gripping rope over shoulder
capsule(884, 706, 838, 684, 19, HAM)
capsule(908, 722, 856, 706, 17, HAM_D)
ellipse(836, 682, 21, 18, HAM_L)
ellipse(858, 708, 19, 16, HAM_L)

# ---------- taut tow rope: cart -> paws, plus harness ----------
capsule(736, 716, 842, 686, 7, ROPE)
capsule(730, 734, 858, 710, 6, ROPE)
for t in (0.18, 0.38, 0.58, 0.78):  # rope twist ticks
    x = 736 + (842 - 736) * t
    y = 716 + (686 - 716) * t
    capsule(x - 7, y + 7, x + 7, y - 7, 3, (116, 80, 42), 200)
# flour paw-print trail across the foreground counter
for x, y, a in ((120, 928, -18), (220, 958, 12), (330, 936, -10),
                (448, 966, 14), (566, 940, -12), (684, 968, 10)):
    rot_ellipse(x, y, 17, 12, a, CREAM, 150)
    for dx in (-14, 0, 14):
        ellipse(x + dx, y - 18, 6, 7, CREAM, 150)

# strain / motion marks + rolling crumbs
for x, y, ln, a in ((700, 880, 64, 0), (756, 916, 84, 0), (300, 916, 70, 0)):
    capsule(x, y, x + ln, y, 5, WOOD_LINE, 130)
for x, y, r in ((724, 846, 6), (756, 824, 5), (282, 852, 5), (660, 872, 4)):
    ellipse(x, y, r, r * 0.7, CROIS_D)
# vignette corners
for cx, cy in ((0, 0), (1024, 0), (0, 1024), (1024, 1024)):
    ellipse(cx, cy, 340, 340, (120, 62, 30), 26)

# ---------- downsample + PNG ----------
out = bytearray(1024 * 1024 * 3)
for y in range(1024):
    r0 = (2 * y) * W * 3
    r1 = (2 * y + 1) * W * 3
    o = y * 1024 * 3
    for x in range(1024):
        i0 = r0 + 6 * x
        i1 = r1 + 6 * x
        j = o + 3 * x
        out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
        out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
        out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2

raw = bytearray()
for y in range(1024):
    raw.append(0)
    raw += out[y * 3072:(y + 1) * 3072]


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(dest_dir, exist_ok=True)
dest = os.path.join(dest_dir, "entry.png")
with open(dest, "wb") as f:
    f.write(png)
os.chmod(dest, 0o644)
print(dest, len(png))
