#!/usr/bin/env python3
"""One image: rain starts the second the laundry goes out.

Pure-stdlib rasterizer: draws a flat-color cartoon scene into an RGB
buffer and encodes it as a 1024x1024 PNG. Deterministic, no assets.
"""
import binascii
import os
import struct
import zlib

W = 1024
H = 1024
buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W - 1, x1)
    y0, y1 = max(0, y0), min(H - 1, y1)
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int((r * r - dy * dy) ** 0.5) if abs(dy) <= r else 0
        rect(cx - dx, y, cx + dx, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        dx = int(rx * (1 - t * t) ** 0.5) if abs(t) <= 1 else 0
        rect(cx - dx, y, cx + dx, y, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, w // 2)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        circle(x, y, r, c)


def polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]), y, c)


def polyline(points, w, c):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], w, c)


def drop(cx, cy, s, c):
    """Fat raindrop: round bottom, pointed top."""
    circle(cx, cy, s, c)
    polygon([(cx - s, cy), (cx + s, cy), (cx, cy - s * 2)], c)
    circle(cx - s // 3, cy + s // 4, max(2, s // 4), (220, 240, 255))


def splash(cx, cy, c):
    line(cx - 16, cy, cx - 6, cy - 10, 4, c)
    line(cx + 16, cy, cx + 6, cy - 10, 4, c)
    line(cx, cy - 2, cx, cy - 14, 4, c)


# --- palette -------------------------------------------------------------
SKY_SUN = (168, 220, 252)
SKY_STORM = (110, 130, 152)
SUN = (255, 205, 50)
SUN_EDGE = (240, 165, 30)
CLOUD_DARK = (74, 86, 104)
CLOUD_LIGHT = (96, 110, 130)
GRASS = (88, 178, 96)
GRASS_D = (72, 160, 82)
POST = (120, 82, 44)
POST_D = (92, 62, 32)
INK = (38, 42, 54)
RAIN = (52, 128, 235)
PUDDLE = (110, 183, 233)
SKIN = (242, 196, 155)
HAIR = (70, 48, 32)

# --- sky: sunny left, storm right, diagonal divide -----------------------
rect(0, 0, W - 1, 812, SKY_SUN)
polygon([(560, 0), (W - 1, 0), (W - 1, 812), (820, 812)], SKY_STORM)

# sun with rays, top-left
for ang in range(0, 360, 45):
    import math
    x1 = 150 + int(96 * math.cos(math.radians(ang)))
    y1 = 150 + int(96 * math.sin(math.radians(ang)))
    x2 = 150 + int(130 * math.cos(math.radians(ang)))
    y2 = 150 + int(130 * math.sin(math.radians(ang)))
    line(x1, y1, x2, y2, 12, SUN_EDGE)
circle(150, 150, 74, SUN)
ellipse(150, 150, 74, 74, SUN)
# smug sunglasses: the sun knew exactly when the laundry would go out
rect(96, 128, 140, 152, INK)
rect(160, 128, 204, 152, INK)
rect(140, 134, 160, 142, INK)
rect(76, 132, 96, 140, INK)
rect(204, 132, 224, 140, INK)
rect(104, 134, 122, 140, (255, 255, 255))
rect(168, 134, 186, 140, (255, 255, 255))
for x in range(126, 175):
    import math
    y = 176 + int(12 * math.sin((x - 126) / 49 * math.pi))
    circle(x, y, 4, INK)

# small white cloud on the sunny side
for cx, cy, r in [(330, 120, 42), (385, 105, 52), (445, 122, 40)]:
    circle(cx, cy, r, (255, 255, 255))
rect(300, 118, 478, 152, (255, 255, 255))

# --- storm cloud parked exactly over the clothesline ---------------------
for cx, cy, r in [(520, 210, 74), (620, 180, 92), (730, 175, 96), (835, 205, 78)]:
    circle(cx, cy, r, CLOUD_DARK)
rect(455, 200, 905, 262, CLOUD_DARK)
for cx, cy, r in [(560, 185, 46), (680, 160, 54), (795, 185, 44)]:
    circle(cx, cy, r, CLOUD_LIGHT)
# grumpy cloud face: the sky waited for this moment
circle(655, 215, 10, (30, 36, 48))
circle(725, 215, 10, (30, 36, 48))
line(640, 196, 672, 208, 7, (30, 36, 48))
line(740, 196, 708, 208, 7, (30, 36, 48))
for x in range(662, 719):
    import math
    y = 252 - int(10 * math.sin((x - 662) / 57 * math.pi))
    circle(x, y, 4, (30, 36, 48))

# --- ground ---------------------------------------------------------------
rect(0, 812, W - 1, H - 1, GRASS)
for x in range(0, W, 128):
    rect(x, 812, x + 63, H - 1, GRASS_D)
rect(0, 812, W - 1, 824, (60, 140, 72))

# --- clothesline ----------------------------------------------------------
for px in (104, 912):
    rect(px - 10, 318, px + 10, 830, POST)
    rect(px - 34, 318, px + 34, 336, POST_D)
    rect(px - 16, 812, px + 16, 838, POST_D)


def line_y(x):
    # gentle sag between the posts
    t = (x - 104) / (912 - 104)
    return int(330 + 46 * 4 * t * (1 - t))


for x in range(104, 913, 6):
    circle(x, line_y(x), 4, INK)


def pin(x, c=(245, 220, 120)):
    y = line_y(x)
    rect(x - 5, y - 6, x + 5, y + 22, c)
    rect(x - 5, y + 6, x + 5, y + 10, (200, 170, 80))


def tshirt(x, w, body, trim):
    y = line_y(x + w // 2) + 8
    polygon([(x + 18, y), (x + w - 18, y), (x + w + 14, y + 52),
             (x + w - 8, y + 66), (x + w - 8, y + 190), (x + 8, y + 190),
             (x + 8, y + 66), (x - 14, y + 52)], body)
    ellipse(x + w // 2, y + 4, 26, 12, trim)
    rect(x + 8, y + 176, x + w - 8, y + 190, trim)
    pin(x + 22)
    pin(x + w - 22)
    return y


def towel(x, w, h, base, stripe):
    y = line_y(x + w // 2) + 8
    rect(x, y, x + w, y + h, base)
    rect(x, y + h - 34, x + w, y + h - 22, stripe)
    rect(x, y + h - 16, x + w, y + h - 6, stripe)
    pin(x + 16)
    pin(x + w - 16)
    return y


def pants(x, w, body, trim):
    y = line_y(x + w // 2) + 8
    rect(x, y, x + w, y + 40, body)
    rect(x, y + 40, x + w // 2 - 4, y + 215, body)
    rect(x + w // 2 + 4, y + 40, x + w, y + 215, body)
    rect(x, y, x + w, y + 12, trim)
    rect(x, y + 200, x + w // 2 - 4, y + 215, trim)
    rect(x + w // 2 + 4, y + 200, x + w, y + 215, trim)
    pin(x + 18)
    pin(x + w - 18)
    return y


def dress(x, w, body, trim):
    y = line_y(x + w // 2) + 8
    polygon([(x + 26, y), (x + w - 26, y), (x + w - 34, y + 70),
             (x + w + 6, y + 205), (x - 6, y + 205), (x + 34, y + 70)], body)
    rect(x + 30, y + 62, x + w - 30, y + 78, trim)
    pin(x + 30)
    pin(x + w - 30)
    return y


def sock(x, body, trim, stretch=0):
    y = line_y(x + 16) + 8
    polygon([(x, y), (x + 34, y), (x + 34, y + 78 + stretch),
             (x + 58, y + 96 + stretch), (x + 58, y + 122 + stretch),
             (x, y + 122 + stretch)], body)
    rect(x, y, x + 34, y + 14, trim)
    pin(x + 17)
    return y + 122 + stretch


tshirt(150, 150, (232, 72, 85), (178, 42, 56))
towel(340, 118, 168, (250, 250, 246), (52, 128, 235))
pants(492, 118, (46, 196, 182), (30, 150, 138))
dress(644, 124, (244, 114, 182), (196, 72, 140))
sock(800, (255, 197, 61), (230, 150, 30))
wet_bottom = sock(856, (61, 90, 128), (44, 66, 96), stretch=26)

# wet spots where the first drops have already landed on the clothes
for cx, cy, rx, ry, c in [(545, 470, 26, 20, (30, 150, 138)),
                          (700, 500, 24, 18, (196, 72, 140)),
                          (575, 545, 18, 14, (30, 150, 138)),
                          (392, 420, 20, 15, (190, 220, 245))]:
    ellipse(cx, cy, rx, ry, c)

# drips falling off the already-drenched sock, in a column to its puddle
for dx, dy, s in [(880, 30, 9), (902, 58, 10), (868, 74, 9), (886, 130, 10),
                  (878, 205, 9), (892, 285, 10), (884, 360, 9)]:
    drop(dx, wet_bottom + dy, s, RAIN)
ellipse(886, 966, 92, 20, PUDDLE)
ellipse(886, 966, 52, 11, (150, 205, 242))

# --- first fat raindrops, only over the laundry ---------------------------
drops = [(500, 300, 13), (560, 350, 16), (620, 300, 12), (680, 360, 17),
         (740, 310, 13), (800, 350, 16), (860, 300, 14), (530, 430, 15),
         (650, 450, 14), (770, 440, 15), (880, 420, 13), (590, 520, 12),
         (710, 530, 13), (830, 520, 12), (470, 380, 11), (900, 500, 12)]
for cx, cy, s in drops:
    drop(cx, cy, s, RAIN)
# the rain front creeping toward the still-dry side
drop(440, 330, 10, RAIN)
drop(405, 400, 9, RAIN)
splash(452, 362, RAIN)
# splashes where drops land on clothes and grass
for cx, cy in [(560, 392), (700, 420), (820, 400), (640, 856), (760, 866),
               (880, 850)]:
    splash(cx, cy, RAIN)

# --- the owner, sprinting in with the basket ------------------------------
# motion lines
for yy, x0 in [(700, 930), (760, 950), (820, 935)]:
    line(x0, yy, 1006, yy, 9, (255, 255, 255))
# legs (running pose, heading left)
line(812, 806, 730, 876, 34, (44, 62, 110))
line(730, 876, 678, 942, 30, (44, 62, 110))
line(812, 806, 884, 872, 34, (44, 62, 110))
line(884, 872, 946, 908, 30, (44, 62, 110))
ellipse(670, 950, 30, 13, INK)
ellipse(954, 916, 30, 13, INK)
# torso leaning into the sprint
line(762, 706, 812, 806, 52, (245, 130, 32))
# arms reaching forward, hands gripping the basket rim
line(766, 724, 700, 762, 30, (245, 130, 32))
line(700, 762, 664, 774, 24, SKIN)
line(776, 750, 706, 790, 30, (245, 130, 32))
line(706, 790, 672, 800, 24, SKIN)
circle(660, 776, 13, SKIN)
circle(668, 802, 13, SKIN)
# basket, with one rescued dry shirt already inside
polygon([(612, 758), (712, 758), (696, 836), (628, 836)], (196, 140, 78))
polygon([(640, 758), (688, 758), (680, 730), (648, 730)], (250, 250, 246))
rect(612, 758, 712, 774, (160, 108, 54))
line(624, 796, 700, 796, 5, (160, 108, 54))
line(630, 818, 694, 818, 5, (160, 108, 54))
line(640, 760, 652, 834, 5, (160, 108, 54))
line(676, 760, 672, 834, 5, (160, 108, 54))
# head: eyes up at the cloud, mouth open in betrayal
circle(748, 656, 46, SKIN)
for x in range(706, 791):
    import math
    t = (x - 748) / 46
    if abs(t) <= 1:
        top = 656 - int(46 * (1 - t * t) ** 0.5)
        rect(x, top, x, top + 16, HAIR)
circle(730, 648, 11, (255, 255, 255))
circle(762, 648, 11, (255, 255, 255))
circle(727, 644, 5, INK)
circle(759, 644, 5, INK)
line(716, 628, 740, 622, 6, HAIR)
line(750, 622, 774, 628, 6, HAIR)
ellipse(746, 682, 13, 17, (120, 40, 40))
ellipse(746, 690, 8, 7, (200, 90, 90))
# a drop lands right on the owner's head
drop(748, 578, 11, RAIN)
splash(748, 606, RAIN)


# --- PNG encode ------------------------------------------------------------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
