#!/usr/bin/env python3
"""Render v2 of the news-image-20261204 entry: 'Friday 4 December 2026'.

Draws a 1024x1024 broadsheet front page with 31 numbered stories, all dated
Friday 4 December 2026, and writes candidate_a.png / candidate_b.png plus
300px thumbnails. Candidate A heroes: Papua, Kyiv, US jobs. Candidate B
heroes: Kyiv, Hormuz, Kim. Numbering follows display order; map pins use
the display numbers 1-13. Flat colours only, no grain.
"""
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

_font_cache = {}
TRIMS = []


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def tw(d, text, f):
    return d.textlength(text, font=f)


def wrap(d, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, path, size, max_w, max_lines, tag, min_size=7.5):
    """Wrap text; shrink font until it fits max_lines, else trim + record."""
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


def draw_lines(d, x, y, lines, f, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def wrap_mixed(d, tokens, max_w):
    """tokens: list of (word, font). Returns list of lines (lists of tokens)."""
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


def draw_mixed(d, x, y, lines, fill, lh):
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
    h = 13
    bg = {"CONFIRMED": TEAL, "OFFICIAL": NAVY, "CLAIM": RED,
          "TODAY": GOLD}.get(label, NAVY)
    fg = INK if label == "TODAY" else (255, 255, 255)
    d.rounded_rectangle([x_right - w, y, x_right, y + h], 6, fill=bg)
    d.text((x_right - w + 6, y + 2), label, font=f, fill=fg)
    return w


def number_badge(d, cx, cy, r, n):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = font(SANS_B, r + 2)
    t = str(n)
    d.text((cx - tw(d, t, f) / 2, cy - r * 0.72), t, font=f,
           fill=(255, 255, 255))


def place_strip(d, x, y, w, h, text, size, indent=6):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    f = font(SANS_B, size)
    d.text((x + indent, y + (h - size) / 2 - 1), text, font=f,
           fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def scene(d, key, x, y, w, h):
    bg = {
        "papua": (232, 217, 184), "kyiv": (217, 222, 232),
        "usjobs": (228, 233, 242), "hormuz": (191, 216, 220),
        "kim": (227, 220, 203), "rbi": (239, 230, 210),
        "kospi": (242, 227, 222), "woolworths": (231, 239, 221),
        "italy": (237, 228, 216), "sydney": (246, 227, 194),
        "paris": (222, 230, 240), "venezuela": (226, 235, 221),
        "gambia": (239, 227, 206),
    }[key]
    d.rectangle([x, y, x + w, y + h], fill=bg)
    gy = y + h  # ground line (badge strip covers bottom of scene)
    if key == "papua":
        d.polygon([(x, gy), (x + w * 0.30, y + h * 0.25),
                   (x + w * 0.55, gy)], fill=(74, 96, 62))
        d.polygon([(x + w * 0.38, gy), (x + w * 0.68, y + h * 0.35),
                   (x + w, gy)], fill=(58, 80, 50))
        for cx, cy, r in [(0.42, 0.30, 0.16), (0.50, 0.20, 0.20),
                          (0.60, 0.12, 0.13)]:
            rr = r * h
            d.ellipse([x + w * cx - rr, y + h * cy - rr, x + w * cx + rr,
                       y + h * cy + rr], fill=(150, 148, 140))
        for i in range(14):
            cx = x + 8 + i * (w - 16) / 13
            cy = gy - h * 0.22 - (i % 3) * h * 0.05
            r = max(1.6, h * 0.045)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 36, 30))
    elif key == "kyiv":
        px = x + w * 0.30
        d.line([px, y + h * 0.08, px, gy - h * 0.18], fill=(60, 60, 66),
               width=3)
        fy = y + h * 0.38
        d.rectangle([px + 2, fy, px + w * 0.26, fy + h * 0.16],
                    fill=(62, 110, 178))
        d.rectangle([px + 2, fy + h * 0.16, px + w * 0.26, fy + h * 0.32],
                    fill=(240, 200, 60))
        cx = x + w * 0.72
        d.rectangle([cx - w * 0.02, gy - h * 0.36, cx + w * 0.02,
                     gy - h * 0.18], fill=(250, 248, 240),
                    outline=(120, 110, 90))
        d.ellipse([cx - h * 0.06, gy - h * 0.54, cx + h * 0.06,
                   gy - h * 0.36], fill=(240, 170, 40))
        d.ellipse([cx - h * 0.03, gy - h * 0.49, cx + h * 0.03,
                   gy - h * 0.38], fill=(255, 220, 120))
    elif key == "usjobs":
        ax = x + w * 0.08
        ay = gy - h * 0.20
        d.line([ax, y + h * 0.10, ax, ay], fill=(90, 95, 110), width=2)
        d.line([ax, ay, x + w - w * 0.05, ay], fill=(90, 95, 110), width=2)
        heights = [0.62, 0.55, 0.34, 0.10]
        bw = (w * 0.84) / 4
        for i, hh in enumerate(heights):
            bx = ax + w * 0.03 + i * bw
            col = RED if i == 3 else NAVY
            d.rectangle([bx, ay - hh * h * 0.68, bx + bw * 0.72, ay],
                        fill=col)
        d.line([ax + w * 0.05, y + h * 0.28, x + w - w * 0.08, ay - h * 0.06],
               fill=RED, width=3)
        ex, ey = x + w - w * 0.08, ay - h * 0.06
        d.polygon([(ex, ey), (ex - w * 0.05, ey - h * 0.03),
                   (ex - w * 0.01, ey - h * 0.16)], fill=RED)
    elif key == "hormuz":
        wy = y + h * 0.62
        d.rectangle([x, wy, x + w, gy], fill=(90, 140, 160))
        hx = x + w * 0.12
        d.polygon([(hx, wy - h * 0.12), (hx + w * 0.55, wy - h * 0.12),
                   (hx + w * 0.48, wy + h * 0.10), (hx + w * 0.06,
                   wy + h * 0.10)], fill=(70, 70, 78))
        d.rectangle([hx + w * 0.38, wy - h * 0.32, hx + w * 0.50,
                     wy - h * 0.12], fill=(200, 200, 205))
        import math
        mx, my = x + w * 0.82, y + h * 0.42
        for ang in range(0, 360, 45):
            ex = mx + h * 0.20 * math.cos(math.radians(ang))
            ey = my + h * 0.20 * math.sin(math.radians(ang))
            d.line([mx, my, ex, ey], fill=(40, 40, 46), width=2)
        r = h * 0.12
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=(40, 40, 46))
    elif key == "kim":
        ty = gy - h * 0.42
        d.line([x + w * 0.03, ty + h * 0.24, x + w - w * 0.03,
                ty + h * 0.24], fill=(90, 85, 75), width=2)
        d.rectangle([x + w * 0.10, ty - h * 0.20, x + w * 0.62,
                     ty + h * 0.16], fill=(52, 74, 52))
        d.rectangle([x + w * 0.62, ty - h * 0.30, x + w * 0.86,
                     ty + h * 0.16], fill=(40, 60, 40))
        for i in range(4):
            wx = x + w * 0.15 + i * w * 0.11
            d.rectangle([wx, ty - h * 0.14, wx + w * 0.07, ty - h * 0.02],
                        fill=(235, 228, 200))
        for cx in (0.20, 0.45, 0.72):
            r = h * 0.09
            d.ellipse([x + w * cx - r, ty + h * 0.10, x + w * cx + r,
                       ty + h * 0.10 + 2 * r], fill=(30, 30, 30))
        d.rectangle([x + w * 0.88, y + h * 0.12, x + w * 0.88 + 2,
                     ty + h * 0.16], fill=(90, 85, 75))
        d.rectangle([x + w * 0.88 + 2, y + h * 0.12, x + w * 0.88 + w * 0.07,
                     y + h * 0.26], fill=RED)
    elif key == "rbi":
        cx = x + w / 2
        d.polygon([(cx - w * 0.34, y + h * 0.28), (cx + w * 0.34, y + h * 0.28),
                   (cx, y + h * 0.10)], fill=(150, 120, 70))
        for i in range(4):
            cxx = cx - w * 0.27 + i * w * 0.18
            d.rectangle([cxx - 3, y + h * 0.32, cxx + 3, gy - h * 0.26],
                        fill=(170, 140, 85))
        d.rectangle([cx - w * 0.36, gy - h * 0.26, cx + w * 0.36,
                     gy - h * 0.18], fill=(150, 120, 70))
        r = h * 0.13
        d.ellipse([cx - r, y + h * 0.15, cx + r, y + h * 0.15 + 2 * r],
                  fill=GOLD)
    elif key == "kospi":
        pts = [(x + w * 0.05, y + h * 0.22), (x + w * 0.30, y + h * 0.30),
               (x + w * 0.48, y + h * 0.26), (x + w * 0.66, y + h * 0.55),
               (x + w * 0.84, y + h * 0.62), (x + w - w * 0.06, gy - h * 0.22)]
        d.line(pts, fill=RED, width=4)
        ex, ey = x + w - w * 0.06, gy - h * 0.22
        d.polygon([(ex, ey), (ex - w * 0.06, ey - h * 0.04),
                   (ex - w * 0.01, ey - h * 0.18)], fill=RED)
        for gx in (0.25, 0.5, 0.75):
            d.line([x + w * gx, y + h * 0.12, x + w * gx, gy - h * 0.18],
                   fill=(215, 200, 195), width=1)
    elif key == "woolworths":
        tx, ty = x + w * 0.30, y + h * 0.14
        d.polygon([(tx, ty), (tx + w * 0.42, ty), (tx + w * 0.42, ty + h * 0.40),
                   (tx + w * 0.21, ty + h * 0.62), (tx, ty + h * 0.40)],
                  fill=(250, 250, 246), outline=(90, 130, 70), width=3)
        r = h * 0.09
        d.ellipse([tx + w * 0.21 - r, ty + h * 0.08, tx + w * 0.21 + r,
                   ty + h * 0.08 + 2 * r], outline=(90, 130, 70), width=2)
        d.line([tx + w * 0.08, ty + h * 0.34, tx + w * 0.18, ty + h * 0.44,
                tx + w * 0.34, ty + h * 0.22], fill=RED, width=4)
    elif key == "italy":
        for fx in (0.16, 0.44, 0.72):
            px = x + w * fx
            d.line([px, y + h * 0.34, px, gy - h * 0.24], fill=(90, 80, 70),
                   width=2)
            d.rectangle([px - w * 0.11, y + h * 0.12, px + w * 0.11,
                         y + h * 0.34], fill=(250, 248, 242),
                        outline=(120, 110, 95), width=2)
            d.line([px - w * 0.07, y + h * 0.20, px + w * 0.07,
                    y + h * 0.20], fill=RED, width=3)
        d.rectangle([x + w * 0.06, gy - h * 0.30, x + w * 0.94,
                     gy - h * 0.20], fill=(60, 70, 90))
    elif key == "sydney":
        import math
        sx, sy = x + w * 0.34, y + h * 0.42
        for ang in range(0, 360, 30):
            ex = sx + h * 0.44 * math.cos(math.radians(ang))
            ey = sy + h * 0.44 * math.sin(math.radians(ang))
            d.line([sx, sy, ex, ey], fill=(235, 160, 40), width=3)
        r = h * 0.27
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(245, 180, 50))
        tx = x + w * 0.74
        tw2 = max(2.5, w * 0.02)
        d.rounded_rectangle([tx - tw2, y + h * 0.10, tx + tw2, gy - h * 0.30],
                            4, fill=(250, 250, 246),
                            outline=(150, 130, 110), width=2)
        d.rectangle([tx - tw2 * 0.6, y + h * 0.26, tx + tw2 * 0.6,
                     gy - h * 0.30], fill=RED)
        r = h * 0.14
        d.ellipse([tx - r, gy - h * 0.30 - r, tx + r, gy - h * 0.30 + r],
                  fill=RED)
    elif key == "paris":
        wy = y + h * 0.66
        d.rectangle([x, wy, x + w, gy], fill=(110, 150, 185))
        hx = x + w * 0.14
        d.polygon([(hx, wy - h * 0.10), (hx + w * 0.60, wy - h * 0.10),
                   (hx + w * 0.52, wy + h * 0.14), (hx + w * 0.08,
                   wy + h * 0.14)], fill=(50, 60, 80))
        d.rectangle([hx + w * 0.42, wy - h * 0.30, hx + w * 0.54,
                     wy - h * 0.10], fill=(220, 220, 225))
        fx = hx + w * 0.46
        d.line([fx, wy - h * 0.30, fx, wy - h * 0.58], fill=(60, 60, 60),
               width=2)
        for i, c in enumerate([(50, 80, 160), (245, 245, 245), (200, 60, 50)]):
            d.rectangle([fx + 1 + i * w * 0.03, wy - h * 0.58,
                         fx + 1 + (i + 1) * w * 0.03, wy - h * 0.44], fill=c)
    elif key == "venezuela":
        px, py = x + w * 0.30, y + h * 0.26
        d.polygon([(px, py), (px + w * 0.44, py + h * 0.07),
                   (px + w * 0.30, py + h * 0.16),
                   (px + w * 0.34, py + h * 0.32),
                   (px + w * 0.24, py + h * 0.32),
                   (px + w * 0.16, py + h * 0.19), (px, py + h * 0.19)],
                  fill=(240, 240, 244), outline=(90, 110, 130), width=2)
        for i in range(16):
            cx = x + 8 + i * (w - 16) / 15
            cy = gy - h * 0.20 - (i % 2) * h * 0.05
            r = max(1.6, h * 0.045)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(50, 70, 50))
    elif key == "gambia":
        cx = x + w * 0.42
        d.polygon([(cx - w * 0.20, y + h * 0.30), (cx + w * 0.20, y + h * 0.30),
                   (cx + w * 0.15, gy - h * 0.20), (cx - w * 0.15,
                   gy - h * 0.20)], fill=(120, 130, 140),
                  outline=(70, 80, 90), width=2)
        d.rectangle([cx - w * 0.20, y + h * 0.30, cx + w * 0.20,
                     y + h * 0.38], fill=(90, 100, 110))
        r = h * 0.09
        for fx, fy in [(0.70, 0.34), (0.78, 0.52), (0.68, 0.62), (0.84, 0.68)]:
            d.ellipse([x + w * fx - r, y + h * fy - r, x + w * fx + r,
                       y + h * fy + r], fill=(245, 245, 240),
                      outline=(100, 100, 100), width=1)


