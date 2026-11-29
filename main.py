#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - SATURDAY 28 NOVEMBER 2026.

Pure Python stdlib news-image entry. Draws a 1024x1024 front page summing
up 20 stories that happened or were first reported on 28 Nov 2026.
Own bitmap font, own PNG writer, deterministic, no network, no randomness.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (176, 30, 36)
NAVY = (27, 58, 92)
TEAL = (14, 110, 110)
GOLD = (176, 124, 20)
GREY = (90, 90, 86)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
GREEN = (34, 120, 60)
AMBER = (150, 96, 0)
BLUE = (40, 90, 160)
PURPLE = (110, 60, 140)
REGION = {
    "N AMERICA": (40, 90, 160),
    "S AMERICA": (34, 120, 60),
    "EUROPE": (110, 60, 140),
    "M EAST": (176, 30, 36),
    "AFRICA": (176, 124, 20),
    "ASIA": (14, 110, 110),
    "OCEANIA": (200, 90, 40),
}

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
F = {}
def _g(ch, rows):
    F[ch] = rows

_g("A", ["01110", "10001", "10001", "11111", "10001", "10001", "10001"])
_g("B", ["11110", "10001", "10001", "11110", "10001", "10001", "11110"])
_g("C", ["01110", "10001", "10000", "10000", "10000", "10001", "01110"])
_g("D", ["11110", "10001", "10001", "10001", "10001", "10001", "11110"])
_g("E", ["11111", "10000", "10000", "11110", "10000", "10000", "11111"])
_g("F", ["11111", "10000", "10000", "11110", "10000", "10000", "10000"])
_g("G", ["01110", "10001", "10000", "10111", "10001", "10001", "01111"])
_g("H", ["10001", "10001", "10001", "11111", "10001", "10001", "10001"])
_g("I", ["01110", "00100", "00100", "00100", "00100", "00100", "01110"])
_g("J", ["00111", "00010", "00010", "00010", "00010", "10010", "01100"])
_g("K", ["10001", "10010", "10100", "11000", "10100", "10010", "10001"])
_g("L", ["10000", "10000", "10000", "10000", "10000", "10000", "11111"])
_g("M", ["10001", "11011", "10101", "10101", "10001", "10001", "10001"])
_g("N", ["10001", "11001", "10101", "10011", "10001", "10001", "10001"])
_g("O", ["01110", "10001", "10001", "10001", "10001", "10001", "01110"])
_g("P", ["11110", "10001", "10001", "11110", "10000", "10000", "10000"])
_g("Q", ["01110", "10001", "10001", "10001", "10101", "10010", "01101"])
_g("R", ["11110", "10001", "10001", "11110", "10100", "10010", "10001"])
_g("S", ["01111", "10000", "10000", "01110", "00001", "00001", "11110"])
_g("T", ["11111", "00100", "00100", "00100", "00100", "00100", "00100"])
_g("U", ["10001", "10001", "10001", "10001", "10001", "10001", "01110"])
_g("V", ["10001", "10001", "10001", "10001", "10001", "01010", "00100"])
_g("W", ["10001", "10001", "10001", "10101", "10101", "11011", "10001"])
_g("X", ["10001", "10001", "01010", "00100", "01010", "10001", "10001"])
_g("Y", ["10001", "10001", "01010", "00100", "00100", "00100", "00100"])
_g("Z", ["11111", "00001", "00010", "00100", "01000", "10000", "11111"])
_g("0", ["01110", "10001", "10011", "10101", "11001", "10001", "01110"])
_g("1", ["00100", "01100", "00100", "00100", "00100", "00100", "01110"])
_g("2", ["01110", "10001", "00001", "00110", "01000", "10000", "11111"])
_g("3", ["11111", "00010", "00100", "00010", "00001", "10001", "01110"])
_g("4", ["00010", "00110", "01010", "10010", "11111", "00010", "00010"])
_g("5", ["11111", "10000", "11110", "00001", "00001", "10001", "01110"])
_g("6", ["00110", "01000", "10000", "11110", "10001", "10001", "01110"])
_g("7", ["11111", "00001", "00010", "00100", "01000", "01000", "01000"])
_g("8", ["01110", "10001", "10001", "01110", "10001", "10001", "01110"])
_g("9", ["01110", "10001", "10001", "01111", "00001", "00010", "01100"])
_g(" ", ["00000", "00000", "00000", "00000", "00000", "00000", "00000"])
_g(".", ["00000", "00000", "00000", "00000", "00000", "01100", "01100"])
_g(",", ["00000", "00000", "00000", "00000", "01100", "00100", "01000"])
_g(":", ["00000", "01100", "01100", "00000", "01100", "01100", "00000"])
_g(";", ["00000", "01100", "01100", "00000", "01100", "00100", "01000"])
_g("'", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g("-", ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
_g("/", ["00001", "00010", "00010", "00100", "01000", "01000", "10000"])
_g("(", ["00010", "00100", "01000", "01000", "01000", "00100", "00010"])
_g(")", ["01000", "00100", "00010", "00010", "00010", "00100", "01000"])
_g("%", ["11001", "11010", "00010", "00100", "01000", "01011", "10011"])
_g("+", ["00000", "00100", "00100", "01110", "00100", "00100", "00000"])
_g("!", ["00100", "00100", "00100", "00100", "00100", "00000", "00100"])
_g("?", ["01110", "10001", "00001", "00110", "00100", "00000", "00100"])
_g("&", ["01100", "10010", "10100", "01000", "10101", "10010", "01101"])
_g("=", ["00000", "00000", "11111", "00000", "11111", "00000", "00000"])
_g("*", ["00000", "10101", "01110", "11111", "01110", "10101", "00000"])
_g("$", ["00100", "01111", "10100", "01110", "00101", "11110", "00100"])
_g("[", ["01110", "01000", "01000", "01000", "01000", "01000", "01110"])
_g("]", ["01110", "00010", "00010", "00010", "00010", "00010", "01110"])

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)
for i in range(W * H):
    px[i * 3:i * 3 + 3] = bytes(PAPER)

def setpix(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o:o + 3] = bytes(c)

def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            setpix(xx, yy, c)

def hline(x, y, w, t, c):
    rect(x, y, w, t, c)

def vline(x, y, h, c):
    rect(x, y, 1, h, c)

def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill:
                if d <= r * r:
                    setpix(xx, yy, c)
            else:
                if r * r - 2 * r <= d <= r * r:
                    setpix(xx, yy, c)

def line(x0, y0, x1, y1, c):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        setpix(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)

def poly(pts, c):
    # scanline fill of a simple polygon
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                setpix(x, y, c)

def text(x, y, s, scale, c):
    s = s.upper()
    cx = x
    for ch in s:
        g = F.get(ch, F[" "])
        for r in range(7):
            for cc in range(5):
                if g[r][cc] == "1":
                    rect(cx + cc * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx

def twidth(s, scale):
    return len(s) * 6 * scale - scale

def wrap(s, scale, maxw):
    words = s.split(" ")
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if twidth(t, scale) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def text_wrapped(x, y, s, scale, maxw, c, lh=None):
    lh = lh or (7 * scale + 3)
    yy = y
    for ln in wrap(s, scale, maxw):
        text(x, yy, ln, scale, c)
        yy += lh
    return yy

def chip(x, y, label, bg):
    w_ = twidth(label, 2) + 10
    rect(x, y, w_, 20, bg)
    text(x + 5, y + 3, label, 2, WHITE)
    return x + w_

# ---------------------------------------------------------------- data
# (num, region, headline, summary, source, chip, chip colour)
HEROES = [
    (1, "ASIA", "SCHOOL BLAST KILLS 10 IN AFGHANISTAN",
     "DEPOT BLAST BY SCHOOL IN KUNAR. 110 HURT. BBC",
     "BBC / AL JAZEERA", "CONFIRMED", GREEN),
    (2, "ASIA", "MYANMAR STRIKES KILL DOZENS",
     "WEDDING HIT, 20 DEAD. SCHOOL HIT, 30+ DEAD. REUTERS",
     "REUTERS / GUARDIAN", "REPORTED", AMBER),
    (3, "M EAST", "MISSILE AT RIYADH INTERCEPTED",
     "HOUTHIS CLAIM AIRPORT HITS. SAUDI HITS BACK. REUTERS",
     "REUTERS", "CONFIRMED", GREEN),
    (4, "EUROPE", "RUSSIA: 1,246 DRONES DOWNED",
     "KYIV: 9 KILLED, 7 IN NIZHYN. CEASEFIRE BID. REUTERS",
     "REUTERS / CBS", "CLAIM", AMBER),
]
SECONDARY = [
    (5, "M EAST", "2 MSF STAFF KILLED IN GAZA",
     "STRIKE HITS CLINIC IN GAZA CITY.",
     "MSF / BBC", "CONFIRMED", GREEN),
    (6, "M EAST", "US DISABLES IRAN SHIP",
     "PACIFIC ARCHER HIT IN GULF OF OMAN.",
     "US CENTCOM", "CONFIRMED", GREEN),
    (7, "M EAST", "NETANYAHU OFFERS EISENKOT",
     "EISENKOT MAY LEAD FIRST.",
     "GUARDIAN / CBC", "CONFIRMED", GREEN),
    (8, "ASIA", "TAIWAN: KMT HOLDS TAIPEI",
     "RULING DPP NEARLY DOUBLES AREAS HELD.",
     "JAPAN TIMES", "CONFIRMED", GREEN),
    (9, "OCEANIA", "LABOR LOSES VICTORIA",
     "COALITION WINS. WILSON PREMIER.",
     "GUARDIAN / ABC", "CONFIRMED", GREEN),
    (10, "S AMERICA", "FALKLANDS OIL BID REJECTED",
     "TRIBUNAL: NO SAY OVER SOVEREIGNTY.",
     "BBC / CBS", "CONFIRMED", GREEN),
    (11, "AFRICA", "CULT LEADER GUILTY",
     "123 DEAD. TOLD THEM TO FAST.",
     "BBC / RFI", "CONFIRMED", GREEN),
    (12, "N AMERICA", "BLACK FRIDAY: $13BN RECORD",
     "S+P 500 UP 1.6%. BEST WEEK.",
     "ADOBE / REUTERS", "CONFIRMED", GREEN),
]
ALSO = [
    (13, "S AMERICA", "PERU HELI CRASH KILLS 8 - AP", "AP"),
    (14, "EUROPE", "FRANCE: 44,500 MARCH - REUTERS", "REUTERS"),
    (15, "N AMERICA", "COLLEGE BOARD DATA BREACH - REUTERS", "REUTERS"),
    (16, "AFRICA", "UGANDA EBOLA MRNA TRIAL - AFRICANEWS", "AFRICANEWS"),
    (17, "S AMERICA", "EL NINO FLOODS PERU ECUADOR - GUARDIAN", "GUARDIAN"),
    (18, "S AMERICA", "PALMEIRAS WIN COPA 1-0 - REUTERS", "REUTERS"),
    (19, "EUROPE", "S+P CUTS FRANCE OUTLOOK - FRANCE 24", "FRANCE 24"),
    (20, "EUROPE", "ZELENSKY: TRUMP-PUTIN 'STRANGE' - BBC", "BBC"),
]
TIMELINE = [
    ("OVERNIGHT", "1,246 DRONES", "DOWNED"),
    ("03:45 UTC", "2 MSF STAFF", "KILLED"),
    ("MORNING", "KUNAR BLAST", "10 DEAD"),
    ("MIDDAY", "TAIWAN VOTES", "KMT HOLDS"),
    ("AFTERNOON", "LABOR LOSES", "VICTORIA"),
    ("EVENING", "PALMEIRAS", "WIN COPA 1-0"),
]
REGION_COUNTS = [
    ("N AMERICA", 2), ("S AMERICA", 4), ("EUROPE", 4), ("M EAST", 4),
    ("AFRICA", 2), ("ASIA", 3), ("OCEANIA", 1),
]
# map pins: (story num, x, y) relative to map origin (mx, my)
PINS = [(1, 520, 70), (2, 545, 100), (3, 415, 118), (4, 300, 50),
        (5, 380, 92), (6, 450, 92), (7, 355, 62), (8, 585, 95),
        (9, 565, 130), (10, 120, 120), (11, 315, 105), (12, 70, 60)]

# ---------------------------------------------------------------- art
def draw_burst(cx, cy, r, c):
    for k in range(8):
        ang = k * 3.14159 / 4
        f = 0.9 if k % 2 == 0 else 0.55
        line(cx, cy, int(cx + r * f * math.cos(ang)),
             int(cy + r * f * math.sin(ang)), c)
    circle(cx, cy, r // 3, c)

def hero_art(kind, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    if kind == 0:  # school blast: building + burst
        rect(x + 18, y + 62, 84, 42, NAVY)
        rect(x + 30, y + 76, 16, 28, GOLD)
        rect(x + 74, y + 76, 16, 28, GOLD)
        poly([(x + 14, y + 62), (x + 60, y + 34), (x + 106, y + 62)], RED)
        draw_burst(cx + 18, cy - 28, 26, RED)
        circle(cx + 18, cy - 28, 8, GOLD)
    elif kind == 1:  # airstrike: plane + burst below
        poly([(x + 14, y + 40), (x + 96, y + 52), (x + 14, y + 64)], INK)
        rect(x + 40, y + 30, 10, 44, INK)
        draw_burst(cx, cy + 30, 24, RED)
        circle(cx, cy + 30, 7, GOLD)
        rect(x + 20, y + 92, 80, 6, TEAL)
    elif kind == 2:  # missile intercept: rocket up, shield
        poly([(x + 52, y + 14), (x + 68, y + 44), (x + 52, y + 38), (x + 36, y + 44)], RED)
        rect(x + 48, y + 44, 8, 26, INK)
        draw_burst(cx + 30, cy - 18, 16, GOLD)
        poly([(x + 66, y + 70), (x + 100, y + 70), (x + 100, y + 92), (x + 83, y + 106), (x + 66, y + 92)], TEAL)
        text(x + 74, y + 78, "S", 2, WHITE)
    else:  # drones: quad drones in sky
        for dx, dy in [(30, 30), (80, 22), (55, 55), (88, 62)]:
            circle(x + dx, y + dy, 9, INK)
            line(x + dx - 14, y + dy - 8, x + dx + 14, y + dy + 8, INK)
            line(x + dx - 14, y + dy + 8, x + dx + 14, y + dy - 8, INK)
        line(x + 20, y + 92, x + 100, y + 92, RED)
        text(x + 24, y + 96, "1,246", 2, RED)

def icon(kind, x, y, c):
    if kind == 0:  # cross
        rect(x + 12, y + 2, 8, 28, c)
        rect(x + 2, y + 10, 28, 8, c)
    elif kind == 1:  # ship
        poly([(x + 4, y + 18), (x + 28, y + 18), (x + 24, y + 28), (x + 8, y + 28)], c)
        rect(x + 14, y + 4, 3, 14, c)
        poly([(x + 17, y + 4), (x + 28, y + 12), (x + 17, y + 12)], RED)
    elif kind == 2:  # handshake-ish: two blocks
        rect(x + 2, y + 10, 12, 12, c)
        rect(x + 18, y + 10, 12, 12, RED)
        line(x + 2, y + 16, x + 30, y + 16, INK)
    elif kind == 3:  # ballot box
        rect(x + 4, y + 12, 24, 16, c)
        rect(x + 12, y + 4, 8, 8, RED)
    elif kind == 4:  # map pin
        circle(x + 16, y + 12, 10, c)
        circle(x + 16, y + 12, 4, WHITE)
        poly([(x + 10, y + 18), (x + 22, y + 18), (x + 16, y + 30)], c)
    elif kind == 5:  # gavel
        rect(x + 4, y + 6, 20, 7, c)
        line(x + 8, y + 20, x + 24, y + 28, c)
    elif kind == 6:  # oil drop
        poly([(x + 16, y + 2), (x + 28, y + 18), (x + 16, y + 30), (x + 4, y + 18)], c)
    else:  # flag
        rect(x + 6, y + 4, 3, 26, c)
        poly([(x + 9, y + 4), (x + 28, y + 10), (x + 9, y + 16)], RED)

# ---------------------------------------------------------------- layout
rect(0, 0, W, 8, RED)
# masthead
text(24, 22, "THE WORLD IN ONE DAY", 5, INK)
rect(700, 20, 300, 62, RED)
text(716, 30, "20 STORIES", 3, WHITE)
text(716, 56, "7 REGIONS - 9 FIELDS", 2, WHITE)
text(24, 66, "SATURDAY 28 NOVEMBER 2026", 3, RED)
text(24, 96, "EVERY STORY HAPPENED OR WAS FIRST REPORTED ON 28 NOV 2026. SOURCES NAMED.",
     2, GREY)
hline(24, 118, 976, 3, INK)

# timeline bar
rect(24, 128, 976, 60, INK)
ty = 134
cw = 976 // 6
for i, (t, l1, l2) in enumerate(TIMELINE):
    x0 = 24 + i * cw
    if i:
        vline(x0, 132, 52, (70, 70, 70))
    text(x0 + 8, ty, t, 2, GOLD)
    text(x0 + 8, ty + 17, l1, 2, WHITE)
    text(x0 + 8, ty + 34, l2, 2, WHITE)

# heroes: 2x2 grid
hy, hh = 196, 118
hw = 488
for i, (num, reg, head, summ, src, ch, cc) in enumerate(HEROES):
    x0 = 24 + (i % 2) * (hw + 0)
    y0 = hy + (i // 2) * (hh + 8)
    rect(x0, y0, hw, hh, WHITE)
    rect(x0, y0, hw, 4, REGION[reg])
    rect(x0, y0 + 4, 118, hh - 4, LIGHT)
    hero_art(i, x0 + 4, y0 + 8, 110, hh - 12)
    tx = x0 + 130
    text(tx, y0 + 12, str(num) + "  " + reg, 2, REGION[reg])
    chip(tx + 210, y0 + 10, ch, cc)
    yy = text_wrapped(tx, y0 + 34, head, 3, hw - 142, INK, lh=24)
    text_wrapped(tx, yy + 2, summ, 2, hw - 142, INK, lh=17)

# secondary grid: 4 cols x 2 rows
sy, sh, sw = 448, 124, 244
SHORT_REG = {"N AMERICA": "N AMER", "S AMERICA": "S AMER"}
for i, (num, reg, head, summ, src, ch, cc) in enumerate(SECONDARY):
    col, row = i % 4, i // 4
    x0 = 24 + col * (sw + 2)
    y0 = sy + row * (sh + 4)
    rect(x0, y0, sw, sh, WHITE)
    rect(x0, y0, sw, 4, REGION[reg])
    text(x0 + 8, y0 + 10, str(num) + " " + SHORT_REG.get(reg, reg), 2, REGION[reg])
    chip(x0 + sw - 118, y0 + 8, ch, cc)
    icon(i % 8, x0 + 8, y0 + 32, REGION[reg])
    yy = text_wrapped(x0 + 48, y0 + 32, head, 2, sw - 56, INK, lh=17)
    text_wrapped(x0 + 8, y0 + 70, summ, 2, sw - 16, INK, lh=16)
    text(x0 + 8, y0 + sh - 18, src, 2, GREY)

# map + region legend
my, mh = 708, 128
rect(24, my, 976, mh, WHITE)
rect(24, my, 976, 4, NAVY)
text(36, my + 12, "WHERE IT HAPPENED - NUMBERED PINS = STORY NUMBERS", 2, NAVY)
mx, mw = 36, 600
# rough continents
poly([(mx + 10, my + 60), (mx + 40, my + 42), (mx + 90, my + 40), (mx + 120, my + 55),
      (mx + 110, my + 80), (mx + 70, my + 95), (mx + 30, my + 85)], (190, 205, 220))  # N America
poly([(mx + 95, my + 100), (mx + 130, my + 100), (mx + 140, my + 125), (mx + 115, my + 145),
      (mx + 95, my + 130)], (170, 200, 170))  # S America
poly([(mx + 260, my + 42), (mx + 300, my + 38), (mx + 320, my + 55), (mx + 295, my + 68),
      (mx + 265, my + 60)], (200, 190, 220))  # Europe
poly([(mx + 270, my + 75), (mx + 320, my + 72), (mx + 340, my + 95), (mx + 320, my + 125),
      (mx + 285, my + 118), (mx + 268, my + 95)], (220, 200, 160))  # Africa
poly([(mx + 350, my + 40), (mx + 480, my + 38), (mx + 540, my + 55), (mx + 560, my + 85),
      (mx + 520, my + 110), (mx + 450, my + 105), (mx + 400, my + 90), (mx + 350, my + 65)],
     (200, 220, 200))  # Asia
poly([(mx + 520, my + 120), (mx + 570, my + 118), (mx + 580, my + 135), (mx + 540, my + 140)],
     (230, 200, 170))  # Oceania
for num, px_, py_ in PINS:
    circle(mx + px_, my + py_, 10, RED)
    off = -5 if num < 10 else -11
    text(mx + px_ + off, my + py_ - 7, str(num), 2, WHITE)
# legend
lx = 660
text(lx, my + 12, "BY REGION - 20 STORIES", 2, NAVY)
ly = my + 36
for k, (name, cnt) in enumerate(REGION_COUNTS):
    cx_ = lx + (170 if k >= 4 else 0)
    ry = ly + (k % 4) * 17
    rect(cx_, ry, 14, 14, REGION[name])
    text(cx_ + 20, ry, name + " " + str(cnt), 2, INK)
text(lx, my + 108, "MAP STYLISED, NOT TO SCALE", 2, GREY)

# also-on list
ay = 842
text(24, ay, "ALSO ON SATURDAY - 8 MORE STORIES", 2, RED)
hline(24, ay + 20, 976, 2, INK)
for i, (num, reg, head, src) in enumerate(ALSO):
    col, row = i % 2, i // 2
    x0 = 24 + col * 500
    y0 = ay + 28 + row * 22
    text(x0, y0, str(num), 2, RED)
    text(x0 + 30, y0, head, 2, INK)

# date check footer
dy = 954
rect(24, dy, 976, 44, NAVY)
text(36, dy + 6, "DATE CHECK - EXCLUDED: UK MIGRATION 77,000 (27 NOV) - TRUMP GDP ROW (27 NOV)", 2, WHITE)
text(36, dy + 24, "NOT YET: SPAIN VOTES 29 NOV - DUTERTE TRIAL 30 NOV - F1 QATAR GP 29 NOV", 2, GOLD)
text(24, 1006, "SOURCES: BBC REUTERS AP GUARDIAN AL JAZEERA - ALL FIRST REPORTED 28 NOV 2026",
     2, GREY)

# ---------------------------------------------------------------- PNG write
def chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))

outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
os.makedirs(outdir, exist_ok=True)
with open(os.path.join(outdir, "entry.png"), "wb") as f:
    f.write(png)
print("wrote", os.path.join(outdir, "entry.png"), len(png), "bytes")
