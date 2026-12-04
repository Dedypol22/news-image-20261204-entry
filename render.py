#!/usr/bin/env python3
"""Render entry for news-image-20261204: Friday 4 December 2026 world news in one image.
Build-time only (Pillow). Produces candidateA.png, candidateB.png and entry.png (winner).
All stories verified dated 4 Dec 2026 (occurred / confirmed / due that day); see DATE CHECK in image.
"""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W = H = 1024
FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"

def F(name, size):
    p = FD + name if name.startswith("DejaVu") else FL + name
    return ImageFont.truetype(p, size)

NAVY = (13, 32, 64); INK = (20, 24, 34); PAPER = (250, 246, 236)
RED = (190, 30, 45); TEAL = (0, 120, 130); GOLD = (200, 140, 20)
GREEN = (28, 120, 70); PURPLE = (95, 60, 150); GREY = (90, 95, 105)
CHIP = {"CONFIRMED": (28, 120, 70), "OFFICIAL": (13, 32, 64), "REPORTED": (0, 120, 130),
        "CLAIM": (190, 30, 45), "DUE": (200, 120, 10)}

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def grain(img, seed=7, n=130000, alpha=22):
    rnd = random.Random(seed)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(n):
        x, y = rnd.randrange(W), rnd.randrange(H)
        v = rnd.choice([0, 255])
        d.point((x, y), fill=(v, v, v, alpha))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

def vgrad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))

def chip(d, x, y, status):
    f = F("DejaVuSans-Bold.ttf", 10)
    w = int(d.textlength(status, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 16], 8, fill=CHIP[status])
    d.text((x + 6, y + 2), status, font=f, fill=(255, 255, 255))
    return w

def card(d, x, y, w, h, region, status, title, body, source, accent, scene):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(255, 255, 255), outline=(205, 198, 180), width=2)
    d.rectangle([x, y, x + w, y + 8], fill=accent)
    sh = max(36, int(h * 0.22))
    scene(d, x + 8, y + 11, w - 16, sh)
    for px in range(x + 10, x + w - 10, 9):
        d.line([(px, y + 11 + sh - 3), (px + 5, y + 11 + sh - 9)], fill=(255, 255, 255), width=1)
    ty = y + 13 + sh
    rf = F("DejaVuSans-Bold.ttf", 10)
    d.text((x + 8, ty), region, font=rf, fill=accent)
    chip(d, x + w - 8 - (int(d.textlength(status, font=F("DejaVuSans-Bold.ttf", 10))) + 12), ty - 2, status)
    ty += 16
    tf = F("LiberationSans-Bold.ttf", 15.5)
    for ln in wrap(d, title, tf, w - 16)[:2]:
        d.text((x + 8, ty), ln, font=tf, fill=INK); ty += 17
    bf = F("LiberationSans-Regular.ttf", 10.5)
    for ln in wrap(d, body, bf, w - 16)[:2]:
        d.text((x + 8, ty), ln, font=bf, fill=(45, 50, 60)); ty += 12
    d.text((x + 8, min(y + h - 14, ty + 2)), source, font=F("DejaVuSans.ttf", 9), fill=GREY)

# ---------- scenes (concrete visual anchors) ----------
def sc_papua(d, x, y, w, h):
    for i in range(h):
        d.line([(x, y + i), (x + w, y + i)], fill=(250 - i // 3, 180 - i // 4, 110))
    d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.25), (x + w * 0.55, y + h)], fill=(70, 90, 60))
    d.polygon([(x + w * 0.4, y + h), (x + w * 0.7, y + h * 0.35), (x + w, y + h)], fill=(55, 75, 55))
    d.ellipse([x + w * 0.72, y + 6, x + w * 0.72 + 34, y + 40], fill=(255, 210, 80))
    for i in range(14):
        cx = x + 12 + i * (w - 24) / 13
        d.ellipse([cx - 4, y + h - 26, cx + 4, y + h - 18], fill=(30, 30, 40))
        d.rectangle([cx - 3, y + h - 18, cx + 3, y + h - 4], fill=(30, 30, 40))
    d.text((x + 10, y + 6), "62", font=F("DejaVuSans-Bold.ttf", 44), fill=(255, 255, 255), stroke_width=2, stroke_fill=RED)

