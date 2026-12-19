# It Was the Mouse -- one-frame denial gag, drawn with the standard library only.
# Anchor: a haloed cat sits on the keyboard, one paw still planted on the red
# ENTER key that just sent gibberish to the boss and 46 others, while the
# other paw points accusingly at a tiny shrugging mouse. "HIM."
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W - 1, x1)
    y0, y1 = max(0, y0), min(H - 1, y1)
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx), y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]), y, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def ring(cx, cy, rx, ry, w, c, tilt=0.0, a0=0.0, a1=math.tau):
    steps = 220
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x, y = rx * math.cos(a), ry * math.sin(a)
        xr = cx + x * math.cos(tilt) - y * math.sin(tilt)
        yr = cy + x * math.sin(tilt) + y * math.cos(tilt)
        circle(xr, yr, w / 2, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    ":": "00000 00100 00100 00000 00100 00100 00000",
    "+": "00000 00100 00100 01110 00100 00100 00000",
    ";": "00000 00100 00100 00000 00100 00100 01000",
    ".": "00000 00000 00000 00000 00000 00110 00110",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, scale, c):
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "]).split()
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + gx * scale + scale - 1,
                         y + gy * scale + scale - 1, c)
        x += 6 * scale
    return x


def text_w(s, scale):
    return len(s) * 6 * scale - scale


# palette
WALL = (250, 231, 199)
WALL2 = (244, 214, 168)
DESK = (146, 96, 58)
DESK2 = (120, 76, 44)
NAVY = (31, 42, 68)
SCREEN = (214, 243, 252)
INK = (35, 40, 58)
RED = (224, 49, 49)
ORANGE = (245, 158, 66)
ORANGE_D = (214, 110, 38)
CREAM = (255, 243, 222)
PINK = (248, 150, 160)
GREY = (150, 158, 172)
GREY_D = (104, 112, 128)
GOLD = (250, 199, 44)
WHITE = (255, 255, 255)
KEY = (226, 232, 240)
KEY_D = (71, 85, 105)

# room: warm wall over a wooden desk
for y in range(H):
    t = y / H
    c = tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3))
    rect(0, y, W - 1, y, c)
rect(0, 756, W - 1, H - 1, DESK)
rect(0, 756, W - 1, 776, DESK2)
for x in range(40, W, 170):
    line(x, 790, x + 90, 790, 5, DESK2)

# monitor, top right: the crime scene evidence, glowing
rrect(548, 58, 988, 478, 26, NAVY)
rrect(572, 82, 964, 424, 14, SCREEN)
rect(572, 82, 964, 138, (147, 197, 253))
text(592, 96, "TO: BOSS + 46", 4, INK)
text(592, 166, "ASDFGHJKL;", 5, INK)
text(592, 222, "ASDFGHJKL;", 5, INK)
text(592, 278, "QWERTYUIOP", 5, (90, 110, 140))
# red SENT stamp, slightly overlapping the gibberish
for i in range(6):
    rrect(700 - i, 336 - i, 940 + i, 410 + i, 10, RED)
rrect(706, 342, 934, 404, 8, SCREEN)
text(736, 352, "SENT!", 6, RED)
rect(742, 478, 794, 540, NAVY)
rrect(672, 536, 864, 562, 10, NAVY)

# keyboard across the desk, one giant red ENTER key
poly([(86, 792), (938, 792), (992, 1006), (32, 1006)], KEY_D)
poly([(104, 808), (920, 808), (968, 990), (56, 990)], (51, 65, 85))
for row in range(3):
    y = 822 + row * 52
    for col in range(11):
        x = 118 + col * 62 + row * 10
        if row == 2 and col > 7:
            continue
        rrect(x, y, x + 50, y + 40, 7, KEY)
rrect(688, 918, 940, 986, 10, RED)
text(706, 946, "ENTER", 5, WHITE)

# cat tail curling out from behind the body, striped tip up
line(580, 826, 686, 792, 46, ORANGE)
line(686, 792, 736, 700, 42, ORANGE)
line(736, 700, 726, 622, 38, ORANGE)
circle(726, 614, 24, CREAM)
line(700, 748, 748, 726, 14, ORANGE_D)
line(724, 676, 764, 662, 14, ORANGE_D)