# ---------------------------------------------------------------- data
STORIES = {
    "papua": dict(badge="WAMENA, PAPUA", region="ASIA • UNREST",
                  head="Police put Papua toll at 62 dead",
                  body="National police said Friday 62 people died — 39 in "
                       "Wamena — with 69 injured and 11,111 displaced, "
                       "after riots that began Tuesday over a false rumour "
                       "18 students were killed.",
                  card_body="Police said Friday 62 died — 39 in Wamena — "
                            "69 injured, 11,111 displaced, after riots "
                            "since Tuesday over a false rumour.",
                  why="Indonesia's deadliest unrest in years, with ~1,900 "
                      "extra personnel flown in.",
                  src="Reuters · Xinhua, Fri", chip="CONFIRMED",
                  pin=(138, -4)),
    "kyiv": dict(badge="KYIV, UKRAINE", region="EUROPE • WAR",
                 head="Kyiv mourns 13+ killed in strikes",
                 body="Ukraine held a Day of Mourning on Friday — flags at "
                      "half-mast, entertainment banned — for 13+ civilians "
                      "killed by Russian strikes on 2–3 Dec, four at an "
                      "Obolon mall.",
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
                   why="A fifth of world oil sails this strait; even an "
                       "unverified claim moves prices.",
                   src="IRGC via Reuters, Fri", chip="CLAIM",
                   pin=(56.3, 26.5)),
    "kim": dict(badge="PYONGYANG", region="ASIA • DIPLOMACY",
                head="Kim returns home from China visit",
                body="Kim Jong Un arrived home at dawn Friday by private "
                     "train from Tianjin, ending his first state visit to "
                     "China and talks with Xi Jinping.",
                why="Pyongyang and Beijing are closing ranks as regional "
                    "tensions rise.",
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
                  src="Yonhap · WSJ, Fri", chip="CONFIRMED",
                  pin=(127, 37.6)),
    "woolworths": dict(badge="SYDNEY", region="OCEANIA • COURTS",
                       head="Woolworths loses 'Prices Dropped' case",
                       body="The Federal Court ruled Friday all 12 sample "
                            "discount tickets misleading. Separately, "
                            "criminals accessed a database holding 14M "
                            "customer records.",
                       src="Reuters · ACCC, Fri", chip="CONFIRMED",
                       pin=(151.2, -33.9), pin_off=(-10, -8)),
    "italy": dict(badge="ROME", region="EUROPE • LABOUR",
                  head="Italy holds 24-hour general strike",
                  body="Grassroots unions struck Friday: rail halted Thu "
                       "21:00–Fri 21:00, flights ran in protected windows, "
                       "rallies in 11 cities for pay and services.",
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
                      src="AP · AFP, Fri", chip="CONFIRMED",
                      pin=(-66.9, 10.5)),
    "gambia": dict(badge="BANJUL", region="AFRICA • ELECTIONS",
                   head="Gambia falls silent before Saturday vote",
                   body="Campaigning closed; 1,146,474 voters choose "
                        "Saturday among 7 candidates. President Barrow, "
                        "61, seeks a third term against Darboe and "
                        "Bensouda.",
                   src="AP · The Point, Fri", chip="TODAY",
                   pin=(-16.6, 13.45)),
}

