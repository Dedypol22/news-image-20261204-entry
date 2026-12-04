#!/usr/bin/env python3
"""Render v3 of the news-image-20261204 entry.

A 1024x1024 broadsheet front page for Friday 4 December 2026: 31 numbered
stories, all dated that Friday, across all six continents. Version 3 keeps
the proven v2 foundation (dense front page, 31 sourced stories, UTC
timeline, pin map, date check) and rebuilds every illustration as a large,
layered scene - gradient skies, lit windows, waves, crowds, flags - so the
page reads as pictures first and text second, at full size and at 300px.

Build-time only (Pillow). Writes entry.png plus a 300px thumbnail check.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")

W = H = 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
BODY = (45, 43, 38)
MUTED = (96, 90, 78)
RED = (179, 53, 43)
NAVY = (31, 58, 95)
GOLD = (192, 138, 45)
TEAL = (30, 110, 106)
RULE = (196, 186, 164)
BOXBG = (255, 253, 247)
MAPLAND = (216, 207, 187)
MAPEDGE = (185, 174, 148)
MAPSEA = (222, 231, 236)
WHITE = (255, 255, 255)

_fonts = {}
TRIMS = []


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def tw(d, text, f):
    return d.textlength(text, font=f)


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, path, size, max_w, max_lines, tag, min_size=7.5):
    """Wrap text, shrinking the font until it fits max_lines."""
    s = size
    while s >= min_size:
        f = font(path, s)
        lines = wrap(d, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        s -= 0.5
    f = font(path, min_size)
    lines = wrap(d, text, f, max_w)
    if len(lines) > max_lines:
        keep = lines[:max_lines]
        last = keep[-1]
        while last and tw(d, last + "…", f) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        keep[-1] = last + "…"
        TRIMS.append(tag)
        return f, keep
    return f, lines


def put(d, x, y, lines, f, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def wrap_mixed(d, tokens, max_w):
    lines, cur, cur_w = [], [], 0.0
    for word, f in tokens:
        ww = tw(d, word, f)
        add = ww if not cur else tw(d, " ", f) + ww
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(word, f)], ww
        else:
            cur.append((word, f))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def put_mixed(d, x, y, lines, fill, lh):
    for line in lines:
        cx = x
        for i, (word, f) in enumerate(line):
            if i:
                cx += tw(d, " ", f)
            d.text((cx, y), word, font=f, fill=fill)
            cx += tw(d, word, f)
        y += lh
    return y


def chip(d, x_right, y, label):
    f = font(SANS_B, 7.5)
    w = tw(d, label, f) + 12
    bg = {"CONFIRMED": TEAL, "OFFICIAL": NAVY, "CLAIM": RED,
          "TODAY": GOLD}.get(label, NAVY)
    fg = INK if label == "TODAY" else WHITE
    d.rounded_rectangle([x_right - w, y, x_right, y + 13], 6, fill=bg)
    d.text((x_right - w + 6, y + 2), label, font=f, fill=fg)


def badge(d, cx, cy, r, n):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=WHITE, width=2)
    f = font(SANS_B, r + 2)
    t = str(n)
    d.text((cx - tw(d, t, f) / 2, cy - r * 0.72), t, font=f, fill=WHITE)


def place_strip(d, x, y, w, h, text, size, indent=6):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    f = font(SANS_B, size)
    d.text((x + indent, y + (h - size) / 2 - 1), text, font=f, fill=WHITE)


# ------------------------------------------------------------- scene tools
def vgrad(img, x, y, w, h, top, bottom):
    """Vertical colour gradient painted straight into the image."""
    px = img.load()
    for j in range(int(h)):
        t = j / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for i in range(int(w)):
            px[int(x) + i, int(y) + j] = c


def cloud(d, cx, cy, r, fill):
    for dx, dy, rr in [(-1.1, 0.15, 0.62), (-0.35, -0.25, 0.85),
                       (0.45, -0.15, 0.75), (1.05, 0.18, 0.55)]:
        d.ellipse([cx + dx * r - rr * r, cy + dy * r - rr * r * 0.62,
                   cx + dx * r + rr * r, cy + dy * r + rr * r * 0.62],
                  fill=fill)


def windows(d, x, y, w, h, cols, rows, lit, dark):
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            col = lit if (r * 7 + c * 3) % 5 in (0, 2) else dark
            d.rectangle([x + c * cw + cw * 0.22, y + r * ch + ch * 0.22,
                         x + (c + 1) * cw - cw * 0.22,
                         y + (r + 1) * ch - ch * 0.22], fill=col)


def crowd(d, x, y, w, rows, colour, spread=14):
    for r in range(rows):
        n = max(6, int(w / spread))
        for i in range(n):
            cx = x + 6 + i * (w - 12) / max(1, n - 1) + (r % 2) * 4
            cy = y + r * 9
            rr = 2.6
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=colour)
            d.line([cx, cy + rr, cx, cy + rr + 4], fill=colour, width=2)


def waves(d, x, y, w, rows, colour):
    for r in range(rows):
        yy = y + r * 7
        pts = []
        for i in range(25):
            pts.append((x + i * w / 24, yy + 2.2 * math.sin(i * 1.7 + r)))
        d.line(pts, fill=colour, width=2)


def flag_ua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 2], fill=(62, 110, 178))
    d.rectangle([x, y + h / 2, x + w, y + h], fill=(240, 200, 60))


def flag_fr(d, x, y, w, h):
    for i, c in enumerate([(50, 80, 160), (245, 245, 245), (200, 60, 50)]):
        d.rectangle([x + i * w / 3, y, x + (i + 1) * w / 3, y + h], fill=c)


def tanker(d, x, y, w, h, hull=(52, 60, 74)):
    """Oil tanker hull + superstructure, bow to the right."""
    d.polygon([(x, y), (x + w * 0.86, y), (x + w, y + h * 0.34),
               (x + w * 0.90, y + h), (x + w * 0.10, y + h),
               (x, y + h * 0.55)], fill=hull)
    d.rectangle([x + w * 0.08, y - h * 0.52, x + w * 0.24, y],
                fill=(224, 226, 230))
    d.rectangle([x + w * 0.08, y - h * 0.52, x + w * 0.24, y - h * 0.34],
                fill=(70, 90, 120))
    for i in range(4):
        d.rectangle([x + w * (0.32 + i * 0.13), y - h * 0.20,
                     x + w * (0.42 + i * 0.13), y], fill=(96, 104, 116))
    d.line([x + w * 0.16, y - h * 0.52, x + w * 0.16, y - h * 0.95],
           fill=(60, 60, 66), width=2)


def candle(d, cx, base_y, h):
    d.rectangle([cx - 2.5, base_y - h, cx + 2.5, base_y],
                fill=(250, 248, 240), outline=(150, 140, 120))
    d.ellipse([cx - 3.4, base_y - h - 9, cx + 3.4, base_y - h + 1],
              fill=(240, 170, 40))
    d.ellipse([cx - 1.6, base_y - h - 6, cx + 1.6, base_y - h],
              fill=(255, 226, 140))


# ------------------------------------------------------------------ scenes
def scene(img, d, key, x, y, w, h):
    gy = y + h
    if key == "papua":
        vgrad(img, x, y, w, h, (246, 226, 190), (233, 205, 160))
        d.polygon([(x, gy), (x + w * 0.34, y + h * 0.30), (x + w * 0.62, gy)],
                  fill=(86, 112, 70))
        d.polygon([(x + w * 0.40, gy), (x + w * 0.72, y + h * 0.38),
                   (x + w, gy)], fill=(64, 90, 56))
        for cx, cy, r in [(0.46, 0.34, 0.13), (0.52, 0.24, 0.16),
                          (0.59, 0.15, 0.11)]:
            rr = r * h
            d.ellipse([x + w * cx - rr, y + h * cy - rr, x + w * cx + rr,
                       y + h * cy + rr], fill=(158, 154, 144))
            d.ellipse([x + w * cx - rr * 0.6, y + h * cy - rr * 0.7,
                       x + w * cx + rr * 0.6, y + h * cy + rr * 0.4],
                      fill=(178, 174, 164))
        for hx in (0.10, 0.20, 0.82, 0.90):
            bx, by = x + w * hx, gy - h * 0.30
            d.rectangle([bx, by, bx + w * 0.07, by + h * 0.12],
                        fill=(140, 110, 80))
            d.polygon([(bx - 2, by), (bx + w * 0.035, by - h * 0.07),
                       (bx + w * 0.07 + 2, by)], fill=(96, 72, 50))
        for tx_ in (0.06, 0.30, 0.66, 0.76, 0.94):
            txx, tyy = x + w * tx_, gy - h * 0.34
            d.line([txx, tyy + h * 0.10, txx, tyy + h * 0.16],
                   fill=(70, 56, 40), width=2)
            d.ellipse([txx - 5, tyy - 4, txx + 5, tyy + 6],
                      fill=(52, 80, 46))
        crowd(d, x + 4, gy - h * 0.26, w - 8, 2, (40, 36, 30))
    elif key == "kyiv":
        vgrad(img, x, y, w, h, (196, 208, 228), (226, 230, 240))
        for bx, bw, bh in [(0.04, 0.16, 0.52), (0.24, 0.13, 0.66),
                           (0.62, 0.15, 0.58), (0.80, 0.16, 0.46)]:
            d.rectangle([x + w * bx, gy - h * bh, x + w * (bx + bw),
                         gy - h * 0.18], fill=(112, 122, 140))
            windows(d, x + w * bx + 3, gy - h * bh + 4, w * bw - 6,
                    h * bh - h * 0.24, 3, 5, (250, 220, 140), (84, 94, 112))
        px = x + w * 0.47
        d.line([px, y + h * 0.06, px, gy - h * 0.24], fill=(60, 60, 66),
               width=3)
        flag_ua(d, px + 2, y + h * 0.30, w * 0.17, h * 0.20)
        for sx_ in range(14):
            sxx = x + 6 + sx_ * (w - 12) / 13
            syy = y + h * (0.10 + (sx_ % 4) * 0.07)
            d.ellipse([sxx - 1.4, syy - 1.4, sxx + 1.4, syy + 1.4],
                      fill=(250, 252, 254))
        d.rectangle([x, gy - h * 0.24, x + w, gy], fill=(150, 148, 152))
        for i in range(7):
            candle(d, x + w * (0.30 + i * 0.065), gy - h * 0.24, h * 0.15)
    elif key == "usjobs":
        vgrad(img, x, y, w, h, (228, 236, 248), (244, 246, 250))
        ax, ay = x + w * 0.10, gy - h * 0.16
        for i in range(4):
            yy = y + h * (0.14 + i * 0.17)
            d.line([ax, yy, x + w - w * 0.05, yy], fill=(206, 214, 228),
                   width=1)
        d.line([ax, y + h * 0.08, ax, ay], fill=(90, 95, 110), width=2)
        d.line([ax, ay, x + w - w * 0.04, ay], fill=(90, 95, 110), width=2)
        heights = [0.66, 0.60, 0.38, 0.09]
        bw = (w * 0.82) / 4
        for i, hh in enumerate(heights):
            bx = ax + w * 0.04 + i * bw
            d.rectangle([bx, ay - hh * h * 0.72, bx + bw * 0.70, ay],
                        fill=RED if i == 3 else NAVY)
            d.rectangle([bx, ay - hh * h * 0.72, bx + bw * 0.70,
                         ay - hh * h * 0.72 + 3], fill=(255, 255, 255))
        d.line([ax + w * 0.06, y + h * 0.26, x + w - w * 0.10, ay - h * 0.05],
               fill=RED, width=3)
        ex, ey = x + w - w * 0.10, ay - h * 0.05
        d.polygon([(ex + 6, ey + 2), (ex - 8, ey - 4), (ex - 2, ey - 14)],
                  fill=RED)
        f = font(SANS_B, 10)
        d.text((x + w * 0.62, y + h * 0.10), "−6,000", font=f, fill=RED)
    elif key == "hormuz":
        vgrad(img, x, y, w, h, (198, 224, 232), (168, 206, 216))
        cloud(d, x + w * 0.24, y + h * 0.18, h * 0.16, (240, 246, 248))
        wy = y + h * 0.60
        d.rectangle([x, wy, x + w, gy], fill=(86, 138, 160))
        waves(d, x + 2, wy + 4, w - 4, 3, (150, 190, 205))
        tanker(d, x + w * 0.56, wy - h * 0.16, w * 0.26, h * 0.10,
               hull=(110, 122, 134))
        tanker(d, x + w * 0.06, wy - h * 0.10, w * 0.58, h * 0.20)
        mx, my = x + w * 0.84, y + h * 0.40
        for ang in range(0, 360, 30):
            ex = mx + h * 0.22 * math.cos(math.radians(ang))
            ey = my + h * 0.22 * math.sin(math.radians(ang))
            d.line([mx, my, ex, ey], fill=(40, 40, 46), width=3)
            d.ellipse([ex - 2.5, ey - 2.5, ex + 2.5, ey + 2.5],
                      fill=(40, 40, 46))
        r = h * 0.13
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=(40, 40, 46))
        d.ellipse([mx - r * 0.4, my - r * 0.4, mx + r * 0.4, my + r * 0.4],
                  fill=(90, 90, 98))
        d.line([mx, my + r, mx, wy + h * 0.16], fill=(40, 40, 46), width=2)
    elif key == "kim":
        vgrad(img, x, y, w, h, (236, 228, 208), (244, 238, 224))
        ty = gy - h * 0.34
        d.rectangle([x + w * 0.06, ty - h * 0.26, x + w * 0.58, ty + h * 0.10],
                    fill=(52, 74, 52))
        d.rectangle([x + w * 0.58, ty - h * 0.38, x + w * 0.86, ty + h * 0.10],
                    fill=(40, 60, 40))
        d.rectangle([x + w * 0.06, ty - h * 0.26, x + w * 0.86, ty - h * 0.20],
                    fill=(200, 60, 50))
        for i in range(5):
            wx = x + w * 0.11 + i * w * 0.095
            d.rectangle([wx, ty - h * 0.16, wx + w * 0.06, ty - h * 0.02],
                        fill=(240, 232, 200))
        d.rectangle([x + w * 0.64, ty - h * 0.32, x + w * 0.80, ty - h * 0.16],
                    fill=(240, 232, 200))
        for cx in (0.16, 0.34, 0.50, 0.70):
            r = h * 0.075
            d.ellipse([x + w * cx - r, ty + h * 0.04, x + w * cx + r,
                       ty + h * 0.04 + 2 * r], fill=(30, 30, 30))
            d.ellipse([x + w * cx - r * 0.4, ty + h * 0.04 + r * 0.6,
                       x + w * cx + r * 0.4, ty + h * 0.04 + r * 1.4],
                      fill=(120, 120, 126))
        d.line([x + w * 0.02, ty + h * 0.20, x + w - w * 0.02, ty + h * 0.20],
               fill=(90, 85, 75), width=3)
        for i in range(9):
            sx = x + w * 0.05 + i * w * 0.11
            d.line([sx, ty + h * 0.20, sx, ty + h * 0.26], fill=(120, 110, 95),
                   width=3)
        px = x + w * 0.90
        d.line([px, y + h * 0.10, px, ty + h * 0.10], fill=(90, 85, 75),
               width=2)
        d.rectangle([px + 1, y + h * 0.10, px + w * 0.07, y + h * 0.22],
                    fill=RED)
    elif key == "rbi":
        vgrad(img, x, y, w, h, (242, 233, 212), (248, 240, 222))
        cx = x + w * 0.46
        d.polygon([(cx - w * 0.36, y + h * 0.30), (cx + w * 0.36, y + h * 0.30),
                   (cx, y + h * 0.10)], fill=(150, 120, 70))
        d.rectangle([cx - w * 0.36, y + h * 0.30, cx + w * 0.36, y + h * 0.36],
                    fill=(132, 104, 58))
        for i in range(5):
            cxx = cx - w * 0.28 + i * w * 0.14
            d.rectangle([cxx - 3, y + h * 0.40, cxx + 3, gy - h * 0.24],
                        fill=(176, 146, 90))
            d.rectangle([cxx - 5, y + h * 0.38, cxx + 5, y + h * 0.42],
                        fill=(150, 120, 70))
        d.rectangle([cx - w * 0.38, gy - h * 0.24, cx + w * 0.38, gy - h * 0.16],
                    fill=(150, 120, 70))
        r = h * 0.16
        d.ellipse([cx - r, y + h * 0.13, cx + r, y + h * 0.13 + 2 * r],
                  fill=GOLD, outline=(150, 110, 30), width=2)
        f = font(SANS_B, 13)
        d.text((cx - tw(d, "₹", f) / 2, y + h * 0.13 + r * 0.55), "₹", font=f,
               fill=(120, 84, 16))
        ax = x + w * 0.84
        d.line([ax, gy - h * 0.30, ax, y + h * 0.30], fill=TEAL, width=4)
        d.polygon([(ax, y + h * 0.16), (ax - 7, y + h * 0.32),
                   (ax + 7, y + h * 0.32)], fill=TEAL)
        f = font(SANS_B, 9)
        d.text((ax - tw(d, "6.00%", f) / 2, y + h * 0.38), "6.00%", font=f,
               fill=TEAL)
    elif key == "kospi":
        vgrad(img, x, y, w, h, (244, 230, 224), (250, 240, 234))
        for i in range(4):
            yy = y + h * (0.16 + i * 0.18)
            d.line([x + w * 0.06, yy, x + w - w * 0.05, yy],
                   fill=(226, 208, 200), width=1)
        candles = [(0.14, 0.30, 0.44), (0.28, 0.36, 0.50), (0.42, 0.34, 0.52),
                   (0.56, 0.50, 0.66), (0.70, 0.60, 0.74), (0.84, 0.70, 0.84)]
        for fx, top, bot in candles:
            cx = x + w * fx
            d.line([cx, y + h * (top - 0.06), cx, y + h * (bot + 0.05)],
                   fill=(150, 90, 80), width=2)
            d.rectangle([cx - w * 0.045, y + h * top, cx + w * 0.045,
                         y + h * bot], fill=RED)
        pts = [(x + w * 0.10, y + h * 0.24), (x + w * 0.32, y + h * 0.32),
               (x + w * 0.52, y + h * 0.42), (x + w * 0.72, y + h * 0.62),
               (x + w * 0.90, gy - h * 0.14)]
        d.line(pts, fill=(120, 30, 24), width=4)
        ex, ey = pts[-1]
        d.polygon([(ex + 4, ey + 4), (ex - 10, ey - 2), (ex - 3, ey - 13)],
                  fill=(120, 30, 24))
        f = font(SANS_B, 11)
        d.text((x + w * 0.40, y + h * 0.05), "−5.01%", font=f, fill=RED)
    elif key == "woolworths":
        vgrad(img, x, y, w, h, (233, 242, 224), (242, 248, 234))
        for sx in (0.06, 0.78):
            bx = x + w * sx
            d.rectangle([bx, y + h * 0.22, bx + w * 0.16, gy - h * 0.16],
                        fill=(210, 220, 200))
            for r in range(3):
                yy = y + h * (0.32 + r * 0.16)
                d.line([bx + 3, yy, bx + w * 0.16 - 3, yy],
                       fill=(150, 165, 135), width=2)
                for c in range(3):
                    d.rectangle([bx + 4 + c * w * 0.045, yy - 6,
                                 bx + 4 + c * w * 0.045 + 5, yy - 1],
                                fill=(120, 150, 90))
        tx, ty = x + w * 0.34, y + h * 0.12
        d.polygon([(tx, ty), (tx + w * 0.34, ty), (tx + w * 0.34, ty + h * 0.34),
                   (tx + w * 0.17, ty + h * 0.56), (tx, ty + h * 0.34)],
                  fill=(252, 252, 248), outline=(90, 130, 70), width=3)
        r = h * 0.07
        d.ellipse([tx + w * 0.17 - r, ty + h * 0.06, tx + w * 0.17 + r,
                   ty + h * 0.06 + 2 * r], outline=(90, 130, 70), width=2)
        d.line([tx + w * 0.06, ty + h * 0.28, tx + w * 0.15, ty + h * 0.38,
                tx + w * 0.28, ty + h * 0.18], fill=RED, width=4)
        d.line([tx + w * 0.08, ty + h * 0.16, tx + w * 0.26, ty + h * 0.40],
               fill=RED, width=3)
    elif key == "italy":
        vgrad(img, x, y, w, h, (240, 231, 218), (248, 240, 228))
        for fx in (0.14, 0.40, 0.66):
            px = x + w * fx
            d.line([px, y + h * 0.36, px, gy - h * 0.30], fill=(90, 80, 70),
                   width=2)
            d.rectangle([px - w * 0.10, y + h * 0.12, px + w * 0.10,
                         y + h * 0.36], fill=(252, 250, 244),
                        outline=(120, 110, 95), width=2)
            d.line([px - w * 0.06, y + h * 0.20, px + w * 0.06, y + h * 0.20],
                   fill=RED, width=3)
            d.line([px - w * 0.06, y + h * 0.27, px + w * 0.04, y + h * 0.27],
                   fill=(90, 80, 70), width=2)
        d.rectangle([x + w * 0.80, y + h * 0.30, x + w * 0.96, gy - h * 0.30],
                    fill=(70, 90, 120))
        d.rectangle([x + w * 0.80, y + h * 0.42, x + w * 0.96, y + h * 0.50],
                    fill=(200, 60, 50))
        crowd(d, x + 4, gy - h * 0.36, w - 8, 2, (70, 60, 50))
    elif key == "sydney":
        vgrad(img, x, y, w, h, (250, 232, 196), (246, 216, 168))
        sx, sy = x + w * 0.30, y + h * 0.38
        for ang in range(0, 360, 24):
            ex = sx + h * 0.46 * math.cos(math.radians(ang))
            ey = sy + h * 0.46 * math.sin(math.radians(ang))
            d.line([sx, sy, ex, ey], fill=(235, 160, 40), width=3)
        r = h * 0.26
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(246, 182, 52),
                  outline=(220, 150, 30), width=2)
        for bx, bw, bh in [(0.52, 0.09, 0.40), (0.64, 0.07, 0.52),
                           (0.86, 0.08, 0.34)]:
            d.rectangle([x + w * bx, gy - h * bh, x + w * (bx + bw),
                         gy - h * 0.14], fill=(120, 110, 100))
            windows(d, x + w * bx + 2, gy - h * bh + 3, w * bw - 4,
                    h * bh - h * 0.20, 2, 4, (250, 226, 160), (96, 88, 80))
        tx = x + w * 0.78
        d.rounded_rectangle([tx - 3.5, y + h * 0.10, tx + 3.5, gy - h * 0.28],
                            4, fill=(252, 252, 248), outline=(150, 130, 110),
                            width=2)
        d.rectangle([tx - 2, y + h * 0.22, tx + 2, gy - h * 0.28], fill=RED)
        r = h * 0.13
        d.ellipse([tx - r, gy - h * 0.28 - r, tx + r, gy - h * 0.28 + r],
                  fill=RED)
        f = font(SANS_B, 10)
        d.text((tx - tw(d, "40°+", f) - 8, y + h * 0.12), "40°+", font=f,
               fill=RED)
    elif key == "paris":
        vgrad(img, x, y, w, h, (216, 228, 242), (230, 238, 248))
        ex = x + w * 0.82
        d.polygon([(ex - w * 0.07, gy - h * 0.30), (ex, y + h * 0.10),
                   (ex + w * 0.07, gy - h * 0.30)], outline=(90, 100, 120),
                  width=3)
        d.line([ex - w * 0.045, gy - h * 0.44, ex + w * 0.045, gy - h * 0.44],
               fill=(90, 100, 120), width=2)
        wy = y + h * 0.62
        d.rectangle([x, wy, x + w, gy], fill=(110, 150, 185))
        waves(d, x + 2, wy + 4, w - 4, 2, (170, 200, 220))
        tanker(d, x + w * 0.08, wy - h * 0.08, w * 0.52, h * 0.18,
               hull=(50, 60, 80))
        flag_fr(d, x + w * 0.15, wy - h * 0.42, w * 0.09, h * 0.13)
        for i, c in enumerate([(200, 60, 50), (50, 90, 160), (240, 200, 60)]):
            fx = x + w * (0.30 + i * 0.10)
            d.line([fx, wy - h * 0.30, fx, wy - h * 0.08], fill=(80, 80, 86),
                   width=2)
            d.rectangle([fx + 1, wy - h * 0.30, fx + w * 0.05, wy - h * 0.20],
                        fill=c)
    elif key == "venezuela":
        vgrad(img, x, y, w, h, (224, 238, 226), (238, 246, 234))
        cloud(d, x + w * 0.22, y + h * 0.20, h * 0.13, (250, 252, 250))
        px, py = x + w * 0.28, y + h * 0.24
        d.polygon([(px, py), (px + w * 0.46, py + h * 0.06),
                   (px + w * 0.30, py + h * 0.16), (px + w * 0.34, py + h * 0.32),
                   (px + w * 0.24, py + h * 0.32), (px + w * 0.16, py + h * 0.19),
                   (px, py + h * 0.19)], fill=(244, 244, 248),
                  outline=(90, 110, 130), width=2)
        for i in range(5):
            wx = px + w * 0.06 + i * w * 0.05
            d.ellipse([wx, py + h * 0.07, wx + 4, py + h * 0.07 + 4],
                      fill=(90, 130, 170))
        d.polygon([(px + w * 0.02, py - h * 0.10), (px + w * 0.10, py),
                   (px, py + h * 0.02)], fill=(90, 130, 170))
        for i, c in enumerate([(240, 200, 60), (50, 90, 160), (200, 60, 50)]):
            fx = x + w * (0.10 + i * 0.16)
            d.line([fx, gy - h * 0.44, fx, gy - h * 0.20], fill=(80, 80, 86),
                   width=2)
            d.rectangle([fx + 1, gy - h * 0.44, fx + w * 0.07, gy - h * 0.34],
                        fill=c)
        crowd(d, x + 4, gy - h * 0.34, w - 8, 2, (50, 70, 50))
    elif key == "gambia":
        vgrad(img, x, y, w, h, (244, 231, 208), (250, 240, 220))
        sx, sy = x + w * 0.82, y + h * 0.24
        r = h * 0.14
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(246, 182, 52))
        cx = x + w * 0.36
        d.polygon([(cx - w * 0.17, y + h * 0.34), (cx + w * 0.17, y + h * 0.34),
                   (cx + w * 0.13, gy - h * 0.18), (cx - w * 0.13, gy - h * 0.18)],
                  fill=(120, 130, 140), outline=(70, 80, 90), width=2)
        d.rectangle([cx - w * 0.17, y + h * 0.34, cx + w * 0.17, y + h * 0.42],
                    fill=(90, 100, 110))
        d.rectangle([cx - w * 0.07, y + h * 0.36, cx + w * 0.07, y + h * 0.40],
                    fill=(40, 44, 50))
        d.rectangle([cx - w * 0.05, y + h * 0.20, cx + w * 0.05, y + h * 0.36],
                    fill=(252, 252, 248), outline=(120, 120, 120))
        d.line([cx - w * 0.03, y + h * 0.27, cx - w * 0.005, y + h * 0.31,
                cx + w * 0.035, y + h * 0.23], fill=TEAL, width=3)
        for i in range(4):
            qx = x + w * (0.60 + i * 0.09)
            qy = gy - h * 0.30 + (i % 2) * 5
            d.ellipse([qx - 3, qy - 8, qx + 3, qy - 2], fill=(70, 56, 44))
            d.line([qx, qy - 2, qx, qy + 7], fill=(70, 56, 44), width=3)


# ------------------------------------------------------------------- data
STORIES = {
    "papua": dict(badge="WAMENA, PAPUA", region="ASIA • UNREST",
                  head="Police put Papua toll at 62 dead",
                  body="National police said Friday 62 people died — 39 in "
                       "Wamena — with 69 injured and 11,111 displaced, "
                       "after riots since Tuesday over a false rumour that "
                       "18 students were killed.",
                  card_body="Police said Friday 62 died — 39 in Wamena — "
                            "69 injured, 11,111 displaced, after riots "
                            "since Tuesday over a false rumour.",
                  why="Indonesia's deadliest unrest in years; ~1,900 extra "
                      "personnel flown in.",
                  src="Reuters · Xinhua, Fri", chip="CONFIRMED",
                  pin=(138, -4)),
    "kyiv": dict(badge="KYIV, UKRAINE", region="EUROPE • WAR",
                 head="Kyiv mourns 13+ killed in strikes",
                 body="Ukraine held a Day of Mourning on Friday — flags at "
                      "half-mast, entertainment banned — for 13+ civilians "
                      "killed by Russian strikes on 2–3 Dec, four at an "
                      "Obolon mall.",
                 card_body="A Day of Mourning on Friday — flags half-mast — "
                           "for 13+ civilians killed by strikes on 2–3 Dec.",
                 why="A capital pausing to bury its dead as strikes on "
                     "cities intensify.",
                 src="Reuters · MFA Ukraine, Fri", chip="CONFIRMED",
                 pin=(30.5, 50.4)),
    "usjobs": dict(badge="WASHINGTON", region="N. AMERICA • ECONOMY",
                   head="US payrolls fall 6,000 in November",
                   body="Payrolls fell 6,000 against +85,000 expected; "
                        "unemployment held 4.0%. October was revised to "
                        "+144,000 and September to just +3,000 — a stalled "
                        "labour market.",
                   card_body="Payrolls fell 6,000 vs +85,000 expected; "
                             "jobless rate 4.0%. September revised to just "
                             "+3,000. Fed meets 8–9 Dec.",
                   why="The Fed decides rates on 8–9 Dec with hiring now "
                       "flat.",
                   src="BLS, Fri 13:30 UTC", chip="OFFICIAL",
                   pin=(-77, 38.9)),
    "hormuz": dict(badge="STRAIT OF HORMUZ", region="ASIA • ENERGY",
                   head="Iran says 3 tankers struck mines",
                   body="The IRGC said Friday three oil tankers hit naval "
                        "mines since Thursday night — two near Khasab, one "
                        "off Musandam. Reuters could not verify the claim.",
                   src="IRGC via Reuters, Fri", chip="CLAIM",
                   pin=(56.3, 26.5)),
    "kim": dict(badge="PYONGYANG", region="ASIA • DIPLOMACY",
                head="Kim returns home from China visit",
                body="Kim Jong Un arrived home at dawn Friday by private "
                     "train from Tianjin, ending his first state visit to "
                     "China and talks with Xi Jinping.",
                src="KCNA via Reuters, Fri", chip="CONFIRMED",
                pin=(125.8, 39)),
    "rbi": dict(badge="MUMBAI", region="ASIA • ECONOMY",
                head="India's RBI hikes 50bp to 6.00%",
                body="A surprise rise on Friday, 5–1, with October "
                     "inflation at 6.1% above tolerance. FY27 growth "
                     "forecast raised to 7.5%.",
                src="RBI · Reuters, Fri", chip="OFFICIAL", pin=(72.9, 19.1)),
    "kospi": dict(badge="SEOUL", region="ASIA • MARKETS",
                  head="KOSPI plunges 5.01% on AI doubts",
                  body="Seoul closed at 5,241.55 with sell-side sidecars "
                       "triggered, after the WSJ reported OpenAI revenue "
                       "~20% below its Q4 target. SoftBank slid 7%.",
                  card_body="Seoul closed 5,241.55, sidecars triggered, "
                            "after WSJ put OpenAI revenue ~20% below "
                            "target.",
                  src="Yonhap · WSJ, Fri", chip="CONFIRMED",
                  pin=(127, 37.6)),
    "woolworths": dict(badge="SYDNEY", region="OCEANIA • COURTS",
                       head="Woolworths loses 'Prices Dropped' case",
                       body="The Federal Court ruled Friday all 12 sample "
                            "discount tickets misleading. Separately, "
                            "criminals accessed a database holding 14M "
                            "customer records.",
                       card_body="Federal Court ruled Friday all 12 sample "
                                 "discount tickets misleading; criminals "
                                 "also hit a 14M-record database.",
                       src="Reuters · ACCC, Fri", chip="CONFIRMED",
                       pin=(151.2, -33.9), pin_off=(-10, -8)),
    "italy": dict(badge="ROME", region="EUROPE • LABOUR",
                  head="Italy holds 24-hour general strike",
                  body="Grassroots unions struck Friday: rail halted Thu "
                       "21:00–Fri 21:00, flights ran in protected windows, "
                       "rallies in 11 cities for pay and services.",
                  card_body="Unions struck Friday: rail halted Thu 21:00–"
                            "Fri 21:00, rallies in 11 cities for pay and "
                            "services.",
                  src="ENAC · US Embassy, Fri", chip="CONFIRMED",
                  pin=(12.5, 41.9), pin_off=(6, 7)),
    "sydney": dict(badge="SYDNEY", region="OCEANIA • CLIMATE",
                   head="Sydney heatwave: 39°C, west over 40°",
                   body="The first major summer heatwave brought total fire "
                        "bans across Greater Sydney, the Central Coast and "
                        "Blue Mountains on Friday.",
                   src="Reuters, Fri", chip="CONFIRMED",
                   pin=(151.2, -33.9), pin_off=(10, 8)),
    "paris": dict(badge="PARIS", region="EUROPE • SANCTIONS",
                  head="40 nations meet on Russia shadow fleet",
                  body="France and Britain co-hosted Friday's talks; Paris "
                       "proposed banning services to ships supplying fuel "
                       "to Russia. The fleet is put at 600–700 vessels.",
                  src="Reuters, Fri", chip="CONFIRMED", pin=(2.35, 48.9),
                  pin_off=(-7, -5)),
    "venezuela": dict(badge="CARACAS", region="S. AMERICA • POLITICS",
                      head="González returns from exile",
                      body="Edmundo González, 77, landed at 01:28 UTC "
                           "Friday after two years in Spain. María Corina "
                           "Machado greeted him as crowds chanted "
                           "'elections now'.",
                      card_body="González, 77, landed 01:28 UTC Friday "
                                "after two years in Spain; crowds "
                                "chanted 'elections now'.",
                      src="AP · AFP, Fri", chip="CONFIRMED",
                      pin=(-66.9, 10.5)),
    "gambia": dict(badge="BANJUL", region="AFRICA • ELECTIONS",
                   head="Gambia falls silent before Saturday vote",
                   body="Campaigning closed; 1,146,474 voters choose "
                        "Saturday among 7 candidates. President Barrow, "
                        "61, seeks a third term against Darboe and "
                        "Bensouda.",
                   card_body="Campaigning closed; 1,146,474 voters pick "
                             "Saturday among 7. Barrow seeks a third "
                             "term.",
                   src="AP · The Point, Fri", chip="TODAY",
                   pin=(-16.6, 13.45)),
}

ALSO = [
    (14, "CANADA — Jobs +24,000; jobless 6.4%",
     "Full-time +47,000, part-time −23,000 (Statistics Canada, Fri)."),
    (15, "MARKETS — Bitcoin $51,835, two-year low",
     "Down 3.5% Friday after a 9% overnight plunge (Reuters)."),
    (16, "WASHINGTON — Bolton sentencing Friday",
     "Prosecutors seek 5 years; plea caps term at 60 months (AP)."),
    (17, "GENEVA — Chess Game 9: Sindarov leads 5–3",
     "Gukesh, Black, must outscore him in six games (FIDE)."),
    (18, "FLORIDA — Falcon 9 CHORUS lifts off 12:55 UTC",
     "Two radar satellites; booster landed at LZ-40 (SpaceX)."),
    (19, "ARIZONA — TSMC breaks ground on Phase 5",
     "Trump at Phoenix ceremony; $265bn US pledge (Reuters)."),
    (20, "MANILA — Duterte testifies, trial Day 49",
     "VP tells senators she did nothing wrong (Rappler)."),
    (21, "BRASÍLIA — Top court begins Dosimetry case",
     "Virtual plenary weighs Jan-8 sentence cuts (STF)."),
    (22, "MONTEVIDEO — Mercosur gathers; Milei to chair",
     "Argentina takes rotating presidency (Reuters)."),
    (23, "MACAU — AI expo opens as CES rival",
     "Chinese firms pitch buyers amid tech curbs (SCMP)."),
    (24, "PILBARA — Fortescue accused of stonewalling",
     "Yindjibarndi urge WA action on mine water (Nine)."),
    (25, "ACCRA — Banks 'digitised faster than secured'",
     "Friday warning after attacks hit mobile banking (MyJoyOnline)."),
    (26, "ABU DHABI — F1 finale: Verstappen tops FP1",
     "1:26.381 Friday, 0.254s clear of Leclerc (PlanetF1)."),
    (27, "AUCKLAND — U15 semis: Australia 131–35 Fiji",
     "NZ beat Samoa 83–74; final Saturday (FIBA)."),
    (28, "GQEBERHA — 2nd ODI: Bangladesh bowl first",
     "South Africa lead 1–0; Jansen took 4-45 (CSA)."),
    (29, "BRUSSELS — Eurozone retail sales +0.1%",
     "October +0.1% year on year; Italy −0.2% (Eurostat)."),
    (30, "WORLDWIDE — Hanukkah begins at sundown",
     "First candle lit Friday evening (Timesanddates)."),
    (31, "CALIFORNIA — NROL-132 set for 20:02 UTC",
     "Falcon 9 go for classified launch (SpaceX)."),
]

NUMBERS = [("62", "PAPUA DEAD"), ("13+", "KYIV MOURNED"),
           ("−6,000", "US PAYROLLS"), ("6.00%", "RBI REPO"),
           ("−5.01%", "KOSPI CLOSE"), ("40°C+", "SYDNEY WEST")]

TIMELINE = [("01:28", "González lands"), ("dawn", "Kim home"),
            ("04:30", "RBI 6.00%"), ("04:50", "Papua toll 62"),
            ("09:30", "F1 FP1"), ("12:55", "Falcon CHORUS"),
            ("13:30", "US payrolls −6k"), ("14:00", "Chess Game 9"),
            ("14:30", "Bolton sentencing"), ("20:02", "NROL-132")]

DATECHECK = ("Gaza tent floods (Wed–Thu) · Sudan Nyala drone (Thu) · "
             "NHS flu 3,834 beds (Thu) · Europe €112bn study (Thu) · "
             "India quota vote (Thu) · Huang hearing (Thu) · "
             "Nepal 3,915 dead (Thu) · Nigeria 9 killed (Wed) · "
             "Netherlands strike called off (Tue)")

LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-70, 55), (-65, 50), (-70, 44), (-74, 40),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26),
     (-97, 22), (-94, 18), (-90, 14), (-83, 9), (-79, 9), (-83, 15),
     (-87, 21), (-90, 21), (-97, 16), (-105, 20), (-110, 24), (-114, 29),
     (-117, 33), (-122, 37), (-124, 46), (-130, 54), (-145, 60),
     (-158, 58), (-165, 60)],
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -39),
     (-62, -41), (-65, -45), (-67, -50), (-68, -55), (-71, -54), (-73, -46),
     (-73, -37), (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1), (-77, 4)],
    [(-17, 15), (-16, 21), (-13, 27), (-9, 31), (-6, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (35, 24), (38, 20),
     (40, 15), (43, 12), (48, 11), (51, 12), (51, 10), (48, 5), (42, -2),
     (40, -8), (40, -15), (36, -20), (33, -26), (28, -33), (20, -35),
     (17, -32), (14, -27), (12, -18), (13, -12), (9, -1), (9, 4), (4, 6),
     (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
    [(-9, 37), (-9, 43), (-2, 49), (0, 46), (-5, 48), (-1, 50), (5, 53),
     (8, 55), (8, 57), (18, 56), (21, 60), (25, 60), (30, 60), (28, 66),
     (32, 70), (45, 68), (60, 69), (75, 72), (90, 75), (105, 77),
     (120, 73), (135, 72), (150, 70), (165, 69), (178, 66), (170, 60),
     (160, 55), (156, 51), (142, 50), (140, 42), (135, 35), (129, 33),
     (122, 31), (120, 25), (110, 20), (108, 12), (104, 6), (100, 6),
     (98, 10), (92, 16), (89, 22), (86, 20), (80, 13), (77, 8), (72, 20),
     (66, 25), (61, 25), (57, 26), (56, 27), (51, 24), (50, 26), (48, 30),
     (43, 29), (39, 21), (38, 20), (35, 28), (34, 31), (36, 36), (30, 36),
     (27, 37), (23, 36), (19, 40), (12, 44), (10, 44), (7, 44), (3, 43),
     (0, 39), (-2, 37)],
    [(95, 5), (100, 0), (104, -4), (106, -6), (102, -4), (97, 2)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (116, -3), (110, -3)],
    [(131, -1), (138, -2), (146, -6), (150, -9), (147, -9), (140, -8),
     (133, -4)],
    [(105, -6), (110, -7), (114, -8), (114, -9), (106, -8)],
    [(120, 18), (122, 14), (121, 10), (122, 7), (120, 10), (120, 14)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (139, 38), (136, 35), (132, 33)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 54), (1, 51)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (133, -32), (136, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (142, -11),
     (142, -14), (141, -17), (140, -18), (136, -15), (135, -12), (132, -11),
     (130, -13), (126, -14), (122, -17), (118, -20)],
]

M = 24
CW = W - 2 * M


def hero(img, d, n, key, x, y, w, h):
    s = STORIES[key]
    d.rectangle([x, y, x + w, y + h], fill=BOXBG, outline=RULE, width=1)
    sh = 92
    scene(img, d, key, x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 1 + sh], outline=RULE, width=1)
    place_strip(d, x + 1, y + 1 + sh - 17, w - 2, 17, s["badge"], 9)
    badge(d, x + 16, y + 16, 12.5, n)
    ix, iw = x + 9, w - 18
    cy = y + sh + 6
    d.text((ix, cy), s["region"], font=font(SANS_B, 9), fill=RED)
    cy += 12
    f, lines = fit(d, s["head"], SERIF_B, 20, iw, 2, key + ":head")
    cy = put(d, ix, cy, lines, f, INK, 22.5)
    cy += 2
    f, lines = fit(d, s["body"], SANS, 11, iw, 4, key + ":body")
    cy = put(d, ix, cy, lines, f, BODY, 12.8)
    cy += 3
    d.text((ix, cy), "WHY IT MATTERS", font=font(SANS_B, 8.5), fill=RED)
    cy += 11
    f, lines = fit(d, s["why"], SANS, 10.5, iw, 2, key + ":why")
    put(d, ix, cy, lines, f, BODY, 12.3)
    by = y + h - 16
    d.text((ix, by + 1), s["src"], font=font(SANS, 9), fill=MUTED)
    chip(d, x + w - 9, by, s["chip"])


def card(img, d, n, key, x, y, w, h):
    s = STORIES[key]
    d.rectangle([x, y, x + w, y + h], fill=BOXBG, outline=RULE, width=1)
    sh = 48
    scene(img, d, key, x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 1 + sh], outline=RULE, width=1)
    place_strip(d, x + 1, y + 1 + sh - 13, w - 2, 13, s["badge"], 7.5,
                indent=26)
    badge(d, x + 13, y + 13, 10, n)
    ix, iw = x + 7, w - 14
    cy = y + sh + 5
    d.text((ix, cy), s["region"], font=font(SANS_B, 7.5), fill=RED)
    cy += 9.5
    f, lines = fit(d, s["head"], SERIF_B, 13.5, iw, 2, key + ":chead",
                   min_size=10.5)
    cy = put(d, ix, cy, lines, f, INK, 14.5)
    cy += 1
    body = s.get("card_body", s["body"])
    f, lines = fit(d, body, SANS, 8.9, iw, 4, key + ":cbody", min_size=7.9)
    put(d, ix, cy, lines, f, BODY, 10.2)
    by = y + h - 15
    d.text((ix, by + 1), s["src"], font=font(SANS, 7.8), fill=MUTED)
    chip(d, x + w - 7, by, s["chip"])


def draw_map(d, x, y, w, h, order):
    d.rectangle([x, y, x + w, y + h], fill=MAPSEA, outline=RULE, width=1)
    lon0, lon1, lat1, lat0 = -175, 185, 84, -60
    scale = min(w / (lon1 - lon0), h / (lat1 - lat0))
    ox = x + (w - (lon1 - lon0) * scale) / 2
    oy = y + (h - (lat1 - lat0) * scale) / 2

    def proj(lon, lat):
        return (ox + (lon - lon0) * scale, oy + (lat1 - lat) * scale)

    for glon in range(-150, 181, 30):
        gx, _ = proj(glon, 0)
        d.line([gx, y + 2, gx, y + h - 2], fill=(206, 219, 228), width=1)
    for glat in range(-40, 81, 20):
        _, gy2 = proj(0, glat)
        d.line([x + 2, gy2, x + w - 2, gy2], fill=(206, 219, 228), width=1)
    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=MAPLAND,
                  outline=MAPEDGE)
    for n, key in enumerate(order, start=1):
        s = STORIES[key]
        lon, lat = s["pin"]
        px, py = proj(lon, lat)
        dx, dy = s.get("pin_off", (0, 0))
        if dx or dy:
            d.line([px, py, px + dx, py + dy], fill=(120, 110, 90), width=1)
            d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=RED)
        badge(d, px + dx, py + dy, 7, n)


def render():
    heroes = ["papua", "kyiv", "usjobs"]
    cards = ["hormuz", "kim", "rbi", "kospi", "woolworths", "italy",
             "sydney", "paris", "venezuela", "gambia"]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    f = font(SANS_B, 11.5)
    d.text((M, 14), "THE WORLD IN ONE DAY", font=f, fill=RED)
    rt = "31 SOURCED STORIES • ALL 6 CONTINENTS • ALL TIMES UTC"
    d.text((W - M - tw(d, rt, f), 14), rt, font=f, fill=NAVY)
    f = font(SERIF_B, 52)
    title = "Friday 4 December 2026"
    d.text(((W - tw(d, title, f)) / 2, 28), title, font=f, fill=INK)
    sub = ("Papua toll 62 · Kyiv mourns · US payrolls fall 6,000 · "
           "Hormuz mine claim · Kim returns · KOSPI −5.01%")
    f = font(SANS, 14.5)
    d.text(((W - tw(d, sub, f)) / 2, 84), sub, font=f, fill=MUTED)
    d.line([M, 104, W - M, 104], fill=INK, width=2)

    # numbers strip
    ny, nh = 108, 38
    cell_w = CW / 6
    d.rectangle([M, ny, W - M, ny + nh], fill=NAVY)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + i * cell_w + cell_w / 2
        f = font(SERIF_B, 19)
        d.text((cx - tw(d, num, f) / 2, ny + 3), num, font=f, fill=WHITE)
        f = font(SANS_B, 8)
        d.text((cx - tw(d, lab, f) / 2, ny + 26), lab, font=f,
               fill=(210, 220, 235))
        if i:
            d.line([M + i * cell_w, ny + 5, M + i * cell_w, ny + nh - 5],
                   fill=(90, 110, 140), width=1)

    # heroes: three equal leads, large scenes
    hy, hh = 152, 266
    hw = (CW - 2 * 12) / 3
    for i, key in enumerate(heroes):
        hero(img, d, i + 1, key, M + i * (hw + 12), hy, hw, hh)

    # timeline
    ty = 424
    d.text((M, ty), "FRIDAY IN UTC", font=font(SANS_B, 10.5), fill=RED)
    d.line([M + 96, ty + 6, W - M, ty + 6], fill=RULE, width=1)
    colw = CW / 5
    for i, (t, lab) in enumerate(TIMELINE):
        cx = M + (i % 5) * colw
        ry = ty + 14 + (i // 5) * 14
        d.text((cx, ry), t, font=font(SANS_B, 10), fill=NAVY)
        d.text((cx + tw(d, t, font(SANS_B, 10)) + 5, ry), lab,
               font=font(SANS, 9.5), fill=INK)

    # cards: ten drawn scenes
    cy0, ch, cw_, gap = 468, 146, (CW - 4 * 10) / 5, 6
    for i, key in enumerate(cards):
        cx = M + (i % 5) * (cw_ + 10)
        cy = cy0 + (i // 5) * (ch + gap)
        card(img, d, 4 + i, key, cx, cy, cw_, ch)

    # bottom band: map + coverage + date check | also stories
    by = 770
    d.text((M, by), "WHERE IT HAPPENED", font=font(SANS_B, 10.5), fill=RED)
    draw_map(d, M, by + 15, 400, 118, heroes + cards)
    ty2 = by + 138
    d.text((M, ty2), "COVERAGE BY CONTINENT", font=font(SANS_B, 9.5),
           fill=NAVY)
    tally = ("ASIA 8 · EUROPE 5 · N. AMERICA 6 · S. AMERICA 3 · "
             "AFRICA 3 · OCEANIA 4 · WORLDWIDE 2")
    f, lines = fit(d, tally, SANS_B, 9, 400, 2, "tally")
    put(d, M, ty2 + 12, lines, f, INK, 11)
    dy = ty2 + 36
    d.rectangle([M, dy, M + 400, 1000], fill=(243, 238, 226), outline=RULE,
                width=1)
    d.text((M + 8, dy + 5), "DATE CHECK — NOT FRIDAY, LEFT OUT",
           font=font(SANS_B, 9.5), fill=RED)
    f, lines = fit(d, DATECHECK, SANS, 8.8, 384, 4, "datecheck")
    yy = put(d, M + 8, dy + 18, lines, f, BODY, 10.6)
    f, lines = fit(d, "Every numbered story is dated Friday 4 December "
                      "2026. Sources named on every story; times UTC.",
                   SANS_B, 8.6, 384, 2, "datecheck2")
    put(d, M + 8, yy + 2, lines, f, NAVY, 10.2)

    rx = 440
    d.text((rx, by), "AND ALSO FRIDAY — 18 MORE, ALL DATED 4 DECEMBER",
           font=font(SANS_B, 10.5), fill=RED)
    col_w = (W - M - rx - 14) / 2
    cols = [ALSO[:9], ALSO[9:]]
    avail = 1000 - (by + 15)
    chosen = None
    for size in (9.0, 8.8, 8.6, 8.4):
        fb, fr = font(SANS_B, size), font(SANS, size)
        lh = size + 1.5
        laid, ok = [], True
        for col in cols:
            entries, total = [], 0
            for n, lead, text in col:
                tokens = [(w_, fb) for w_ in (f"{n} · {lead}").split()] + \
                         [(w_, fr) for w_ in text.split()]
                lines = wrap_mixed(d, tokens, col_w)
                entries.append(lines)
                total += len(lines) * lh + 3.5
            laid.append(entries)
            if total > avail:
                ok = False
        if ok:
            chosen = (size, lh, laid)
            break
    if chosen is None:
        size, lh = 8.4, 9.9
        fb, fr = font(SANS_B, size), font(SANS, size)
        laid = []
        for col in cols:
            entries = []
            for n, lead, text in col:
                tokens = [(w_, fb) for w_ in (f"{n} · {lead}").split()] + \
                         [(w_, fr) for w_ in text.split()]
                entries.append(wrap_mixed(d, tokens, col_w))
            laid.append(entries)
        chosen = (size, lh, laid)
        TRIMS.append("also-overflow")
    size, lh, laid = chosen
    for ci, entries in enumerate(laid):
        cx = rx + ci * (col_w + 14)
        yy = by + 15
        for lines in entries:
            yy = put_mixed(d, cx, yy, lines, (40, 38, 33), lh) + 3.5

    # footer legend
    d.line([M, 1004, W - M, 1004], fill=RULE, width=1)
    foot = ("CONFIRMED verified by named sources · OFFICIAL on the record · "
            "CLAIM unverified · TODAY scheduled Friday")
    f = font(SANS, 8.5)
    d.text(((W - tw(d, foot, f)) / 2, 1008), foot, font=f, fill=MUTED)
    return img


def save_png(img, path):
    img.save(path, optimize=True)
    size = os.path.getsize(path)
    if size > 950 * 1024:
        q = img.quantize(colors=256, method=Image.MEDIANCUT)
        q.save(path, optimize=True)
        size = os.path.getsize(path)
    return size


def main():
    img = render()
    ep = os.path.join(HERE, "entry.png")
    size = save_png(img, ep)
    print(f"entry: {ep} {size} bytes ({size / 1024:.0f} KB)")
    thumb = img.resize((300, 300), Image.LANCZOS)
    tp = os.path.join(HERE, "thumb_300.png")
    thumb.save(tp, optimize=True)
    print(f"thumb: {tp} {os.path.getsize(tp)} bytes")
    print("TRIMS:", TRIMS if TRIMS else "none")


if __name__ == "__main__":
    main()