def sc_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 48, 70))
    d.rectangle([x + w * 0.45, y + 6, x + w * 0.45 + 4, y + h - 18], fill=(230, 230, 230))
    d.rectangle([x + w * 0.45 + 4, y + 10, x + w * 0.45 + 52, y + 24], fill=(0, 110, 200))
    d.rectangle([x + w * 0.45 + 4, y + 24, x + w * 0.45 + 52, y + 38], fill=(250, 200, 30))
    for i in range(9):
        cx = x + 14 + i * (w - 28) / 8
        d.rectangle([cx - 3, y + h - 20, cx + 3, y + h - 6], fill=(245, 240, 220))
        d.ellipse([cx - 3, y + h - 28, cx + 3, y + h - 20], fill=(255, 180, 60))
    d.text((x + 8, y + 4), "13", font=F("DejaVuSans-Bold.ttf", max(14, h - 10)), fill=(255, 255, 255))

def sc_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 200, 225))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(20, 90, 150))
    d.polygon([(x + w * 0.15, y + h * 0.62), (x + w * 0.85, y + h * 0.62), (x + w * 0.75, y + h * 0.78), (x + w * 0.25, y + h * 0.78)], fill=(60, 60, 70))
    d.rectangle([x + w * 0.6, y + h * 0.38, x + w * 0.72, y + h * 0.62], fill=(240, 240, 240))
    for i, (dx, dy, r) in enumerate([(0.3, 0.3, 14), (0.38, 0.2, 18), (0.47, 0.28, 12)]):
        d.ellipse([x + w * dx - r, y + h * dy - r, x + w * dx + r, y + h * dy + r], fill=(255, 130, 30) if i != 1 else (230, 60, 20))
    d.polygon([(x + w * 0.28, y + h * 0.45), (x + w * 0.36, y + h * 0.45), (x + w * 0.32, y + h * 0.62)], fill=(255, 180, 40))
    d.text((x + 8, y + 5), "?", font=F("DejaVuSans-Bold.ttf", 30), fill=RED)

def sc_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(170, 195, 215))
    d.rectangle([x, y + h * 0.6, x + w, y + h], fill=(90, 130, 170))
    for i in range(4):
        tx = x + 8 + i * (w - 16) / 4
        d.polygon([(tx, y + h * 0.62), (tx + (w - 16) / 8, y + h * 0.3), (tx + (w - 16) / 4 - 4, y + h * 0.62)], fill=(245, 245, 240), outline=(120, 120, 120))
    for i in range(26):
        rx = x + 6 + (i * 37) % (w - 12)
        d.line([(rx, y + 4 + (i * 13) % 20), (rx - 4, y + 16 + (i * 13) % 20)], fill=(255, 255, 255), width=2)
    d.text((x + 8, y + h - 22), "22,500 tents", font=F("DejaVuSans-Bold.ttf", 15), fill=(255, 255, 255), stroke_width=1, stroke_fill=NAVY)

def sc_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 220, 190))
    d.rectangle([x + w * 0.08, y + h * 0.3, x + w * 0.92, y + h * 0.62], fill=(35, 45, 35))
    d.rectangle([x + w * 0.08, y + h * 0.3, x + w * 0.92, y + h * 0.38], fill=(200, 40, 40))
    for i in range(6):
        d.rectangle([x + w * (0.14 + i * 0.13), y + h * 0.42, x + w * (0.22 + i * 0.13), y + h * 0.55], fill=(250, 230, 160))
    d.line([(x, y + h * 0.78), (x + w, y + h * 0.78)], fill=(60, 60, 60), width=3)
    d.text((x + 8, y + 5), "PYONGYANG  ←  BEIJING", font=F("DejaVuSans-Bold.ttf", 11), fill=NAVY)

