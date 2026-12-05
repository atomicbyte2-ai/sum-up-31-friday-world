#!/usr/bin/env python3
"""Render the Sum Up 31 news image: Friday 4 December 2026, 1024x1024 PNG.

Deterministic: no random, no network, no timestamps in the output.
Run:  python3 render.py   -> writes entry.png next to this file.
All facts come from ../facts.md (4 Dec 2026 UTC). Drawn scenes, not photos.
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (247, 241, 227)
NAVY = (20, 33, 61)
NAVY2 = (30, 46, 84)
INK = (26, 26, 26)
BODY = (64, 64, 64)
GREY = (96, 96, 96)
RED = (185, 28, 28)
GOLD = (214, 176, 58)
CARD_LINE = (203, 192, 172)
RULE = (226, 220, 206)

SLAB = os.path.join(HERE, "fonts", "RobotoSlab[wght].ttf")
INTER = os.path.join(HERE, "fonts", "Inter[opsz,wght].ttf")

_CACHE = {}


def _font(path, size, variation=None):
    key = (path, int(size * 2), variation)
    if key not in _CACHE:
        f = ImageFont.truetype(path, int(size))
        if variation:
            f.set_variation_by_name(variation)
        _CACHE[key] = f
    return _CACHE[key]


def slab(size, var="Bold"):
    return _font(SLAB, size, var)


def inter(size, var="Regular"):
    return _font(INTER, size, var)


REGIONS = {
    "Europe": (37, 99, 235),
    "E. Europe": (124, 58, 237),
    "Middle East": (180, 83, 9),
    "Africa": (220, 38, 38),
    "South Asia": (13, 148, 136),
    "East Asia": (190, 18, 60),
    "SE Asia": (101, 163, 13),
    "Oceania": (8, 145, 178),
    "N. America": (21, 128, 61),
    "Latin Am.": (219, 39, 119),
    "Global": (71, 85, 105),
}
CERT = {"OFFICIAL": (21, 128, 61), "CONFIRMED": (29, 78, 216),
        "REPORTED": (180, 83, 9), "CLAIM": (220, 38, 38)}
CERT_DESC = {"OFFICIAL": "an authority's own word or count",
             "CONFIRMED": "2+ outlets", "REPORTED": "one outlet",
             "CLAIM": "one side's word, unverified"}

# ------------------------------------------------------------------- data
# n, place, field, region, cert, headline, body, why (leads only), src,
# chip, lat, lon, scene
CARDS = [
    dict(n=1, place="KHASAB", field="CONFLICT/ENERGY", region="Middle East",
         cert="CLAIM",
         headline="Iran says three tankers hit Hormuz mines",
         body="IRGC claims three tankers struck mines overnight; no ships named.",
         why="Threatens world's key oil chokepoint",
         src="Reuters \u00b7 OilPrice", chip="3 TANKERS HIT",
         lat=26.18, lon=56.25, scene="tanker"),
    dict(n=2, place="NEW YORK", field="MARKETS/CRYPTO", region="Global",
         cert="CONFIRMED",
         headline="Bitcoin crashes below $50,000",
         body="Bitcoin fell to $48,239 on quantum fears after record $4bn realised losses.",
         why="Crypto winter deepens fast",
         src="Motley Fool \u00b7 CoinGecko", chip="BTC $48,239",
         lat=40.71, lon=-74.01, scene="bitcoin"),
    dict(n=3, place="DZERZHINSK", field="WAR", region="E. Europe",
         cert="CONFIRMED",
         headline="Ukraine hits Russia's biggest explosives plant",
         body="Drones struck Sverdlov plant, sole maker of octogen and hexogen explosives.",
         why="Degrades Russian missile production",
         src="Reuters \u00b7 Ukrainian General Staff", chip="SVERDLOV PLANT HIT",
         lat=56.24, lon=43.45, scene="drones"),
    dict(n=4, place="KYIV", field="WAR", region="E. Europe",
         cert="CONFIRMED",
         headline="Russian strikes kill eight across Ukraine",
         body="Eight killed in Kyiv and Zaporizhzhia; mall badly damaged.",
         src="AFP \u00b7 SANA", chip="8 KILLED",
         lat=50.45, lon=30.52, scene="strikes"),
    dict(n=5, place="GAZA CITY", field="DISASTER/AID", region="Middle East",
         cert="OFFICIAL",
         headline="Gaza floods drown tents, UN urges aid",
         body="Floods hit 67 sites and 5,000 families; 22,500 tents damaged.",
         src="UN \u00b7 Al Jazeera", chip="22,500 TENTS FLOODED",
         lat=31.50, lon=34.47, scene="flood"),
    dict(n=6, place="KINSHASA", field="HEALTH", region="Africa",
         cert="OFFICIAL",
         headline="Congo Ebola deaths reach 6,162",
         body="Cases top 12,484; fatality rate 49.4% in worst outbreak ever.",
         src="DRC Ministry \u00b7 ECDC", chip="6,162 DEAD",
         lat=-4.32, lon=15.31, scene="globe"),
    dict(n=7, place="JAYAPURA", field="CONFLICT", region="SE Asia",
         cert="OFFICIAL",
         headline="Papua unrest death toll rises to 64",
         body="62 killed in Papua, two in Kendari; 69 injured, thousands displaced.",
         src="Indonesian Police \u00b7 AP", chip="64 DEAD",
         lat=-2.53, lon=140.72, scene="unrest"),
    dict(n=8, place="WASHINGTON", field="ECONOMY", region="N. America",
         cert="OFFICIAL",
         headline="US economy lost 6,000 jobs in November",
         body="Payrolls fell 6,000 vs 90,000 expected; jobless edged to 4.0%.",
         src="BLS \u00b7 XTB", chip="\u22126,000 JOBS",
         lat=38.91, lon=-77.04, scene="jobs"),
    dict(n=9, place="WASHINGTON", field="TECH/POLITICS", region="N. America",
         cert="CONFIRMED",
         headline="Trump defends Nvidia chief after Senate grilling",
         body="Trump backed Jensen Huang; Nvidia fell ~8% after delayed 10-Q.",
         src="Reuters \u00b7 Stocktwits", chip="NVDA \u22128%",
         lat=38.91, lon=-77.04, scene="chip"),
    dict(n=10, place="SAROV", field="WAR/SECURITY", region="Europe",
         cert="CONFIRMED",
         headline="Blast kills five at Russian nuclear centre",
         body="Gunpowder blast killed five staff; radiation levels normal.",
         src="Reuters \u00b7 TASS", chip="5 DEAD",
         lat=54.93, lon=43.33, scene="blast"),
    dict(n=11, place="SAN FRANCISCO", field="TECH/MARKETS", region="N. America",
         cert="REPORTED",
         headline="OpenAI revenue misses internal targets",
         body="OpenAI ended November near $50bn revenue, ~20% below target.",
         src="WSJ \u00b7 FXStreet", chip="~20% BELOW TARGET",
         lat=37.77, lon=-122.42, scene="ai"),
    dict(n=12, place="KYIV", field="HUMAN RIGHTS", region="E. Europe",
         cert="CONFIRMED",
         headline="Russia deported 38,601 Ukrainian children",
         body="Yale lab: up to 38,601 children moved or deported since 2022.",
         src="Yale HRL \u00b7 ISW", chip="38,601 CHILDREN",
         lat=50.45, lon=30.52, scene="bus"),
    dict(n=13, place="SYDNEY", field="CLIMATE", region="Oceania",
         cert="CONFIRMED",
         headline="Sydney swelters at 40\u00b0C in heatwave",
         body="Heatwave hit 40\u00b0C; fire bans and cooling hubs opened.",
         src="Reuters \u00b7 BoM", chip="40\u00b0C",
         lat=-33.87, lon=151.21, scene="heat"),
]

# num, city, text, region, field
ALSO = [
    (14, "Paris", "fake Macron transcript row", "Europe", "POLITICS/SECURITY"),
    (15, "Brussels", "\u20ac1.79bn more for Ukraine", "Europe", "DIPLOMACY/ECONOMY"),
    (16, "Paris", "poverty hits 20-year high", "Europe", "ECONOMY/SOCIETY"),
    (17, "Moscow", "claims 332 drones downed", "E. Europe", "WAR"),
    (18, "London", "oil slides to $92.10", "Middle East", "MARKETS/ENERGY"),
    (19, "New York", "Gaza force deal signed", "Middle East", "DIPLOMACY"),
    (20, "Jerusalem", "Eisenkot vows new govt", "Middle East", "POLITICS"),
    (21, "Beirut", "Hezbollah protests wound 5", "Middle East", "POLITICS/UNREST"),
    (22, "Fizi", "drone strikes kill 12 civilians", "Africa", "WAR"),
    (23, "Dakar", "boat tragedy kills 100+", "Africa", "MIGRATION/DISASTER"),
    (24, "Cape Town", "122 bodies in fraud probe", "Africa", "JUSTICE/CRIME"),
    (25, "New Delhi", "Tejas jets offered to Manila", "South Asia", "DEFENCE/DIPLOMACY"),
    (26, "Mumbai", "repo rate hiked to 6.00%", "South Asia", "MARKETS/ECONOMY"),
    (27, "Seoul", "Yoon sentence cut to 23 years", "East Asia", "JUSTICE"),
    (28, "Manila", "US gives $126m aid deal", "East Asia", "DIPLOMACY/ECONOMY"),
    (29, "Pyongyang", "wage surge fuels inflation", "East Asia", "ECONOMY"),
    (30, "Manila", "Duterte testifies at trial", "SE Asia", "JUSTICE/POLITICS"),
    (31, "Jakarta", "weighs financial hub", "SE Asia", "ECONOMY"),
    (32, "Port Moresby", "Bougainville bid rejected", "Oceania", "POLITICS"),
    (33, "Sydney", "Woolworths breach hits 14m", "Oceania", "TECHNOLOGY/CYBER"),
    (34, "Washington", "Bolton jailed six months", "N. America", "JUSTICE"),
    (35, "Washington", "Democrats win 260th seat", "N. America", "POLITICS"),
    (36, "Ventura", "California storm kills 3", "N. America", "DISASTER"),
    (37, "Montevideo", "Mercosur split on trade", "Latin Am.", "ECONOMY/DIPLOMACY"),
    (38, "La Paz", "army deployed in diesel strike", "Latin Am.", "POLITICS/UNREST"),
    (39, "Geneva", "Sindarov leads Gukesh 5.5\u20133.5", "Global", "SPORT"),
]

TIMELINE = [
    ("04:21", "Oil slides to $92.10"),
    ("07:08", "Gaza floods alarm"),
    ("08:30", "Congo drone strikes"),
    ("09:07", "Papua toll rises to 64"),
    ("13:30", "US loses 6,000 jobs"),
    ("21:16", "Bitcoin below $50,000"),
]

NUMBERS = [
    ("38,601", "children deported by Russia since 2022"),
    ("6,162", "Ebola deaths in DR Congo"),
    ("$48,239", "Bitcoin as it fell below $50,000"),
    ("\u22126,000", "US jobs lost in November"),
    ("22,500", "Gaza tents flooded or damaged"),
]

REGION_COUNTS = [("EUROPE", 4), ("E. EUROPE", 4), ("MIDDLE EAST", 6),
                 ("AFRICA", 4), ("SOUTH ASIA", 2), ("EAST ASIA", 3),
                 ("SE ASIA", 3), ("OCEANIA", 3), ("N. AMERICA", 6),
                 ("LATIN AM.", 2), ("GLOBAL", 2)]


def count_fields():
    labels = {c["field"] for c in CARDS}
    labels |= {a[4] for a in ALSO}
    return len(labels)


# ------------------------------------------------------------------ helpers
def wrap(d, text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, max_size, min_size, maxw, max_lines, var="ExtraBold",
              path=SLAB):
    """Largest size in range whose wrap fits max_lines lines."""
    size = max_size
    while size > min_size:
        fnt = _font(path, size, var)
        if len(wrap(d, text, fnt, maxw)) <= max_lines:
            return fnt, wrap(d, text, fnt, maxw)
        size -= 0.5
    fnt = _font(path, min_size, var)
    lines = wrap(d, text, fnt, maxw)
    if len(lines) > max_lines:
        print(f"TRUNCATED: {text[:40]!r} -> {len(lines)} lines, keeping {max_lines}")
    return fnt, lines[:max_lines]


def shrink(d, text, size, maxw, var="Regular", path=INTER, floor=8):
    while size > floor and d.textlength(text, font=_font(path, size, var)) > maxw:
        size -= 0.5
    return _font(path, size, var)


def vgrad(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def pill(d, x, y, w, h, fill):
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)


def badge(d, x, y, n, color, r=12):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=color,
              outline=(255, 255, 255), width=2)
    t = str(n)
    fnt = inter(13 if n < 10 else 11, "Bold")
    tw = d.textlength(t, font=fnt)
    d.text((x + r - tw / 2, y + r - 7.5), t, font=fnt, fill=(255, 255, 255))


def fact_chip(d, x, y, text, fnt):
    w = d.textlength(text, font=fnt) + 12
    d.rounded_rectangle([x, y, x + w, y + 18], radius=4, fill=(18, 18, 18))
    d.text((x + 6, y + 3), text, font=fnt, fill=(255, 255, 255))
    return w

# ------------------------------------------------------------------- scenes
def scene_tanker(d, x, y, w, h):
    vgrad(d, x, y, w, h, (250, 186, 110), (214, 120, 60))
    d.ellipse([x + w - 52, y + 6, x + w - 22, y + 36], fill=(255, 226, 140))
    # distant tanker silhouette on the horizon
    d.rectangle([x + 8, y + h * 0.44, x + 66, y + h * 0.54], fill=(150, 90, 60))
    d.rectangle([x + 14, y + h * 0.38, x + 34, y + h * 0.44], fill=(150, 90, 60))
    # gulls
    for gx, gy in [(0.30, 0.12), (0.38, 0.08), (0.46, 0.14)]:
        d.arc([x + w * gx, y + h * gy, x + w * gx + 10, y + h * gy + 6],
              200, 340, fill=(80, 60, 40), width=2)
    # sea
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(24, 78, 122))
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.62 + 3], fill=(160, 200, 230))
    # tanker hull
    d.polygon([(x + 8, y + h * 0.52), (x + w - 8, y + h * 0.52),
               (x + w - 24, y + h * 0.76), (x + 24, y + h * 0.76)],
              fill=(120, 40, 30))
    for i, c in enumerate([(200, 60, 40), (40, 120, 180), (220, 160, 40)]):
        cx = x + 30 + i * 52
        d.rectangle([cx, y + h * 0.34, cx + 44, y + h * 0.52], fill=c)
    d.rectangle([x + w - 48, y + h * 0.28, x + w - 34, y + h * 0.52],
                fill=(240, 240, 240))
    # explosion flash above the deck
    d.ellipse([x + w * 0.52, y + 2, x + w * 0.52 + 30, y + 30], fill=(255, 200, 60))
    d.ellipse([x + w * 0.52 + 7, y + 9, x + w * 0.52 + 23, y + 23],
              fill=(255, 90, 30))
    # spiky mine in the water, bottom left
    mx, my = x + 26, y + h - 18
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 30, 30))
    for a in range(8):
        ang = a * math.pi / 4
        d.line([(mx + 7 * math.cos(ang), my + 7 * math.sin(ang)),
                (mx + 12 * math.cos(ang), my + 12 * math.sin(ang))],
               fill=(30, 30, 30), width=2)
    # smoke puffs
    for sx, sy, r in [(0.72, 0.10, 8), (0.80, 0.04, 6), (0.62, 0.14, 6)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                   y + h * sy + r], fill=(90, 90, 90))


def scene_bitcoin(d, x, y, w, h):
    vgrad(d, x, y, w, h, (26, 34, 64), (12, 18, 38))
    # falling candlesticks, left to right
    tops = [14, 20, 30, 38, 48, 58]
    for i, top in enumerate(tops):
        px = x + 14 + i * (w - 28) // 6
        col = (60, 200, 120) if i % 3 == 0 else (220, 70, 60)
        d.line([(px, y + top - 6), (px, y + top + 16)], fill=col, width=2)
        d.rectangle([px - 5, y + top, px + 5, y + top + 12], fill=col)
    # steep red down-line with arrowhead
    pts = [(x + 12, y + 12), (x + w * 0.38, y + 30),
           (x + w * 0.66, y + 46), (x + w - 16, y + h - 14)]
    d.line(pts, fill=(255, 70, 60), width=3)
    d.polygon([(x + w - 16, y + h - 14), (x + w - 30, y + h - 20),
               (x + w - 28, y + h - 6)], fill=(255, 70, 60))
    # gold coin, bottom right
    cx, cy, r = x + w - 34, y + h - 26, 15
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26),
              outline=(255, 220, 120), width=2)
    d.text((cx - 6, cy - 8), "B", font=inter(14, "Bold"), fill=(255, 255, 255))
    # dashed $50,000 floor line
    fy = y + h - 34
    for i in range(0, w - 60, 10):
        d.line([(x + 8 + i, fy), (x + 8 + i + 6, fy)], fill=(255, 210, 60), width=2)


def scene_drones(d, x, y, w, h):
    vgrad(d, x, y, w, h, (16, 22, 48), (34, 44, 86))
    for sx, sy in [(14, 10), (52, 6), (110, 12), (168, 8), (210, 16)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # plant: chimneys and sheds along the bottom
    for i, bh in enumerate([30, 48, 26, 40, 54, 32]):
        bx = x + 4 + i * (w // 6)
        d.rectangle([bx, y + h - bh, bx + w // 7, y + h], fill=(10, 14, 30))
        for wy in range(3):
            d.rectangle([bx + 3, y + h - bh + 5 + wy * 11,
                         bx + 8, y + h - bh + 10 + wy * 11],
                        fill=(255, 220, 90))
    # smoke from the tallest chimney
    for sx, sy, r in [(0.62, 0.10, 7), (0.68, 0.05, 5), (0.56, 0.14, 5)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                   y + h * sy + r], fill=(70, 70, 70))
    # pale moon, top right
    d.ellipse([x + w - 30, y + 4, x + w - 12, y + 22], fill=(240, 240, 220))
    # drones with red trails
    for i in range(4):
        dx = x + 30 + i * 46
        dy = y + 16 + (i % 2) * 12
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 255, 255))
        d.line([(dx, dy), (dx - 22, dy + 14)], fill=(255, 90, 60), width=2)
    # orange blast glow on the plant roof
    d.ellipse([x + w * 0.40, y + h * 0.55, x + w * 0.40 + 26, y + h * 0.55 + 26],
              fill=(255, 160, 40))
    d.ellipse([x + w * 0.40 + 6, y + h * 0.55 + 6, x + w * 0.40 + 20,
               y + h * 0.55 + 20], fill=(255, 230, 120))


def scene_strikes(d, x, y, w, h):
    vgrad(d, x, y, w, h, (250, 200, 130), (232, 150, 90))
    # rooftops
    for i, bh in enumerate([22, 30, 18, 26]):
        bx = x + 6 + i * (w // 4)
        d.rectangle([bx, y + h - bh, bx + w // 4 - 4, y + h], fill=(120, 70, 50))
        d.rectangle([bx + 4, y + h - bh - 6, bx + w // 4 - 8, y + h - bh],
                    fill=(90, 55, 40))
    # smoke columns
    for sx in (0.25, 0.62, 0.85):
        d.ellipse([x + w * sx - 8, y + 8, x + w * sx + 8, y + 24], fill=(90, 90, 90))
        d.ellipse([x + w * sx - 5, y + 22, x + w * sx + 11, y + 38],
                  fill=(120, 120, 120))
    # jets overhead, larger for readability at small size
    for i in range(3):
        jx = x + 24 + i * 62
        jy = y + 14 + (i % 2) * 10
        d.polygon([(jx, jy), (jx + 28, jy + 6), (jx, jy + 12)], fill=(50, 50, 50))
        d.polygon([(jx + 8, jy + 4), (jx + 20, jy - 6), (jx + 24, jy + 4)],
                  fill=(70, 70, 70))
        d.line([(jx, jy + 6), (jx - 18, jy + 14)], fill=(255, 255, 255), width=2)
    # explosion glow over the rooftops
    d.ellipse([x + w * 0.42, y + h * 0.52, x + w * 0.42 + 26, y + h * 0.52 + 26],
              fill=(255, 160, 40))
    d.ellipse([x + w * 0.42 + 6, y + h * 0.52 + 6, x + w * 0.42 + 20,
               y + h * 0.52 + 20], fill=(255, 230, 120))


def scene_flood(d, x, y, w, h):
    vgrad(d, x, y, w, h, (120, 140, 170), (80, 100, 130))
    # rain streaks
    for i in range(14):
        rx = x + 8 + i * 15
        d.line([(rx, y + 4), (rx - 3, y + 16)], fill=(200, 215, 235), width=1)
    # flood water, bottom half
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(40, 90, 140))
    for wy in (0.60, 0.74, 0.88):
        for i in range(4):
            wx = x + 10 + i * 52 + (wy * 20) % 26
            d.arc([wx, y + h * wy, wx + 22, y + h * wy + 8], 0, 180,
                  fill=(160, 200, 230), width=2)
    # tents half-submerged
    for i, tx in enumerate([0.10, 0.42, 0.72]):
        bx = x + w * tx
        col = [(220, 220, 210), (200, 90, 60), (90, 130, 180)][i]
        d.polygon([(bx, y + h * 0.62), (bx + 34, y + h * 0.30),
                   (bx + 68, y + h * 0.62)], fill=col)
        d.polygon([(bx + 26, y + h * 0.62), (bx + 34, y + h * 0.48),
                   (bx + 42, y + h * 0.62)], fill=(40, 40, 40))
    # red cross flag on the middle tent
    d.line([(x + w * 0.42 + 34, y + h * 0.30), (x + w * 0.42 + 34, y + h * 0.16)],
           fill=(255, 255, 255), width=2)
    d.rectangle([x + w * 0.42 + 34, y + h * 0.16, x + w * 0.42 + 52, y + h * 0.26],
                fill=(220, 40, 40))


def scene_globe(d, x, y, w, h):
    vgrad(d, x, y, w, h, (202, 226, 240), (162, 196, 222))
    cx, cy, r = x + w * 0.32, y + h * 0.52, h * 0.38
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 160, 210),
              outline=(255, 255, 255), width=2)
    d.ellipse([cx - r * 0.55, cy - r, cx + r * 0.55, cy + r],
              outline=(255, 255, 255), width=1)
    d.ellipse([cx - r * 0.7, cy - r * 0.5, cx - r * 0.1, cy + r * 0.1],
              fill=(120, 190, 90))
    d.ellipse([cx + r * 0.1, cy + r * 0.2, cx + r * 0.75, cy + r * 0.7],
              fill=(120, 190, 90))
    # two red case dots on the globe itself
    for ox, oy in [(-8, -6), (6, 4)]:
        d.ellipse([cx + ox - 3, cy + oy - 3, cx + ox + 3, cy + oy + 3],
                  fill=(220, 38, 38))
    # medical cross on the right
    bx = x + w * 0.72
    d.rectangle([bx - 4, y + h * 0.22, bx + 4, y + h * 0.62], fill=(220, 40, 40))
    d.rectangle([bx - 16, y + h * 0.34, bx + 16, y + h * 0.42], fill=(220, 40, 40))
    d.ellipse([bx - 20, y + h * 0.18, bx + 20, y + h * 0.66],
              outline=(220, 40, 40), width=2)


def scene_unrest(d, x, y, w, h):
    vgrad(d, x, y, w, h, (240, 190, 120), (200, 130, 70))
    # street and buildings
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(90, 80, 70))
    for i, bh in enumerate([34, 44, 30]):
        bx = x + 6 + i * (w // 3)
        d.rectangle([bx, y + h * 0.72 - bh, bx + w // 3 - 8, y + h * 0.72],
                    fill=(140, 100, 70))
    # barricade of planks
    bx = x + w * 0.30
    for i in range(4):
        d.rectangle([bx, y + h * 0.58 + i * 6, bx + 84, y + h * 0.58 + i * 6 + 4],
                    fill=(120, 90, 50))
    d.rectangle([bx + 8, y + h * 0.52, bx + 16, y + h * 0.82], fill=(90, 70, 40))
    d.rectangle([bx + 68, y + h * 0.52, bx + 76, y + h * 0.82], fill=(90, 70, 40))
    # fire glow behind the barricade
    d.ellipse([x + w * 0.44, y + h * 0.42, x + w * 0.44 + 24, y + h * 0.42 + 24],
              fill=(255, 160, 40))
    d.ellipse([x + w * 0.44 + 6, y + h * 0.42 + 6, x + w * 0.44 + 18,
               y + h * 0.42 + 18], fill=(255, 230, 120))
    # smoke
    for sx, sy, r in [(0.50, 0.16, 8), (0.58, 0.10, 6), (0.42, 0.20, 6)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                   y + h * sy + r], fill=(90, 90, 90))
    # crowd silhouettes, right side
    for i, fx in enumerate([0.78, 0.86, 0.93]):
        px = x + w * fx
        d.ellipse([px - 4, y + h * 0.56, px + 4, y + h * 0.56 + 8],
                  fill=(40, 40, 40))
        d.rectangle([px - 5, y + h * 0.56 + 8, px + 5, y + h * 0.72],
                    fill=(40, 40, 40))


def scene_jobs(d, x, y, w, h):
    vgrad(d, x, y, w, h, (236, 240, 232), (208, 216, 200))
    # falling bars
    vals = [52, 44, 38, 30, 20]
    for i, bh in enumerate(vals):
        bx = x + 14 + i * (w - 28) // 5
        d.rectangle([bx, y + h - 18 - bh, bx + (w - 28) // 6, y + h - 18],
                    fill=(220, 70, 60) if i == 4 else (70, 110, 160))
    d.line([(x + 8, y + h - 18), (x + w - 8, y + h - 18)], fill=(60, 60, 60),
           width=2)
    # red down arrow
    pts = [(x + 16, y + 10), (x + w * 0.45, y + 26), (x + w - 20, y + 52)]
    d.line(pts, fill=(220, 38, 38), width=3)
    d.polygon([(x + w - 20, y + 52), (x + w - 32, y + 46),
               (x + w - 30, y + 60)], fill=(220, 38, 38))
    # briefcase, bottom right
    bx, by = x + w - 52, y + h - 34
    d.rounded_rectangle([bx, by, bx + 40, by + 22], radius=3, fill=(120, 90, 40))
    d.rectangle([bx + 12, by - 6, bx + 28, by], fill=(120, 90, 40))
    d.line([(bx, by + 10), (bx + 40, by + 10)], fill=(90, 70, 30), width=2)


def scene_chip(d, x, y, w, h):
    vgrad(d, x, y, w, h, (18, 40, 30), (10, 24, 18))
    # circuit traces
    for i in range(5):
        ty = y + 10 + i * 13
        d.line([(x + 6, ty), (x + w * 0.30, ty)], fill=(60, 180, 110), width=2)
        d.line([(x + w * 0.70, ty), (x + w - 6, ty)], fill=(60, 180, 110), width=2)
    # chip in the middle
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 26, cy - 26, cx + 26, cy + 26], fill=(30, 60, 45),
                outline=(255, 210, 60), width=2)
    d.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill=(60, 180, 110))
    for i in range(4):
        px = cx - 18 + i * 12
        d.line([(px, cy - 34), (px, cy - 26)], fill=(255, 210, 60), width=2)
        d.line([(px, cy + 26), (px, cy + 34)], fill=(255, 210, 60), width=2)
        py = cy - 18 + i * 12
        d.line([(cx - 34, py), (cx - 26, py)], fill=(255, 210, 60), width=2)
        d.line([(cx + 26, py), (cx + 34, py)], fill=(255, 210, 60), width=2)
    # small red down arrow, bottom right
    ax, ay = x + w - 34, y + h - 30
    d.polygon([(ax, ay), (ax + 18, ay), (ax + 9, ay + 12)], fill=(220, 70, 60))


def scene_blast(d, x, y, w, h):
    vgrad(d, x, y, w, h, (24, 28, 48), (12, 14, 28))
    for sx, sy in [(16, 8), (60, 12), (150, 6), (200, 14)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # facility: low sheds with lit windows
    for i, bh in enumerate([26, 34, 22, 30]):
        bx = x + 6 + i * (w // 4)
        d.rectangle([bx, y + h - bh, bx + w // 4 - 4, y + h], fill=(40, 44, 64))
        for wy in range(2):
            d.rectangle([bx + 4, y + h - bh + 4 + wy * 10,
                         bx + 10, y + h - bh + 9 + wy * 10],
                        fill=(255, 220, 90))
    # big blast flash, centre: orange halo, yellow core, white heart
    cx, cy = x + w // 2, y + h * 0.42
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(255, 120, 30))
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(255, 200, 60))
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(255, 240, 160))
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 255, 255))
    # blast rays
    for a in range(8):
        ang = a * math.pi / 4
        d.line([(cx + 26 * math.cos(ang), cy + 26 * math.sin(ang)),
                (cx + 38 * math.cos(ang), cy + 38 * math.sin(ang))],
               fill=(255, 200, 60), width=3)
    # smoke ring
    for sx, sy, r in [(0.30, 0.20, 7), (0.70, 0.16, 8), (0.62, 0.28, 6)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                   y + h * sy + r], fill=(90, 90, 90))


def scene_ai(d, x, y, w, h):
    vgrad(d, x, y, w, h, (28, 34, 68), (14, 18, 40))
    # robot head, centre left
    hx, hy = x + w * 0.34, y + h * 0.48
    d.rounded_rectangle([hx - 26, hy - 22, hx + 26, hy + 22], radius=8,
                        fill=(200, 210, 225))
    d.ellipse([hx - 16, hy - 8, hx - 4, hy + 4], fill=(30, 140, 200))
    d.ellipse([hx + 4, hy - 8, hx + 16, hy + 4], fill=(30, 140, 200))
    d.line([(hx - 12, hy + 12), (hx + 12, hy + 12)], fill=(60, 60, 60), width=2)
    d.line([(hx, hy - 22), (hx, hy - 32)], fill=(120, 130, 150), width=3)
    d.ellipse([hx - 3, hy - 36, hx + 3, hy - 30], fill=(255, 210, 60))
    # antennae ears
    d.rectangle([hx - 32, hy - 6, hx - 26, hy + 6], fill=(150, 160, 175))
    d.rectangle([hx + 26, hy - 6, hx + 32, hy + 6], fill=(150, 160, 175))
    # falling chart, right side
    pts = [(x + w * 0.58, y + 12), (x + w * 0.72, y + 26),
           (x + w * 0.86, y + 40), (x + w - 12, y + h - 16)]
    d.line(pts, fill=(255, 70, 60), width=3)
    d.polygon([(x + w - 12, y + h - 16), (x + w - 24, y + h - 22),
               (x + w - 22, y + h - 8)], fill=(255, 70, 60))
    for i, (px, py) in enumerate(pts):
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 210, 60))
    # binary ticks along the bottom
    for i in range(8):
        d.text((x + 8 + i * 22, y + h - 14), "01"[i % 2], font=inter(8),
               fill=(120, 140, 180))


def scene_bus(d, x, y, w, h):
    vgrad(d, x, y, w, h, (250, 226, 160), (240, 200, 120))
    # sun
    d.ellipse([x + w - 40, y + 6, x + w - 14, y + 32], fill=(255, 200, 60))
    # road
    d.rectangle([x, y + h * 0.74, x + w, y + h], fill=(90, 90, 90))
    for i in range(5):
        d.rectangle([x + 6 + i * 42, y + h * 0.86, x + 26 + i * 42,
                     y + h * 0.86 + 3], fill=(255, 255, 255))
    # school bus
    bx, by = x + 14, y + h * 0.34
    d.rounded_rectangle([bx, by, bx + 120, by + 34], radius=6, fill=(247, 180, 30))
    for i in range(4):
        wx = bx + 10 + i * 28
        d.rectangle([wx, by + 8, wx + 20, by + 22], fill=(180, 220, 240))
    d.ellipse([bx + 14, by + 32, bx + 28, by + 46], fill=(30, 30, 30))
    d.ellipse([bx + 92, by + 32, bx + 106, by + 46], fill=(30, 30, 30))
    # three small figures beside the bus
    for i, fx in enumerate([0.72, 0.82, 0.91]):
        px = x + w * fx
        col = [(220, 60, 60), (40, 110, 200), (40, 160, 80)][i]
        d.ellipse([px - 4, y + h * 0.52, px + 4, y + h * 0.52 + 8], fill=col)
        d.rectangle([px - 5, y + h * 0.52 + 8, px + 5, y + h * 0.74], fill=col)
    # paper documents, top left
    for i, (px, py) in enumerate([(0.06, 0.08), (0.16, 0.14)]):
        d.rectangle([x + w * px, y + h * py, x + w * px + 22, y + h * py + 16],
                    fill=(255, 255, 255), outline=(120, 120, 120), width=1)
        d.line([(x + w * px + 4, y + h * py + 5), (x + w * px + 18, y + h * py + 5)],
               fill=(120, 120, 120), width=1)
        d.line([(x + w * px + 4, y + h * py + 10), (x + w * px + 18, y + h * py + 10)],
               fill=(120, 120, 120), width=1)


def scene_heat(d, x, y, w, h):
    vgrad(d, x, y, w, h, (255, 190, 90), (240, 130, 50))
    # big sun
    cx, cy, r = x + w * 0.72, y + h * 0.30, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 230, 120),
              outline=(255, 160, 40), width=3)
    for a in range(12):
        ang = a * math.pi / 6
        d.line([(cx + (r + 2) * math.cos(ang), cy + (r + 2) * math.sin(ang)),
                (cx + (r + 9) * math.cos(ang), cy + (r + 9) * math.sin(ang))],
               fill=(255, 160, 40), width=3)
    # thermometer, left
    tx, ty = x + 22, y + 12
    d.rounded_rectangle([tx, ty, tx + 12, ty + 44], radius=6, fill=(255, 255, 255),
                        outline=(180, 60, 40), width=2)
    d.rectangle([tx + 4, ty + 18, tx + 8, ty + 40], fill=(220, 38, 38))
    d.ellipse([tx - 3, ty + 40, tx + 15, ty + 58], fill=(220, 38, 38))
    d.text((tx + 18, ty + 6), "40\u00b0", font=inter(16, "Bold"), fill=(140, 20, 20))
    # flames along the bottom
    for i, fx in enumerate([0.10, 0.30, 0.52, 0.74, 0.90]):
        px = x + w * fx
        d.polygon([(px, y + h - 4), (px - 9, y + h - 22), (px - 3, y + h - 14),
                   (px + 2, y + h - 28), (px + 8, y + h - 12)],
                  fill=(255, 90, 30) if i % 2 else (255, 160, 40))
    # dry ground
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(160, 110, 60))


SCENES = {"tanker": scene_tanker, "bitcoin": scene_bitcoin,
          "drones": scene_drones, "strikes": scene_strikes,
          "flood": scene_flood, "globe": scene_globe,
          "unrest": scene_unrest, "jobs": scene_jobs, "chip": scene_chip,
          "blast": scene_blast, "ai": scene_ai, "bus": scene_bus,
          "heat": scene_heat}

# --------------------------------------------------------------------- map
PIN_OFFSETS = {
    1: (6, 10),     # Khasab
    2: (0, -10),    # New York
    3: (-16, -10),  # Dzerzhinsk
    4: (-14, 4),    # Kyiv (S10)
    5: (0, 0),      # Gaza City
    6: (0, 0),      # Kinshasa
    7: (0, 0),      # Jayapura
    8: (-14, 4),    # Washington (S43)
    9: (14, 6),     # Washington (S44)
    10: (18, 12),   # Sarov
    11: (0, 0),     # San Francisco
    12: (16, -6),   # Kyiv (S12)
    13: (0, 0),     # Sydney
}


def load_land():
    with open(os.path.join(HERE, "land.geojson")) as f:
        gj = json.load(f)
    polys = []
    for feat in gj["features"]:
        g = feat["geometry"]
        if g["type"] == "Polygon":
            polys.append(g["coordinates"])
        elif g["type"] == "MultiPolygon":
            polys.extend(g["coordinates"])
    return polys


def draw_map(img, x, y, w, h, polys):
    # Draw on a separate image and paste: land polygons (e.g. Antarctica)
    # extend past the projection bounds and must not leak outside the box.
    mimg = Image.new("RGB", (w, h), (214, 228, 238))
    d = ImageDraw.Draw(mimg)

    def proj(lon, lat):
        return ((lon + 170) / 360.0 * w, (84 - lat) / 142.0 * h)

    for poly in polys:
        for ring in poly:
            pts = [proj(lon, lat) for lon, lat in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=(196, 178, 140), outline=(150, 132, 96))
    placed = []
    for c in CARDS:
        px, py = proj(c["lon"], c["lat"])
        ox, oy = PIN_OFFSETS.get(c["n"], (0, 0))
        px, py = px + ox, py + oy
        placed.append((c["n"], px, py))
        col = REGIONS[c["region"]]
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=col,
                  outline=(255, 255, 255), width=1)
        t = str(c["n"])
        fnt = inter(9 if c["n"] < 10 else 8, "Bold")
        tw = d.textlength(t, font=fnt)
        d.text((px - tw / 2, py - 5), t, font=fnt, fill=(255, 255, 255))
    worst = 999.0
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            dist = math.hypot(placed[i][1] - placed[j][1],
                              placed[i][2] - placed[j][2])
            worst = min(worst, dist)
            if dist < 17:
                print(f"PIN OVERLAP: {placed[i][0]} vs {placed[j][0]}: {dist:.1f}px")
    print(f"min pin distance: {worst:.1f}px")
    img.paste(mimg, (x, y))


# -------------------------------------------------------------------- cards
def draw_card(d, c, x, y, w, h, lead=False):
    rc = REGIONS[c["region"]]
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=CARD_LINE)
    sh = 80
    SCENES[c["scene"]](d, x + 1, y + 1, w - 2, sh, )
    badge(d, x + 6, y + 6, c["n"], rc, r=13 if lead else 11)
    chip_fnt = inter(11 if lead else 10, "Bold")
    fact_chip(d, x + 8, y + sh - 24, c["chip"], chip_fnt)

    ky = y + sh + 6
    tag = c["cert"]
    tag_fnt = inter(9 if lead else 8, "Bold")
    tw = d.textlength(tag, font=tag_fnt) + 10
    kicker = f"{c['place']} \u00b7 {c['field']}"
    kick_fnt = shrink(d, kicker, 10.5 if lead else 9.5, w - tw - 24,
                      "Bold", INTER, floor=7.5)
    d.text((x + 8, ky), kicker, font=kick_fnt, fill=rc)
    d.rounded_rectangle([x + w - tw - 6, ky - 1, x + w - 6, ky + 13], radius=3,
                        fill=CERT[tag])
    d.text((x + w - tw - 1, ky + 1), tag, font=tag_fnt, fill=(255, 255, 255))

    hfnt, hlines = fit_lines(d, c["headline"], 18 if lead else 17,
                             14, w - 16, 2, "ExtraBold")
    hy = ky + 17
    for ln in hlines:
        d.text((x + 8, hy), ln, font=hfnt, fill=INK)
        hy += hfnt.size + 2

    nlines = 3 if lead else 2
    bfnt, blines = fit_lines(d, c["body"], 11.5, 10.5, w - 16, nlines,
                             "Regular", INTER)
    by = hy + 2
    for ln in blines:
        d.text((x + 8, by), ln, font=bfnt, fill=BODY)
        by += bfnt.size + 3

    if lead and c.get("why"):
        why_txt = "WHY: " + c["why"]
        wfnt = shrink(d, why_txt, 10, w - 16, "Bold", INTER, floor=8.5)
        d.text((x + 8, by + 2), why_txt, font=wfnt, fill=RED)

    # sources pinned to the card base, with a hairline rule above
    d.line([(x + 8, y + h - 17), (x + w - 8, y + h - 17)], fill=RULE)
    src_fnt = inter(9 if lead else 8.5, "Regular")
    src = c["src"]
    if d.textlength(src, font=src_fnt) > w - 16:
        src_fnt = shrink(d, src, 9 if lead else 8.5, w - 16,
                          "Regular", INTER, floor=7.5)
    d.text((x + 8, y + h - 14), src, font=src_fnt, fill=GREY)


# --------------------------------------------------------------------- main
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    n_stories = len(CARDS) + len(ALSO)
    n_fields = count_fields()

    # ---- top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((12, 5), "THE WORLD ON ONE PAGE", font=inter(12, "Bold"),
           fill=(255, 255, 255))
    right = (f"{n_stories} STORIES \u00b7 11 REGIONS \u00b7 {n_fields} FIELDS \u00b7 "
             "EVERY ONE FROM FRIDAY 4 DECEMBER 2026")
    rfnt = inter(11, "Bold")
    while d.textlength(right, font=rfnt) > 760:
        rfnt = inter(rfnt.size - 0.5, "Bold")
    d.text((W - 12 - d.textlength(right, font=rfnt), 5.5), right, font=rfnt,
           fill=GOLD)

    # ---- title
    title = "Friday 4 December 2026"
    tsize = 66
    while tsize > 40 and d.textlength(title, font=slab(tsize, "Black")) > 1000:
        tsize -= 1
    d.text((12, 28), title, font=slab(tsize, "Black"), fill=NAVY)

    # ---- red subline: top 3 headlines
    sub = ("Iran says three tankers hit Hormuz mines \u00b7 Bitcoin crashes "
           "below $50,000 \u00b7 Ukraine hits Russia's biggest explosives plant")
    ssize = 19
    while ssize > 13 and d.textlength(sub, font=slab(ssize, "SemiBold")) > 1000:
        ssize -= 0.5
    d.text((12, 100), sub, font=slab(ssize, "SemiBold"), fill=RED)

    # ---- region chips (auto-fit so the row never overflows)
    chip_size = 11
    while True:
        cfnt = inter(chip_size, "Bold")
        total = sum(d.textlength(f"{name} {k}", font=cfnt) + 16
                    for name, k in REGION_COUNTS)
        total += 6 * (len(REGION_COUNTS) - 1)
        if total <= 1000 or chip_size <= 8:
            break
        chip_size -= 0.5
    cx = 12
    key_of = {"EUROPE": "Europe", "E. EUROPE": "E. Europe",
              "MIDDLE EAST": "Middle East", "AFRICA": "Africa",
              "SOUTH ASIA": "South Asia", "EAST ASIA": "East Asia",
              "SE ASIA": "SE Asia", "OCEANIA": "Oceania",
              "N. AMERICA": "N. America", "LATIN AM.": "Latin Am.",
              "GLOBAL": "Global"}
    for name, k in REGION_COUNTS:
        t = f"{name} {k}"
        w_ = d.textlength(t, font=cfnt) + 16
        pill(d, cx, 126, w_, 20, REGIONS[key_of[name]])
        d.text((cx + 8, 130), t, font=cfnt, fill=(255, 255, 255))
        cx += w_ + 6

    # ---- timeline band, evenly spaced
    d.rectangle([0, 152, W, 174], fill=NAVY)
    d.text((12, 157), "FRIDAY IN UTC", font=inter(11.5, "Bold"), fill=GOLD)
    items = []
    for t, label in TIMELINE:
        tfnt = inter(12, "Bold")
        lfnt = inter(11, "Regular")
        items.append((t, label, tfnt, lfnt,
                      d.textlength(t, font=tfnt) + 5 +
                      d.textlength(label, font=lfnt)))
    span = W - 12 - 130
    gap = (span - sum(it[4] for it in items)) / max(len(items) - 1, 1)
    tx = 130
    for t, label, tfnt, lfnt, _w in items:
        d.text((tx, 157), t, font=tfnt, fill=(255, 255, 255))
        tw = d.textlength(t, font=tfnt)
        d.text((tx + tw + 5, 157.5), label, font=lfnt, fill=(200, 210, 230))
        tx += tw + 5 + d.textlength(label, font=lfnt) + gap

    # ---- row 1: 3 leads + numbers panel
    y1, h1 = 180, 218
    for c, x in zip(CARDS[:3], [12, 268, 524]):
        draw_card(d, c, x, y1, 248, h1, lead=True)
    px, pw = 780, 232
    d.rectangle([px, y1, px + pw, y1 + h1], fill=NAVY)
    d.text((px + 12, y1 + 8), "THE DAY IN NUMBERS", font=inter(13, "Bold"),
           fill=GOLD)
    ny = y1 + 34
    for i, (num, label) in enumerate(NUMBERS):
        if i:
            d.line([(px + 12, ny - 4), (px + pw - 12, ny - 4)],
                   fill=(70, 84, 120))
        d.text((px + 12, ny), num, font=inter(20, "Bold"),
               fill=(255, 255, 255))
        lab = shrink(d, label, 9.5, pw - 24, "Regular", INTER, floor=8)
        d.text((px + 12, ny + 21), label, font=lab, fill=(200, 210, 230))
        ny += 36

    # ---- rows 2-3: 10 small cards
    xs5 = [12, 214, 416, 618, 820]
    for c, x in zip(CARDS[3:8], xs5):
        draw_card(d, c, x, 404, 192, 190)
    for c, x in zip(CARDS[8:13], xs5):
        draw_card(d, c, x, 600, 192, 190)

    # ---- bottom: ALSO list + map
    by0 = 796
    d.text((12, by0), f"ALSO ON FRIDAY 4 DECEMBER:  {len(ALSO)} MORE STORIES, BY REGION",
           font=inter(13, "Bold"), fill=NAVY)
    d.text((714, by0), "WHERE IT HAPPENED", font=inter(13, "Bold"), fill=NAVY)
    d.text((714, by0 + 16), "pins = pictured stories 1\u201313; colours = regions",
           font=inter(9.5, "Regular"), fill=GREY)
    polys = load_land()
    draw_map(img, 714, by0 + 32, 298, 104, polys)

    cols = [ALSO[0:9], ALSO[9:18], ALSO[18:26]]
    colx = [12, 246, 480]
    for ci, col in enumerate(cols):
        iy = by0 + 24
        for num, city, text, region, _topic in col:
            colr = REGIONS[region]
            r = 7
            d.ellipse([colx[ci], iy, colx[ci] + 2 * r, iy + 2 * r], fill=colr)
            t = str(num)
            tfnt = inter(8 if num < 10 else 7.5, "Bold")
            tw = d.textlength(t, font=tfnt)
            d.text((colx[ci] + r - tw / 2, iy + 2.5), t, font=tfnt,
                   fill=(255, 255, 255))
            full = city + ": " + text
            fnt = shrink(d, full, 10.5, 212, "Regular", INTER, floor=8)
            d.text((colx[ci] + 18, iy + 1), full, font=fnt, fill=BODY)
            iy += 13

    # ---- DATE CHECK (measured to fit inside the box)
    dy = 942
    d.rounded_rectangle([12, dy, W - 12, dy + 34], radius=4, outline=RED,
                        width=2)
    d.text((20, dy + 10), "DATE CHECK", font=inter(11, "Bold"), fill=RED)
    dc1 = ("Earlier day \u2014 left out: Gonz\u00e1lez returns to Venezuela Thu 3 "
           "\u00b7 Kenya oil Wed 3 \u00b7 India delimitation Wed 3 \u00b7 Nepal deaths "
           "3 Dec \u00b7 El Ni\u00f1o warning 3 Dec \u00b7 Bukele bid 3 Dec")
    dc2 = ("Not yet happened: Hezbollah chief speech Sat 5 \u00b7 G20 Miami "
           "5\u20136 Dec \u00b7 Foxconn Nov sales Sat 5")
    ds = 10.5
    while ds > 8 and (d.textlength(dc1, font=inter(ds)) > 880 or
                      d.textlength(dc2, font=inter(ds)) > 880):
        ds -= 0.5
    dfnt = inter(ds)
    d.text((118, dy + 3), dc1, font=dfnt, fill=INK)
    d.text((118, dy + 18), dc2, font=dfnt, fill=INK)

    # ---- footer: HOW SURE legend + sources
    fy = 982
    d.text((12, fy), "HOW SURE:  ", font=inter(10.5, "Bold"), fill=INK)
    fx = 12 + d.textlength("HOW SURE:  ", font=inter(10.5, "Bold"))
    for tag in ["OFFICIAL", "CONFIRMED", "REPORTED", "CLAIM"]:
        desc = CERT_DESC[tag]
        tfnt = inter(10, "Bold")
        tw = d.textlength(tag, font=tfnt) + 8
        d.rounded_rectangle([fx, fy, fx + tw, fy + 14], radius=3,
                            fill=CERT[tag])
        d.text((fx + 4, fy + 1.5), tag, font=tfnt, fill=(255, 255, 255))
        fx += tw + 4
        d.text((fx, fy + 1), desc + "   ", font=inter(10), fill=BODY)
        fx += d.textlength(desc + "   ", font=inter(10))
    d.text((12, fy + 17),
           f"All {n_stories} stories: Fri 4 Dec 2026, UTC. Drawn scenes, not photos.",
           font=inter(9.5), fill=GREY)
    d.text((12, fy + 29),
           "Sources: Reuters, AP, AFP, UN, Yale HRL, BLS, WSJ, Motley Fool, "
           "OilPrice, SCMP.",
           font=inter(9), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes;",
          n_stories, "stories,", 11, "regions,", n_fields, "fields")


if __name__ == "__main__":
    main()
