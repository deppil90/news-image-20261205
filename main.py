#!/usr/bin/env python3
"""news-image-20261205: one image summing up the world news of Saturday 5 December 2026.

Pure standard library. Draws a 1024x1024 newspaper front page procedurally
into a pixel buffer and writes it as a PNG with zlib. No network, no
timestamps, no randomness: running it twice writes byte-identical output.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, '1' = ink. All-caps newspaper face.
F = {
"A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
"B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
"C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
"D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
"E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
"F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
"G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
"H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
"I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
"J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
"K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
"L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
"M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
"N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
"O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
"P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
"Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
"R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
"S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
"T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
"U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
"V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
"W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
"X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
"Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
"Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
"0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
"1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
"2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
"3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
"4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
"5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
"6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
"7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
"8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
"9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
" ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
"'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
"-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
"/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
"(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
"%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
"$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
"&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
"+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
"!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
"?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
"=": ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
"|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
"*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}

def text_width(s, scale):
    return len(s) * 6 * scale - scale

def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words = s.split(" ")
    lines, cur = [], ""
    for w_ in words:
        trial = w_ if not cur else cur + " " + w_
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = c * (x1 - x0)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def disc_outline(self, cx, cy, r, c, t=3):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t <= d <= r + t:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x + a, y + b, c)

    def tri(self, cx, top, half, h, c):
        # filled triangle pointing up: apex (cx, top), base at top+h
        for yy in range(h):
            w_ = half * yy // h
            for xx in range(cx - w_, cx + w_ + 1):
                self.set(xx, top + yy, c)

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            g = F.get(ch.upper(), F["?"])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, c):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, c)

# ---------------------------------------------------------------- palette
PAPER  = bytes([247, 243, 234])
INK    = bytes([20, 33, 61])     # deep navy
NAVY   = bytes([20, 33, 61])
GOLD   = bytes([176, 141, 44])
WHITE  = bytes([255, 255, 255])
GREY   = bytes([90, 90, 88])
LIGHT  = bytes([232, 226, 214])
RED    = bytes([178, 44, 38])
TEAL   = bytes([14, 110, 110])
BLUE   = bytes([36, 90, 158])
ORANGE = bytes([214, 110, 24])
GREEN  = bytes([46, 125, 60])
PURPLE = bytes([96, 64, 140])

# ---------------------------------------------------------------- icons
def icon_scales(cv, x, y, s, c):
    # scales of justice: post, beam, two hanging pans
    cv.rect(x + 38, y + 8, 4, 58, c)
    cv.rect(x + 8, y + 12, 64, 4, c)
    cv.rect(x + 30, y + 66, 20, 4, c)
    for px in (10, 58):
        cv.line(x + px, y + 16, x + px + 4, y + 34, c, 3)
        cv.line(x + px + 8, y + 16, x + px + 4, y + 34, c, 3)
        cv.tri(x + px + 4, y + 34, 12, 12, c)
    cv.circle(x + 40, y + 10, 5, c)

def icon_burst(cv, x, y, s, c):
    # explosion burst: core disc + radiating spikes
    cv.circle(x + 40, y + 38, 14, c)
    for k in range(8):
        import math
        a = k * math.pi / 4
        x0 = x + 40 + int(18 * math.cos(a))
        y0 = y + 38 + int(18 * math.sin(a))
        x1 = x + 40 + int(36 * math.cos(a))
        y1 = y + 38 + int(36 * math.sin(a))
        cv.line(x0, y0, x1, y1, c, 5)
    cv.circle(x + 40, y + 38, 6, PAPER)

def icon_mountain(cv, x, y, s, c):
    # mine in the mountains: peak, flag, tunnel arch
    cv.tri(x + 40, y + 10, 34, 46, c)
    cv.rect(x + 40, y + 4, 3, 14, c)
    cv.tri(x + 43, y + 4, 8, 7, c)
    cv.rect(x + 30, y + 56, 20, 16, PAPER)
    cv.disc_outline(x + 40, y + 72, 10, c, 3)
    cv.rect(x + 6, y + 72, 68, 4, c)

def icon_placard(cv, x, y, s, c):
    # protest placard: sign board on a stick
    cv.rect(x + 12, y + 10, 56, 34, c)
    cv.rect(x + 20, y + 18, 40, 4, PAPER)
    cv.rect(x + 20, y + 28, 28, 4, PAPER)
    cv.rect(x + 36, y + 44, 6, 30, c)
    cv.rect(x + 26, y + 70, 26, 4, c)

def icon_bank(cv, x, y, s, c):
    # central bank: pediment, columns, steps
    cv.tri(x + 40, y + 8, 34, 20, c)
    cv.rect(x + 12, y + 30, 56, 4, c)
    for i in range(4):
        cv.rect(x + 16 + i * 14, y + 36, 6, 26, c)
    cv.rect(x + 10, y + 62, 60, 4, c)
    cv.rect(x + 6, y + 68, 68, 4, c)

def icon_coin(cv, x, y, s, c):
    # coin with a bold B
    cv.disc_outline(x + 40, y + 38, 30, c, 5)
    cv.circle(x + 40, y + 38, 22, LIGHT)
    cv.text("B", x + 28, y + 18, 6, c)

# ---------------------------------------------------------------- layout
# Six verified stories of Saturday 5 December 2026.
# Sources: Reuters world news summary 5 Dec (Reko Diq hostages; Fort Hood
# execution; migrants off Tunisia), AP/WSJ/CNN 4 Dec (Sarov blast, five
# dead), Al Jazeera via Newsmriti 5 Dec (Lebanon grenade attack), Jagran
# Josh / Observer Voice school headlines 5 Dec (RBI rate hike to 6%),
# WSJ/Decrypt 5 Dec (Bitcoin under $50,000), The Hindu 5 Dec (chess).
PANELS = [
    dict(kicker="UNITED STATES  |  JUSTICE", color=BLUE, icon=icon_scales,
         head="ARMY TO EXECUTE FORT HOOD KILLER",
         body="Nidal Hasan, who killed 13 at Fort Hood in 2009, faces a firing squad at 1pm in Texas."),
    dict(kicker="RUSSIA  |  NUCLEAR", color=RED, icon=icon_burst,
         head="BLAST KILLS FIVE AT RUSSIA'S NUCLEAR CENTRE",
         body="Five die in a gunpowder blast at the Sarov weapons research centre; officials say no radiation risk."),
    dict(kicker="PAKISTAN  |  SECURITY", color=ORANGE, icon=icon_mountain,
         head="HOSTAGES SEIZED AT PAKISTAN COPPER MINE",
         body="Militants attack Barrick's Reko Diq copper-gold project in Balochistan and seize hostages; troops move in."),
    dict(kicker="LEBANON  |  UNREST", color=PURPLE, icon=icon_placard,
         head="GRENADE WOUNDS SOLDIERS IN LEBANON",
         body="A grenade blast injures three soldiers as protests by Hezbollah supporters turn violent in Beirut."),
    dict(kicker="INDIA  |  ECONOMY", color=TEAL, icon=icon_bank,
         head="INDIA'S CENTRAL BANK LIFTS RATE TO 6%",
         body="The Reserve Bank raises its key rate by half a point to 6% to tame inflation; home loan costs rise."),
    dict(kicker="MARKETS  |  CRYPTO", color=GREEN, icon=icon_coin,
         head="BITCOIN SLIDES BELOW $50,000",
         body="The token falls under $50,000 as encryption-security fears grip crypto markets; fear hits a record low."),
]

FOOTER = ("ALSO: EX-TRUMP ADVISER BOLTON JAILED FOR SIX MONTHS  -  PAPUA "
          "UNREST DEATH TOLL RISES TO 62  -  GUKESH DRAWS GAME 9, SINDAROV "
          "LEADS  -  23 MIGRANTS DIE OFF TUNISIA  -  WORLD SOIL DAY")

def draw_panel(cv, p, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 8, p["color"])
    # icon zone on the left
    ix, iy = x + 16, y + 26
    cv.rect(ix, iy, 84, 84, LIGHT)
    p["icon"](cv, ix + 2, iy + 2, 1, p["color"])
    tx = x + 116
    tw = w - 116 - 16
    cv.text(p["kicker"], tx, y + 24, 2, p["color"])
    lines = wrap_text(p["head"], 3, tw)
    yy = y + 52
    for ln in lines[:3]:
        cv.text(ln, tx, yy, 3, INK)
        yy += 26
    body = wrap_text(p["body"], 2, tw)
    yy += 6
    for ln in body[:4]:
        cv.text(ln, tx, yy, 2, GREY)
        yy += 19

def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 104, NAVY)
    cv.text_center("ONE DAY IN THE WORLD", W // 2, 18, 6, WHITE)
    cv.text_center("SATURDAY, 5 DECEMBER 2026", W // 2, 68, 3, GOLD)
    cv.rect(0, 104, W, 4, GOLD)
    cv.text_center("SIX STORIES THAT DEFINED THE DAY", W // 2, 118, 2, INK)
    # grid: 2 cols x 3 rows
    gx, gy, gap = 16, 146, 12
    pw = (W - 2 * gx - gap) // 2
    ph = 252
    for i, p in enumerate(PANELS):
        px = gx + (i % 2) * (pw + gap)
        py = gy + (i // 2) * (ph + gap)
        draw_panel(cv, p, px, py, pw, ph)
    # footer ticker
    fy = gy + 3 * ph + 2 * gap + 12
    cv.rect(0, fy - 8, W, 3, GOLD)
    lines = wrap_text(FOOTER, 2, W - 32)
    yy = fy + 8
    for ln in lines:
        cv.text(ln, 16, yy, 2, INK)
        yy += 19
    return cv

# ---------------------------------------------------------------- PNG out
def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)

if __name__ == "__main__":
    main()