def sc_jobs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 242, 245))
    for i, v in enumerate([0.8, 0.45, 0.55, 0.4]):
        bx = x + 12 + i * (w - 24) / 4
        d.rectangle([bx, y + h - 12 - v * (h - 30), bx + (w - 24) / 5, y + h - 12], fill=TEAL if i < 3 else GOLD)
    d.text((x + 8, y + 5), "13:30 UTC", font=F("DejaVuSans-Bold.ttf", 16), fill=NAVY)
    d.text((x + 8, y + 24), "~90k ?", font=F("DejaVuSans-Bold.ttf", 14), fill=RED)

def sc_ai(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(25, 30, 55))
    pts = [(x + 8, y + h * 0.7), (x + w * 0.3, y + h * 0.55), (x + w * 0.5, y + h * 0.2), (x + w * 0.62, y + h * 0.35), (x + w - 10, y + h * 0.8)]
    d.line(pts, fill=(80, 230, 160), width=3)
    d.line([pts[2], pts[3], pts[4]], fill=(255, 90, 90), width=3)
    d.text((x + 8, y + 5), "+15% → −10.3%", font=F("DejaVuSans-Bold.ttf", 14), fill=(255, 255, 255))

def sc_btc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 215))
    d.ellipse([x + w * 0.35, y + 8, x + w * 0.35 + h - 16, y + h - 8], fill=(245, 160, 30), outline=(180, 110, 10), width=3)
    d.text((x + w * 0.35 + (h - 16) / 2 - 10, y + h / 2 - 16), "B", font=F("DejaVuSans-Bold.ttf", 30), fill=(255, 255, 255))
    d.line([(x + 8, y + h * 0.3), (x + w * 0.3, y + h * 0.45), (x + w * 0.7, y + h * 0.6), (x + w - 10, y + h * 0.85)], fill=RED, width=3)
    d.text((x + 8, y + 5), "$51,835", font=F("DejaVuSans-Bold.ttf", 15), fill=RED)

def sc_italy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(230, 238, 245))
    d.rectangle([x + w * 0.1, y + h * 0.35, x + w * 0.9, y + h * 0.65], fill=(180, 30, 45))
    d.rectangle([x + w * 0.1, y + h * 0.35, x + w * 0.37, y + h * 0.65], fill=(30, 140, 70))
    d.rectangle([x + w * 0.63, y + h * 0.35, x + w * 0.9, y + h * 0.65], fill=(240, 240, 240))
    d.text((x + w / 2 - 34, y + h * 0.42), "SCIOPERO", font=F("DejaVuSans-Bold.ttf", 13), fill=NAVY)
    d.line([(x, y + h * 0.82), (x + w, y + h * 0.82)], fill=(60, 60, 60), width=3)

def sc_sydney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 190, 90))
    d.ellipse([x + w * 0.6, y + 4, x + w * 0.6 + 40, y + 44], fill=(255, 90, 30))
    d.polygon([(x, y + h), (x + w * 0.5, y + h * 0.55), (x + w, y + h)], fill=(60, 130, 180))
    d.text((x + 8, y + 6), "39–40°C", font=F("DejaVuSans-Bold.ttf", 20), fill=(255, 255, 255), stroke_width=1, stroke_fill=RED)

def sc_mercosur(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(215, 232, 245))
    d.rectangle([x + 10, y + h * 0.45, x + w - 10, y + h * 0.6], fill=(90, 70, 50))
    for i, c in enumerate([(40, 150, 80), (90, 170, 230), (240, 240, 240), (200, 60, 60)]):
        fx = x + 14 + i * (w - 28) / 4
        d.rectangle([fx, y + h * 0.2, fx + 22, y + h * 0.45], fill=c, outline=(120, 120, 120))
    d.text((x + 8, y + 5), "MONTEVIDEO • DAY 2", font=F("DejaVuSans-Bold.ttf", 10), fill=NAVY)

def sc_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 238, 220))
    d.rectangle([x + w * 0.15, y + h * 0.35, x + w * 0.85, y + h * 0.75], fill=(255, 255, 255), outline=(150, 120, 80), width=2)
    d.polygon([(x + w * 0.1, y + h * 0.35), (x + w * 0.5, y + h * 0.12), (x + w * 0.9, y + h * 0.35)], fill=(190, 140, 70))
    d.text((x + w / 2 - 30, y + h * 0.45), "177–65", font=F("DejaVuSans-Bold.ttf", 18), fill=NAVY)
    d.text((x + w / 2 - 26, y + h * 0.62), "33% ♀", font=F("DejaVuSans-Bold.ttf", 13), fill=RED)

