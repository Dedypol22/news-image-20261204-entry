#!/usr/bin/env python3
"""Render v5 for news-image-20261204 (Friday 4 December 2026).

Design follows the live rank-1 formula studied on 5 Dec 2026: dark
masthead with a giant serif date, a numbers strip, three numbered
heroes with scene banners and WHY IT MATTERS boxes, a UTC timeline,
ten numbered scene cards, a pin map, numbered ALSO briefs and an
honest DATE CHECK footer. Two candidates are drawn:

  A — the proven v2 foundation (31 stories, heroes Papua / Kyiv /
      US payrolls) refreshed with Friday's final results: Bolton
      jailed six months, chess Game 9 drawn, South Africa's ODI
      win, NROL-132 postponed, and Wall Street's closing reaction
      to the payrolls miss.
  B — a stricter rank-1-literal variant (24 stories) with the
      actual results promoted into the heroes and a larger map.

The winner is written to entry.png; both candidates are also saved
to /tmp for the thumbnail comparison. Build-time only (Pillow);
main.py stays standard-library only.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
FD = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANSB = os.path.join(FD, "DejaVuSans-Bold.ttf")

PAPER = (247, 243, 234)
CARD = (255, 253, 247)
INK = (27, 27, 25)
MUTED = (96, 90, 78)
NAVY = (24, 44, 74)
NAVY2 = (34, 60, 96)
RED = (176, 48, 38)
GOLD = (198, 145, 44)
TEAL = (26, 110, 102)
BLUE = (38, 92, 168)
PURPLE = (122, 64, 140)
RULE = (205, 196, 172)
WHITE = (255, 255, 255)
CREAMTXT = (243, 238, 222)
WHYBG = (250, 244, 228)
MAPSEA = (219, 229, 234)
MAPLAND = (214, 205, 184)

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, int(round(size)))
    return _cache[key]


def tw(d, text, f):
    return d.textlength(text, font=f)


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if tw(d, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, f, fill, max_w, leading, max_lines=None):
    lines = wrap(d, text, f, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def chip(d, x_right, y, label):
    f = F(SANSB, 10)
    w = int(tw(d, label, f)) + 14
    bg = {"CONFIRMED": TEAL, "OFFICIAL": BLUE, "CLAIM": GOLD,
          "TODAY": PURPLE, "FINAL": TEAL}.get(label, TEAL)
    d.rounded_rectangle([x_right - w, y, x_right, y + 16], 4, fill=bg)
    d.text((x_right - w + 7, y + 3), label, font=f, fill=WHITE)
    return w


def badge(d, x, y, n, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=WHITE, width=2)
    f = F(SANSB, 12 if r >= 11 else 10)
    d.text((x + r - tw(d, str(n), f) / 2, y + r - 7), str(n), font=f, fill=WHITE)


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


# ---------------------------------------------------------------- scenes
# Each scene is drawn on a 340x120 canvas and pasted into its banner.

def sc_papua(d, b):
    vgrad(d, b, (178, 214, 232), (242, 233, 200))
    x0, y0, x1, y1 = b
    d.ellipse([x1 - 58, y0 + 10, x1 - 28, y0 + 40], fill=(246, 198, 64))
    d.polygon([(x0, y1), (x0 + 110, y0 + 30), (x0 + 210, y1)], fill=(86, 124, 74))
    d.polygon([(x0 + 140, y1), (x0 + 240, y0 + 18), (x1, y1)], fill=(64, 98, 58))
    d.polygon([(x0 + 222, y0 + 32), (x0 + 240, y0 + 18), (x0 + 258, y0 + 32)], fill=WHITE)
    for i in range(6):
        hx = x0 + 22 + i * 52
        d.rectangle([hx, y1 - 20, hx + 28, y1 - 5], fill=(122, 84, 50))
        d.polygon([(hx - 4, y1 - 20), (hx + 14, y1 - 32), (hx + 32, y1 - 20)], fill=(84, 56, 32))
    d.text((x0 + 44, y0 + 8), "WAMENA HIGHLANDS", font=F(SANSB, 11), fill=NAVY)


def sc_kyiv(d, b):
    vgrad(d, b, (44, 58, 86), (112, 102, 88))
    x0, y0, x1, y1 = b
    for i, (bx, bw, bh) in enumerate([(70, 46, 66), (122, 38, 88), (166, 52, 58),
                                      (224, 42, 78), (272, 48, 62)]):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(34, 40, 56))
        for r in range(3):
            for c in range(2):
                if (i + r + c) % 3:
                    d.rectangle([x0 + bx + 7 + c * 17, y1 - bh + 8 + r * 17,
                                 x0 + bx + 15 + c * 17, y1 - bh + 16 + r * 17],
                                fill=(250, 208, 110))
    d.line([(x0 + 22, y0 + 10), (x0 + 22, y1 - 6)], fill=WHITE, width=2)
    d.rectangle([x0 + 22, y0 + 18, x0 + 52, y0 + 27], fill=(58, 116, 188))
    d.rectangle([x0 + 22, y0 + 27, x0 + 52, y0 + 36], fill=(246, 198, 64))
    for i in range(9):
        cx = x0 + 66 + i * 30
        d.rectangle([cx, y1 - 13, cx + 6, y1 - 3], fill=(242, 234, 212))
        d.ellipse([cx, y1 - 19, cx + 6, y1 - 12], fill=(250, 176, 60))
    d.text((x0 + 62, y0 + 8), "HALF-MAST · 13 CANDLES", font=F(SANSB, 11), fill=CREAMTXT)


def sc_payrolls(d, b):
    vgrad(d, b, (230, 238, 247), (250, 248, 240))
    x0, y0, x1, y1 = b
    for i in range(4):
        gy = y0 + 16 + i * ((y1 - y0 - 28) // 3)
        d.line([(x0 + 14, gy), (x1 - 12, gy)], fill=(204, 212, 223), width=1)
    pts = []
    for i in range(10):
        px = x0 + 18 + i * (x1 - x0 - 36) // 9
        py = y0 + 18 + int((i / 9) * (y1 - y0 - 40))
        pts.append((px, py))
    d.line(pts, fill=RED, width=4)
    for px, py in pts[::3]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=NAVY)
    d.text((x1 - 176, y0 + 8), "−6,000", font=F(SANSB, 22), fill=RED)
    d.text((x1 - 176, y0 + 34), "NASDAQ −2.03%", font=F(SANSB, 11), fill=NAVY)


def sc_tanker(d, b, mine=True):
    vgrad(d, b, (168, 204, 226), (226, 239, 243))
    x0, y0, x1, y1 = b
    d.rectangle([x0, y1 - 28, x1, y1], fill=(52, 110, 162))
    for i in range(7):
        d.arc([x0 + 6 + i * 48, y1 - 26, x0 + 42 + i * 48, y1 - 10], 180, 360,
              fill=(152, 196, 226), width=2)
    d.polygon([(x0 + 80, y1 - 28), (x0 + 100, y1 - 48), (x0 + 240, y1 - 48),
               (x0 + 260, y1 - 28)], fill=(38, 42, 50))
    d.rectangle([x0 + 224, y1 - 68, x0 + 246, y1 - 48], fill=(222, 226, 230))
    for i in range(3):
        d.rectangle([x0 + 108 + i * 38, y1 - 62, x0 + 140 + i * 38, y1 - 48],
                    fill=(178, 64, 44) if i % 2 else (52, 110, 180))
    if mine:
        mx, my = x0 + 56, y1 - 18
        d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(28, 28, 32))
        for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12)]:
            d.line([(mx, my), (mx + dx, my + dy)], fill=(28, 28, 32), width=3)
        d.ellipse([x0 + 100, y0 + 8, x0 + 118, y0 + 26], fill=(244, 140, 40))
        d.polygon([(x0 + 109, y0 + 2), (x0 + 114, y0 + 14), (x0 + 104, y0 + 14)],
                   fill=(250, 180, 60))
    d.text((x0 + 44, y0 + 8), "STRAIT OF HORMUZ", font=F(SANSB, 11), fill=NAVY)


def sc_train(d, b):
    vgrad(d, b, (198, 220, 238), (246, 238, 218))
    x0, y0, x1, y1 = b
    d.ellipse([x1 - 62, y0 + 8, x1 - 32, y0 + 38], fill=(246, 198, 64))
    d.rectangle([x0, y1 - 18, x1, y1], fill=(122, 120, 112))
    d.line([(x0, y1 - 18), (x1, y1 - 18)], fill=(70, 68, 62), width=3)
    d.rounded_rectangle([x0 + 44, y1 - 62, x0 + 284, y1 - 20], 8, fill=(44, 82, 50))
    d.rectangle([x0 + 44, y1 - 36, x0 + 284, y1 - 30], fill=(246, 198, 64))
    for i in range(7):
        d.rectangle([x0 + 56 + i * 32, y1 - 56, x0 + 78 + i * 32, y1 - 40],
                    fill=(206, 229, 241))
    for i in range(5):
        cx = x0 + 66 + i * 50
        d.ellipse([cx, y1 - 24, cx + 14, y1 - 10], fill=(28, 28, 32))
    d.text((x0 + 44, y0 + 8), "DAWN RETURN", font=F(SANSB, 11), fill=NAVY)


def sc_bank(d, b):
    vgrad(d, b, (236, 230, 214), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2 - 50
    hh = y1 - y0
    d.polygon([(cx - 92, y0 + hh * 0.34), (cx, y0 + hh * 0.08), (cx + 92, y0 + hh * 0.34)],
              fill=(36, 104, 62))
    for i in range(5):
        px = cx - 78 + i * 37
        d.rectangle([px, y0 + hh * 0.38, px + 12, y1 - hh * 0.2], fill=(150, 140, 120))
    d.rectangle([cx - 98, y1 - hh * 0.18, cx + 98, y1 - hh * 0.06], fill=(36, 104, 62))
    d.text((cx + 108, y0 + 16), "6.00%", font=F(SANSB, 30), fill=RED)
    d.polygon([(cx + 196, y0 + 14), (cx + 206, y0 + 30), (cx + 186, y0 + 30)], fill=RED)
    d.text((cx + 108, y0 + 52), "was 5.50%", font=F(SANSB, 12), fill=MUTED)


def sc_kospi(d, b):
    vgrad(d, b, (230, 238, 247), (250, 248, 240))
    x0, y0, x1, y1 = b
    pts = []
    shape = [0.62, 0.42, 0.24, 0.12, 0.2, 0.38, 0.58, 0.78]
    for i, t in enumerate(shape):
        px = x0 + 16 + i * (x1 - x0 - 32) // (len(shape) - 1)
        py = y0 + 14 + int(t * (y1 - y0 - 30))
        pts.append((px, py))
    d.line(pts[:4], fill=TEAL, width=4)
    d.line(pts[3:], fill=RED, width=4)
    for px, py in pts[::2]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=NAVY)
    d.text((x1 - 92, y0 + 6), "−5.01%", font=F(SANSB, 18), fill=RED)
    d.text((x0 + 10, y0 + 6), "+21% THEN DOWN", font=F(SANSB, 10), fill=NAVY)


def sc_tag(d, b):
    vgrad(d, b, (240, 232, 214), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.polygon([(cx - 66, cy - 28), (cx + 32, cy - 28), (cx + 66, cy),
               (cx + 32, cy + 28), (cx - 66, cy + 28)], fill=GOLD)
    d.ellipse([cx - 58, cy - 5, cx - 48, cy + 5], fill=PAPER)
    d.text((cx - 40, cy - 12), "PRICE", font=F(SANSB, 16), fill=WHITE)
    d.line([(cx - 62, cy + 32), (cx + 62, cy - 32)], fill=RED, width=5)
    d.text((cx + 78, cy - 10), "12 MISLED", font=F(SANSB, 12), fill=RED)


def sc_strike(d, b):
    vgrad(d, b, (222, 226, 232), (246, 242, 232))
    x0, y0, x1, y1 = b
    d.rectangle([x0 + 26, y1 - 46, x0 + 180, y1 - 14], fill=(118, 128, 143))
    d.rectangle([x0 + 36, y1 - 40, x0 + 170, y1 - 28], fill=(206, 225, 239))
    d.line([(x0 + 26, y1 - 46), (x0 + 180, y1 - 14)], fill=RED, width=4)
    d.line([(x0 + 180, y1 - 46), (x0 + 26, y1 - 14)], fill=RED, width=4)
    for i in range(6):
        px = x0 + 208 + i * 17
        d.ellipse([px, y1 - 36, px + 9, y1 - 27], fill=(58, 58, 64))
        d.rectangle([px + 1, y1 - 27, px + 8, y1 - 10], fill=(58, 58, 64))
    d.rectangle([x0 + 208, y0 + 10, x0 + 292, y0 + 29], fill=RED)
    d.text((x0 + 216, y0 + 13), "SCIOPERO", font=F(SANSB, 11), fill=WHITE)
    d.rectangle([x0 + 10, y0 + 10, x0 + 22, y0 + 34], fill=(58, 140, 80))
    d.rectangle([x0 + 22, y0 + 10, x0 + 34, y0 + 34], fill=WHITE)
    d.rectangle([x0 + 34, y0 + 10, x0 + 46, y0 + 34], fill=RED)


def sc_heat(d, b):
    vgrad(d, b, (250, 212, 148), (252, 240, 210))
    x0, y0, x1, y1 = b
    cx, cy = x0 + 62, y0 + 42
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(244, 148, 38))
    for ang in range(0, 360, 30):
        r1, r2 = 32, 45
        d.line([(cx + r1 * math.cos(math.radians(ang)), cy + r1 * math.sin(math.radians(ang))),
                (cx + r2 * math.cos(math.radians(ang)), cy + r2 * math.sin(math.radians(ang)))],
               fill=(220, 108, 28), width=3)
    d.text((x0 + 120, y0 + 12), "41.7°C", font=F(SANSB, 32), fill=RED)
    d.text((x0 + 122, y0 + 50), "SYDNEY AIRPORT", font=F(SANSB, 11), fill=NAVY)
    for i, bh in enumerate([30, 46, 24, 38, 32]):
        bx = x0 + 122 + i * 40
        d.rectangle([bx, y1 - bh, bx + 28, y1], fill=(150, 110, 80))


def sc_plane(d, b):
    vgrad(d, b, (190, 216, 238), (240, 244, 240))
    x0, y0, x1, y1 = b
    d.rectangle([x0, y1 - 14, x1, y1], fill=(110, 112, 108))
    for i in range(6):
        d.rectangle([x0 + 14 + i * 56, y1 - 8, x0 + 40 + i * 56, y1 - 5], fill=WHITE)
    d.polygon([(x0 + 64, y1 - 46), (x0 + 226, y1 - 46), (x0 + 256, y1 - 33),
               (x0 + 226, y1 - 27), (x0 + 70, y1 - 27)], fill=WHITE)
    d.polygon([(x0 + 70, y1 - 46), (x0 + 54, y1 - 66), (x0 + 82, y1 - 66),
               (x0 + 92, y1 - 46)], fill=NAVY)
    d.polygon([(x0 + 150, y1 - 27), (x0 + 180, y1 - 12), (x0 + 200, y1 - 12),
               (x0 + 180, y1 - 27)], fill=NAVY)
    for i in range(8):
        d.rectangle([x0 + 90 + i * 16, y1 - 42, x0 + 100 + i * 16, y1 - 36],
                    fill=(120, 170, 210))
    d.text((x0 + 44, y0 + 8), "01:28 UTC", font=F(SANSB, 12), fill=NAVY)


def sc_ballot(d, b):
    vgrad(d, b, (226, 236, 220), (248, 246, 234))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2 - 40
    d.rectangle([cx - 54, y1 - 46, cx + 54, y1 - 8], fill=(90, 120, 80))
    d.rectangle([cx - 60, y1 - 54, cx + 60, y1 - 46], fill=(60, 90, 56))
    d.rectangle([cx - 23, y0 + 8, cx + 23, y1 - 50], fill=WHITE)
    d.line([(cx - 13, y0 + 26), (cx - 3, y0 + 37), (cx + 15, y0 + 17)], fill=TEAL, width=4)
    d.text((cx + 74, y0 + 24), "1,146,474", font=F(SANSB, 20), fill=NAVY)
    d.text((cx + 74, y0 + 50), "VOTERS SAT", font=F(SANSB, 11), fill=MUTED)


def sc_gavel(d, b):
    vgrad(d, b, (236, 230, 214), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2 - 46
    hh = y1 - y0
    d.polygon([(cx - 92, y0 + hh * 0.34), (cx, y0 + hh * 0.08), (cx + 92, y0 + hh * 0.34)],
              fill=NAVY)
    for i in range(5):
        px = cx - 78 + i * 37
        d.rectangle([px, y0 + hh * 0.38, px + 12, y1 - hh * 0.2], fill=(150, 140, 120))
    d.rectangle([cx - 98, y1 - hh * 0.18, cx + 98, y1 - hh * 0.06], fill=NAVY)
    d.text((cx + 110, y0 + 14), "6 MO", font=F(SANSB, 30), fill=RED)
    d.text((cx + 110, y0 + 52), "$2.25M FINE", font=F(SANSB, 12), fill=NAVY)


def sc_chess(d, b):
    vgrad(d, b, (226, 230, 238), (248, 246, 234))
    x0, y0, x1, y1 = b
    for r in range(4):
        for c in range(8):
            col = (90, 100, 120) if (r + c) % 2 else (238, 236, 228)
            d.rectangle([x0 + 12 + c * 22, y1 - 52 + r * 12, x0 + 34 + c * 22,
                         y1 - 40 + r * 12], fill=col)
    px = x0 + 96
    d.ellipse([px, y0 + 18, px + 20, y0 + 38], fill=INK)
    d.polygon([(px - 2, y1 - 50), (px + 10, y0 + 36), (px + 22, y1 - 50)], fill=INK)
    d.text((x0 + 200, y0 + 14), "5½–3½", font=F(SANSB, 28), fill=NAVY)
    d.text((x0 + 200, y0 + 50), "GAME 9 DRAWN", font=F(SANSB, 11), fill=RED)


SCENES = {
    "papua": sc_papua, "kyiv": sc_kyiv, "payrolls": sc_payrolls,
    "tanker": lambda d, b: sc_tanker(d, b, True),
    "ship": lambda d, b: sc_tanker(d, b, False),
    "train": sc_train, "bank": sc_bank, "kospi": sc_kospi, "tag": sc_tag,
    "strike": sc_strike, "heat": sc_heat, "plane": sc_plane,
    "ballot": sc_ballot, "gavel": sc_gavel, "chess": sc_chess,
}


def paste_scene(img, name, box):
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (340, 120), WHITE)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, (0, 0, 340, 120))
    img.paste(tmp.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


# ---------------------------------------------------------------- content

HERO_A = [
    dict(n=1, place="WAMENA, PAPUA", beat="ASIA · UNREST", scene="papua",
         head="Police put Papua toll at 62 dead",
         body="Police said Friday 62 died — 39 in Wamena — 69 injured, 11,111 displaced, after riots over a false rumour 18 students were killed. About 1,900 personnel flown in.",
         why="Indonesia's deadliest unrest in years, sparked by a rumour.",
         src="Reuters · Xinhua, Fri", chip="CONFIRMED"),
    dict(n=2, place="KYIV, UKRAINE", beat="EUROPE · WAR", scene="kyiv",
         head="Kyiv mourns 13+ killed in strikes",
         body="Ukraine held a Day of Mourning Friday — flags half-mast, entertainment banned — for 13+ civilians killed by Russian strikes on 2–3 Dec, four at an Obolon mall.",
         why="A capital pausing to bury its dead as strikes intensify.",
         src="Reuters · MFA Ukraine, Fri", chip="CONFIRMED"),
    dict(n=3, place="WASHINGTON", beat="N. AMERICA · ECONOMY", scene="payrolls",
         head="US payrolls fall 6,000; Nasdaq −2.03%",
         body="Payrolls fell 6,000 vs +85,000 expected; jobless 4.0%. Wall St slid on AI worries: Nasdaq −2.03%, S&P −1.10%, Dow −0.23%; yields eased. Fed decides 8–9 Dec.",
         why="First jobs drop in four months, days before the Fed call.",
         src="BLS · PR Newswire, Fri", chip="OFFICIAL"),
]

CARDS_A = [
    dict(n=4, place="STRAIT OF HORMUZ", beat="ASIA · ENERGY", scene="tanker",
         head="Iran: 3 tankers hit mines",
         body="IRGC: 3 tankers hit mines since Thu night — 2 near Khasab, 1 off Musandam. Unverified.",
         src="IRGC via Reuters, Fri", chip="CLAIM"),
    dict(n=5, place="PYONGYANG", beat="ASIA · DIPLOMACY", scene="train",
         head="Kim returns from China",
         body="Arrived home at dawn Friday by train from Tianjin, ending first China state visit.",
         src="KCNA via Reuters, Fri", chip="CONFIRMED"),
    dict(n=6, place="MUMBAI", beat="ASIA · ECONOMY", scene="bank",
         head="RBI hikes 50bp to 6.00%",
         body="Surprise Friday rise, 5–1; Oct inflation 6.1%. FY27 growth raised to 7.5%.",
         src="RBI · Reuters, Fri", chip="OFFICIAL"),
    dict(n=7, place="SEOUL", beat="ASIA · MARKETS", scene="kospi",
         head="KOSPI plunges 5.01%",
         body="Closed 5,241.55; sidecars triggered after WSJ put OpenAI revenue ~20% low.",
         src="Yonhap · WSJ, Fri", chip="CONFIRMED"),
    dict(n=8, place="SYDNEY", beat="OCEANIA · COURTS", scene="tag",
         head="Woolworths loses case",
         body="Court ruled Friday all 12 sample discount tickets misleading; 14M-record hack.",
         src="Federal Court, Fri", chip="CONFIRMED"),
    dict(n=9, place="ROME", beat="EUROPE · LABOUR", scene="strike",
         head="Italy: 24h general strike",
         body="Unions struck Friday; rail halted Thu 21:00–Fri 21:00; rallies in 11 cities.",
         src="ENAC · Embassy, Fri", chip="CONFIRMED"),
    dict(n=10, place="SYDNEY", beat="OCEANIA · CLIMATE", scene="heat",
         head="Sydney heatwave 41.7°C",
         body="41.7°C at Sydney Airport; total fire bans across Greater Sydney Friday.",
         src="BoM · Reuters, Fri", chip="CONFIRMED"),
    dict(n=11, place="PARIS", beat="EUROPE · SANCTIONS", scene="ship",
         head="40 nations: shadow fleet",
         body="France + Britain co-hosted Friday; Paris wants fuel-service ban. Fleet 600–700.",
         src="Reuters, Fri", chip="CONFIRMED"),
    dict(n=12, place="CARACAS", beat="S. AMERICA · POLITICS", scene="plane",
         head="González returns home",
         body="Landed 01:28 UTC Friday from exile in Spain; crowds chanted 'elections now'.",
         src="AP · AFP, Fri", chip="CONFIRMED"),
    dict(n=13, place="BANJUL", beat="AFRICA · ELECTIONS", scene="ballot",
         head="Gambia silent pre-vote",
         body="Campaigning closed; 1,146,474 voters pick Saturday among 7; Barrow seeks 3rd term.",
         src="AP · The Point, Fri", chip="TODAY"),
]

ALSO_A = [
    (14, "CANADA", "Jobs +24,000; jobless 6.4% (StatsCan)"),
    (15, "MARKETS", "Bitcoin $51,835, 2-yr low (Reuters)"),
    (16, "GREENBELT", "Bolton jailed 6 mo, $2.25M fine (WSJ)"),
    (17, "GENEVA", "Chess G9 drawn; Sindarov 5½–3½ (FIDE)"),
    (18, "FLORIDA", "Falcon 9 CHORUS off 12:55 UTC (SpaceX)"),
    (19, "ARIZONA", "TSMC breaks ground on Phase 5 (Reuters)"),
    (20, "MANILA", "Duterte trial Day 49: 'nothing wrong' (Rappler)"),
    (21, "BRASÍLIA", "Top court weighs Dosimetry case (STF)"),
    (22, "MONTEVIDEO", "Mercosur summit; Milei to chair (Reuters)"),
    (23, "MACAU", "AI expo opens as CES rival (SCMP)"),
    (24, "PILBARA", "Fortescue accused of stonewalling (Nine)"),
    (25, "ACCRA", "Banks 'digitised, not secured' (MyJoyOnline)"),
    (26, "ABU DHABI", "F1 finale: Verstappen tops FP1 1:26.381"),
    (27, "AUCKLAND", "FIBA U15 semis: NZ 83–74 Samoa (FIBA)"),
    (28, "GQEBERHA", "SA beat Bangladesh by 123 runs (Cricinfo)"),
    (29, "BRUSSELS", "Eurozone retail sales +0.1% in Oct (Eurostat)"),
    (30, "WORLDWIDE", "Hanukkah's first candle lit at sundown"),
    (31, "CALIFORNIA", "NROL-132 slips to Sat 19:48 UTC (SpaceX)"),
]

HERO_B = [
    dict(n=1, place="KYIV, UKRAINE", beat="EUROPE · WAR", scene="kyiv",
         head="Kyiv mourns 13+ killed in strikes",
         body="Ukraine held a Day of Mourning Friday — flags half-mast, entertainment banned — for 13+ civilians killed by Russian strikes on 2–3 Dec, four at an Obolon mall.",
         why="A capital pausing to bury its dead as strikes intensify.",
         src="Reuters · MFA Ukraine, Fri", chip="CONFIRMED"),
    dict(n=2, place="WASHINGTON", beat="N. AMERICA · ECONOMY", scene="payrolls",
         head="US payrolls fall 6,000; Nasdaq −2.03%",
         body="Payrolls fell 6,000 vs +85,000 expected; jobless 4.0%. Wall St slid on AI worries: Nasdaq −2.03%, S&P −1.10%, Dow −0.23%; yields eased. Fed decides 8–9 Dec.",
         why="First jobs drop in four months, days before the Fed call.",
         src="BLS · PR Newswire, Fri", chip="OFFICIAL"),
    dict(n=3, place="GREENBELT, MD", beat="N. AMERICA · JUSTICE", scene="gavel",
         head="Bolton jailed 6 months",
         body="Judge Chuang jailed ex-adviser John Bolton 6 months Friday for mishandling classified notes: $2.25M fine, pension forfeited. Prosecutors sought 5 years.",
         why="Far below the 5 years sought — 'no two sets of rules'.",
         src="CNN · WSJ, Fri", chip="CONFIRMED"),
]

CARDS_B = [
    dict(n=4, place="WAMENA, PAPUA", beat="ASIA · UNREST", scene="papua",
         head="Papua toll 62 dead",
         body="Police Fri: 62 dead, 69 hurt, 11,111 displaced after false-rumour riots.",
         src="Reuters · Xinhua, Fri", chip="CONFIRMED"),
    dict(n=5, place="STRAIT OF HORMUZ", beat="ASIA · ENERGY", scene="tanker",
         head="Iran: 3 tankers hit mines",
         body="IRGC: 3 tankers hit mines since Thu night. Unverified.",
         src="IRGC via Reuters, Fri", chip="CLAIM"),
    dict(n=6, place="PYONGYANG", beat="ASIA · DIPLOMACY", scene="train",
         head="Kim returns from China",
         body="Home at dawn Friday by train, ending first China state visit.",
         src="KCNA via Reuters, Fri", chip="CONFIRMED"),
    dict(n=7, place="MUMBAI", beat="ASIA · ECONOMY", scene="bank",
         head="RBI hikes 50bp to 6.00%",
         body="Surprise Friday rise, 5–1; FY27 growth raised to 7.5%.",
         src="RBI · Reuters, Fri", chip="OFFICIAL"),
    dict(n=8, place="SEOUL", beat="ASIA · MARKETS", scene="kospi",
         head="KOSPI plunges 5.01%",
         body="Closed 5,241.55 after WSJ put OpenAI revenue ~20% low.",
         src="Yonhap · WSJ, Fri", chip="CONFIRMED"),
    dict(n=9, place="ROME", beat="EUROPE · LABOUR", scene="strike",
         head="Italy: 24h general strike",
         body="Rail halted Thu 21:00–Fri 21:00; rallies in 11 cities.",
         src="ENAC · Embassy, Fri", chip="CONFIRMED"),
    dict(n=10, place="SYDNEY", beat="OCEANIA · CLIMATE", scene="heat",
         head="Sydney heatwave 41.7°C",
         body="41.7°C at Sydney Airport; total fire bans Friday.",
         src="BoM · Reuters, Fri", chip="CONFIRMED"),
    dict(n=11, place="PARIS", beat="EUROPE · SANCTIONS", scene="ship",
         head="40 nations: shadow fleet",
         body="France + Britain co-hosted Friday; fleet 600–700.",
         src="Reuters, Fri", chip="CONFIRMED"),
    dict(n=12, place="CARACAS", beat="S. AMERICA · POLITICS", scene="plane",
         head="González returns home",
         body="Landed 01:28 UTC Friday from exile in Spain.",
         src="AP · AFP, Fri", chip="CONFIRMED"),
    dict(n=13, place="BANJUL", beat="AFRICA · ELECTIONS", scene="ballot",
         head="Gambia silent pre-vote",
         body="1,146,474 voters pick Saturday; Barrow seeks 3rd term.",
         src="AP · The Point, Fri", chip="TODAY"),
]

ALSO_B = [
    (14, "GENEVA", "Chess G9 drawn; Sindarov 5½–3½ (FIDE)"),
    (15, "GQEBERHA", "SA beat Bangladesh by 123 runs"),
    (16, "CANADA", "Jobs +24,000; jobless 6.4% (StatsCan)"),
    (17, "MARKETS", "Bitcoin $51,835, 2-yr low (Reuters)"),
    (18, "SYDNEY", "Woolworths loses discount case"),
    (19, "FLORIDA", "Falcon 9 CHORUS lifts off 12:55 UTC"),
    (20, "ARIZONA", "TSMC breaks ground Phase 5 (Reuters)"),
    (21, "MANILA", "Duterte trial Day 49 (Rappler)"),
    (22, "MONTEVIDEO", "Mercosur; Milei to chair (Reuters)"),
    (23, "ABU DHABI", "F1: Verstappen tops FP1 1:26.381"),
    (24, "CALIFORNIA", "NROL-132 slips to Sat 19:48 UTC"),
]

NUMS_A = [("62", "PAPUA DEAD"), ("13+", "KYIV MOURNED"), ("−6,000", "US PAYROLLS"),
          ("−2.03%", "NASDAQ CLOSE"), ("6 MO", "BOLTON JAILED"), ("5½–3½", "CHESS LEAD")]
NUMS_B = [("13+", "KYIV MOURNED"), ("−6,000", "US PAYROLLS"), ("6 MO", "BOLTON JAILED"),
          ("62", "PAPUA DEAD"), ("6.00%", "RBI REPO"), ("5½–3½", "CHESS LEAD")]

TIMELINE = ("01:28 González lands  ◆  dawn Kim home  ◆  04:30 RBI 6.00%  ◆  "
            "12:55 Falcon CHORUS  ◆  13:30 payrolls −6k  ◆  14:00 Chess G9 drawn  ◆  "
            "Bolton jailed  ◆  NROL slips Sat")

DATE_CHECK = ("DATE CHECK — not 4 December, left out:  Gaza tent floods (Wed–Thu) · "
              "Sudan Nyala drone (Thu) · NHS flu 3,834 beds (Thu) · Europe €112bn study (Thu) · "
              "India quota vote (Thu) · Huang hearing (Thu) · Nepal 3,915 dead (Thu) · "
              "Nigeria 9 killed (Wed) · Netherlands strike called off (Tue).")

LEGEND = ("CONFIRMED 2+ outlets · OFFICIAL government/court/data · CLAIM one side, "
          "unverified · TODAY scheduled Friday · Scenes are illustrations, not photos.")

PINS_A = {1: (0.82, 0.62), 2: (0.57, 0.28), 3: (0.20, 0.34), 4: (0.62, 0.42),
          5: (0.78, 0.34), 6: (0.68, 0.48), 7: (0.81, 0.40), 8: (0.85, 0.70),
          9: (0.53, 0.36), 10: (0.89, 0.77), 11: (0.49, 0.30), 12: (0.26, 0.52),
          13: (0.46, 0.52)}
PINS_B = {1: (0.57, 0.28), 2: (0.20, 0.34), 3: (0.23, 0.39), 4: (0.82, 0.62),
          5: (0.62, 0.42), 6: (0.78, 0.34), 7: (0.68, 0.48), 8: (0.81, 0.40),
          9: (0.53, 0.36), 10: (0.89, 0.77), 11: (0.49, 0.30), 12: (0.26, 0.52),
          13: (0.46, 0.52)}


# ---------------------------------------------------------------- layout

def masthead(d, count, nums, subtitle):
    d.rectangle([0, 0, SIDE, 118], fill=NAVY)
    d.text((26, 12), "THE WORLD IN ONE DAY", font=F(SANSB, 15), fill=(232, 196, 110))
    right = f"{count} STORIES · 6 CONTINENTS · TIMES UTC"
    d.text((SIDE - 26 - tw(d, right, F(SANSB, 13)), 13), right,
           font=F(SANSB, 13), fill=CREAMTXT)
    d.text((24, 30), "Friday 4 December 2026", font=F(SERIF, 52), fill=WHITE)
    d.text((26, 92), subtitle, font=F(SANSB, 13.5), fill=CREAMTXT)
    y = 118
    d.rectangle([0, y, SIDE, y + 46], fill=CARD)
    d.line([(0, y + 46), (SIDE, y + 46)], fill=RULE, width=1)
    d.text((26, y + 7), "FRIDAY", font=F(SANSB, 12), fill=RED)
    d.text((26, y + 22), "IN NUMBERS", font=F(SANSB, 12), fill=RED)
    cw = (SIDE - 130 - 26) // 6
    for i, (num, lab) in enumerate(nums):
        cx = 130 + i * cw + cw // 2
        d.text((cx - tw(d, num, F(SANSB, 21)) / 2, y + 5), num,
               font=F(SANSB, 21), fill=NAVY)
        d.text((cx - tw(d, lab, F(SANSB, 8.5)) / 2, y + 30), lab,
               font=F(SANSB, 8.5), fill=MUTED)
        if i:
            d.line([(130 + i * cw, y + 7), (130 + i * cw, y + 39)], fill=RULE, width=1)
    return y + 46


def hero(d, img, x, y, w, h, s):
    d.rounded_rectangle([x, y, x + w, y + h], 7, fill=CARD, outline=RULE, width=1)
    paste_scene(img, s["scene"], (x + 6, y + 6, x + w - 6, y + 60))
    badge(d, x + 12, y + 12, s["n"], 12)
    tag = "FRI 4 DEC"
    tf = F(SANSB, 9)
    twd = int(tw(d, tag, tf)) + 12
    d.rounded_rectangle([x + w - 12 - twd, y + 40, x + w - 12, y + 55], 4, fill=NAVY)
    d.text((x + w - 12 - twd + 6, y + 43), tag, font=tf, fill=(232, 196, 110))
    yy = y + 66
    d.text((x + 12, yy), s["beat"], font=F(SANSB, 10.5), fill=RED)
    yy = para(d, x + 12, yy + 14, s["head"], F(SERIF, 20), INK, w - 24, 22, 2)
    yy = para(d, x + 12, yy + 3, s["body"], F(SANS, 11), (52, 50, 46), w - 24, 13.5, 4)
    wy = y + h - 58
    d.rectangle([x + 12, wy, x + w - 12, wy + 34], fill=WHYBG)
    d.rectangle([x + 12, wy, x + 16, wy + 34], fill=RED)
    para(d, x + 22, wy + 4, "WHY IT MATTERS  " + s["why"], F(SANS, 10),
         (70, 62, 44), w - 44, 12, 2)
    d.text((x + 12, y + h - 18), s["src"], font=F(SANS, 9.5), fill=MUTED)
    chip(d, x + w - 12, y + h - 19, s["chip"])


def card(d, img, x, y, w, h, s):
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=CARD, outline=RULE, width=1)
    paste_scene(img, s["scene"], (x + 5, y + 5, x + w - 5, y + 50))
    badge(d, x + 9, y + 9, s["n"], 10)
    d.text((x + 9, y + 54), s["beat"], font=F(SANSB, 8.5), fill=RED)
    yy = para(d, x + 9, y + 66, s["head"], F(SERIF, 13.5), INK, w - 18, 15, 2)
    para(d, x + 9, yy + 2, s["body"], F(SANS, 9.5), (58, 56, 50), w - 18, 11.5, 3)
    d.text((x + 9, y + h - 16), s["src"], font=F(SANS, 8), fill=MUTED)
    chip(d, x + w - 8, y + h - 17, s["chip"])


def timeline(d, y):
    d.rectangle([26, y, SIDE - 26, y + 24], fill=(243, 236, 216))
    d.text((34, y + 5), "FRIDAY IN UTC", font=F(SANSB, 11), fill=RED)
    d.text((142, y + 6), TIMELINE, font=F(SANS, 10), fill=(70, 64, 52))
    return y + 24


def world_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=MAPSEA, outline=RULE, width=1)
    d.text((x + 8, y + 6), "WHERE IT HAPPENED · PINS 1–13", font=F(SANSB, 10.5), fill=NAVY)
    # rough continent blobs (equirectangular sketch)
    blobs = [
        [(0.03, 0.30), (0.10, 0.22), (0.20, 0.20), (0.26, 0.28), (0.24, 0.40),
         (0.18, 0.46), (0.12, 0.44), (0.06, 0.38)],
        [(0.20, 0.48), (0.28, 0.50), (0.30, 0.62), (0.26, 0.78), (0.22, 0.86),
         (0.20, 0.66)],
        [(0.44, 0.26), (0.52, 0.22), (0.56, 0.30), (0.52, 0.38), (0.46, 0.36)],
        [(0.45, 0.42), (0.55, 0.40), (0.58, 0.52), (0.54, 0.70), (0.49, 0.72),
         (0.45, 0.56)],
        [(0.56, 0.24), (0.72, 0.20), (0.84, 0.26), (0.86, 0.38), (0.78, 0.48),
         (0.66, 0.50), (0.58, 0.40)],
        [(0.78, 0.66), (0.90, 0.64), (0.92, 0.76), (0.84, 0.82), (0.78, 0.76)],
    ]
    top = y + 24
    mh = h - 30
    for blob in blobs:
        pts = [(x + 6 + px * (w - 12), top + py * mh) for px, py in blob]
        d.polygon(pts, fill=MAPLAND, outline=(178, 166, 140))
    for n, (px, py) in pins.items():
        cx, cy = x + 6 + px * (w - 12), top + py * mh
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=WHITE, width=1)
        f = F(SANSB, 9)
        d.text((cx - tw(d, str(n), f) / 2, cy - 5), str(n), font=f, fill=WHITE)


def also_block(d, x, y, w, items, title):
    d.text((x, y), title, font=F(SANSB, 12.5), fill=RED)
    y += 19
    colw = (w - 16) // 2
    half = (len(items) + 1) // 2
    cols = [items[:half], items[half:]]
    row_h = 21
    for ci, col in enumerate(cols):
        cx = x + ci * (colw + 16)
        for ri, (n, place, line) in enumerate(col):
            yy = y + ri * row_h
            d.ellipse([cx, yy + 1, cx + 17, yy + 18], fill=NAVY)
            f = F(SANSB, 9)
            d.text((cx + 8.5 - tw(d, str(n), f) / 2, yy + 4), str(n), font=f, fill=WHITE)
            d.text((cx + 22, yy + 2), place, font=F(SANSB, 9.5), fill=RED)
            px = cx + 22 + tw(d, place, F(SANSB, 9.5)) + 6
            para(d, px, yy + 2, line, F(SANS, 9.5), INK, cx + colw - px, 11, 1)
    return y + half * row_h


def footer(d, y, tally):
    d.rectangle([0, y, SIDE, SIDE], fill=NAVY)
    d.text((26, y + 7), tally, font=F(SANSB, 11.5), fill=(232, 196, 110))
    para(d, 26, y + 24, DATE_CHECK, F(SANS, 9.5), CREAMTXT, SIDE - 52, 12, 2)
    d.text((26, y + 50), LEGEND, font=F(SANS, 8.5), fill=(180, 196, 220))


def render(path, heroes, cards, also, nums, pins, count, subtitle, tally,
           map_w=336):
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    d = ImageDraw.Draw(img)
    y = masthead(d, count, nums, subtitle) + 7
    hw = (SIDE - 52 - 16) // 3
    for i, s in enumerate(heroes):
        hero(d, img, 26 + i * (hw + 8), y, hw, 238, s)
    y += 238 + 7
    y = timeline(d, y) + 7
    cw = (SIDE - 52 - 4 * 6) // 5
    for i, s in enumerate(cards):
        r, c = divmod(i, 5)
        card(d, img, 26 + c * (cw + 6), y + r * 154, cw, 148, s)
    y += 2 * 154 + 7
    map_h = 196
    world_map(d, 26, y, map_w, map_h, pins)
    also_block(d, 26 + map_w + 14, y, SIDE - 52 - map_w - 14, also,
               f"ALSO ON FRIDAY 4 DECEMBER · {len(also)} MORE")
    y += map_h + 7
    footer(d, y, tally)
    img.save(path, optimize=True)
    return path


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    sub_a = ("Papua toll 62 · Kyiv mourns its dead · US payrolls fall 6,000 · "
             "Bolton jailed · Chess drawn — each dated 4 Dec")
    tally_a = ("COVERAGE:  ASIA 8 · EUROPE 5 · N. AMERICA 6 · S. AMERICA 3 · "
               "AFRICA 3 · OCEANIA 4 · WORLDWIDE 2  =  31")
    render("/tmp/candidate_a.png", HERO_A, CARDS_A, ALSO_A, NUMS_A, PINS_A, 31,
           sub_a, tally_a)
    sub_b = ("Kyiv mourns its dead · US payrolls fall 6,000 · Bolton jailed 6 months · "
             "Papua toll 62 — each dated 4 Dec")
    tally_b = ("COVERAGE:  ASIA 6 · EUROPE 4 · N. AMERICA 5 · S. AMERICA 2 · "
               "AFRICA 2 · OCEANIA 3 · WORLDWIDE 2  =  24")
    render("/tmp/candidate_b.png", HERO_B, CARDS_B, ALSO_B, NUMS_B, PINS_B, 24,
           sub_b, tally_b, map_w=420)
    # default entry = candidate A until the thumbnail verdict lands
    render(os.path.join(here, "entry.png"), HERO_A, CARDS_A, ALSO_A, NUMS_A,
           PINS_A, 31, sub_a, tally_a)
    print("rendered candidate A (31) and candidate B (24); entry.png = A")


if __name__ == "__main__":
    main()