ALSO = [
    (14, "CANADA — Jobs +24,000; unemployment 6.4%",
     "Full-time work rose 47,000 as part-time fell 23,000 "
     "(Statistics Canada, Fri)."),
    (15, "MARKETS — Bitcoin $51,835, a two-year low",
     "Fell 3.5% on Friday, extending a 9% overnight plunge (Reuters)."),
    (16, "WASHINGTON — Bolton faces sentencing Friday",
     "Prosecutors seek 5 years for retaining defence secrets; the plea "
     "caps the term at 60 months and sets a $2.25m fine (AP)."),
    (17, "GENEVA — Chess Game 9: Sindarov leads 5–3",
     "Gukesh, playing Black, must outscore the leader over the last six "
     "games (FIDE)."),
    (18, "FLORIDA — Falcon 9 CHORUS lifts off 12:55 UTC",
     "Two radar satellites aboard; booster B1090 landed at Landing "
     "Zone 40 (SpaceX)."),
    (19, "ARIZONA — TSMC breaks ground on Phase 5",
     "Trump attended Friday's Phoenix ceremony; $265bn US commitment, "
     "21,000 jobs (Reuters)."),
    (20, "MANILA — Duterte testifies on trial Day 49",
     "The vice-president told senators Friday she did nothing wrong over "
     "undeclared cash (Rappler)."),
    (21, "BRASÍLIA — Top court begins Dosimetry judgment",
     "A virtual plenary from Friday weighs the law that could cut Jan-8 "
     "sentences (STF)."),
    (22, "MONTEVIDEO — Mercosur leaders gather; Milei to chair",
     "Argentina prepares to take the rotating presidency amid a "
     "Milei–Lula rift (Reuters)."),
    (23, "MACAU — AI expo opens as CES rival",
     "Chinese firms pitch global buyers on Friday amid US–China tech "
     "curbs (SCMP)."),
    (24, "PILBARA — Fortescue accused of stonewalling",
     "Yindjibarndi leaders urge WA to intervene over Solomon mine water "
     "levels (Nine)."),
    (25, "ACCRA — Banks 'digitised faster than secured'",
     "A Friday warning after coordinated attacks disrupted mobile "
     "banking (MyJoyOnline)."),
    (26, "ABU DHABI — F1 finale: Verstappen tops FP1",
     "1:26.381 on Friday, 0.254s clear of Leclerc at Yas Marina "
     "(PlanetF1)."),
    (27, "AUCKLAND — U15 semis: Australia 131–35 Fiji",
     "New Zealand beat Samoa 83–74 to set up Saturday's final (FIBA)."),
    (28, "GQEBERHA — 2nd ODI: Bangladesh bowl first",
     "South Africa lead the series 1–0 after Jansen's 4-45 in the "
     "opener (CSA)."),
    (29, "BRUSSELS — Eurozone retail sales +0.1%",
     "October sales rose 0.1% year on year; Italy fell 0.2% on the "
     "month (Eurostat)."),
    (30, "WORLDWIDE — Hanukkah begins at sundown",
     "The first candle is lit on Friday evening, starting eight nights "
     "(Timesanddates)."),
    (31, "CALIFORNIA — NROL-132 set for 20:02 UTC",
     "A Falcon 9 is go for Friday night's classified launch from "
     "Vandenberg (SpaceX)."),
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

M = 28
CW = W - 2 * M  # 968


def draw_hero(d, n, key, x, y, w, h):
    s = STORIES[key]
    d.rectangle([x, y, x + w, y + h], fill=BOXBG, outline=RULE, width=1)
    sh = 60
    scene(d, key, x + 1, y + 1, w - 2, sh)
    place_strip(d, x + 1, y + 1 + sh - 16, w - 2, 16, s["badge"], 8.5)
    number_badge(d, x + 15, y + 15, 12, n)
    ix, iw = x + 8, w - 16
    cy = y + sh + 5
    f = font(SANS_B, 9)
    d.text((ix, cy), s["region"], font=f, fill=RED)
    cy += 12
    f, lines = fit_lines(d, s["head"], SERIF_B, 19, iw, 2, key + ":head")
    cy = draw_lines(d, ix, cy, lines, f, INK, 21.5)
    cy += 2
    f, lines = fit_lines(d, s["body"], SANS, 11, iw, 4, key + ":body")
    cy = draw_lines(d, ix, cy, lines, f, (45, 43, 38), 12.8)
    cy += 3
    d.text((ix, cy), "WHY IT MATTERS", font=font(SANS_B, 8.5), fill=RED)
    cy += 11
    f, lines = fit_lines(d, s["why"], SANS, 10.5, iw, 2, key + ":why")
    draw_lines(d, ix, cy, lines, f, (45, 43, 38), 12.3)
    by = y + h - 15
    d.text((ix, by + 1), s["src"], font=font(SANS, 9), fill=MUTED)
    chip(d, x + w - 8, by, s["chip"])


def draw_card(d, n, key, x, y, w, h):
    s = STORIES[key]
    d.rectangle([x, y, x + w, y + h], fill=BOXBG, outline=RULE, width=1)
    sh = 25
    scene(d, key, x + 1, y + 1, w - 2, sh)
    place_strip(d, x + 1, y + 1 + sh - 12, w - 2, 12, s["badge"], 7,
                indent=24)
    number_badge(d, x + 12, y + 12, 9.5, n)
    ix, iw = x + 6, w - 12
    cy = y + sh + 3
    d.text((ix, cy), s["region"], font=font(SANS_B, 7.5), fill=RED)
    cy += 9.5
    f, lines = fit_lines(d, s["head"], SERIF_B, 13, iw, 2, key + ":chead",
                         min_size=10)
    cy = draw_lines(d, ix, cy, lines, f, INK, 14)
    cy += 1
    body = s.get("card_body", s["body"])
    f, lines = fit_lines(d, body, SANS, 8.8, iw, 5, key + ":cbody",
                         min_size=7.8)
    draw_lines(d, ix, cy, lines, f, (45, 43, 38), 10.4)
    by = y + h - 14
    d.text((ix, by + 1), s["src"], font=font(SANS, 7.8), fill=MUTED)
    chip(d, x + w - 6, by, s["chip"])


def draw_map(d, x, y, w, h, order):
    d.rectangle([x, y, x + w, y + h], fill=MAPSEA, outline=RULE, width=1)
    lon0, lon1, lat1, lat0 = -175, 185, 84, -60
    scale = min(w / (lon1 - lon0), h / (lat1 - lat0))
    ox = x + (w - (lon1 - lon0) * scale) / 2
    oy = y + (h - (lat1 - lat0) * scale) / 2

    def proj(lon, lat):
        return (ox + (lon - lon0) * scale, oy + (lat1 - lat) * scale)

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
        number_badge(d, px + dx, py + dy, 6.5, n)


def render(variant):
    if variant == "A":
        heroes = ["papua", "kyiv", "usjobs"]
        cards = ["hormuz", "kim", "rbi", "kospi", "woolworths", "italy",
                 "sydney", "paris", "venezuela", "gambia"]
        subtitle = ("Papua toll 62 · Kyiv mourns · US payrolls fall 6,000 · "
                    "Hormuz mine claim · Kim returns · KOSPI −5.01%")
    else:
        heroes = ["kyiv", "hormuz", "kim"]
        cards = ["papua", "usjobs", "rbi", "kospi", "woolworths", "italy",
                 "sydney", "paris", "venezuela", "gambia"]
        subtitle = ("Kyiv mourns · Hormuz mine claim · Kim returns · "
                    "Papua toll 62 · US payrolls fall 6,000 · KOSPI −5.01%")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    f = font(SANS_B, 11)
    d.text((M, 20), "THE WORLD IN ONE DAY", font=f, fill=RED)
    rt = "31 SOURCED STORIES • ALL 6 CONTINENTS • ALL TIMES UTC"
    d.text((W - M - tw(d, rt, f), 20), rt, font=f, fill=NAVY)
    f = font(SERIF_B, 50)
    title = "Friday 4 December 2026"
    d.text(((W - tw(d, title, f)) / 2, 34), title, font=f, fill=INK)
    f = font(SANS, 14.5)
    d.text(((W - tw(d, subtitle, f)) / 2, 90), subtitle, font=f, fill=MUTED)
    d.line([M, 108, W - M, 108], fill=INK, width=2)

    # numbers strip
    ny, nh = 112, 38
    cell_w = CW / 6
    d.rectangle([M, ny, W - M, ny + nh], fill=NAVY)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + i * cell_w + cell_w / 2
        f = font(SERIF_B, 19)
        d.text((cx - tw(d, num, f) / 2, ny + 3), num, font=f,
               fill=(255, 255, 255))
        f = font(SANS_B, 8)
        d.text((cx - tw(d, lab, f) / 2, ny + 26), lab, font=f,
               fill=(210, 220, 235))
        if i:
            d.line([M + i * cell_w, ny + 5, M + i * cell_w, ny + nh - 5],
                   fill=(90, 110, 140), width=1)

    # heroes
    hy, hh = 156, 222
    hw = (CW - 2 * 12) / 3
    for i, key in enumerate(heroes):
        draw_hero(d, i + 1, key, M + i * (hw + 12), hy, hw, hh)

    # timeline
    ty = 384
    d.text((M, ty), "FRIDAY IN UTC", font=font(SANS_B, 10.5), fill=RED)
    d.line([M + 96, ty + 6, W - M, ty + 6], fill=RULE, width=1)
    tw_ = CW / 5
    for i, (t, lab) in enumerate(TIMELINE):
        cx = M + (i % 5) * tw_
        ry = ty + 14 + (i // 5) * 14
        d.text((cx, ry), t, font=font(SANS_B, 10), fill=NAVY)
        d.text((cx + tw(d, t, font(SANS_B, 10)) + 5, ry), lab,
               font=font(SANS, 9.5), fill=INK)

    # cards
    cy0, ch, cw_, gap = 430, 129, (CW - 4 * 10) / 5, 6
    for i, key in enumerate(cards):
        cx = M + (i % 5) * (cw_ + 10)
        cy = cy0 + (i // 5) * (ch + gap)
        draw_card(d, 4 + i, key, cx, cy, cw_, ch)

    # bottom: map + tally + date check (left), ALSO (right)
    by = 700
    d.text((M, by), "WHERE IT HAPPENED", font=font(SANS_B, 10.5), fill=RED)
    draw_map(d, M, by + 16, 360, 110, heroes + cards)
    ty2 = by + 132
    d.text((M, ty2), "COVERAGE BY CONTINENT", font=font(SANS_B, 9.5),
           fill=NAVY)
    tally = "ASIA 8 · EUROPE 5 · N. AMERICA 6 · S. AMERICA 3 · AFRICA 3 · OCEANIA 4 · WORLDWIDE 2"
    f, lines = fit_lines(d, tally, SANS_B, 9, 360, 2, "tally")
    draw_lines(d, M, ty2 + 13, lines, f, INK, 11.5)
    dy = ty2 + 42
    d.rectangle([M, dy, M + 360, 1000], fill=(243, 238, 226), outline=RULE,
                width=1)
    d.text((M + 8, dy + 6), "DATE CHECK — NOT FRIDAY, LEFT OUT",
           font=font(SANS_B, 9.5), fill=RED)
    f, lines = fit_lines(d, DATECHECK, SANS, 9, 344, 6, "datecheck")
    yy = draw_lines(d, M + 8, dy + 20, lines, f, (45, 43, 38), 11)
    f, lines = fit_lines(d, "Every numbered story above is dated Friday "
                            "4 December 2026. Sources are named on every "
                            "story; all times UTC.", SANS_B, 8.8, 344, 3,
                         "datecheck2")
    draw_lines(d, M + 8, yy + 3, lines, f, NAVY, 10.5)

    rx = 400
    d.text((rx, by), "AND ALSO FRIDAY — 18 MORE, ALL DATED 4 DECEMBER",
           font=font(SANS_B, 10.5), fill=RED)
    col_w = (W - M - rx - 14) / 2
    cols = [ALSO[:8], ALSO[8:]]
    avail = 1000 - (by + 16)
    chosen = None
    for size in (9.2, 9.0, 8.8, 8.6, 8.4):
        fb, fr = font(SANS_B, size), font(SANS, size)
        lh = size + 1.6
        laid = []
        ok = True
        for col in cols:
            entries, total = [], 0
            for n, lead, text in col:
                tokens = [(w_, fb) for w_ in (f"{n} · {lead}").split()] + \
                         [(w_, fr) for w_ in text.split()]
                lines = wrap_mixed(d, tokens, col_w)
                entries.append(lines)
                total += len(lines) * lh + 4
            laid.append(entries)
            if total > avail:
                ok = False
        if ok:
            chosen = (size, lh, laid)
            break
    if chosen is None:
        size, lh = 8.4, 10.0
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
        yy = by + 16
        for lines in entries:
            yy = draw_mixed(d, cx, yy, lines, (40, 38, 33), lh) + 4

    # footer
    d.line([M, 1004, W - M, 1004], fill=RULE, width=1)
    foot = ("CONFIRMED verified by named sources · OFFICIAL on the record · "
            "REPORTED sourced account · CLAIM unverified · TODAY scheduled "
            "Friday")
    f = font(SANS, 8.5)
    d.text(((W - tw(d, foot, f)) / 2, 1008), foot, font=f, fill=MUTED)
    return img


def save_png(img, path):
    img.save(path, optimize=True)
    size = os.path.getsize(path)
    if size > 300 * 1024:
        q = img.quantize(colors=256, method=Image.MEDIANCUT)
        q.save(path, optimize=True)
        size = os.path.getsize(path)
    return size


def main():
    for variant in ("A", "B"):
        img = render(variant)
        p = os.path.join(HERE, f"candidate_{variant.lower()}.png")
        size = save_png(img, p)
        thumb = img.resize((300, 300), Image.LANCZOS)
        tp = os.path.join(HERE, f"thumb_{variant.lower()}.png")
        thumb.save(tp, optimize=True)
        print(f"candidate {variant}: {p} {size} bytes "
              f"({size / 1024:.0f} KB), thumb {os.path.getsize(tp)} bytes")
        if variant == "A":
            ep = os.path.join(HERE, "entry.png")
            esize = save_png(img, ep)
            print(f"entry: {ep} {esize} bytes ({esize / 1024:.0f} KB)")
    print("TRIMS:", TRIMS if TRIMS else "none")


if __name__ == "__main__":
    main()