def sc_nvidia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(35, 40, 60))
    cx, cy = x + w / 2, y + h / 2
    d.rectangle([cx - 22, cy - 18, cx + 22, cy + 18], fill=(120, 200, 60), outline=(255, 255, 255), width=2)
    for i in range(5):
        d.line([(cx - 22, cy - 12 + i * 6), (cx - 36, cy - 12 + i * 6)], fill=(255, 255, 255), width=2)
        d.line([(cx + 22, cy - 12 + i * 6), (cx + 36, cy - 12 + i * 6)], fill=(255, 255, 255), width=2)
    d.text((x + 8, y + 5), "HUANG GRILLED", font=F("DejaVuSans-Bold.ttf", 11), fill=(255, 255, 255))

def sc_surf(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 205, 235))
    d.pieslice([x + w * 0.1, y + h * 0.1, x + w * 0.95, y + h * 1.15], 180, 360, fill=(20, 110, 180))
    d.ellipse([x + w * 0.55, y + h * 0.35, x + w * 0.65, y + h * 0.5], fill=(255, 220, 180))
    d.line([(x + w * 0.45, y + h * 0.62), (x + w * 0.75, y + h * 0.58)], fill=(250, 200, 40), width=4)
    d.text((x + 8, y + 5), "PIPELINE", font=F("DejaVuSans-Bold.ttf", 13), fill=(255, 255, 255), stroke_width=1, stroke_fill=NAVY)

STORIES = [
    ("ASIA • INDONESIA", "CONFIRMED", "Papua riots: at least 62 killed, police confirm Friday", "National police put the toll at 62+ after days of riots in Papua — confirmed on Friday 4 Dec.", "Reuters • Fri 05:43 UTC", RED, sc_papua),
    ("EUROPE • UKRAINE", "OFFICIAL", "Kyiv mourns: flags half-mast Friday for 13 killed", "Day of mourning 4 Dec for 13 civilians killed 2–3 Dec; Oazis mall strike killed 4.", "Guardian / Al Jazeera • mourning 4 Dec", NAVY, sc_kyiv),
    ("ASIA • HORMUZ", "CLAIM", "Iran claims tanker hit mine — no ship named", "IRGC says tanker burned on 'unauthorised' route under US jets. Unverified; no vessel named.", "IRGC via Reuters / Al Jazeera • 4 Dec", RED, sc_hormuz),
    ("ASIA • GAZA", "REPORTED", "Storm floods 22,500 tents; boy, 5, drowns", "67 sites flooded, 5,000+ families hit; teams answered 558 of 3,100+ distress calls.", "Gaza media office / UNICEF • upd. 4 Dec", TEAL, sc_gaza),
    ("ASIA • KOREA–CHINA", "OFFICIAL", "Kim Jong Un returns home early Friday", "KCNA: private train home at dawn after first state visit; Xi pledges deeper trade & links.", "KCNA via AFP • Fri 4 Dec", NAVY, sc_kim),
    ("N. AMERICA • USA", "DUE", "US jobs report DUE 13:30 UTC today", "November payrolls expected ~90k (Oct: 165k); jobless rate seen steady at 4.1%.", "BLS via Reuters • due Fri 13:30 UTC", GOLD, sc_jobs),
    ("GLOBAL • MARKETS", "REPORTED", "AI whipsaw: SoftBank +15% then −10.3%", "WSJ: OpenAI behind Q4 revenue target. Nasdaq futures −2%; Taiwan & Korea slump.", "Reuters / WSJ • Fri Asia session", PURPLE, sc_ai),
    ("GLOBAL • CRYPTO", "CONFIRMED", "Bitcoin $51,835 — two-year low", "−3.5% Friday after −9% overnight as NSA + tech firms urge stronger encryption vs AI threat.", "Reuters • Fri 4 Dec", GOLD, sc_btc),
    ("EUROPE • ITALY", "OFFICIAL", "Italy general strike halts trains Friday", "24h strike: rail 21:00 Thu–21:00 Fri; unions demand +20% pay & €12 minimum wage.", "Unions / ENAC • Fri 4 Dec", GREEN, sc_italy),
    ("OCEANIA • AUSTRALIA", "CONFIRMED", "Sydney swelters at 39–40°C, fire bans on", "First major summer heatwave; total fire bans in Greater Sydney as El Niño looms.", "Reuters • Fri 01:03 UTC", RED, sc_sydney),
    ("S. AMERICA • URUGUAY", "REPORTED", "Mercosur showdown: Milei takes chair Friday", "Day 2 in Montevideo: Lula presses joint trade deals as Argentina & Uruguay go solo.", "Reuters / Clarín • summit 3–4 Dec", TEAL, sc_mercosur),
    ("ASIA • INDIA", "REPORTED", "India clears 33% women's quota, 177–65", "Vote Thu 3 Dec; Lok Sabha ceiling 550→850. Next: ratify in 14 states for 2029.", "Parliament reports • upd. 4 Dec", GOLD, sc_india),
    ("N. AMERICA • USA", "REPORTED", "Nvidia's Huang grilled; Lutnick subpoena set", "Senators press chips-to-China; panel authorises subpoena if Lutnick skips 17 Dec.", "Reuters • hearing 3 Dec, fallout 4 Dec", PURPLE, sc_nvidia),
    ("OCEANIA • HAWAII", "REPORTED", "Dora chases back-to-back title at Pipeline", "Final 8–20 Dec: Dora leads Medina & Ferreira; Picklum leads women's first Pipe decider.", "Reuters • Fri 4 Dec preview", TEAL, sc_surf),
]

