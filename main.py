#!/usr/bin/env python3
"""One Image: A Snowman Waiting in Line for Hot Coffee.

Pure-stdlib renderer (no PIL in the grader): a tiny supersampled RGB
canvas with span primitives and a hand-rolled PNG encoder (zlib/struct).

The gag in one frame: inside a warm cafe, a snowman queues patiently
behind two humans for the one drink that could melt him. He clutches a
coin, stares longingly at the steaming cup on the counter, and is
already dripping into a little melt puddle of his own -- but he is not
leaving the line.
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)
rng = random.Random(20261222)


def _span(y, x0, x1, color, alpha=255):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    r, g, b = color
    base = (y * CW + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        buf[base:base + n * 3] = bytes((r, g, b)) * n
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        for i in range(base, base + n * 3, 3):
            buf[i] = int(r * a + buf[i] * ia)
            buf[i + 1] = int(g * a + buf[i + 1] * ia)
            buf[i + 2] = int(b * a + buf[i + 2] * ia)


def rect(x0, y0, x1, y1, color, alpha=255):
    for y in range(int(y0 * S), int(y1 * S)):
        _span(y, int(x0 * S), int(x1 * S), color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    y0, y1 = int((cy - ry) * S), int((cy + ry) * S)
    for y in range(y0, y1 + 1):
        t = ((y / S) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, int((cx - dx) * S), int((cx + dx) * S), color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=255):
    ys = [p[1] for p in points]
    y0, y1 = int(min(ys) * S), int(max(ys) * S)
    n = len(points)
    for y in range(y0, y1 + 1):
        fy = y / S
        xs = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if (y_a <= fy < y_b) or (y_b <= fy < y_a):
                xs.append(x_a + (fy - y_a) * (x_b - x_a) / (y_b - y_a))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(xs[i] * S), int(xs[i + 1] * S), color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=255):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist * S / max(1.0, width * S / 3)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def outline_ellipse(cx, cy, rx, ry, width, color, alpha=255):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = 2 * math.pi * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


def arc(cx, cy, r, a0, a1, width, color):
    steps = 40
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


# ------------------------------------------------------------ cafe interior
for y in range(0, 820):
    t = y / 820
    rect(0, y, W, y + 1, (int(250 - 28 * t), int(226 - 34 * t),
                          int(190 - 40 * t)))          # warm cream wall
rect(0, 820, W, H, (150, 98, 62))                      # wooden floor
for i in range(9):
    line(0, 845 + i * 22, W, 845 + i * 22, 4, (122, 76, 46))
for i in range(7):
    line(90 + i * 150, 820, 40 + i * 160, H, 4, (122, 76, 46))

# snowy window, top-left: the cold world he came in from
rect(48, 58, 330, 330, (96, 64, 42))
rect(66, 76, 312, 312, (168, 205, 238))
rect(66, 258, 312, 312, (244, 248, 252))               # snowdrift outside
ellipse(140, 262, 95, 30, (244, 248, 252))
ellipse(262, 268, 80, 26, (244, 248, 252))
line(189, 76, 189, 312, 12, (96, 64, 42))
line(66, 194, 312, 194, 12, (96, 64, 42))
for _ in range(46):
    fx, fy = rng.uniform(78, 302), rng.uniform(86, 250)
    circle(fx, fy, rng.uniform(3, 6), (255, 255, 255))
# little pine tree outside the window
poly([(105, 150), (72, 225), (138, 225)], (46, 120, 82))
poly([(105, 190), (64, 268), (146, 268)], (38, 105, 72))
rect(98, 262, 112, 286, (96, 64, 42))

# hanging lamps with warm glow
for lx in (470, 700, 915):
    line(lx, 0, lx, 88, 7, (70, 50, 38))
    circle(lx, 150, 86, (255, 214, 130), alpha=70)
    poly([(lx - 52, 140), (lx + 52, 140), (lx + 24, 84), (lx - 24, 84)],
         (196, 84, 58))
    circle(lx, 148, 20, (255, 226, 150))

# ------------------------------------------------------------ coffee counter
rect(742, 500, 1024, 548, (96, 64, 42))                # counter top
rect(758, 548, 1024, 880, (128, 84, 54))               # counter body
for i in range(4):
    rect(786 + i * 62, 580, 826 + i * 62, 845, (112, 72, 46))
rect(742, 500, 1024, 518, (150, 104, 68))
# espresso machine behind the counter
rect(880, 330, 1010, 500, (70, 74, 88))
rect(880, 330, 1010, 368, (96, 102, 118))
rect(902, 392, 958, 440, (44, 48, 60))
circle(985, 356, 11, (232, 60, 60))
circle(985, 392, 11, (120, 220, 140))
line(930, 440, 930, 472, 12, (44, 48, 60))
# shelf of cups
rect(770, 300, 1015, 316, (96, 64, 42))
for i, cc in enumerate([(232, 72, 72), (245, 170, 60), (72, 160, 170),
                        (240, 240, 245), (150, 110, 220)]):
    cx = 800 + i * 48
    poly([(cx - 17, 262), (cx + 17, 262), (cx + 13, 300), (cx - 13, 300)], cc)
    arc(cx + 20, 281, 11, -1.2, 1.2, 6, cc)

# barista, waving the next customer forward
bx, by = 838, 500
poly([(bx - 58, by), (bx + 58, by), (bx + 44, by - 118), (bx - 44, by - 118)],
     (52, 110, 120))                                   # apron torso
rect(bx - 44, by - 118, bx + 44, by - 92, (240, 240, 245))
line(bx + 48, by - 100, bx + 104, by - 168, 26, (52, 110, 120))   # waving arm
circle(bx + 108, by - 176, 17, (250, 195, 150))
line(bx - 48, by - 100, bx - 78, by - 30, 26, (52, 110, 120))
circle(bx - 80, by - 22, 15, (250, 195, 150))
circle(bx, by - 178, 56, (250, 195, 150))              # head
poly([(bx - 56, by - 196), (bx - 40, by - 244), (bx + 8, by - 228),
      (bx + 44, by - 246), (bx + 56, by - 196), (bx + 30, by - 214),
      (bx - 30, by - 214)], (60, 42, 30))              # hair
circle(bx - 20, by - 182, 7, (30, 30, 40))
circle(bx + 20, by - 182, 7, (30, 30, 40))
arc(bx, by - 168, 24, 0.25, math.pi - 0.25, 7, (150, 80, 60))
ellipse(bx - 38, by - 162, 12, 8, (248, 160, 140), alpha=170)
ellipse(bx + 38, by - 162, 12, 8, (248, 160, 140), alpha=170)

# THE cup: big, steaming, waiting on the counter
cup_x, cup_y = 788, 500
ellipse(cup_x, cup_y - 4, 58, 13, (210, 200, 190))     # saucer
poly([(cup_x - 44, cup_y - 74), (cup_x + 44, cup_y - 74),
      (cup_x + 34, cup_y - 8), (cup_x - 34, cup_y - 8)], (245, 245, 248))
ellipse(cup_x, cup_y - 74, 44, 12, (110, 66, 38))      # coffee surface
ellipse(cup_x - 12, cup_y - 76, 16, 5, (168, 112, 70))
arc(cup_x + 48, cup_y - 44, 22, -1.25, 1.25, 10, (245, 245, 248))
rect(cup_x - 40, cup_y - 52, cup_x + 40, cup_y - 38, (196, 84, 58))  # sleeve band
for sx, ph in [(cup_x - 22, 0.0), (cup_x + 4, 1.6), (cup_x + 26, 3.1)]:
    prev = None
    for i in range(25):
        t = i / 24
        p = (sx + 13 * math.sin(ph + t * 5.2), cup_y - 92 - t * 108)
        if prev:
            line(prev[0], prev[1], p[0], p[1], 9, (255, 255, 255), alpha=190)
        prev = p

# hanging coffee-cup sign over the counter, clear of the barista's face
line(958, 168, 958, 182, 6, (70, 50, 38))
circle(958, 228, 48, (96, 64, 42))
circle(958, 228, 41, (250, 238, 214))
poly([(935, 220), (977, 220), (972, 250), (940, 250)], (196, 84, 58))
arc(980, 235, 11, -1.25, 1.25, 7, (196, 84, 58))
for sx in (947, 963):
    prev = None
    for i in range(13):
        t = i / 12
        p = (sx + 6 * math.sin(t * 5.0), 212 - t * 28)
        if prev:
            line(prev[0], prev[1], p[0], p[1], 6, (150, 110, 80))
        prev = p


# ------------------------------------------------------------ the queue
def human(cx, ground, coat, pants, skin, hair, phone=False):
    # legs + shoes, side-on, facing right toward the counter
    line(cx - 16, ground - 150, cx - 24, ground - 10, 32, pants)
    line(cx + 18, ground - 150, cx + 30, ground - 10, 32, pants)
    ellipse(cx - 14, ground - 4, 30, 12, (45, 45, 55))
    ellipse(cx + 42, ground - 4, 30, 12, (45, 45, 55))
    poly([(cx - 56, ground - 330), (cx + 56, ground - 330),
          (cx + 46, ground - 140), (cx - 46, ground - 140)], coat)
    rect(cx - 46, ground - 168, cx + 46, ground - 140, coat)
    # arm bent forward, holding a phone / waiting
    line(cx + 40, ground - 300, cx + 82, ground - 228, 28, coat)
    line(cx + 82, ground - 228, cx + 108, ground - 268, 22, skin)
    circle(cx + 110, ground - 272, 15, skin)
    if phone:
        rect(cx + 96, ground - 330, cx + 132, ground - 262, (35, 38, 50))
        rect(cx + 102, ground - 322, cx + 126, ground - 276, (170, 215, 245))
    line(cx - 44, ground - 300, cx - 66, ground - 190, 28, coat)
    circle(cx - 68, ground - 182, 15, skin)
    # head in profile, nose pointing at the coffee
    circle(cx + 6, ground - 392, 54, skin)
    poly([(cx + 52, ground - 398), (cx + 76, ground - 382),
          (cx + 50, ground - 372)], skin)
    poly([(cx - 48, ground - 410), (cx - 34, ground - 458),
          (cx + 22, ground - 452), (cx + 54, ground - 416),
          (cx + 20, ground - 424), (cx - 26, ground - 426)], hair)
    circle(cx + 30, ground - 398, 7, (30, 30, 40))
    arc(cx + 34, ground - 368, 15, 0.3, 1.9, 6, (150, 80, 60))


human(648, 905, (72, 130, 190), (60, 70, 110), (238, 180, 140),
      (40, 32, 28), phone=True)                        # first in line, on phone
human(508, 918, (232, 150, 60), (90, 70, 100), (250, 205, 165),
      (120, 70, 40))                                   # second, patient

# queue rope on posts, in front of the line
for px in (120, 400, 680):
    line(px, 952, px, 838, 13, (90, 70, 50))
    circle(px, 832, 15, (196, 150, 70))
    ellipse(px, 958, 34, 10, (90, 70, 50))
for x0, x1 in [(120, 400), (400, 680)]:
    prev = None
    for i in range(31):
        t = i / 30
        p = (x0 + (x1 - x0) * t, 845 + 44 * 4 * t * (1 - t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], 11, (190, 48, 58))
        prev = p

# ------------------------------------------------------------ the snowman
sx, ground = 248, 928
ellipse(sx + 6, ground + 34, 190, 34, (120, 180, 225))     # melt puddle
ellipse(sx + 6, ground + 30, 150, 26, (150, 205, 245))
outline_ellipse(sx - 70, ground + 34, 52, 11, 5, (220, 242, 255))
outline_ellipse(sx + 92, ground + 40, 38, 9, 5, (220, 242, 255))
# body: two big snowballs, soft blue shadow on the warm side
circle(sx, ground - 118, 148, (248, 251, 255))
ellipse(sx + 78, ground - 92, 78, 104, (205, 226, 248), alpha=160)
circle(sx, ground - 118, 148, (248, 251, 255), alpha=0)
circle(sx + 6, ground - 330, 104, (248, 251, 255))         # head
ellipse(sx + 58, ground - 306, 52, 74, (205, 226, 248), alpha=150)
# coal buttons
for by in (ground - 196, ground - 138, ground - 80):
    circle(sx + 26, by, 13, (35, 38, 50))
# stick arms: one clutching his coin up, one tapping impatiently
line(sx + 108, ground - 196, sx + 196, ground - 282, 13, (96, 64, 42))
line(sx + 196, ground - 282, sx + 232, ground - 326, 10, (96, 64, 42))
line(sx + 196, ground - 282, sx + 244, ground - 268, 10, (96, 64, 42))
line(sx - 112, ground - 190, sx - 196, ground - 118, 13, (96, 64, 42))
line(sx - 196, ground - 118, sx - 232, ground - 152, 10, (96, 64, 42))
line(sx - 196, ground - 118, sx - 238, ground - 96, 10, (96, 64, 42))
# the coin, held high and ready
circle(sx + 238, ground - 330, 30, (245, 190, 60))
circle(sx + 238, ground - 330, 23, (255, 214, 96))
circle(sx + 238, ground - 330, 10, (225, 165, 45))
# red scarf
ellipse(sx + 4, ground - 248, 96, 34, (210, 48, 58))
rect(sx - 78, ground - 248, sx - 34, ground - 140, (210, 48, 58))
for i in range(4):
    line(sx - 72 + i * 12, ground - 140, sx - 72 + i * 12, ground - 112,
         7, (180, 36, 46))
rect(sx - 78, ground - 208, sx - 34, ground - 190, (245, 190, 80))
# face: eyes locked on the coffee, carrot nose pointing the way
circle(sx + 38, ground - 362, 17, (255, 255, 255))
circle(sx + 88, ground - 356, 15, (255, 255, 255))
circle(sx + 47, ground - 360, 9, (28, 30, 42))             # pupils right
circle(sx + 96, ground - 354, 8, (28, 30, 42))
circle(sx + 50, ground - 364, 3, (255, 255, 255))
line(sx + 18, ground - 392, sx + 56, ground - 400, 9, (90, 120, 160))
line(sx + 72, ground - 390, sx + 104, ground - 394, 9, (90, 120, 160))
poly([(sx + 62, ground - 340), (sx + 196, ground - 322),
      (sx + 64, ground - 312)], (245, 128, 40))            # carrot nose
line(sx + 96, ground - 334, sx + 98, ground - 320, 6, (205, 96, 28))
line(sx + 132, ground - 330, sx + 134, ground - 320, 6, (205, 96, 28))
arc(sx + 52, ground - 316, 40, 0.35, 2.2, 9, (90, 110, 150))   # hopeful smile
ellipse(sx - 34, ground - 322, 20, 13, (250, 170, 175), alpha=190)
ellipse(sx + 92, ground - 306, 16, 11, (250, 170, 175), alpha=170)
# earmuffs, because he dressed for the weather he came from
arc(sx + 4, ground - 348, 102, math.pi * 1.08, math.pi * 1.92, 13,
    (72, 160, 170))
circle(sx - 94, ground - 336, 30, (72, 160, 170))
circle(sx - 94, ground - 336, 19, (110, 195, 205))
# melt drips: the cafe is warm and he knows it
for dx, dy, dr in [(sx + 128, ground - 250, 11), (sx - 118, ground - 160, 10),
                   (sx + 142, ground - 120, 12), (sx + 60, ground - 446, 9)]:
    poly([(dx, dy - dr * 2.0), (dx - dr * 0.8, dy + dr * 0.3),
          (dx + dr * 0.8, dy + dr * 0.3)], (120, 185, 235))
    circle(dx, dy + dr * 0.3, dr * 0.85, (120, 185, 235))
    circle(dx - dr * 0.3, dy, dr * 0.28, (225, 245, 255))
# a thought bubble: the cup he is dreaming of
for cx, cy, r in [(sx + 168, ground - 470, 15), (sx + 206, ground - 508, 23),
                  (sx + 268, ground - 560, 66)]:
    circle(cx, cy, r, (255, 255, 255))
    outline_ellipse(cx, cy, r, r, 4, (205, 190, 175))
tx, ty = sx + 268, ground - 560
poly([(tx - 34, ty - 12), (tx + 34, ty - 12), (tx + 26, ty + 38),
      (tx - 26, ty + 38)], (196, 84, 58))
ellipse(tx, ty - 12, 34, 10, (110, 66, 38))
arc(tx + 38, ty + 12, 17, -1.25, 1.25, 8, (196, 84, 58))
for sx2 in (tx - 14, tx + 12):
    prev = None
    for i in range(13):
        t = i / 12
        p = (sx2 + 7 * math.sin(t * 5.0), ty - 26 - t * 30)
        if prev:
            line(prev[0], prev[1], p[0], p[1], 7, (170, 140, 115))
        prev = p
# heart over the thought cup
hx, hy = tx + 44, ty - 52
circle(hx - 11, hy, 13, (232, 72, 96))
circle(hx + 11, hy, 13, (232, 72, 96))
poly([(hx - 23, hy + 4), (hx + 23, hy + 4), (hx, hy + 34)], (232, 72, 96))

# ------------------------------------------------------------- PNG output
raw = bytearray()
for y in range(H):
    raw.append(0)
    row0 = (2 * y) * CW * 3
    row1 = (2 * y + 1) * CW * 3
    for x in range(W):
        i0 = row0 + 6 * x
        i1 = row1 + 6 * x
        raw.append((buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) // 4)
        raw.append((buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) // 4)
        raw.append((buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) // 4)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
