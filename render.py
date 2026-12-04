#!/usr/bin/env python3
"""Render v4 for news-image-20261204.

Recipe: 27 stories, every one explicitly dated Friday 4 December 2026,
in a light flat layout — big type, generous whitespace, flat-colour
scenes, no microtext wall. Three heroes, twelve scene cards, twelve
large briefs. Candidate A uses that hierarchy; candidate B puts the
24 non-hero stories in one equal matrix. Both are rendered so the
stronger thumbnail can be picked.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (250, 246, 238)
INK = (26, 26, 24)
RED = (178, 44, 34)
NAVY = (31, 58, 95)
TEAL = (23, 107, 107)
GOLD = (196, 141, 38)
GREY = (92, 88, 80)
LINE = (214, 206, 192)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading, max_lines=None):
    x, y = xy
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, bg):
    fnt = font(SANS_B, 10)
    w = int(draw.textlength(label, font=fnt)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 17], 8, fill=bg)
    draw.text((x + 7, y + 3), label, font=fnt, fill=WHITE)
    return x + w


def grad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


# ---------- flat scenes (drawn inside a box) ----------

def scene_papua(d, b):
    grad(d, b, (196, 222, 235), (240, 232, 205))
    x0, y0, x1, y1 = b
    d.ellipse([x1 - 52, y0 + 8, x1 - 24, y0 + 36], fill=(244, 197, 66))
    d.polygon([(x0, y1), (x0 + 90, y0 + 34), (x0 + 170, y1)], fill=(84, 122, 74))
    d.polygon([(x0 + 110, y1), (x0 + 205, y0 + 22), (x1, y1)], fill=(64, 98, 60))
    d.polygon([(x0 + 188, y0 + 34), (x0 + 205, y0 + 22), (x0 + 222, y0 + 34)], fill=WHITE)
    for i in range(5):
        hx = x0 + 26 + i * 52
        d.rectangle([hx, y1 - 20, hx + 26, y1 - 6], fill=(120, 84, 52))
        d.polygon([(hx - 3, y1 - 20), (hx + 13, y1 - 30), (hx + 29, y1 - 20)], fill=(88, 58, 34))


def scene_kyiv(d, b):
    grad(d, b, (52, 66, 92), (120, 110, 96))
    x0, y0, x1, y1 = b
    for i, (bx, bw, bh) in enumerate([(8, 44, 62), (58, 36, 84), (100, 50, 54), (156, 40, 76), (202, 46, 60), (254, 40, 70)]):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(38, 44, 60))
        for r in range(3):
            for c in range(2):
                if (i + r + c) % 3:
                    d.rectangle([x0 + bx + 7 + c * 16, y1 - bh + 8 + r * 16, x0 + bx + 15 + c * 16, y1 - bh + 16 + r * 16], fill=(250, 208, 110))
    d.line([(x0 + 18, y0 + 12), (x0 + 18, y1 - 8)], fill=WHITE, width=2)
    d.rectangle([x0 + 18, y0 + 12, x0 + 44, y0 + 21], fill=(52, 110, 180))
    d.rectangle([x0 + 18, y0 + 21, x0 + 44, y0 + 30], fill=(244, 197, 66))
    for i in range(7):
        cx = x0 + 30 + i * 40
        d.rectangle([cx, y1 - 12, cx + 5, y1 - 3], fill=(240, 232, 210))
        d.ellipse([cx, y1 - 17, cx + 5, y1 - 11], fill=(250, 176, 60))


def scene_chart(d, b, down=True, label="-6,000"):
    grad(d, b, (232, 238, 246), (250, 248, 240))
    x0, y0, x1, y1 = b
    for i in range(4):
        gy = y0 + 14 + i * ((y1 - y0 - 24) // 3)
        d.line([(x0 + 12, gy), (x1 - 10, gy)], fill=(205, 212, 222), width=1)
    pts = []
    n = 9
    for i in range(n):
        px = x0 + 16 + i * (x1 - x0 - 32) // (n - 1)
        t = i / (n - 1)
        py = y0 + 16 + int(t * (y1 - y0 - 34)) if down else y1 - 16 - int(t * (y1 - y0 - 34))
        pts.append((px, py))
    d.line(pts, fill=RED if down else TEAL, width=4)
    for px, py in pts[::2]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=NAVY)
    d.text((x1 - 74, y0 + 6), label, font=font(SANS_B, 17), fill=RED if down else TEAL)


def scene_ship(d, b, mine=True):
    grad(d, b, (170, 205, 225), (225, 238, 242))
    x0, y0, x1, y1 = b
    d.rectangle([x0, y1 - 26, x1, y1], fill=(52, 110, 160))
    for i in range(6):
        d.arc([x0 + 8 + i * 44, y1 - 24, x0 + 40 + i * 44, y1 - 10], 180, 360, fill=(150, 195, 225), width=2)
    d.polygon([(x0 + 70, y1 - 26), (x0 + 88, y1 - 44), (x0 + 210, y1 - 44), (x0 + 228, y1 - 26)], fill=(40, 44, 52))
    d.rectangle([x0 + 196, y1 - 62, x0 + 216, y1 - 44], fill=(220, 224, 228))
    for i in range(3):
        d.rectangle([x0 + 96 + i * 34, y1 - 56, x0 + 124 + i * 34, y1 - 44], fill=(178, 64, 44) if i % 2 else (52, 110, 180))
    if mine:
        mx, my = x0 + 52, y1 - 18
        d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 30, 34))
        for dx, dy in [(-10, 0), (10, 0), (0, -10), (0, 10)]:
            d.line([(mx, my), (mx + dx, my + dy)], fill=(30, 30, 34), width=3)


def scene_train(d, b):
    grad(d, b, (200, 220, 238), (244, 238, 220))
    x0, y0, x1, y1 = b
    d.rectangle([x0, y1 - 18, x1, y1], fill=(120, 118, 110))
    d.line([(x0, y1 - 18), (x1, y1 - 18)], fill=(70, 68, 62), width=3)
    d.rounded_rectangle([x0 + 40, y1 - 58, x0 + 250, y1 - 20], 8, fill=(46, 84, 52))
    d.rectangle([x0 + 40, y1 - 34, x0 + 250, y1 - 28], fill=(244, 197, 66))
    for i in range(6):
        d.rectangle([x0 + 52 + i * 32, y1 - 52, x0 + 72 + i * 32, y1 - 38], fill=(205, 228, 240))
    for i in range(4):
        cx = x0 + 62 + i * 52
        d.ellipse([cx, y1 - 24, cx + 14, y1 - 10], fill=(30, 30, 34))
    d.ellipse([x0 + 258, y0 + 10, x0 + 284, y0 + 36], fill=(244, 197, 66))


def scene_bank(d, b):
    grad(d, b, (236, 230, 214), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2
    hh = y1 - y0
    d.polygon([(cx - 90, y0 + hh * 0.34), (cx, y0 + hh * 0.08), (cx + 90, y0 + hh * 0.34)], fill=NAVY)
    for i in range(5):
        px = cx - 76 + i * 36
        d.rectangle([px, y0 + hh * 0.38, px + 12, y1 - hh * 0.2], fill=(150, 140, 120))
    d.rectangle([cx - 96, y1 - hh * 0.18, cx + 96, y1 - hh * 0.06], fill=NAVY)
    d.text((cx - 30, y0 + hh * 0.4), "6.00%", font=font(SANS_B, 16), fill=RED)


def scene_tag(d, b):
    grad(d, b, (240, 232, 214), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.polygon([(cx - 62, cy - 26), (cx + 30, cy - 26), (cx + 62, cy), (cx + 30, cy + 26), (cx - 62, cy + 26)], fill=(196, 141, 38))
    d.ellipse([cx - 54, cy - 5, cx - 44, cy + 5], fill=CREAM)
    d.text((cx - 38, cy - 11), "PRICE", font=font(SANS_B, 15), fill=WHITE)
    d.line([(cx - 58, cy + 30), (cx + 58, cy - 30)], fill=RED, width=5)


def scene_strike(d, b):
    grad(d, b, (222, 226, 232), (246, 242, 232))
    x0, y0, x1, y1 = b
    d.rectangle([x0 + 30, y1 - 44, x0 + 170, y1 - 14], fill=(120, 130, 145))
    d.rectangle([x0 + 40, y1 - 38, x0 + 160, y1 - 26], fill=(205, 224, 238))
    d.line([(x0 + 30, y1 - 44), (x0 + 170, y1 - 14)], fill=RED, width=4)
    d.line([(x0 + 170, y1 - 44), (x0 + 30, y1 - 14)], fill=RED, width=4)
    for i in range(5):
        px = x0 + 196 + i * 16
        d.ellipse([px, y1 - 34, px + 9, y1 - 25], fill=(60, 60, 66))
        d.rectangle([px + 1, y1 - 25, px + 8, y1 - 10], fill=(60, 60, 66))
    d.rectangle([x0 + 196, y0 + 10, x0 + 272, y0 + 28], fill=RED)
    d.text((x0 + 204, y0 + 13), "SCIOPERO", font=font(SANS_B, 11), fill=WHITE)


def scene_sun(d, b):
    grad(d, b, (250, 214, 150), (252, 240, 210))
    x0, y0, x1, y1 = b
    cx, cy = x0 + 70, y0 + 40
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(244, 150, 40))
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 32, 44
        d.line([(cx + r1 * math.cos(math.radians(ang)), cy + r1 * math.sin(math.radians(ang))),
                (cx + r2 * math.cos(math.radians(ang)), cy + r2 * math.sin(math.radians(ang)))], fill=(220, 110, 30), width=3)
    d.text((x0 + 130, y0 + 16), "40°C+", font=font(SANS_B, 30), fill=RED)
    for i, bh in enumerate([30, 44, 24, 38]):
        bx = x0 + 130 + i * 42
        d.rectangle([bx, y1 - bh, bx + 30, y1], fill=(150, 110, 80))


def scene_plane(d, b):
    grad(d, b, (190, 216, 238), (240, 244, 240))
    x0, y0, x1, y1 = b
    d.rectangle([x0, y1 - 14, x1, y1], fill=(110, 112, 108))
    for i in range(5):
        d.rectangle([x0 + 14 + i * 56, y1 - 8, x0 + 40 + i * 56, y1 - 5], fill=WHITE)
    d.polygon([(x0 + 60, y1 - 44), (x0 + 210, y1 - 44), (x0 + 238, y1 - 32), (x0 + 210, y1 - 26), (x0 + 66, y1 - 26)], fill=WHITE)
    d.polygon([(x0 + 66, y1 - 44), (x0 + 52, y1 - 62), (x0 + 78, y1 - 62), (x0 + 86, y1 - 44)], fill=NAVY)
    d.polygon([(x0 + 140, y1 - 26), (x0 + 168, y1 - 12), (x0 + 186, y1 - 12), (x0 + 168, y1 - 26)], fill=NAVY)
    for i in range(7):
        d.rectangle([x0 + 84 + i * 16, y1 - 40, x0 + 94 + i * 16, y1 - 34], fill=(120, 170, 210))


def scene_ballot(d, b):
    grad(d, b, (226, 236, 220), (248, 246, 234))
    x0, y0, x1, y1 = b
    cx = (x0 + x1) // 2
    d.rectangle([cx - 52, y1 - 44, cx + 52, y1 - 8], fill=(90, 120, 80))
    d.rectangle([cx - 58, y1 - 52, cx + 58, y1 - 44], fill=(60, 90, 56))
    d.rectangle([cx - 22, y0 + 8, cx + 22, y1 - 48], fill=WHITE)
    d.line([(cx - 12, y0 + 24), (cx - 3, y0 + 34), (cx + 14, y0 + 16)], fill=TEAL, width=4)


def scene_coin(d, b):
    grad(d, b, (240, 232, 206), (250, 246, 238))
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(240, 165, 40), outline=(196, 120, 20), width=3)
    d.text((cx - 12, cy - 20), "₿", font=font(SANS_B, 36), fill=WHITE)
    d.text((cx + 44, cy - 12), "$51,835", font=font(SANS_B, 19), fill=RED)
    d.line([(cx - 110, cy + 26), (cx - 60, cy + 8), (cx - 44, cy + 30)], fill=RED, width=3)


SCENES = {
    "papua": scene_papua, "kyiv": scene_kyiv, "ship": lambda d, b: scene_ship(d, b, True),
    "ship2": lambda d, b: scene_ship(d, b, False), "train": scene_train, "bank": scene_bank,
    "tag": scene_tag, "strike": scene_strike, "sun": scene_sun, "plane": scene_plane,
    "ballot": scene_ballot, "coin": scene_coin,
    "chart_down": lambda d, b: scene_chart(d, b, True, "-5.01%"),
    "chart_up": lambda d, b: scene_chart(d, b, False, "+24k"),
    "jobs": lambda d, b: scene_chart(d, b, True, "-6,000"),
}

# ---------- content: every story dated Friday 4 Dec 2026 ----------

HEROES = [
    dict(n=1, place="WAMENA, PAPUA", tag="ASIA · UNREST", scene="papua",
         head="Police put Papua toll at 62 dead",
         body="Police said Friday 62 died — 39 in Wamena — 69 injured, 11,111 displaced, after riots over a false rumour 18 students were killed. Indonesia's deadliest unrest in years; ~1,900 personnel flown in.",
         why="",
         src="Reuters · Xinhua, Fri", status="CONFIRMED"),
    dict(n=2, place="KYIV, UKRAINE", tag="EUROPE · WAR", scene="kyiv",
         head="Kyiv mourns 13+ killed in strikes",
         body="Ukraine held a Day of Mourning Friday — flags half-mast, entertainment banned — for 13+ civilians killed by Russian strikes on 2–3 Dec, four at an Obolon mall. A capital pausing to bury its dead.",
         why="",
         src="Reuters · MFA Ukraine, Fri", status="CONFIRMED"),
    dict(n=3, place="WASHINGTON", tag="N. AMERICA · ECONOMY", scene="jobs",
         head="US payrolls fall 6,000 in November",
         body="Payrolls fell 6,000 vs +85,000 expected; jobless held 4.0%. October revised to +144,000, September to +3,000 — a stalled labour market. The Fed decides rates 8–9 Dec.",
         why="",
         src="BLS, Fri 13:30 UTC", status="OFFICIAL"),
]

CARDS = [
    dict(n=4, place="STRAIT OF HORMUZ", tag="ASIA · ENERGY", scene="ship",
         head="Iran: 3 tankers hit mines",
         body="IRGC: 3 tankers hit mines since Thu night — 2 near Khasab, 1 off Musandam. Unverified.",
         src="IRGC via Reuters, Fri", status="CLAIM"),
    dict(n=5, place="PYONGYANG", tag="ASIA · DIPLOMACY", scene="train",
         head="Kim returns from China",
         body="Arrived home at dawn Friday by train from Tianjin, ending first China state visit.",
         src="KCNA via Reuters, Fri", status="CONFIRMED"),
    dict(n=6, place="MUMBAI", tag="ASIA · ECONOMY", scene="bank",
         head="RBI hikes 50bp to 6.00%",
         body="Surprise Friday rise, 5–1; Oct inflation 6.1%. FY27 growth raised to 7.5%.",
         src="RBI · Reuters, Fri", status="OFFICIAL"),
    dict(n=7, place="SEOUL", tag="ASIA · MARKETS", scene="chart_down",
         head="KOSPI plunges 5.01%",
         body="Closed 5,241.55; sidecars triggered after WSJ put OpenAI revenue ~20% low.",
         src="Yonhap · WSJ, Fri", status="CONFIRMED"),
    dict(n=8, place="SYDNEY", tag="OCEANIA · COURTS", scene="tag",
         head="Woolworths loses case",
         body="Court ruled Friday all 12 sample discount tickets misleading; 14M-record hack.",
         src="Federal Court, Fri", status="CONFIRMED"),
    dict(n=9, place="ROME", tag="EUROPE · LABOUR", scene="strike",
         head="Italy: 24h general strike",
         body="Unions struck Friday; rail halted Thu 21:00–Fri 21:00; rallies in 11 cities.",
         src="ENAC · US Embassy, Fri", status="CONFIRMED"),
    dict(n=10, place="SYDNEY", tag="OCEANIA · CLIMATE", scene="sun",
         head="Sydney heatwave 40°+",
         body="39°C in city, west over 40°: total fire bans across Greater Sydney Friday.",
         src="Reuters, Fri", status="CONFIRMED"),
    dict(n=11, place="PARIS", tag="EUROPE · SANCTIONS", scene="ship2",
         head="40 nations: shadow fleet",
         body="France + Britain co-hosted Friday; Paris wants fuel-service ban. Fleet 600–700.",
         src="Reuters, Fri", status="CONFIRMED"),
    dict(n=12, place="CARACAS", tag="S. AMERICA · POLITICS", scene="plane",
         head="González returns home",
         body="Landed 01:28 UTC Friday from exile in Spain; crowds chanted 'elections now'.",
         src="AP · AFP, Fri", status="CONFIRMED"),
    dict(n=13, place="BANJUL", tag="AFRICA · ELECTIONS", scene="ballot",
         head="Gambia silent pre-vote",
         body="Campaigning closed; 1,146,474 voters pick Saturday among 7; Barrow seeks 3rd term.",
         src="AP · The Point, Fri", status="TODAY"),
    dict(n=14, place="OTTAWA", tag="N. AMERICA · ECONOMY", scene="chart_up",
         head="Canada jobs +24,000",
         body="Jobs +24,000 Friday; jobless 6.4%. Full-time +47,000, part-time −23,000.",
         src="Statistics Canada, Fri", status="OFFICIAL"),
    dict(n=15, place="MARKETS", tag="WORLDWIDE · CRYPTO", scene="coin",
         head="Bitcoin $51,835 low",
         body="Fell to $51,835 Friday, down 3.5% after a 9% overnight plunge. Two-year low.",
         src="Reuters, Fri", status="CONFIRMED"),
]

BRIEFS = [
    (16, "WASHINGTON", "Bolton sentencing Friday", "Prosecutors seek 5 years; plea caps term at 60 months (AP)."),
    (17, "GENEVA", "Chess G9: Sindarov leads 5–3", "Black must outscore him in six games (FIDE)."),
    (18, "FLORIDA", "Falcon 9 CHORUS lifts off", "12:55 UTC; two radar satellites; booster landed at LZ-40 (SpaceX)."),
    (19, "ARIZONA", "TSMC breaks ground on Phase 5", "Trump at Phoenix ceremony; $265bn US pledge (Reuters)."),
    (20, "MANILA", "Duterte trial Day 49", "VP tells senators she did nothing wrong (Rappler)."),
    (21, "BRASÍLIA", "Top court: Dosimetry case", "Virtual plenary weighs Jan-8 sentence cuts (STF)."),
    (22, "MONTEVIDEO", "Mercosur; Milei to chair", "Argentina takes rotating presidency (Reuters)."),
    (23, "MACAU", "AI expo opens as CES rival", "Chinese firms pitch buyers amid tech curbs (SCMP)."),
    (24, "PILBARA", "Fortescue stonewalling claim", "Yindjibarndi urge action on mine water (Nine)."),
    (25, "ACCRA", "Banks 'digitised, not secured'", "Friday warning after attacks hit mobile banking (MyJoyOnline)."),
    (26, "ABU DHABI", "F1 finale: Verstappen tops FP1", "1:26.381 Friday; Leclerc 0.25s back (PlanetF1)."),
    (27, "AUCKLAND", "FIBA U15: NZ 83–74 Samoa", "Semis: Australia 131–35 Fiji; final Saturday (FIBA)."),
]

NUMBERS = [("62", "PAPUA DEAD"), ("13+", "KYIV MOURNED"), ("−6,000", "US PAYROLLS"),
           ("6.00%", "RBI REPO"), ("−5.01%", "KOSPI CLOSE"), ("$51,835", "BITCOIN")]

TIMELINE = [("01:28", "González lands"), ("dawn", "Kim home"), ("04:30", "RBI 6.00%"),
            ("12:55", "Falcon CHORUS"), ("13:30", "US payrolls −6k"), ("14:30", "Bolton sentencing")]

DATE_CHECK = ("DATE CHECK — NOT FRIDAY, LEFT OUT:  Gaza tent floods (Wed–Thu) · Sudan Nyala drone (Thu) · "
              "NHS flu 3,834 beds (Thu) · Europe €112bn study (Thu) · India quota vote (Thu) · "
              "Huang hearing (Thu) · Nepal 3,915 dead (Thu) · Nigeria 9 killed (Wed) · "
              "Netherlands strike called off (Tue).")

TALLY = "COVERAGE:  ASIA 8 · EUROPE 4 · N. AMERICA 5 · S. AMERICA 3 · AFRICA 2 · OCEANIA 4 · WORLDWIDE 1  =  27"


def masthead(d, img_w=W):
    d.rectangle([0, 0, W, 6], fill=RED)
    d.text((28, 16), "THE WORLD IN ONE DAY", font=font(SANS_B, 17), fill=RED)
    right = "27 STORIES · EVERY ONE DATED FRIDAY · 6 CONTINENTS"
    d.text((W - 28 - d.textlength(right, font=font(SANS_B, 13)), 18), right, font=font(SANS_B, 13), fill=NAVY)
    d.text((28, 34), "Friday 4 December 2026", font=font(SERIF_B, 48), fill=INK)
    d.text((30, 88), "Papua toll 62 · Kyiv mourns · US payrolls fall 6,000 · Hormuz mine claim · Kim returns · KOSPI −5.01%",
           font=font(SANS, 14), fill=GREY)
    y = 108
    d.rectangle([28, y, W - 28, y + 40], fill=NAVY)
    cw = (W - 56) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 28 + i * cw + cw // 2
        d.text((cx - d.textlength(num, font=font(SANS_B, 20)) / 2, y + 3), num, font=font(SANS_B, 20), fill=WHITE)
        d.text((cx - d.textlength(lab, font=font(SANS_B, 9)) / 2, y + 26), lab, font=font(SANS_B, 9), fill=(180, 200, 224))
        if i:
            d.line([(28 + i * cw, y + 5), (28 + i * cw, y + 35)], fill=(90, 120, 160), width=1)
    return y + 40


def draw_scene(img, name, box):
    """Draw a scene on a fixed 320x120 canvas, then scale into box."""
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (320, 120), WHITE)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, (0, 0, 320, 120))
    img.paste(tmp.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def hero_card(d, x, y, w, h, s, img=None):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=WHITE, outline=LINE, width=1)
    d.ellipse([x + 10, y + 10, x + 34, y + 34], fill=RED)
    d.text((x + 22 - d.textlength(str(s["n"]), font=font(SANS_B, 14)) / 2, y + 14), str(s["n"]), font=font(SANS_B, 14), fill=WHITE)
    draw_scene(img, s["scene"], (x + 8, y + 36, x + w - 8, y + 94))
    d.rectangle([x + 8, y + 94, x + w - 8, y + 109], fill=NAVY)
    d.text((x + 14, y + 97), s["place"], font=font(SANS_B, 11), fill=WHITE)
    d.text((x + w - 14 - d.textlength("FRI 4 DEC", font=font(SANS_B, 10)), y + 97), "FRI 4 DEC", font=font(SANS_B, 10), fill=(244, 197, 66))
    yy = y + 113
    d.text((x + 12, yy), s["tag"], font=font(SANS_B, 10), fill=RED)
    yy = text_block(d, (x + 12, yy + 13), s["head"], font(SERIF_B, 19), INK, w - 24, 21, 2)
    text_block(d, (x + 12, yy + 2), s["body"], font(SANS, 11), (52, 50, 46), w - 24, 13, 4)
    d.text((x + 12, y + h - 17), s["src"], font=font(SANS, 10), fill=GREY)
    chip(d, x + w - 96, y + h - 18, s["status"], TEAL if s["status"] != "CLAIM" else GOLD)


def small_card(d, x, y, w, h, s, img=None):
    d.rounded_rectangle([x, y, x + w, y + h], 7, fill=WHITE, outline=LINE, width=1)
    draw_scene(img, s["scene"], (x + 7, y + 7, x + 97, y + h - 7))
    d.ellipse([x + 104, y + 7, x + 124, y + 27], fill=RED)
    d.text((x + 114 - d.textlength(str(s["n"]), font=font(SANS_B, 11)) / 2, y + 10), str(s["n"]), font=font(SANS_B, 11), fill=WHITE)
    d.text((x + 129, y + 9), s["place"], font=font(SANS_B, 10), fill=NAVY)
    d.text((x + w - 8 - d.textlength("FRI 4 DEC", font=font(SANS_B, 9)), y + 10), "FRI 4 DEC", font=font(SANS_B, 9), fill=GOLD)
    tx, tw = x + 104, w - 112
    yy = text_block(d, (tx, y + 29), s["head"], font(SERIF_B, 13.5), INK, tw, 15.5, 2)
    text_block(d, (tx, yy + 1), s["body"], font(SANS, 10), (58, 56, 50), tw, 12, 2)
    d.text((tx, y + h - 16), s["src"], font=font(SANS, 9), fill=GREY)
    chip(d, x + w - 84, y + h - 17, s["status"], TEAL if s["status"] != "CLAIM" else GOLD)


def timeline(d, y):
    d.line([(28, y + 2), (W - 28, y + 2)], fill=NAVY, width=2)
    d.text((28, y + 8), "FRIDAY IN UTC", font=font(SANS_B, 12), fill=RED)
    line = "  ·  ".join(f"{t} {lab}" for t, lab in TIMELINE)
    d.text((148, y + 9), line, font=font(SANS, 10), fill=GREY)
    return y + 28


def briefs_block(d, y, cols=4):
    d.text((28, y), "AND ALSO FRIDAY — 12 MORE, ALL DATED 4 DECEMBER", font=font(SANS_B, 13), fill=RED)
    y += 19
    cw = (W - 56 - (cols - 1) * 14) // cols
    rows = (len(BRIEFS) + cols - 1) // cols
    rh = 50
    for idx, (n, place, head, body) in enumerate(BRIEFS):
        r, c = divmod(idx, cols)
        x = 28 + c * (cw + 14)
        yy = y + r * rh
        d.ellipse([x, yy + 2, x + 18, yy + 20], fill=NAVY)
        d.text((x + 9 - d.textlength(str(n), font=font(SANS_B, 10)) / 2, yy + 5), str(n), font=font(SANS_B, 10), fill=WHITE)
        d.text((x + 24, yy), place, font=font(SANS_B, 10), fill=RED)
        text_block(d, (x + 24, yy + 13), head, font(SANS_B, 11), INK, cw - 24, 12.5, 2)
        text_block(d, (x + 24, yy + 27), body, font(SANS, 9.5), (58, 56, 50), cw - 24, 11, 2)
    return y + rows * rh


def footer(d, y):
    d.line([(28, y), (W - 28, y)], fill=LINE, width=1)
    d.text((28, y + 4), TALLY, font=font(SANS_B, 12), fill=NAVY)
    legend = "CLAIM = unverified · TODAY = scheduled Friday"
    d.text((W - 28 - d.textlength(legend, font=font(SANS, 9.5)), y + 5), legend, font=font(SANS, 9.5), fill=GREY)
    text_block(d, (28, y + 20), DATE_CHECK, font(SANS, 9.5), GREY, W - 56, 11.5, 2)


def render_a(path):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    y = masthead(d) + 8
    hw = (W - 56 - 16) // 3
    for i, s in enumerate(HEROES):
        hero_card(d, 28 + i * (hw + 8), y, hw, 242, s, img)
    y += 242 + 6
    y = timeline(d, y) + 2
    cw = (W - 56 - 12) // 3
    for i, s in enumerate(CARDS):
        r, c = divmod(i, 3)
        small_card(d, 28 + c * (cw + 6), y + r * 92, cw, 86, s, img)
    y += 4 * 92 + 4
    y = briefs_block(d, y)
    footer(d, y + 2)
    img.save(path, optimize=True)
    return path


def render_b(path):
    """Equal-matrix variant: heroes, then all 24 other stories as equal cards."""
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    y = masthead(d) + 10
    hw = (W - 56 - 16) // 3
    for i, s in enumerate(HEROES):
        hero_card(d, 28 + i * (hw + 8), y, hw, 288, s, img)
    y += 288 + 8
    y = timeline(d, y) + 2
    rest = CARDS + [dict(n=n, place=p, tag="", scene="coin", head=h, body=b, src="", status="FRI") for n, p, h, b in BRIEFS]
    cw = (W - 56 - 30) // 6
    for i, s in enumerate(rest):
        r, c = divmod(i, 6)
        x, yy = 28 + c * (cw + 6), y + r * 92
        d.rounded_rectangle([x, yy, x + cw, yy + 86], 6, fill=WHITE, outline=LINE, width=1)
        d.ellipse([x + 6, yy + 6, x + 24, yy + 24], fill=RED)
        d.text((x + 15 - d.textlength(str(s["n"]), font=font(SANS_B, 10)) / 2, yy + 9), str(s["n"]), font=font(SANS_B, 10), fill=WHITE)
        d.text((x + 28, yy + 8), s["place"][:16], font=font(SANS_B, 8.5), fill=NAVY)
        if s["scene"] in SCENES and s["n"] <= 15:
            draw_scene(img, s["scene"], (x + 6, yy + 27, x + cw - 6, yy + 52))
            text_block(d, (x + 7, yy + 55), s["head"], font(SANS_B, 10), INK, cw - 14, 12, 2)
        else:
            text_block(d, (x + 7, yy + 28), s["head"], font(SANS_B, 10.5), INK, cw - 14, 12.5, 2)
            text_block(d, (x + 7, yy + 54), s["body"], font(SANS, 8.5), GREY, cw - 14, 10.5, 2)
    y += 4 * 92 + 6
    footer(d, y + 16)
    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    render_a(os.path.join(here, "entry.png"))
    render_a("/tmp/candidate_a.png")
    render_b("/tmp/candidate_b.png")
    print("rendered entry.png (candidate A) plus both candidates")