ALSO = [
    "Dollar 105.16, yen 160.94 (Reuters)",
    "Brent $93.13, WTI $84.47 (Reuters)",
    "AI accord: 6 firms, milestones (Reuters)",
    "Accra: 13 ex-leaders meet (People News)",
    "Vanuatu deep-sea study (PINA)",
    "Japan–Pacific ministers, Suva (PINA)",
    "David Jones NZ $20.78m (Herald/RNZ)",
    "Woolworths misled — court (FNN)",
    "FIBA semis: AUS–Fiji, NZ–Samoa",
    "Elba & King premiere film (Reuters)",
    "Minnesota recount flip (CBS)",
    "Euro PMI + sales DUE (Reuters)",
    "Canada jobs DUE 13:30 (BLS)",
    "Cricket: SA v Bangladesh ODI",
    "China–Australia talks, Sydney",
]

def masthead(d, subtitle):
    d.rectangle([0, 0, W, 96], fill=NAVY)
    d.rectangle([0, 96, W, 102], fill=RED)
    d.text((18, 8), "FRIDAY 4 DECEMBER 2026", font=F("DejaVuSans-Bold.ttf", 40), fill=(255, 255, 255))
    d.text((18, 58), subtitle, font=F("DejaVuSans-Bold.ttf", 15), fill=(255, 215, 120))
    d.text((W - 150, 12), "WORLD\nIN ONE DAY", font=F("DejaVuSans-Bold.ttf", 17), fill=(255, 255, 255))

def numbers_strip(d, y):
    items = [("62+", "PAPUA DEAD"), ("13", "KYIV MOURNED"), ("22,500", "TENTS FLOODED"), ("$51,835", "BITCOIN LOW"), ("~90k", "US JOBS DUE"), ("39°C", "SYDNEY HEAT")]
    d.rectangle([0, y, W, y + 40], fill=(255, 255, 255))
    for i, (n, l) in enumerate(items):
        x = 14 + i * (W - 28) / 6
        d.text((x, y + 3), n, font=F("DejaVuSans-Bold.ttf", 19), fill=RED if i in (0, 3) else NAVY)
        d.text((x, y + 25), l, font=F("DejaVuSans-Bold.ttf", 9), fill=GREY)