# body sitting squarely ON the keyboard
ellipse(402, 682, 212, 196, ORANGE)
ellipse(402, 726, 128, 132, CREAM)
for sx, sy in ((268, 586), (300, 640), (520, 600), (492, 652)):
    line(sx, sy, sx + 44, sy + 12, 15, ORANGE_D)

# ears, then the huge denying head
poly([(252, 318), (282, 128), (404, 238)], ORANGE)
poly([(552, 318), (522, 128), (400, 238)], ORANGE)
poly([(286, 282), (300, 178), (366, 240)], PINK)
poly([(518, 282), (504, 178), (438, 240)], PINK)
ellipse(402, 372, 196, 178, ORANGE)
ellipse(402, 448, 116, 82, CREAM)
for sx in (336, 402, 468):
    line(sx, 216, sx, 262, 17, ORANGE_D)
line(240, 372, 292, 384, 15, ORANGE_D)
line(564, 372, 512, 384, 15, ORANGE_D)

# crooked halo: innocence, attempted
ring(402, 118, 104, 30, 17, GOLD, tilt=-0.16)

# wide innocent eyes, pupils slid toward the mouse he is blaming
ellipse(322, 372, 52, 62, WHITE)
ellipse(482, 372, 52, 62, WHITE)
circle(300, 392, 25, INK)
circle(460, 392, 25, INK)
circle(292, 382, 8, WHITE)
circle(452, 382, 8, WHITE)
# raised brows, the universal "who, me?"
line(268, 292, 356, 274, 13, ORANGE_D)
line(448, 274, 536, 292, 13, ORANGE_D)
# pink nose, tiny whistling mouth off to one side
poly([(386, 438), (418, 438), (402, 458)], PINK)
ring(452, 482, 17, 14, 8, INK)
line(402, 458, 402, 476, 7, INK)
# blush and whiskers
ellipse(262, 452, 34, 18, PINK)
ellipse(542, 452, 34, 18, PINK)
for dy in (-18, 0, 18):
    line(282, 452 + dy // 2, 168, 438 + dy, 6, WHITE)
    line(522, 452 + dy // 2, 636, 438 + dy, 6, WHITE)
# one guilty sweat drop
poly([(606, 300), (584, 348), (628, 348)], (96, 184, 245))
circle(606, 352, 22, (96, 184, 245))

# left paw points accusingly down at the mouse
line(252, 640, 176, 724, 62, ORANGE)
ellipse(162, 736, 48, 38, CREAM)
line(142, 756, 102, 794, 26, CREAM)
circle(100, 796, 15, CREAM)
# right paw stretches out and stays planted on ENTER
line(548, 668, 756, 862, 66, ORANGE)
ellipse(820, 900, 82, 46, CREAM)
for tx in (776, 820, 864):
    line(tx, 870, tx, 902, 9, PINK)
# impact marks where the paw hit the key
for a in (-0.9, -0.45, 0.0, 0.45):
    x1 = 820 + 118 * math.sin(a)
    y1 = 900 - 92 * math.cos(a)
    line(x1, y1, x1 + 34 * math.sin(a), y1 - 34 * math.cos(a), 11, GOLD)

# the accused: a tiny mouse, shrugging for its life
line(96, 930, 34, 972, 10, PINK)
ellipse(128, 906, 62, 52, GREY)
ellipse(128, 922, 36, 32, (226, 232, 240))
circle(92, 848, 27, GREY)
circle(164, 848, 27, GREY)
circle(92, 848, 15, PINK)
circle(164, 848, 15, PINK)
circle(128, 878, 40, GREY)
circle(112, 872, 7, INK)
circle(144, 872, 7, INK)
circle(128, 890, 8, PINK)
line(104, 896, 66, 906, 5, WHITE)
line(152, 896, 190, 906, 5, WHITE)
# both little arms up: "don't look at me"
line(84, 916, 48, 878, 15, GREY_D)
line(172, 916, 208, 878, 15, GREY_D)
poly([(214, 824), (200, 852), (228, 852)], (96, 184, 245))
circle(214, 856, 14, (96, 184, 245))

# speech bubble, one word of denial
ellipse(150, 128, 128, 82, WHITE)
poly([(222, 182), (300, 252), (196, 204)], WHITE)
ring(150, 128, 128, 82, 9, INK)
text(150 - text_w("HIM.", 9) // 2, 128 - 32, "HIM.", 9, INK)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    size = write_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
