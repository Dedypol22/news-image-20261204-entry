#!/usr/bin/env python3
"""Render v6 for news-image-20261204 (Friday 4 December 2026).

Two candidates drawn from the v6 spec, both on verified Friday facts:

  A — dense broadsheet in the manner of the live leaders: 24 dated
      stories, 13 drawn scenes, a numbered map whose pins match the
      story numbers, a UTC timeline and an honest DATE CHECK.
  B — the standing 31-story foundation kept whole, with the numbered
      map and larger, richer scenes carried over from A.

Scenes are painted on a double-size canvas with layered gradients,
lit windows, waves, crowds, flags and candle glow, then reduced, so
the finished sheet holds broadsheet density at thumbnail size.
Build-time only (Pillow); main.py stays standard-library only.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
FD = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SERIFR = os.path.join(FD, "DejaVuSerif.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANSB = os.path.join(FD, "DejaVuSans-Bold.ttf")

PAPER = (246, 241, 230)
CARD = (255, 253, 248)
INK = (26, 26, 24)
MUTED = (94, 88, 76)
NAVY = (22, 42, 72)
NAVY2 = (30, 56, 92)
RED = (172, 44, 34)
GOLD = (196, 142, 40)
GOLDTXT = (234, 200, 116)
TEAL = (24, 108, 100)
BLUE = (36, 90, 166)
PURPLE = (118, 62, 138)
RULE = (202, 192, 168)
WHITE = (255, 255, 255)
CREAMTXT = (244, 239, 224)
WHYBG = (250, 243, 226)
MAPSEA = (214, 226, 232)
MAPLAND = (216, 206, 182)
MAPEDGE = (172, 160, 134)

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


def badge(d, x, y, n, r=12):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=WHITE, width=2)
    f = F(SANSB, 13 if r >= 12 else 11)
    d.text((x + r - tw(d, str(n), f) / 2, y + r - 7.5), str(n), font=f, fill=WHITE)


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, int(y1 - y0))
    for i in range(steps):
        t = i / steps
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def grain(d, box, seed, count, dark=False):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(count):
        gx = rng.uniform(x0, x1)
        gy = rng.uniform(y0, y1)
        s = rng.uniform(0.6, 1.8)
        if dark:
            col = (rng.randint(30, 60), rng.randint(30, 55), rng.randint(35, 60))
        else:
            v = rng.randint(225, 252)
            col = (v, v - rng.randint(0, 8), v - rng.randint(6, 18))
        d.ellipse([gx, gy, gx + s, gy + s], fill=col)


def crowd(d, x0, ybase, x1, seed, n=26, col=(40, 38, 44)):
    rng = random.Random(seed)
    for _ in range(n):
        cx = rng.uniform(x0, x1)
        h = rng.uniform(9, 15)
        d.ellipse([cx, ybase - h, cx + 5, ybase - h + 5], fill=col)
        d.rectangle([cx + 0.5, ybase - h + 5, cx + 4.5, ybase], fill=col)


# ---------------------------------------------------------------- scenes
# Painted on a 680x240 canvas (2x) and reduced into each banner.

def sc_papua(d, b):
    vgrad(d, b, (168, 208, 230), (244, 232, 198))
    x0, y0, x1, y1 = b
    grain(d, (x0, y0, x1, y0 + 90), 11, 160)
    d.ellipse([x1 - 120, y0 + 16, x1 - 56, y0 + 80], fill=(246, 196, 64))
    d.ellipse([x1 - 112, y0 + 24, x1 - 64, y0 + 72], fill=(250, 212, 92))
    d.polygon([(x0, y1), (x0 + 220, y0 + 52), (x0 + 420, y1)], fill=(88, 128, 76))
    d.polygon([(x0 + 270, y1), (x0 + 480, y0 + 30), (x1, y1)], fill=(62, 96, 56))
    d.polygon([(x0 + 448, y0 + 58), (x0 + 480, y0 + 30), (x0 + 514, y0 + 58)], fill=WHITE)
    for i in range(9):
        hx = x0 + 30 + i * 74
        d.rectangle([hx, y1 - 42, hx + 44, y1 - 10], fill=(126, 86, 50))
        d.polygon([(hx - 6, y1 - 42), (hx + 22, y1 - 64), (hx + 50, y1 - 42)], fill=(82, 54, 30))
        d.rectangle([hx + 16, y1 - 30, hx + 27, y1 - 10], fill=(60, 40, 24))
    for i in range(5):
        sx = x0 + 150 + i * 26
        d.ellipse([sx, y0 + 96 - i * 14, sx + 34, y0 + 116 - i * 14], fill=(120, 116, 110))
    crowd(d, x0 + 40, y1 - 4, x1 - 40, 12, 30)
    d.text((x0 + 84, y0 + 14), "WAMENA HIGHLANDS", font=F(SANSB, 22), fill=NAVY)


def sc_kyiv(d, b):
    vgrad(d, b, (38, 52, 82), (116, 104, 88))
    x0, y0, x1, y1 = b
    grain(d, (x0, y0, x1, y0 + 80), 21, 120, dark=True)
    rng = random.Random(22)
    for i, (bx, bw, bh) in enumerate([(120, 84, 128), (216, 66, 166), (294, 92, 108),
                                      (398, 74, 148), (484, 86, 118), (582, 70, 140)]):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(32, 38, 54))
        for r in range(5):
            for c in range(3):
                if rng.random() < 0.62:
                    wx = x0 + bx + 10 + c * (bw // 3)
                    wy = y1 - bh + 12 + r * 24
                    d.rectangle([wx, wy, wx + 12, wy + 14], fill=(250, 208, 110))
    d.polygon([(x0 + 318, y1 - 108), (x0 + 340, y1 - 148), (x0 + 362, y1 - 108)], fill=(196, 164, 84))
    d.line([(x0 + 40, y0 + 16), (x0 + 40, y1 - 14)], fill=WHITE, width=4)
    d.rectangle([x0 + 40, y0 + 30, x0 + 100, y0 + 48], fill=(58, 116, 188))
    d.rectangle([x0 + 40, y0 + 48, x0 + 100, y0 + 66], fill=(246, 198, 64))
    for i in range(13):
        cx = x0 + 120 + i * 42
        d.ellipse([cx - 7, y1 - 44, cx + 19, y1 - 18], fill=(250, 190, 90))
        d.rectangle([cx, y1 - 28, cx + 12, y1 - 6], fill=(244, 236, 214))
        d.ellipse([cx + 1, y1 - 40, cx + 11, y1 - 26], fill=(252, 182, 62))
    d.text((x0 + 118, y0 + 14), "DAY OF MOURNING · 13 CANDLES", font=F(SANSB, 21), fill=CREAMTXT)


def sc_payrolls(d, b):
    vgrad(d, b, (228, 237, 247), (250, 248, 240))
    x0, y0, x1, y1 = b
    for i in range(5):
        gy = y0 + 26 + i * ((y1 - y0 - 44) // 4)
        d.line([(x0 + 24, gy), (x1 - 20, gy)], fill=(202, 211, 222), width=2)
    base = y1 - 30
    for i, bh in enumerate([66, 74, 58, 82, 70, 52, 34, 18]):
        bx = x0 + 36 + i * 46
        col = (52, 110, 180) if i < 6 else RED
        d.rectangle([bx, base - bh, bx + 30, base], fill=col)
    pts = []
    for i in range(12):
        px = x0 + 30 + i * (x1 - x0 - 60) // 11
        py = y0 + 30 + int((i / 11) ** 1.3 * (y1 - y0 - 66))
        pts.append((px, py))
    d.line(pts, fill=RED, width=7)
    for px, py in pts[::3]:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=NAVY)
    d.polygon([(pts[-1][0] - 4, pts[-1][1] + 16), (pts[-1][0] + 14, pts[-1][1] - 2),
               (pts[-1][0] - 16, pts[-1][1] - 4)], fill=RED)
    d.text((x1 - 268, y0 + 12), "−6,000", font=F(SANSB, 46), fill=RED)
    d.text((x1 - 266, y0 + 66), "NASDAQ −2.03%", font=F(SANSB, 20), fill=NAVY)
    d.text((x0 + 84, y0 + 12), "VS +85,000 EXPECTED", font=F(SANSB, 19), fill=NAVY)


def sc_tanker(d, b, mine=True):
    vgrad(d, b, (162, 200, 224), (228, 240, 244))
    x0, y0, x1, y1 = b
    grain(d, (x0, y0, x1, y0 + 70), 31, 120)
    d.rectangle([x0, y1 - 58, x1, y1], fill=(48, 106, 160))
    for i in range(11):
        d.arc([x0 + 8 + i * 62, y1 - 54, x0 + 56 + i * 62, y1 - 24], 180, 360,
              fill=(156, 200, 228), width=4)
        d.arc([x0 + 30 + i * 62, y1 - 34, x0 + 70 + i * 62, y1 - 12], 180, 360,
              fill=(120, 176, 216), width=3)
    d.polygon([(x0 + 150, y1 - 58), (x0 + 190, y1 - 96), (x0 + 480, y1 - 96),
               (x0 + 520, y1 - 58)], fill=(36, 40, 48))
    d.rectangle([x0 + 448, y1 - 136, x0 + 492, y1 - 96], fill=(222, 226, 230))
    d.rectangle([x0 + 456, y1 - 128, x0 + 484, y1 - 116], fill=(120, 170, 210))
    for i in range(5):
        d.rectangle([x0 + 210 + i * 52, y1 - 124, x0 + 256 + i * 52, y1 - 96],
                    fill=(178, 64, 44) if i % 2 else (52, 110, 180))
    if mine:
        mx, my = x0 + 104, y1 - 34
        d.ellipse([mx - 15, my - 15, mx + 15, my + 15], fill=(26, 26, 30))
        for dx, dy in [(-24, 0), (24, 0), (0, -24), (0, 24), (-17, -17), (17, 17)]:
            d.line([(mx, my), (mx + dx, my + dy)], fill=(26, 26, 30), width=6)
        d.ellipse([x0 + 196, y0 + 14, x0 + 230, y0 + 48], fill=(244, 140, 40))
        d.polygon([(x0 + 213, y0 + 4), (x0 + 224, y0 + 26), (x0 + 202, y0 + 26)], fill=(250, 182, 62))
        d.text((x0 + 242, y0 + 18), "CLAIM", font=F(SANSB, 24), fill=RED)
    d.text((x0 + 150, y0 + 14), "STRAIT OF HORMUZ", font=F(SANSB, 22), fill=NAVY)


def sc_train(d, b):
    vgrad(d, b, (244, 206, 168), (198, 220, 238))
    x0, y0, x1, y1 = b
    d.ellipse([x1 - 128, y0 + 14, x1 - 58, y0 + 84], fill=(246, 180, 64))
    d.rectangle([x0, y1 - 36, x1, y1], fill=(118, 116, 108))
    d.line([(x0, y1 - 36), (x1, y1 - 36)], fill=(66, 64, 58), width=5)
    for i in range(12):
        d.rectangle([x0 + 14 + i * 56, y1 - 26, x0 + 38 + i * 56, y1 - 18], fill=(84, 82, 76))
    d.rounded_rectangle([x0 + 80, y1 - 124, x0 + 568, y1 - 40], 14, fill=(42, 80, 48))
    d.rectangle([x0 + 80, y1 - 72, x0 + 568, y1 - 60], fill=(246, 198, 64))
    for i in range(10):
        d.rectangle([x0 + 102 + i * 48, y1 - 112, x0 + 138 + i * 48, y1 - 82], fill=(208, 230, 242))
    d.polygon([(x0 + 568, y1 - 124), (x0 + 616, y1 - 84), (x0 + 568, y1 - 40)], fill=(36, 68, 42))
    for i in range(8):
        cx = x0 + 120 + i * 58
        d.ellipse([cx, y1 - 48, cx + 26, y1 - 22], fill=(26, 26, 30))
    d.text((x0 + 150, y0 + 14), "DAWN RETURN", font=F(SANSB, 21), fill=NAVY)


def sc_bank(d, b):
    vgrad(d, b, (234, 228, 210), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2 - 110
    hh = y1 - y0
    d.polygon([(cx - 190, y0 + hh * 0.36), (cx, y0 + hh * 0.08), (cx + 190, y0 + hh * 0.36)], fill=(34, 102, 60))
    d.ellipse([cx - 22, y0 + hh * 0.2, cx + 22, y0 + hh * 0.3], fill=(250, 246, 238))
    for i in range(6):
        px = cx - 164 + i * 60
        d.rectangle([px, y0 + hh * 0.4, px + 24, y1 - hh * 0.2], fill=(148, 138, 118))
        d.rectangle([px - 4, y0 + hh * 0.4, px + 28, y0 + hh * 0.45], fill=(120, 110, 92))
    d.rectangle([cx - 202, y1 - hh * 0.18, cx + 202, y1 - hh * 0.06], fill=(34, 102, 60))
    d.text((cx + 222, y0 + 26), "6.00%", font=F(SANSB, 62), fill=RED)
    d.polygon([(cx + 412, y0 + 24), (cx + 434, y0 + 58), (cx + 390, y0 + 58)], fill=RED)
    d.text((cx + 224, y0 + 102), "was 5.50%", font=F(SANSB, 22), fill=MUTED)


def sc_kospi(d, b):
    vgrad(d, b, (228, 237, 247), (250, 248, 240))
    x0, y0, x1, y1 = b
    for i in range(4):
        gy = y0 + 30 + i * ((y1 - y0 - 50) // 3)
        d.line([(x0 + 22, gy), (x1 - 18, gy)], fill=(204, 212, 223), width=2)
    pts = []
    shape = [0.64, 0.44, 0.26, 0.13, 0.2, 0.4, 0.6, 0.8]
    for i, t in enumerate(shape):
        px = x0 + 28 + i * (x1 - x0 - 56) // (len(shape) - 1)
        py = y0 + 26 + int(t * (y1 - y0 - 58))
        pts.append((px, py))
    d.line(pts[:4], fill=TEAL, width=7)
    d.line(pts[3:], fill=RED, width=7)
    for px, py in pts[::2]:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=NAVY)
    d.text((x1 - 196, y0 + 12), "−5.01%", font=F(SANSB, 38), fill=RED)
    d.text((x0 + 150, y0 + 12), "+21% RUN, THEN DOWN", font=F(SANSB, 20), fill=NAVY)
    d.text((x1 - 196, y0 + 60), "CLOSE 5,241.55", font=F(SANSB, 18), fill=MUTED)


def sc_tag(d, b):
    vgrad(d, b, (238, 230, 210), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2 - 70, (y0 + y1) // 2
    d.polygon([(cx - 140, cy - 58), (cx + 66, cy - 58), (cx + 140, cy),
               (cx + 66, cy + 58), (cx - 140, cy + 58)], fill=GOLD)
    d.polygon([(cx - 140, cy - 58), (cx + 66, cy - 58), (cx + 140, cy),
               (cx + 66, cy + 58), (cx - 140, cy + 58)], outline=(160, 116, 30), width=4)
    d.ellipse([cx - 122, cy - 11, cx - 100, cy + 11], fill=PAPER)
    d.text((cx - 84, cy - 26), "PRICE", font=F(SANSB, 34), fill=WHITE)
    d.line([(cx - 132, cy + 66), (cx + 132, cy - 66)], fill=RED, width=10)
    d.text((cx + 168, cy - 34), "12 TICKETS", font=F(SANSB, 26), fill=RED)
    d.text((cx + 168, cy + 2), "MISLEADING", font=F(SANSB, 26), fill=RED)


def sc_strike(d, b):
    vgrad(d, b, (220, 225, 232), (246, 242, 232))
    x0, y0, x1, y1 = b
    d.rectangle([x0 + 20, y0 + 18, x0 + 46, y0 + 70], fill=(56, 140, 80))
    d.rectangle([x0 + 46, y0 + 18, x0 + 72, y0 + 70], fill=WHITE)
    d.rectangle([x0 + 72, y0 + 18, x0 + 98, y0 + 70], fill=RED)
    d.rectangle([x0 + 44, y1 - 94, x0 + 352, y1 - 26], fill=(116, 127, 142))
    d.rectangle([x0 + 64, y1 - 82, x0 + 332, y1 - 56], fill=(208, 226, 240))
    d.line([(x0 + 44, y1 - 94), (x0 + 352, y1 - 26)], fill=RED, width=7)
    d.line([(x0 + 352, y1 - 94), (x0 + 44, y1 - 26)], fill=RED, width=7)
    crowd(d, x0 + 392, y1 - 10, x1 - 24, 41, 22)
    d.rectangle([x0 + 396, y0 + 16, x0 + 576, y0 + 58], fill=RED)
    d.text((x0 + 412, y0 + 24), "SCIOPERO", font=F(SANSB, 24), fill=WHITE)
    d.text((x0 + 120, y0 + 14), "RAIL HALTED 24H", font=F(SANSB, 21), fill=NAVY)


def sc_heat(d, b):
    vgrad(d, b, (248, 208, 142), (252, 240, 208))
    x0, y0, x1, y1 = b
    cx, cy = x0 + 118, y0 + 84
    for ang in range(0, 360, 24):
        r1, r2 = 62, 88
        d.line([(cx + r1 * math.cos(math.radians(ang)), cy + r1 * math.sin(math.radians(ang))),
                (cx + r2 * math.cos(math.radians(ang)), cy + r2 * math.sin(math.radians(ang)))],
               fill=(218, 106, 26), width=6)
    d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(244, 146, 36))
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=(250, 172, 62))
    d.text((x0 + 238, y0 + 20), "41.7°C", font=F(SANSB, 66), fill=RED)
    d.text((x0 + 242, y0 + 98), "SYDNEY AIRPORT · FIRE BANS", font=F(SANSB, 21), fill=NAVY)
    rng = random.Random(51)
    for i, bh in enumerate([58, 92, 46, 76, 62, 84]):
        bx = x0 + 242 + i * 68
        d.rectangle([bx, y1 - bh, bx + 52, y1], fill=(148, 108, 78))
        for _ in range(4):
            wx = bx + rng.randint(6, 34)
            wy = y1 - bh + rng.randint(8, max(10, bh - 16))
            d.rectangle([wx, wy, wx + 9, wy + 11], fill=(250, 222, 150))


def sc_plane(d, b):
    vgrad(d, b, (188, 214, 238), (240, 244, 240))
    x0, y0, x1, y1 = b
    grain(d, (x0, y0, x1, y0 + 70), 61, 110)
    crowd(d, x0 + 60, y1 - 26, x0 + 320, 62, 18, col=(52, 52, 60))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(108, 110, 106))
    for i in range(9):
        d.rectangle([x0 + 22 + i * 74, y1 - 15, x0 + 62 + i * 74, y1 - 9], fill=WHITE)
    d.polygon([(x0 + 120, y1 - 92), (x0 + 452, y1 - 92), (x0 + 514, y1 - 66),
               (x0 + 452, y1 - 52), (x0 + 132, y1 - 52)], fill=WHITE)
    d.polygon([(x0 + 132, y1 - 92), (x0 + 102, y1 - 134), (x0 + 158, y1 - 134),
               (x0 + 180, y1 - 92)], fill=NAVY)
    d.polygon([(x0 + 300, y1 - 52), (x0 + 362, y1 - 22), (x0 + 404, y1 - 22),
               (x0 + 362, y1 - 52)], fill=NAVY)
    for i in range(12):
        d.rectangle([x0 + 176 + i * 24, y1 - 84, x0 + 194 + i * 24, y1 - 72], fill=(118, 168, 208))
    d.text((x0 + 150, y0 + 14), "LANDED 01:28 UTC", font=F(SANSB, 22), fill=NAVY)


def sc_ballot(d, b):
    vgrad(d, b, (224, 234, 218), (248, 246, 234))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2 - 90
    d.rectangle([cx - 108, y1 - 92, cx + 108, y1 - 14], fill=(88, 118, 78))
    d.rectangle([cx - 120, y1 - 108, cx + 120, y1 - 92], fill=(58, 88, 54))
    d.rectangle([cx - 46, y0 + 14, cx + 46, y1 - 100], fill=WHITE)
    d.line([(cx - 26, y0 + 52), (cx - 6, y0 + 74), (cx + 30, y0 + 34)], fill=TEAL, width=8)
    for i, col in enumerate([(206, 60, 48), (52, 110, 180), (56, 140, 80)]):
        d.rectangle([cx - 104 + i * 12, y1 - 78, cx - 96 + i * 12, y1 - 30], fill=col)
    d.text((cx + 148, y0 + 40), "1,146,474", font=F(SANSB, 42), fill=NAVY)
    d.text((cx + 150, y0 + 94), "VOTERS · SATURDAY", font=F(SANSB, 21), fill=MUTED)


def sc_gavel(d, b):
    vgrad(d, b, (234, 228, 210), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2 - 100
    hh = y1 - y0
    d.polygon([(cx - 188, y0 + hh * 0.36), (cx, y0 + hh * 0.08), (cx + 188, y0 + hh * 0.36)], fill=NAVY)
    d.ellipse([cx - 20, y0 + hh * 0.2, cx + 20, y0 + hh * 0.3], fill=(250, 246, 238))
    for i in range(6):
        px = cx - 162 + i * 60
        d.rectangle([px, y0 + hh * 0.4, px + 24, y1 - hh * 0.2], fill=(148, 138, 118))
    d.rectangle([cx - 200, y1 - hh * 0.18, cx + 200, y1 - hh * 0.06], fill=NAVY)
    d.text((cx + 222, y0 + 26), "6 MO", font=F(SANSB, 62), fill=RED)
    d.text((cx + 224, y0 + 102), "$2.25M FINE", font=F(SANSB, 24), fill=NAVY)


SCENES = {
    "papua": sc_papua, "kyiv": sc_kyiv, "payrolls": sc_payrolls,
    "tanker": lambda d, b: sc_tanker(d, b, True),
    "ship": lambda d, b: sc_tanker(d, b, False),
    "train": sc_train, "bank": sc_bank, "kospi": sc_kospi, "tag": sc_tag,
    "strike": sc_strike, "heat": sc_heat, "plane": sc_plane,
    "ballot": sc_ballot, "gavel": sc_gavel,
}


def paste_scene(img, name, box):
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (680, 240), WHITE)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, (0, 0, 680, 240))
    img.paste(tmp.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


# ---------------------------------------------------------------- content

HEROES = [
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
    dict(n=8, place="SYDNEY", beat="OCEANIA · CLIMATE", scene="heat",
         head="Sydney heatwave 41.7°C",
         body="41.7°C at Sydney Airport; total fire bans across Greater Sydney Friday.",
         src="BoM · Reuters, Fri", chip="CONFIRMED"),
    dict(n=9, place="ROME", beat="EUROPE · LABOUR", scene="strike",
         head="Italy: 24h general strike",
         body="Unions struck Friday; rail halted Thu 21:00–Fri 21:00; rallies in 11 cities.",
         src="ENAC · Embassy, Fri", chip="CONFIRMED"),
    dict(n=10, place="PARIS", beat="EUROPE · SANCTIONS", scene="ship",
         head="40 nations: shadow fleet",
         body="France + Britain co-hosted Friday; Paris wants fuel-service ban. Fleet 600–700.",
         src="Reuters, Fri", chip="CONFIRMED"),
    dict(n=11, place="CARACAS", beat="S. AMERICA · POLITICS", scene="plane",
         head="González returns home",
         body="Landed 01:28 UTC Friday from exile in Spain; crowds chanted 'elections now'.",
         src="AP · AFP, Fri", chip="CONFIRMED"),
    dict(n=12, place="BANJUL", beat="AFRICA · ELECTIONS", scene="ballot",
         head="Gambia silent pre-vote",
         body="Campaigning closed; 1,146,474 voters pick Saturday among 7; Barrow seeks 3rd term.",
         src="AP · The Point, Fri", chip="TODAY"),
    dict(n=13, place="GREENBELT, MD", beat="N. AMERICA · JUSTICE", scene="gavel",
         head="Bolton jailed 6 months",
         body="Judge jailed ex-adviser John Bolton 6 months Friday: $2.25M fine, pension forfeited.",
         src="CNN · WSJ, Fri", chip="CONFIRMED"),
]

ALSO_A = [
    (14, "CANADA", "Jobs +24,000; jobless 6.4% (StatsCan)"),
    (15, "MARKETS", "Bitcoin $51,835, 2-yr low (Reuters)"),
    (16, "GENEVA", "Chess G9 drawn; Sindarov 5½–3½ (FIDE)"),
    (17, "GQEBERHA", "SA beat Bangladesh by 123 runs (Cricinfo)"),
    (18, "ABU DHABI", "F1 finale: Verstappen tops FP1 1:26.381"),
    (19, "SYDNEY", "Woolworths loses discount case (Federal Court)"),
    (20, "AUCKLAND", "FIBA U15 semis: NZ 83–74 Samoa (FIBA)"),
    (21, "MONTEVIDEO", "Mercosur summit; Milei to chair (Reuters)"),
    (22, "BRUSSELS", "Eurozone retail sales +0.1% in Oct (Eurostat)"),
    (23, "WORLDWIDE", "Hanukkah's first candle lit at sundown"),
    (24, "CALIFORNIA", "NROL-132 slips to Sat 19:48 UTC (SpaceX)"),
]

CARDS_B = [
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

ALSO_B = [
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

NUMS = [("62", "PAPUA DEAD"), ("13+", "KYIV MOURNED"), ("−6,000", "US PAYROLLS"),
        ("−2.03%", "NASDAQ CLOSE"), ("6 MO", "BOLTON JAILED"), ("5½–3½", "CHESS LEAD")]

TIMELINE_A = ("01:28 González lands  ◆  dawn Kim home  ◆  04:30 RBI 6.00%  ◆  "
              "KOSPI −5.01%  ◆  13:30 payrolls −6k  ◆  14:00 Chess G9 drawn  ◆  "
              "Bolton jailed  ◆  NROL slips Sat")
TIMELINE_B = ("01:28 González lands  ◆  dawn Kim home  ◆  04:30 RBI 6.00%  ◆  "
              "12:55 Falcon CHORUS  ◆  13:30 payrolls −6k  ◆  14:00 Chess G9 drawn  ◆  "
              "Bolton jailed  ◆  NROL slips Sat")

DATE_CHECK = ("DATE CHECK — not 4 December, left out:  Gaza tent floods (Wed–Thu) · "
              "Sudan Nyala drone (Thu) · NHS flu 3,834 beds (Thu) · Europe €112bn study (Thu) · "
              "India quota vote (Thu) · Huang hearing (Thu) · Nepal 3,915 dead (Thu) · "
              "Nigeria 9 killed (Wed) · Netherlands strike called off (Tue).")

LEGEND = ("CONFIRMED 2+ outlets · OFFICIAL government/court/data · CLAIM one side, "
          "unverified · TODAY scheduled Friday · Scenes are illustrations, not photos.")

PINS_A = {1: (0.82, 0.62), 2: (0.575, 0.27), 3: (0.20, 0.33), 4: (0.625, 0.42),
          5: (0.785, 0.33), 6: (0.68, 0.48), 7: (0.815, 0.40), 8: (0.885, 0.76),
          9: (0.53, 0.37), 10: (0.495, 0.305), 11: (0.26, 0.52), 12: (0.46, 0.52),
          13: (0.235, 0.39)}
PINS_B = {1: (0.82, 0.62), 2: (0.575, 0.27), 3: (0.20, 0.33), 4: (0.625, 0.42),
          5: (0.785, 0.33), 6: (0.68, 0.48), 7: (0.815, 0.40), 8: (0.855, 0.70),
          9: (0.53, 0.37), 10: (0.885, 0.76), 11: (0.495, 0.305), 12: (0.26, 0.52),
          13: (0.46, 0.52)}


# ---------------------------------------------------------------- layout

def masthead(d, count, subtitle):
    vgrad(d, (0, 0, SIDE, 134), NAVY, NAVY2)
    grain(d, (0, 0, SIDE, 134), 71, 160, dark=True)
    d.text((24, 10), "The World in One Day", font=F(SERIF, 21), fill=GOLDTXT)
    right = f"{count} DATED STORIES · 6 CONTINENTS · TIMES UTC"
    d.text((SIDE - 24 - tw(d, right, F(SANSB, 12.5)), 15), right,
           font=F(SANSB, 12.5), fill=CREAMTXT)
    d.line([(24, 38), (SIDE - 24, 38)], fill=(90, 116, 158), width=1)
    d.text((22, 42), "Friday 4 December 2026", font=F(SERIF, 56), fill=WHITE)
    d.text((24, 106), subtitle, font=F(SANSB, 13.5), fill=CREAMTXT)
    y = 134
    d.rectangle([0, y, SIDE, y + 48], fill=CARD)
    d.line([(0, y + 48), (SIDE, y + 48)], fill=RULE, width=1)
    d.text((24, y + 7), "FRIDAY", font=F(SANSB, 12), fill=RED)
    d.text((24, y + 23), "IN NUMBERS", font=F(SANSB, 12), fill=RED)
    cw = (SIDE - 128 - 24) // 6
    for i, (num, lab) in enumerate(NUMS):
        cx = 128 + i * cw + cw // 2
        d.text((cx - tw(d, num, F(SANSB, 22)) / 2, y + 5), num,
               font=F(SANSB, 22), fill=NAVY)
        d.text((cx - tw(d, lab, F(SANSB, 8.5)) / 2, y + 31), lab,
               font=F(SANSB, 8.5), fill=MUTED)
        if i:
            d.line([(128 + i * cw, y + 7), (128 + i * cw, y + 41)], fill=RULE, width=1)
    return y + 48


def hero(d, img, x, y, w, h, s):
    d.rounded_rectangle([x, y, x + w, y + h], 7, fill=CARD, outline=RULE, width=1)
    paste_scene(img, s["scene"], (x + 6, y + 6, x + w - 6, y + 78))
    badge(d, x + 12, y + 12, s["n"], 12)
    tag = "FRI 4 DEC"
    tf = F(SANSB, 9)
    twd = int(tw(d, tag, tf)) + 12
    d.rounded_rectangle([x + w - 12 - twd, y + 56, x + w - 12, y + 72], 4, fill=NAVY)
    d.text((x + w - 12 - twd + 6, y + 59), tag, font=tf, fill=GOLDTXT)
    yy = y + 84
    d.text((x + 12, yy), s["beat"] + "  ·  " + s["place"], font=F(SANSB, 10), fill=RED)
    yy = para(d, x + 12, yy + 15, s["head"], F(SERIF, 20), INK, w - 24, 22, 2)
    yy = para(d, x + 12, yy + 3, s["body"], F(SANS, 10.5), (52, 50, 46), w - 24, 12.5, 4)
    wy = y + h - 58
    d.rectangle([x + 12, wy, x + w - 12, wy + 34], fill=WHYBG)
    d.rectangle([x + 12, wy, x + 16, wy + 34], fill=RED)
    para(d, x + 22, wy + 4, "WHY IT MATTERS  " + s["why"], F(SANS, 10),
         (70, 62, 44), w - 44, 12, 2)
    d.text((x + 12, y + h - 18), s["src"], font=F(SANS, 9.5), fill=MUTED)
    chip(d, x + w - 12, y + h - 19, s["chip"])


def card(d, img, x, y, w, h, s):
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=CARD, outline=RULE, width=1)
    paste_scene(img, s["scene"], (x + 5, y + 5, x + w - 5, y + 59))
    badge(d, x + 9, y + 9, s["n"], 10)
    d.text((x + 9, y + 63), s["beat"], font=F(SANSB, 8.5), fill=RED)
    yy = para(d, x + 9, y + 75, s["head"], F(SERIF, 13.5), INK, w - 18, 14.5, 2)
    para(d, x + 9, yy + 2, s["body"], F(SANS, 9), (58, 56, 50), w - 18, 11, 3)
    d.text((x + 9, y + h - 16), s["src"], font=F(SANS, 8), fill=MUTED)
    chip(d, x + w - 8, y + h - 17, s["chip"])


def timeline(d, y, text):
    d.rectangle([22, y, SIDE - 22, y + 25], fill=(243, 236, 216))
    d.rectangle([22, y, SIDE - 22, y + 25], outline=RULE, width=1)
    d.text((30, y + 6), "FRIDAY IN UTC", font=F(SANSB, 11), fill=RED)
    d.text((140, y + 6), text, font=F(SANS, 10), fill=(70, 64, 52))
    return y + 25


def world_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=MAPSEA, outline=RULE, width=1)
    grain(d, (x, y, x + w, y + h), 81, 900)
    d.text((x + 8, y + 6), "WHERE IT HAPPENED · NUMBERED MAP 1–13", font=F(SANSB, 10.5), fill=NAVY)
    top = y + 24
    mh = h - 30
    for gi in range(1, 6):
        gx = x + 6 + gi * (w - 12) / 6
        d.line([(gx, top), (gx, top + mh)], fill=(196, 210, 218), width=1)
    for gi in range(1, 4):
        gy = top + gi * mh / 4
        d.line([(x + 6, gy), (x + w - 6, gy)], fill=(196, 210, 218), width=1)
    blobs = [
        [(0.03, 0.30), (0.08, 0.22), (0.16, 0.19), (0.23, 0.22), (0.27, 0.28),
         (0.25, 0.36), (0.20, 0.44), (0.15, 0.47), (0.10, 0.44), (0.05, 0.38)],
        [(0.20, 0.48), (0.26, 0.49), (0.30, 0.56), (0.29, 0.68), (0.25, 0.82),
         (0.22, 0.88), (0.20, 0.68), (0.19, 0.56)],
        [(0.44, 0.28), (0.48, 0.23), (0.53, 0.24), (0.56, 0.30), (0.53, 0.37),
         (0.48, 0.38), (0.45, 0.34)],
        [(0.45, 0.42), (0.52, 0.40), (0.57, 0.46), (0.58, 0.56), (0.54, 0.70),
         (0.50, 0.74), (0.46, 0.62), (0.44, 0.50)],
        [(0.56, 0.26), (0.64, 0.20), (0.74, 0.20), (0.82, 0.25), (0.87, 0.33),
         (0.84, 0.42), (0.78, 0.48), (0.70, 0.47), (0.64, 0.50), (0.60, 0.42),
         (0.57, 0.34)],
        [(0.66, 0.50), (0.72, 0.50), (0.71, 0.60), (0.67, 0.58)],
        [(0.78, 0.66), (0.86, 0.63), (0.92, 0.69), (0.91, 0.79), (0.84, 0.83),
         (0.78, 0.78)],
        [(0.90, 0.84), (0.94, 0.84), (0.93, 0.89), (0.90, 0.88)],
    ]
    for blob in blobs:
        pts = [(x + 6 + px * (w - 12), top + py * mh) for px, py in blob]
        d.polygon(pts, fill=MAPLAND, outline=MAPEDGE)
    labels = [("N. AMERICA", 0.09, 0.21), ("S. AMERICA", 0.24, 0.66),
              ("EUROPE", 0.405, 0.30), ("AFRICA", 0.505, 0.60),
              ("ASIA", 0.72, 0.28), ("OCEANIA", 0.845, 0.49)]
    for text, px, py in labels:
        d.text((x + 6 + px * (w - 12) - tw(d, text, F(SANSB, 8)) / 2,
                top + py * mh), text, font=F(SANSB, 8), fill=(120, 110, 88))
    for n, (px, py) in pins.items():
        cx, cy = x + 6 + px * (w - 12), top + py * mh
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, outline=WHITE, width=2)
        f = F(SANSB, 10)
        d.text((cx - tw(d, str(n), f) / 2, cy - 5.5), str(n), font=f, fill=WHITE)


def also_block(d, x, y, w, items, title, cols):
    d.text((x, y), title, font=F(SANSB, 12), fill=RED)
    y += 16
    colw = (w - (cols - 1) * 14) // cols
    per = (len(items) + cols - 1) // cols
    row_h = 10.9 if cols == 1 else 12.4
    for ci in range(cols):
        cx = x + ci * (colw + 14)
        for ri in range(per):
            idx = ci * per + ri
            if idx >= len(items):
                break
            n, place, line = items[idx]
            yy = y + ri * row_h
            d.ellipse([cx, yy + 0.5, cx + 16, yy + 16.5], fill=NAVY)
            f = F(SANSB, 8.5)
            d.text((cx + 8 - tw(d, str(n), f) / 2, yy + 3.5), str(n), font=f, fill=WHITE)
            d.text((cx + 20, yy + 2), place, font=F(SANSB, 9), fill=RED)
            px = cx + 20 + tw(d, place, F(SANSB, 9)) + 5
            para(d, px, yy + 2, line, F(SANS, 9), INK, cx + colw - px, 10.5, 1)
    return y + per * row_h


def footer(d, y, tally):
    vgrad(d, (0, y, SIDE, SIDE), NAVY, NAVY2)
    d.text((24, y + 6), tally, font=F(SANSB, 11.5), fill=GOLDTXT)
    para(d, 24, y + 22, DATE_CHECK, F(SANS, 9.5), CREAMTXT, SIDE - 48, 12, 2)
    d.text((24, y + 47), LEGEND, font=F(SANS, 8.5), fill=(180, 196, 220))


def render(path, cards, also, pins, count, subtitle, tally, map_w, also_cols,
           timeline_text):
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    d = ImageDraw.Draw(img)
    grain(d, (0, 182, SIDE, SIDE), 91, 3200)
    y = masthead(d, count, subtitle) + 7
    hw = (SIDE - 44 - 16) // 3
    for i, s in enumerate(HEROES):
        hero(d, img, 22 + i * (hw + 8), y, hw, 258, s)
    y += 258 + 6
    y = timeline(d, y, timeline_text) + 6
    cw = (SIDE - 44 - 4 * 6) // 5
    for i, s in enumerate(cards):
        r, c = divmod(i, 5)
        card(d, img, 22 + c * (cw + 6), y + r * 168, cw, 162, s)
    y += 2 * 168 + 6
    map_h = 138
    world_map(d, 22, y, map_w, map_h, pins)
    also_block(d, 22 + map_w + 12, y, SIDE - 44 - map_w - 12, also,
               f"ALSO ON FRIDAY 4 DECEMBER · {len(also)} MORE", also_cols)
    y += map_h + 6
    footer(d, y, tally)
    img.save(path, optimize=True)
    return path


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    sub_a = ("Papua toll 62 · Kyiv mourns its dead · US payrolls fall 6,000 · "
             "Bolton jailed · Chess drawn — each dated 4 Dec")
    tally_a = ("COVERAGE:  ASIA 6 · EUROPE 5 · N. AMERICA 4 · S. AMERICA 2 · "
               "AFRICA 2 · OCEANIA 3 · WORLDWIDE 2  =  24")
    render("/tmp/candA_v6.png", CARDS_A, ALSO_A, PINS_A, 24, sub_a, tally_a,
           map_w=512, also_cols=1, timeline_text=TIMELINE_A)
    tally_b = ("COVERAGE:  ASIA 8 · EUROPE 5 · N. AMERICA 6 · S. AMERICA 3 · "
               "AFRICA 3 · OCEANIA 4 · WORLDWIDE 2  =  31")
    render("/tmp/candB_v6.png", CARDS_B, ALSO_B, PINS_B, 31, sub_a, tally_b,
           map_w=438, also_cols=2, timeline_text=TIMELINE_B)
    # Thumbnail verdict: candidate A (24 curated stories, 13 scenes,
    # large numbered map) is the v6 entry.
    render(os.path.join(here, "entry.png"), CARDS_A, ALSO_A, PINS_A, 24,
           sub_a, tally_a, map_w=512, also_cols=1, timeline_text=TIMELINE_A)
    print("rendered /tmp/candA_v6.png (24) and /tmp/candB_v6.png (31)")
    print("entry.png = candidate A (v6 final)")


if __name__ == "__main__":
    main()