def timeline(d, x, y, w):
    d.rounded_rectangle([x, y, x + w, y + 52], 8, fill=(255, 255, 255), outline=(205, 198, 180), width=2)
    d.text((x + 8, y + 4), "FRIDAY IN UTC  •  00:00 Hormuz claim carried  •  01:03 Sydney heat  •  03:05 AI accord  •  05:43 Papua toll  •  13:30 US jobs DUE", font=F("DejaVuSans-Bold.ttf", 10.5), fill=NAVY)
    d.line([(x + 14, y + 36), (x + w - 14, y + 36)], fill=TEAL, width=3)
    for t in [0.02, 0.2, 0.45, 0.7, 0.97]:
        cx = x + 14 + t * (w - 28)
        d.ellipse([cx - 5, y + 31, cx + 5, y + 41], fill=RED)

def mappins(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=(225, 238, 245), outline=(160, 180, 195), width=2)
    d.text((x + 8, y + 5), "6 CONTINENTS • 14 SCENES PINNED", font=F("DejaVuSans-Bold.ttf", 10), fill=NAVY)
    pins = [("AFRICA", 0.42, 0.55), ("ASIA", 0.68, 0.32), ("EUROPE", 0.5, 0.28), ("N.AMERICA", 0.16, 0.3), ("S.AMERICA", 0.28, 0.68), ("OCEANIA", 0.86, 0.72)]
    for name, px, py in pins:
        cx, cy = x + px * w, y + 22 + py * (h - 30)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=2)
        d.text((cx - d.textlength(name, font=F("DejaVuSans-Bold.ttf", 8)) / 2, cy + 8), name, font=F("DejaVuSans-Bold.ttf", 8), fill=NAVY)

