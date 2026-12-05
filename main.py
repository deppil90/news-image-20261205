#!/usr/bin/env python3
"""One Day in the World - Saturday, 5 December 2026.

Pure-stdlib Python program that draws a 1024x1024 newspaper front page
summing up the world news of Saturday 5 December 2026 and writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: no network, no timestamps, no randomness. Two runs write
byte-identical PNGs.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
PANEL = (252, 250, 244)
INK = (26, 26, 26)
SOFT = (110, 102, 86)
RULE = (178, 168, 148)
RED = (155, 27, 27)
BLUE = (31, 58, 95)
GOLD = (176, 132, 24)
GREEN = (38, 102, 62)
ORANGE = (178, 84, 20)
PURPLE = (88, 52, 110)
TEAL = (22, 102, 102)
CREAM = (232, 222, 200)

# Pixel buffer, row-major RGB.
px = bytearray(W * H * 3)


def fill(c):
    r, g, b = c
    for i in range(0, len(px), 3):
        px[i] = r
        px[i + 1] = g
        px[i + 2] = b


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = c
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i] = r
            px[i + 1] = g
            px[i + 2] = b


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def border(x, y, w, h, c, t=1):
    hline(x, y, w, c, t)
    hline(x, y + h - t, w, c, t)
    vline(x, y, h, c, t)
    vline(x + w - t, y, h, c, t)


def line(x0, y0, x1, y1, c, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    r = t // 2
    while True:
        rect(x - r, y - r, t, t, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)


def circle(cx, cy, r, c, t=1):
    x = 0
    y = r
    d = 1 - r
    while x <= y:
        for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)):
            rect(cx + sx - t // 2, cy + sy - t // 2, t, t, c)
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1


def tri(x0, y0, x1, y1, x2, y2, c):
    pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    if ay == cy:
        return

    def edge_x(y, p, q):
        (ex0, ey0), (ex1, ey1) = p, q
        if ey0 == ey1:
            return ex0
        return ex0 + (ex1 - ex0) * (y - ey0) / (ey1 - ey0)

    for y in range(ay, cy + 1):
        if y < by:
            xa = edge_x(y, (ax, ay), (bx, by))
            xb = edge_x(y, (ax, ay), (cx, cy))
        else:
            xa = edge_x(y, (bx, by), (cx, cy))
            xb = edge_x(y, (ax, ay), (cx, cy))
        lo, hi = (xa, xb) if xa <= xb else (xb, xa)
        rect(int(lo), y, int(hi) - int(lo) + 1, 1, c)


def star(cx, cy, r_out, r_in, n, c, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for i in range(1, len(pts) - 1):
        tri(int(pts[0][0]), int(pts[0][1]),
            int(pts[i][0]), int(pts[i][1]),
            int(pts[i + 1][0]), int(pts[i + 1][1]), c)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".###.", "#....", "#....", "#....", ".###."),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "####.", "#....", "#...."),
    "q": (".....", ".....", ".####", "#...#", ".####", "....#", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
}

FONT.update({
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
})


def glyph_rows(ch):
    return FONT.get(ch, FONT["?"])


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        rows = glyph_rows(ch)
        for ry in range(7):
            row = rows[ry]
            for rx in range(5):
                if row[rx] == "#":
                    rect(cx + rx * scale, y + ry * scale, scale, scale, c)
        cx += 6 * scale
    return cx - x


def text_w(s, scale):
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def draw_text_centered(cx, y, s, scale, c):
    x = cx - text_w(s, scale) // 2
    draw_text(x, y, s, scale, c)
    return x


def wrap_lines(s, max_w, scale):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, max_w, scale, c, leading):
    lines = wrap_lines(s, max_w, scale)
    for i, ln in enumerate(lines):
        draw_text(x, y + i * leading, ln, scale, c)
    return len(lines)


def icon_scales(x, y, s, c):
    cx = x + s // 2
    # base and pole
    rect(x + s * 32 // 100, y + s * 86 // 100, s * 36 // 100, s * 6 // 100, c)
    vline(cx - s * 2 // 100, y + s * 22 // 100, s * 64 // 100, c, s * 4 // 100)
    # beam and finial
    hline(x + s * 12 // 100, y + s * 20 // 100, s * 76 // 100, c, s * 4 // 100)
    disc(cx, y + s * 14 // 100, s * 4 // 100, c)
    # left and right pans
    lx = x + s * 16 // 100
    rx = x + s * 84 // 100
    py = y + s * 24 // 100
    by = y + s * 56 // 100
    tri(lx, py, lx - s * 12 // 100, by, lx + s * 12 // 100, by, c)
    tri(rx, py, rx - s * 12 // 100, by, rx + s * 12 // 100, by, c)
    line(lx, py, lx - s * 12 // 100, by, c, 2)
    line(lx, py, lx + s * 12 // 100, by, c, 2)
    line(rx, py, rx - s * 12 // 100, by, c, 2)
    line(rx, py, rx + s * 12 // 100, by, c, 2)


def icon_mine(x, y, s, c):
    # mountain
    tri(x + s * 4 // 100, y + s * 94 // 100,
        x + s // 2, y + s * 12 // 100,
        x + s * 96 // 100, y + s * 94 // 100, c)
    # tunnel mouth
    rect(x + s * 42 // 100, y + s * 72 // 100, s * 16 // 100, s * 22 // 100, INK)
    disc(x + s // 2, y + s * 72 // 100, s * 8 // 100, INK)
    # loose rocks
    disc(x + s * 22 // 100, y + s * 88 // 100, s * 3 // 100, INK)
    disc(x + s * 78 // 100, y + s * 86 // 100, s * 3 // 100, INK)
    disc(x + s * 66 // 100, y + s * 92 // 100, s * 2 // 100, INK)


def icon_blast(x, y, s, c1, c2):
    cx = x + s // 2
    cy = y + s // 2
    star(cx, cy, s * 46 // 100, s * 20 // 100, 10, c1)
    disc(cx, cy, s * 15 // 100, c2)
    disc(cx - s * 34 // 100, cy - s * 30 // 100, s * 3 // 100, c1)
    disc(cx + s * 36 // 100, cy + s * 28 // 100, s * 3 // 100, c1)
    disc(cx + s * 30 // 100, cy - s * 38 // 100, s * 2 // 100, c2)


def icon_jet(x, y, s, c):
    # fuselage as two triangles forming a tapered body
    tri(x + s * 8 // 100, y + s * 50 // 100,
        x + s * 92 // 100, y + s * 50 // 100,
        x + s * 8 // 100, y + s * 60 // 100, c)
    tri(x + s * 92 // 100, y + s * 50 // 100,
        x + s * 88 // 100, y + s * 58 // 100,
        x + s * 8 // 100, y + s * 60 // 100, c)
    # main wing sweeping down and back
    tri(x + s * 42 // 100, y + s * 56 // 100,
        x + s * 62 // 100, y + s * 56 // 100,
        x + s * 46 // 100, y + s * 90 // 100, c)
    # tail fin
    tri(x + s * 12 // 100, y + s * 52 // 100,
        x + s * 26 // 100, y + s * 52 // 100,
        x + s * 15 // 100, y + s * 26 // 100, c)
    # cockpit window
    disc(x + s * 74 // 100, y + s * 51 // 100, s * 2 // 100, PAPER)


def icon_bank(x, y, s, c, arrow_c):
    # pediment, columns, base
    tri(x + s * 8 // 100, y + s * 30 // 100,
        x + s * 68 // 100, y + s * 30 // 100,
        x + s * 38 // 100, y + s * 10 // 100, c)
    rect(x + s * 8 // 100, y + s * 30 // 100, s * 60 // 100, s * 6 // 100, c)
    for cx in (16, 33, 50):
        rect(x + s * cx // 100, y + s * 40 // 100, s * 8 // 100, s * 42 // 100, c)
    rect(x + s * 6 // 100, y + s * 84 // 100, s * 64 // 100, s * 8 // 100, c)
    # rising arrow on the right
    ax = x + s * 82 // 100
    rect(ax, y + s * 34 // 100, s * 6 // 100, s * 52 // 100, arrow_c)
    tri(ax - s * 7 // 100, y + s * 36 // 100,
        ax + s * 13 // 100, y + s * 36 // 100,
        ax + s * 3 // 100, y + s * 12 // 100, arrow_c)


def icon_coin(x, y, s, gold, dark, arrow_c):
    cx = x + s // 2
    cy = y + s // 2
    disc(cx, cy, s * 42 // 100, gold)
    circle(cx, cy, s * 42 // 100, dark, 3)
    # big B in the middle
    bw = text_w("B", 5)
    draw_text(cx - bw // 2, cy - 17, "B", 5, dark)
    # falling arrow at the lower right
    ax = x + s * 76 // 100
    ay = y + s * 62 // 100
    rect(ax, ay, s * 6 // 100, s * 22 // 100, arrow_c)
    tri(ax - s * 7 // 100, ay + s * 20 // 100,
        ax + s * 13 // 100, ay + s * 20 // 100,
        ax + s * 3 // 100, ay + s * 38 // 100, arrow_c)


def icon_globe(cx, cy, r, c):
    circle(cx, cy, r, c, 2)
    vline(cx, cy - r, 2 * r, c, 2)
    hline(cx - r, cy, 2 * r, c, 2)
    # two latitude arcs as short chords
    w = int(r * 0.86)
    hline(cx - w, cy - r // 2, 2 * w, c, 2)
    hline(cx - w, cy + r // 2, 2 * w, c, 2)


# The day's stories. Headlines are capped for two lines at scale 2;
# decks wrap to about four lines at scale 1 beside the pictogram.
STORIES = [
    ("PAKISTAN - SECURITY",
     "MILITANTS SEIZE HOSTAGES AT REKO DIQ MINE",
     "Gunmen storm Barrick's copper-gold camp in Balochistan at dawn, "
     "taking foreign workers hostage. Troops launch a rescue operation.",
     "AT LEAST 2 AUSTRALIANS AMONG THE HOSTAGES",
     RED, "mine"),
    ("UNITED STATES - JUSTICE",
     "FIRING SQUAD SET FOR FORT HOOD SHOOTER",
     "The Supreme Court clears the way. The Army will execute Nidal Hasan "
     "at 1pm in Texas, its first execution in 65 years.",
     "FIRST US MILITARY EXECUTION IN 65 YEARS",
     BLUE, "scales"),
    ("RUSSIA - NUCLEAR",
     "FIVE KILLED IN BLAST AT SAROV NUCLEAR CENTRE",
     "A gunpowder charge detonates at the weapons research site. "
     "Officials say there is no radiation risk.",
     "NO RADIATION RISK, OFFICIALS SAY",
     ORANGE, "blast"),
    ("MIDDLE EAST - TENSIONS",
     "US F-16 DOWN NEAR HORMUZ AS DRONE DESTROYED",
     "A US fighter crashes in the Strait of Hormuz; the pilot is rescued. "
     "US forces destroy an Iranian sea drone.",
     "PILOT RESCUED AFTER EJECTION",
     TEAL, "jet"),
    ("INDIA - ECONOMY",
     "RBI LIFTS KEY RATE TO 6% IN SURPRISE HIKE",
     "The Reserve Bank raises its repo rate by half a point to tame "
     "inflation, twice the rise markets expected.",
     "INFLATION ABOVE THE 6% LIMIT",
     PURPLE, "bank"),
    ("MARKETS - CRYPTO",
     "BITCOIN SLIDES BELOW $50,000",
     "Quantum-security fears drive the coin to its lowest since August "
     "2024, down 60% from its peak.",
     "DOWN 60% FROM THE OCTOBER PEAK",
     GOLD, "coin"),
]

TICKER = ("ALSO NOTED: Bolton jailed six months. Papua unrest toll rises "
          "to 62. Gukesh draws Game 9 as Sindarov keeps the chess lead. "
          "23 migrants die off Tunisia. Gaza floods kill a child. "
          "Saudi downs a Houthi missile. World Soil Day.")


def draw_icon(name, x, y, s):
    if name == "mine":
        icon_mine(x, y, s, (150, 110, 70))
    elif name == "scales":
        icon_scales(x, y, s, BLUE)
    elif name == "blast":
        icon_blast(x, y, s, ORANGE, GOLD)
    elif name == "jet":
        icon_jet(x, y, s, TEAL)
    elif name == "bank":
        icon_bank(x, y, s, PURPLE, RED)
    elif name == "coin":
        icon_coin(x, y, s, GOLD, INK, RED)


def draw_panel(px0, py0, kicker, headline, deck, fact, accent, icon):
    rect(px0, py0, 480, 240, PANEL)
    border(px0, py0, 480, 240, RULE, 1)
    rect(px0, py0, 480, 5, accent)
    draw_text(px0 + 16, py0 + 16, kicker, 1, accent)
    lines = wrap_lines(headline, 480 - 32, 2)
    for i, ln in enumerate(lines[:2]):
        draw_text(px0 + 16, py0 + 34 + i * 18, ln, 2, INK)
    ix, iy = px0 + 16, py0 + 88
    rect(ix, iy, 128, 128, CREAM)
    border(ix, iy, 128, 128, RULE, 1)
    draw_icon(icon, ix, iy, 128)
    draw_para(px0 + 160, py0 + 92, deck, 480 - 160 - 16, 1, INK, 11)
    hline(px0 + 16, py0 + 222, 480 - 32, RULE, 1)
    draw_text(px0 + 16, py0 + 228, fact, 1, accent)


def draw_masthead():
    draw_text_centered(512, 40, "ONE DAY IN THE WORLD", 5, INK)
    date_w = text_w("SATURDAY, 5 DECEMBER 2026", 2)
    draw_text_centered(512, 92, "SATURDAY, 5 DECEMBER 2026", 2, RED)
    icon_globe(512 - date_w // 2 - 32, 100, 13, BLUE)
    icon_globe(512 + date_w // 2 + 32, 100, 13, BLUE)
    hline(24, 126, 976, INK, 3)
    hline(24, 132, 976, INK, 1)


def draw_ticker():
    hline(24, 912, 976, INK, 2)
    lines = wrap_lines(TICKER, 976, 1)
    for i, ln in enumerate(lines[:2]):
        draw_text(24, 928 + i * 12, ln, 1, INK)
    draw_text(24, 928, "ALSO NOTED:", 1, RED)
    hline(24, 972, 976, RULE, 1)
    draw_text_centered(512, 984, "DRAWN FROM REPORTS OF SATURDAY 5 DECEMBER 2026",
                       1, SOFT)


def build():
    fill(PAPER)
    draw_masthead()
    positions = [(24, 146), (520, 146),
                 (24, 402), (520, 402),
                 (24, 658), (520, 658)]
    for (px0, py0), story in zip(positions, STORIES):
        draw_panel(px0, py0, *story)
    draw_ticker()


def main():
    build()
    data = encode_png()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