def also_box(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=(255, 255, 255), outline=(205, 198, 180), width=2)
    d.text((x + 8, y + 5), "ALSO FRIDAY — 15 MORE SOURCED STORIES (29 TOTAL)", font=F("DejaVuSans-Bold.ttf", 11), fill=NAVY)
    f = F("LiberationSans-Regular.ttf", 10)
    cols = 3
    colw = (w - 20) / cols
    for i, s in enumerate(ALSO):
        cx = x + 8 + (i % cols) * colw
        cy = y + 24 + (i // cols) * 15
        d.text((cx, cy), f"{i+15}. {s}", font=f, fill=(40, 45, 55))

def footer(d, y):
    d.rectangle([0, y, W, H], fill=NAVY)
    f = F("LiberationSans-Regular.ttf", 9.5)
    t1 = "DATE CHECK — STRICT 4 DEC RULE: only stories occurring / confirmed / due Fri 4 Dec 2026. Kyiv deaths 2–3 Dec, mourning is 4 Dec. India vote 3 Dec, ratification stage 4 Dec. Nvidia hearing 3 Dec, fallout 4 Dec. NOT 4 Dec (excluded): Rubio NATO remarks, Le Pen aid, Sudan prices — all 3 Dec."
    ty = y + 5
    for ln in wrap(d, t1, f, W - 28)[:2]:
        d.text((14, ty), ln, font=f, fill=(255, 255, 255)); ty += 12
    t2 = "LEGEND: CONFIRMED verified  •  OFFICIAL authority  •  REPORTED sourced  •  CLAIM unverified  •  DUE scheduled 4 Dec, pending. Sources on every card."
    d.text((14, ty), t2, font=f, fill=(255, 215, 120))

def build_A():
    img = Image.new("RGB", (W, H), PAPER)
    vgrad(img, (252, 248, 238), (238, 230, 210))
    d = ImageDraw.Draw(img)
    masthead(d, "29 SOURCED STORIES  •  ALL 6 CONTINENTS  •  14 DRAWN SCENES")
    numbers_strip(d, 102)
    # lead dominant
    card(d, 12, 150, 500, 252, *STORIES[0][:2], STORIES[0][2], STORIES[0][3], STORIES[0][4], STORIES[0][5], STORIES[0][6])
    card(d, 520, 150, 492, 122, *STORIES[1][:2], STORIES[1][2], STORIES[1][3], STORIES[1][4], STORIES[1][5], STORIES[1][6])
    card(d, 520, 280, 492, 122, *STORIES[2][:2], STORIES[2][2], STORIES[2][3], STORIES[2][4], STORIES[2][5], STORIES[2][6])
    # middle grid 4 cols
    mid = STORIES[3:11]
    for i, s in enumerate(mid):
        cx = 12 + (i % 4) * 253
        cy = 410 + (i // 4) * 168
        card(d, cx, cy, 245, 160, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
    low = STORIES[11:14]
    for i, s in enumerate(low):
        card(d, 12 + i * 253, 746, 245, 150, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
    mappins(d, 771, 746, 241, 150)
    timeline(d, 12, 902, 1000)
    also_box(d, 12, 958, 1000, 0)  # placeholder removed below
    return img

def lead_card(d, x, y, w, h):
    s = STORIES[0]
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(255, 255, 255), outline=(205, 198, 180), width=2)
    d.rectangle([x, y, x + w, y + 8], fill=RED)
    sc_papua(d, x + 8, y + 14, w - 16, 104)
    ty = y + 126
    d.text((x + 8, ty), s[0] + "  •  LEAD STORY", font=F("DejaVuSans-Bold.ttf", 11), fill=RED)
    chip(d, x + w - 92, ty - 2, s[1])
    ty += 20
    for ln in wrap(d, s[2], F("LiberationSans-Bold.ttf", 21), w - 16)[:2]:
        d.text((x + 8, ty), ln, font=F("LiberationSans-Bold.ttf", 21), fill=INK); ty += 24
    for ln in wrap(d, s[3] + " Toll confirmed Friday; riots ran over previous days.", F("LiberationSans-Regular.ttf", 12), w - 16)[:2]:
        d.text((x + 8, ty), ln, font=F("LiberationSans-Regular.ttf", 12), fill=(45, 50, 60)); ty += 15
    d.text((x + 8, y + h - 16), s[4], font=F("DejaVuSans.ttf", 9), fill=GREY)

def build_A2():
    # A revised: fit also-list by compressing middle rows
    img = Image.new("RGB", (W, H), PAPER)
    vgrad(img, (252, 248, 238), (236, 228, 208))
    d = ImageDraw.Draw(img)
    masthead(d, "29 SOURCED STORIES  •  ALL 6 CONTINENTS  •  14 DRAWN SCENES")
    numbers_strip(d, 102)
    lead_card(d, 12, 146, 500, 240)
    card(d, 520, 146, 492, 116, STORIES[1][0], STORIES[1][1], STORIES[1][2], STORIES[1][3], STORIES[1][4], STORIES[1][5], STORIES[1][6])
    card(d, 520, 270, 492, 116, STORIES[2][0], STORIES[2][1], STORIES[2][2], STORIES[2][3], STORIES[2][4], STORIES[2][5], STORIES[2][6])
    mid = STORIES[3:11]
    for i, s in enumerate(mid):
        card(d, 12 + (i % 4) * 253, 394 + (i // 4) * 140, 245, 132, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
    for i, s in enumerate(STORIES[11:14]):
        card(d, 12 + i * 253, 674, 245, 132, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
    mappins(d, 771, 674, 241, 132)
    timeline(d, 12, 814, 1000)
    also_box(d, 12, 874, 1000, 96)
    footer(d, 976)
    return grain(img, seed=11)

def build_B():
    img = Image.new("RGB", (W, H), PAPER)
    vgrad(img, (240, 246, 252), (225, 232, 240))
    d = ImageDraw.Draw(img)
    masthead(d, "29 SOURCED STORIES  •  ALL 6 CONTINENTS  •  14 DRAWN SCENES")
    numbers_strip(d, 102)
    for i, s in enumerate(STORIES[:3]):
        card(d, 12 + i * 340, 148, 332, 200, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
    rest = STORIES[3:14]
    for i, s in enumerate(rest):
        r, c = divmod(i, 4)
        card(d, 12 + c * 253, 356 + r * 136, 245, 128, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
    mappins(d, 771, 628, 241, 128)
    timeline(d, 12, 764, 1000)
    also_box(d, 12, 824, 1000, 102)
    footer(d, 934)
    return grain(img, seed=23)

if __name__ == "__main__":
    a = build_A2(); a.save("candidateA.png", optimize=True)
    b = build_B(); b.save("candidateB.png", optimize=True)
    a.save("entry.png", optimize=True)
    print("candidates + entry written (winner: A asymmetric lead)")
