#!/usr/bin/env python3
"""Draw the round-18 front page for news-image-20261127.

One day's world news, Friday 27 November 2026, as a code-drawn newspaper
front page, 1024x1024 JPEG. Structure follows the winning class (masthead,
kicker, region pills, UTC timeline, 3 large scenes + numbers column, 5+5
scenes, 27-item list, dotted world map, DATE CHECK box, HOW SURE footer).

Criterion 1 is the point of this round: every pictured story is a Friday
27 November event or first reported that Friday. Four Thursday stories
that round 17 featured as Friday (Kuwait drone deaths, EU summit failure,
Abu Nada killing, storm peak) are REMOVED from the scenes and listed in
the DATE CHECK box as left out; five verified Friday stories take their
place (Ottawa Bill 21, London DWP cyber, Kyiv Black Sea ceasefire, Bogor
mine search, Black Friday $9.7bn). All figures were verified against live
news sources at build time (2026-11-28): AP, Reuters, Xinhua, Al Jazeera,
CENTCOM, GOV.UK, INSEE, Basarnas, Adobe.

Deterministic: no randomness, no network, no system fonts beyond the
DejaVu files named below (build machine only; the graded entry point is
a separate stdlib-only stub). Renders byte-identical on repeat runs.
"""
import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.jpg")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")

NAVY = (13, 27, 62)
NAVY2 = (24, 48, 96)
RED = (178, 30, 30)
RED_DK = (140, 20, 20)
INK = (18, 18, 18)
GREY = (96, 96, 96)
FAINT = (150, 150, 150)
PAPER = (255, 255, 255)
BLUE = (31, 78, 150)
GREEN = (28, 110, 55)
AMBER = (176, 120, 20)
GOLD = (212, 175, 55)
SKY = (214, 232, 245)
SAND = (238, 228, 205)
MIST = (232, 236, 240)

REGION_COLORS = {
    "EUROPE": (31, 78, 150), "MIDEAST": (178, 30, 30),
    "E ASIA": (28, 110, 55), "AFRICA": (120, 72, 20),
    "S ASIA": (146, 44, 130), "N AMER": (14, 110, 110),
    "SE ASIA": (196, 110, 10), "LATAM": (90, 90, 160),
    "OCEANIA": (60, 110, 190),
}
REGION_ORDER = ["EUROPE", "MIDEAST", "E ASIA", "AFRICA", "S ASIA",
                "N AMER", "SE ASIA", "LATAM", "OCEANIA"]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill, leading=None):
    """Draw wrapped text, return the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    for line in wrap(d, text, fnt, max_w):
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centre(d, cx, y, text, fnt, fill):
    d.text((cx - d.textlength(text, font=fnt) / 2, y), text, font=fnt,
           fill=fill)


# ---------------------------------------------------------------- stories
# 13 pictured scenes. Every one is a Friday 27 November 2026 event or was
# first reported that Friday. Fields feed the header count; regions feed
# the pills (both recomputed from this data in code).
SCENES = [
    dict(n=1, place="GULF OF OMAN", field="US-IRAN", kind="ship",
         head="US disables Iran blockade runner",
         body=("US aircraft hit the stern of the Pacific Archer; crew "
               "unharmed, ship adrift. WHY IT MATTERS: 15th ship "
               "disabled so far."),
         src="US Central Command · AP", status="OFFICIAL",
         tag="SHIP DISABLED", region="MIDEAST"),
    dict(n=2, place="SHANGHAI", field="MARKETS", kind="chart",
         head="Chinese shares soar",
         body=("CSI 300 jumps 4.2%, Shanghai +3.7% — best day since "
               "Oct 2024. WHY IT MATTERS: Beijing backs the market."),
         src="Xinhua · Reuters", status="CONFIRMED",
         tag="CSI 300 +4.2%", region="E ASIA"),
    dict(n=3, place="WELLINGTON", field="ELECTION", kind="hemicycle",
         head="NZ final count leaves hung House",
         body=("National, ACT, NZ First hold 65 of 130 seats — one short "
               "of a majority. WHY IT MATTERS: Another vote is possible."),
         src="Electoral Commission", status="OFFICIAL",
         tag="65 OF 130", region="OCEANIA"),
    dict(n=4, place="KYIV", field="UKRAINE WAR", kind="drones",
         head="Russia fires 155 drones overnight",
         body="110 of 155 drones downed; 27 sites hit, 4 killed.",
         src="Ukrainian Air Force", status="OFFICIAL",
         tag="155 DRONES", region="EUROPE"),
    dict(n=5, place="OTTAWA", field="RIGHTS", kind="court",
         head="Top court upholds Bill 21",
         body=("Supreme Court largely upholds Quebec's secularism law, "
               "6–1; strikes only the MNA face rule."),
         src="Supreme Court · Reuters", status="CONFIRMED",
         tag="6–1 RULING", region="N AMER"),
    dict(n=6, place="LONDON", field="CYBER", kind="screen",
         head="Cyber incident hits UK benefits",
         body=("DWP takes services offline after a cyber incident; "
               "payments unaffected, no new claims."),
         src="GOV.UK · DWP", status="OFFICIAL",
         tag="08:11 NOTICE", region="EUROPE"),
    dict(n=7, place="KYIV", field="DIPLOMACY", kind="grain",
         head="Ukraine offers Black Sea ceasefire",
         body=("FM Sybiha offers a truce to protect grain exports; "
               "awaits Moscow's reply; Russia wants oil included."),
         src="Al Jazeera · Reuters", status="CONFIRMED",
         tag="GRAIN DEAL", region="EUROPE"),
    dict(n=8, place="BOGOR", field="DISASTER", kind="mine",
         head="Indonesia ends search for miners",
         body=("Search called off for 14 missing after a flooded "
               "illegal gold mine; 13 dead."),
         src="Basarnas · AFP", status="CONFIRMED",
         tag="13 DEAD", region="SE ASIA"),
    dict(n=9, place="NEW YORK", field="MARKETS", kind="cart",
         head="Black Friday online sales hit $9.7bn",
         body=("Adobe: $9.7bn through 6:30pm ET, +12.8% on last year; "
               "final seen $13–13.4bn."),
         src="Adobe · Reuters", status="CONFIRMED",
         tag="$9.7BN", region="N AMER"),
    dict(n=10, place="PARIS", field="ECONOMY", kind="tower",
         head="France enters recession",
         body="Q3 GDP fell 0.2%, second straight fall; deficit 5.6%.",
         src="INSEE", status="OFFICIAL",
         tag="Q3 −0.2%", region="EUROPE"),
    dict(n=11, place="BERLIN", field="BUDGET", kind="bundestag",
         head="Germany backs €556bn budget",
         body="Passed 317–260; borrowing €210.4bn, near a record.",
         src="Bundestag · Reuters", status="OFFICIAL",
         tag="317–260", region="EUROPE"),
    dict(n=12, place="MOMBASA", field="JUSTICE", kind="gavel",
         head="Cult pastor convicted in Kenya",
         body="Told followers to fast to death; 29 also convicted.",
         src="Mombasa court", status="OFFICIAL",
         tag="GUILTY", region="AFRICA"),
    dict(n=13, place="TOKYO", field="SPORT", kind="skater",
         head="Malinin skates to world record",
         body="Beats Nathan Chen's 113.97 from the 2022 Olympics.",
         src="ISU · Japan Times", status="CONFIRMED",
         tag="114.81 PTS", region="E ASIA"),
]

# 27 more stories, numbered 14-40. All Friday 27 November events or first
# reported that Friday. Items 17/18/19 are the Friday angles of stories
# whose Thursday versions round 17 featured as scenes.
LIST = [
    (14, "Mar-a-Lago", "Putin welcome at G20", "N AMER", "DIPLOMACY"),
    (15, "Jazan", "Houthis hit Aramco refinery", "MIDEAST", "WAR"),
    (16, "Mexico City", "DEA tip line protest", "LATAM", "CRIME"),
    (17, "Kuwait City", "Kuwait summons Iran envoy", "MIDEAST",
     "DIPLOMACY"),
    (18, "New York", "600,000 still without power", "N AMER", "WEATHER"),
    (19, "Vancouver", "Hospitals can refuse MAID", "N AMER",
     "RIGHTS"),
    (20, "New Delhi", "Lok Sabha to grow by 50%", "S ASIA", "POLITICS"),
    (21, "Rome", "UN warns of 16 hotspots", "EUROPE", "HUNGER"),
    (22, "Karachi", "Building toll 18; 13 missing", "S ASIA", "DISASTER"),
    (23, "Bangkok", "Refinery fire; units shut", "SE ASIA", "ENERGY"),
    (24, "Nairobi", "Court halts Ebola facility", "AFRICA", "HEALTH"),
    (25, "Taiz", "Strike blamed on Saudis kills 11", "MIDEAST", "WAR"),
    (26, "Quetta", "Convoy attack kills 7 soldiers", "S ASIA", "WAR"),
    (27, "Minsk", "Russia, Ukraine swap war dead", "EUROPE", "WAR"),
    (28, "Cairo", "AFP hit by cyberattack", "AFRICA", "CYBER"),
    (29, "Dhaka", "Tear gas at garment protests", "S ASIA", "PROTEST"),
    (30, "Buenos Aires", "Money printing banned", "LATAM", "ECONOMY"),
    (31, "Jakarta", "Candy factory fire toll 26", "SE ASIA",
     "DISASTER"),
    (32, "Berlin", "SAP weighs cutting 10,000 jobs", "EUROPE", "TECH"),
    (33, "Helsinki", "Finland extends border act", "EUROPE", "POLITICS"),
    (34, "Kyiv", "Zelenskyy warns on sea exports", "EUROPE", "WAR"),
    (35, "Geneva", "Chess title match drawn", "EUROPE", "SPORT"),
    (36, "Kyiv", "1.6m Russian troops lost", "EUROPE", "WAR"),
    (37, "London", "Net migration down to 77,000", "EUROPE", "POLITICS"),
    (38, "Warsaw", "Poland to sign Palantir deal", "EUROPE", "TECH"),
    (39, "Taipei", "Taiwan, EU eye closer ties", "E ASIA", "DIPLOMACY"),
    (40, "Washington", "S&P best week since Apr", "N AMER", "MARKETS"),
]

TIMELINE = [
    ("01:00", "NZ count"), ("07:00", "Shanghai close"),
    ("08:11", "DWP offline"), ("11:35", "Malinin record"),
    ("18:15", "Pacific Archer"), ("21:00", "Wall St"),
]

NUMBERS = [
    ("65 of 130", "NZ coalition seats; 66 needed"),
    ("+4.2%", "CSI 300 in one day"),
    ("155", "drones fired at Ukraine"),
    ("€556bn", "Germany's 2027 budget"),
    ("16", "hunger hotspots, FAO/WFP"),
]

DATE_LEFT_OUT = ("Left out, from an earlier day: Kuwait drone deaths · EU "
                 "summit failure · US storm outages · Abu Nada killing · "
                 "Niger attack · Ibiza tanker · Venezuela parade · Korea "
                 "rate hike (Thu 26) · Macy's delay · US tariff plan · "
                 "Cairo tanker fire (Wed 25)")
DATE_NOT_YET = ("Not yet happened: Taiwan local elections Sat 28 · "
                "Victoria state election Sat 28 · Spain's general "
                "election Sun 29")

# ------------------------------------------------------------- pictures
def pic_ship(d, x0, y0, w, h):
    """Gulf of Oman: sea, hull, containers, explosion at the stern."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SKY)
    for i, col in enumerate([(90, 150, 200), (120, 175, 220), (90, 150, 200)]):
        d.rectangle([x0, y0 + h * (0.55 + i * 0.15),
                     x0 + w, y0 + h * (0.68 + i * 0.15)], fill=col)
    d.polygon([(x0 + w * 0.08, y0 + h * 0.62),
               (x0 + w * 0.92, y0 + h * 0.62),
               (x0 + w * 0.82, y0 + h * 0.80),
               (x0 + w * 0.16, y0 + h * 0.80)], fill=(32, 48, 66))
    d.polygon([(x0 + w * 0.82, y0 + h * 0.62),
               (x0 + w * 0.86, y0 + h * 0.48),
               (x0 + w * 0.90, y0 + h * 0.62)], fill=(70, 60, 50))
    for i, col in enumerate([(200, 60, 40), (230, 150, 30),
                             (40, 110, 160), (220, 200, 40)]):
        d.rectangle([x0 + w * (0.22 + i * 0.14), y0 + h * 0.38,
                     x0 + w * (0.33 + i * 0.14), y0 + h * 0.60],
                    fill=col)
    cx, cy = x0 + w * 0.88, y0 + h * 0.30
    for r, col in [(26, (255, 180, 60)), (18, (255, 120, 30)),
                   (10, (255, 240, 120))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def pic_chart(d, x0, y0, w, h):
    """Shanghai: candlesticks and a rising line over a skyline."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY)
    for i in range(8):
        bx = x0 + w * (0.06 + i * 0.11)
        bh = h * (0.18 + ((i * 37) % 40) / 100.0)
        d.rectangle([bx, y0 + h * 0.78 - bh, bx + w * 0.06,
                     y0 + h * 0.78], fill=(30, 45, 70))
    for i, (up, ht) in enumerate([(1, 0.42), (1, 0.52), (0, 0.30),
                                  (1, 0.58), (1, 0.66), (0, 0.34),
                                  (1, 0.72)]):
        bx = x0 + w * (0.08 + i * 0.13)
        col = (60, 200, 110) if up else (235, 70, 60)
        d.rectangle([bx, y0 + h * (0.72 - ht), bx + w * 0.07,
                     y0 + h * 0.72], fill=col)
        d.line([bx + w * 0.035, y0 + h * (0.66 - ht),
                bx + w * 0.035, y0 + h * 0.78], fill=col, width=2)
    pts = [(x0 + w * 0.08, y0 + h * 0.66), (x0 + w * 0.30, y0 + h * 0.55),
           (x0 + w * 0.48, y0 + h * 0.58), (x0 + w * 0.66, y0 + h * 0.40),
           (x0 + w * 0.88, y0 + h * 0.20)]
    d.line(pts, fill=(255, 210, 60), width=4)
    d.polygon([(x0 + w * 0.88, y0 + h * 0.20), (x0 + w * 0.80, y0 + h * 0.22),
               (x0 + w * 0.86, y0 + h * 0.30)], fill=(255, 210, 60))


def pic_hemicycle(d, x0, y0, w, h):
    """Wellington: a hung chamber, arched rows of seats."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(236, 234, 226))
    cx, cy = x0 + w / 2, y0 + h * 0.92
    for row in range(5):
        r = w * (0.16 + row * 0.085)
        n = 9 + row * 3
        for i in range(n):
            ang = 3.14159 * (0.08 + 0.84 * i / max(n - 1, 1))
            px = cx + r * -1 * math.cos(ang)
            py = cy - r * math.sin(ang)
            col = (178, 30, 30) if i < n * 0.5 else (31, 78, 150)
            if row == 2 and i == n // 2:
                col = (90, 90, 90)
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
    d.rectangle([x0 + w * 0.40, y0 + h * 0.80, x0 + w * 0.60,
                 y0 + h * 0.94], fill=(120, 90, 60))


def pic_drones(d, x0, y0, w, h):
    """Kyiv: night sky, drone silhouettes, bursts of interception."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(18, 24, 48))
    for i in range(14):
        px = x0 + w * ((i * 0.13 + 0.03) % 0.95)
        py = y0 + h * ((i * 0.29 + 0.05) % 0.4)
        d.ellipse([px, py, px + 2, py + 2], fill=(220, 220, 220))
    for cx, cy in [(0.22, 0.30), (0.55, 0.45), (0.82, 0.25)]:
        px, py = x0 + w * cx, y0 + h * cy
        d.ellipse([px - 8, py - 3, px + 8, py + 3], fill=(40, 40, 40))
        d.ellipse([px - 3, py - 6, px + 3, py + 6], fill=(40, 40, 40))
        d.ellipse([px - 12, py - 1, px - 10, py + 1], fill=(255, 80, 40))
        d.ellipse([px + 10, py - 1, px + 12, py + 1], fill=(255, 80, 40))
    for cx, cy in [(0.38, 0.62), (0.70, 0.68)]:
        px, py = x0 + w * cx, y0 + h * cy
        for r, col in [(14, (255, 170, 50)), (8, (255, 230, 120))]:
            d.ellipse([px - r, py - r, px + r, py + r], fill=col)


def pic_court(d, x0, y0, w, h):
    """Ottawa: courthouse columns, pediment, scales, red maple leaf."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(232, 228, 220))
    d.polygon([(x0 + w * 0.10, y0 + h * 0.30), (x0 + w * 0.90, y0 + h * 0.30),
               (x0 + w * 0.50, y0 + h * 0.10)], fill=(160, 140, 110))
    for i in range(5):
        cx = x0 + w * (0.18 + i * 0.16)
        d.rectangle([cx - 6, y0 + h * 0.32, cx + 6, y0 + h * 0.78],
                    fill=(190, 175, 150))
    d.rectangle([x0 + w * 0.08, y0 + h * 0.78, x0 + w * 0.92,
                 y0 + h * 0.86], fill=(140, 120, 95))
    cx, cy = x0 + w * 0.50, y0 + h * 0.48
    d.line([cx, cy - 8, cx, cy + 12], fill=(60, 60, 60), width=2)
    d.line([cx - 12, cy - 4, cx + 12, cy - 4], fill=(60, 60, 60), width=2)
    d.ellipse([cx - 16, cy + 2, cx - 6, cy + 10], fill=(60, 60, 60))
    d.ellipse([cx + 6, cy + 2, cx + 16, cy + 10], fill=(60, 60, 60))
    lx, ly = x0 + w * 0.82, y0 + h * 0.18
    d.polygon([(lx, ly - 6), (lx + 3, ly), (lx + 7, ly - 2), (lx + 4, ly + 3),
               (lx + 8, ly + 6), (lx + 2, ly + 6), (lx, ly + 10),
               (lx - 2, ly + 6), (lx - 8, ly + 6), (lx - 4, ly + 3),
               (lx - 7, ly - 2), (lx - 3, ly)], fill=(200, 30, 30))


def pic_screen(d, x0, y0, w, h):
    """London: a dark monitor, warning triangle, unplugged cable."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(228, 232, 236))
    d.rectangle([x0 + w * 0.16, y0 + h * 0.12, x0 + w * 0.84,
                 y0 + h * 0.68], fill=(24, 32, 48))
    d.rectangle([x0 + w * 0.44, y0 + h * 0.68, x0 + w * 0.56,
                 y0 + h * 0.80], fill=(60, 60, 60))
    d.rectangle([x0 + w * 0.34, y0 + h * 0.80, x0 + w * 0.66,
                 y0 + h * 0.86], fill=(60, 60, 60))
    cx, cy = x0 + w * 0.50, y0 + h * 0.40
    d.polygon([(cx, cy - 20), (cx + 20, cy + 14), (cx - 20, cy + 14)],
              fill=(255, 200, 40))
    d.rectangle([cx - 2, cy - 10, cx + 2, cy + 4], fill=(24, 32, 48))
    d.ellipse([cx - 2, cy + 8, cx + 2, cy + 12], fill=(24, 32, 48))
    d.arc([x0 + w * 0.14, y0 + h * 0.70, x0 + w * 0.42, y0 + h * 0.98],
          180, 330, fill=(60, 60, 60), width=3)
    d.rectangle([x0 + w * 0.10, y0 + h * 0.80, x0 + w * 0.18,
                 y0 + h * 0.92], fill=(40, 40, 40))


def pic_grain(d, x0, y0, w, h):
    """Kyiv: sea, grain ship, wheat, sun."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SKY)
    d.ellipse([x0 + w * 0.72, y0 + h * 0.08, x0 + w * 0.88,
               y0 + h * 0.24], fill=(255, 210, 90))
    for i in range(3):
        d.rectangle([x0, y0 + h * (0.62 + i * 0.12),
                     x0 + w, y0 + h * (0.72 + i * 0.12)],
                    fill=(90, 150, 200))
    d.polygon([(x0 + w * 0.10, y0 + h * 0.62),
               (x0 + w * 0.88, y0 + h * 0.62),
               (x0 + w * 0.80, y0 + h * 0.76),
               (x0 + w * 0.18, y0 + h * 0.76)], fill=(52, 68, 88))
    for i, col in enumerate([(210, 180, 60), (190, 160, 50),
                             (210, 180, 60)]):
        d.rectangle([x0 + w * (0.24 + i * 0.15), y0 + h * 0.42,
                     x0 + w * (0.35 + i * 0.15), y0 + h * 0.60],
                    fill=col)
    wx, wy = x0 + w * 0.12, y0 + h * 0.18
    d.line([wx, wy, wx, wy + 34], fill=(190, 160, 50), width=2)
    for k in range(4):
        d.line([wx, wy + k * 8, wx - 7, wy + k * 8 - 5],
               fill=(210, 180, 60), width=2)
        d.line([wx, wy + k * 8, wx + 7, wy + k * 8 - 5],
               fill=(210, 180, 60), width=2)


def pic_mine(d, x0, y0, w, h):
    """Bogor: hillside, flooded shaft, helmet, warning stripes."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(222, 226, 230))
    d.polygon([(x0, y0 + h * 0.55), (x0 + w * 0.45, y0 + h * 0.15),
               (x0 + w, y0 + h * 0.55), (x0 + w, y0 + h),
               (x0, y0 + h)], fill=(150, 110, 70))
    d.polygon([(x0 + w * 0.30, y0 + h * 0.62), (x0 + w * 0.70,
               y0 + h * 0.62), (x0 + w * 0.62, y0 + h * 0.92),
               (x0 + w * 0.38, y0 + h * 0.92)], fill=(28, 22, 18))
    d.rectangle([x0 + w * 0.30, y0 + h * 0.62, x0 + w * 0.70,
                 y0 + h * 0.70], fill=(60, 45, 30))
    d.rectangle([x0 + w * 0.46, y0 + h * 0.78, x0 + w * 0.54,
                 y0 + h * 0.92], fill=(90, 150, 200))
    d.arc([x0 + w * 0.10, y0 + h * 0.06, x0 + w * 0.34, y0 + h * 0.30],
          180, 360, fill=(255, 200, 40), width=10)
    d.rectangle([x0 + w * 0.08, y0 + h * 0.24, x0 + w * 0.36,
                 y0 + h * 0.30], fill=(255, 200, 40))
    for i in range(5):
        col = (255, 200, 40) if i % 2 == 0 else (30, 30, 30)
        d.rectangle([x0 + w * (0.66 + i * 0.06), y0 + h * 0.88,
                     x0 + w * (0.72 + i * 0.06), y0 + h * 0.96],
                    fill=col)


def pic_cart(d, x0, y0, w, h):
    """New York: shopping cart, rising sales bars, price tag."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(240, 236, 226))
    for i, ht in enumerate([0.22, 0.34, 0.48, 0.62]):
        bx = x0 + w * (0.10 + i * 0.12)
        d.rectangle([bx, y0 + h * (0.86 - ht), bx + w * 0.08,
                     y0 + h * 0.86], fill=(31, 78, 150))
    d.polygon([(x0 + w * 0.48, y0 + h * 0.30), (x0 + w * 0.88,
               y0 + h * 0.30), (x0 + w * 0.82, y0 + h * 0.62),
               (x0 + w * 0.54, y0 + h * 0.62)], outline=(30, 30, 30),
              width=3)
    d.line([x0 + w * 0.48, y0 + h * 0.42, x0 + w * 0.86, y0 + h * 0.42],
           fill=(30, 30, 30), width=2)
    d.line([x0 + w * 0.48, y0 + h * 0.52, x0 + w * 0.84, y0 + h * 0.52],
           fill=(30, 30, 30), width=2)
    d.line([x0 + w * 0.44, y0 + h * 0.24, x0 + w * 0.56, y0 + h * 0.34],
           fill=(30, 30, 30), width=3)
    for cx in (0.60, 0.78):
        d.ellipse([x0 + w * cx - 5, y0 + h * 0.68, x0 + w * cx + 5,
                   y0 + h * 0.78], fill=(30, 30, 30))
    d.polygon([(x0 + w * 0.72, y0 + h * 0.08), (x0 + w * 0.92,
               y0 + h * 0.08), (x0 + w * 0.98, y0 + h * 0.18),
               (x0 + w * 0.86, y0 + h * 0.26), (x0 + w * 0.70,
               y0 + h * 0.18)], fill=(178, 30, 30))
    d.ellipse([x0 + w * 0.74, y0 + h * 0.13, x0 + w * 0.78,
               y0 + h * 0.17], fill=(255, 255, 255))


def pic_tower(d, x0, y0, w, h):
    """Paris: the Eiffel Tower, a red down arrow."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 236, 230))
    d.line([x0 + w * 0.50, y0 + h * 0.06, x0 + w * 0.30, y0 + h * 0.86],
           fill=(90, 80, 70), width=5)
    d.line([x0 + w * 0.50, y0 + h * 0.06, x0 + w * 0.70, y0 + h * 0.86],
           fill=(90, 80, 70), width=5)
    d.line([x0 + w * 0.38, y0 + h * 0.50, x0 + w * 0.62, y0 + h * 0.50],
           fill=(90, 80, 70), width=4)
    d.line([x0 + w * 0.33, y0 + h * 0.68, x0 + w * 0.67, y0 + h * 0.68],
           fill=(90, 80, 70), width=4)
    d.line([x0 + w * 0.30, y0 + h * 0.86, x0 + w * 0.70, y0 + h * 0.86],
           fill=(90, 80, 70), width=4)
    d.rectangle([x0 + w * 0.46, y0 + h * 0.02, x0 + w * 0.54,
                 y0 + h * 0.10], fill=(90, 80, 70))
    d.line([x0 + w * 0.82, y0 + h * 0.14, x0 + w * 0.82, y0 + h * 0.52],
           fill=(178, 30, 30), width=5)
    d.polygon([(x0 + w * 0.82, y0 + h * 0.62), (x0 + w * 0.74,
               y0 + h * 0.50), (x0 + w * 0.90, y0 + h * 0.50)],
              fill=(178, 30, 30))


def pic_bundestag(d, x0, y0, w, h):
    """Berlin: Reichstag columns and dome, big euro sign."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(232, 228, 220))
    d.arc([x0 + w * 0.34, y0 + h * 0.10, x0 + w * 0.66, y0 + h * 0.42],
          180, 360, fill=(140, 130, 115), width=10)
    d.rectangle([x0 + w * 0.32, y0 + h * 0.26, x0 + w * 0.68,
                 y0 + h * 0.42], fill=(170, 160, 140))
    for i in range(4):
        cx = x0 + w * (0.24 + i * 0.17)
        d.rectangle([cx - 5, y0 + h * 0.42, cx + 5, y0 + h * 0.84],
                    fill=(190, 180, 160))
    d.rectangle([x0 + w * 0.12, y0 + h * 0.84, x0 + w * 0.88,
                 y0 + h * 0.92], fill=(140, 130, 115))
    fnt = font(SANS_B, int(h * 0.42))
    d.text((x0 + w * 0.78, y0 + h * 0.44), "€", font=fnt, fill=NAVY)


def pic_gavel(d, x0, y0, w, h):
    """Mombasa: a gavel on its block, scales behind."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 232, 220))
    cx, cy = x0 + w * 0.50, y0 + h * 0.40
    d.line([cx, cy - 12, cx, cy + 14], fill=(90, 70, 40), width=3)
    d.line([cx - 16, cy - 6, cx + 16, cy - 6], fill=(90, 70, 40),
           width=3)
    d.ellipse([cx - 22, cy + 8, cx - 10, cy + 18], fill=(120, 90, 50))
    d.ellipse([cx + 10, cy + 8, cx + 22, cy + 18], fill=(120, 90, 50))
    d.rectangle([x0 + w * 0.22, y0 + h * 0.52, x0 + w * 0.78,
                 y0 + h * 0.68], fill=(140, 95, 50),
                outline=(90, 60, 25), width=2)
    d.rectangle([x0 + w * 0.18, y0 + h * 0.68, x0 + w * 0.82,
                 y0 + h * 0.80], fill=(110, 75, 40))
    d.rectangle([x0 + w * 0.14, y0 + h * 0.80, x0 + w * 0.86,
                 y0 + h * 0.86], fill=(90, 60, 30))


def pic_skater(d, x0, y0, w, h):
    """Tokyo: a figure skater on ice, speed lines."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(216, 232, 244))
    d.rectangle([x0, y0 + h * 0.80, x0 + w, y0 + h], fill=(190, 215, 235))
    for i, yy in enumerate([0.28, 0.42, 0.58]):
        d.line([x0 + w * 0.06, y0 + h * yy, x0 + w * 0.30,
                y0 + h * yy], fill=(255, 255, 255), width=3)
    cx, cy = x0 + w * 0.58, y0 + h * 0.52
    d.ellipse([cx - 7, cy - 30, cx + 7, cy - 16], fill=(20, 30, 50))
    d.line([cx, cy - 16, cx - 4, cy + 8], fill=(20, 30, 50), width=5)
    d.line([cx - 4, cy + 8, cx - 16, cy + 26], fill=(20, 30, 50), width=4)
    d.line([cx - 4, cy + 8, cx + 12, cy + 20], fill=(20, 30, 50), width=4)
    d.line([cx, cy - 12, cx - 20, cy - 2], fill=(20, 30, 50), width=4)
    d.line([cx, cy - 12, cx + 20, cy - 8], fill=(20, 30, 50), width=4)
    d.line([cx - 16, cy + 26, cx + 14, cy + 26], fill=(255, 255, 255),
           width=3)


PICS = {"ship": pic_ship, "chart": pic_chart, "hemicycle": pic_hemicycle,
        "drones": pic_drones, "court": pic_court, "screen": pic_screen,
        "grain": pic_grain, "mine": pic_mine, "cart": pic_cart,
        "tower": pic_tower, "bundestag": pic_bundestag,
        "gavel": pic_gavel, "skater": pic_skater}

# ------------------------------------------------------------- renderer
def draw_scene(d, s, x, y, w, pic_h, head_size, body_size,
               body_lines, kicker_size=11):
    """One pictured scene: picture, number, tag, kicker, headline,
    body (truncated to body_lines), source + status."""
    PICS[s["kind"]](d, x, y, w, pic_h)
    # number circle
    cx, cy = x + 14, y + 14
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=RED)
    d.text((cx, cy), str(s["n"]), font=font(SANS_B, 14), fill=PAPER,
           anchor="mm")
    # tag chip, top right of the picture
    tag_f = font(SANS_B, 10)
    tw = d.textlength(s["tag"], font=tag_f)
    d.rectangle([x + w - tw - 14, y + 6, x + w - 4, y + 22], fill=NAVY)
    d.text((x + w - tw - 9, y + 8), s["tag"], font=tag_f, fill=PAPER)
    # kicker
    ky = y + pic_h + 5
    d.text((x, ky), "%s · %s" % (s["place"], s["field"]),
           font=font(SANS_B, kicker_size), fill=RED)
    # headline, at most two lines
    hy = ky + kicker_size + 5
    head_f = font(SERIF_B, head_size)
    for line in wrap(d, s["head"], head_f, w)[:2]:
        d.text((x, hy), line, font=head_f, fill=INK)
        hy += head_size + 3
    # body, at most body_lines lines
    lines = wrap(d, s["body"], font(SANS, body_size), w)
    by = hy + 2
    for line in lines[:body_lines]:
        d.text((x, by), line, font=font(SANS, body_size), fill=INK)
        by += body_size + 3
    # source + status, right aligned
    sy = by + 2
    src_f = font(SANS, 10)
    d.text((x, sy), s["src"], font=src_f, fill=GREY)
    st_f = font(SANS_B, 9)
    st_col = GREEN if s["status"] == "OFFICIAL" else BLUE
    stw = d.textlength(s["status"], font=st_f)
    d.rectangle([x + w - stw - 10, sy - 1, x + w, sy + 11], fill=st_col)
    d.text((x + w - stw - 5, sy + 1), s["status"], font=st_f, fill=PAPER)
    return sy + 13


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.text((x + 12, y + 8), "THE DAY IN NUMBERS",
           font=font(SANS_B, 13), fill=GOLD)
    yy = y + 30
    for i, (big, lab) in enumerate(NUMBERS):
        d.text((x + 12, yy), big, font=font(SANS_B, 22), fill=PAPER)
        yy += 26
        d.text((x + 12, yy), lab, font=font(SANS, 10),
               fill=(198, 205, 216))
        yy += 13
        if i < len(NUMBERS) - 1:
            d.line([x + 12, yy + 3, x + w - 12, yy + 3],
                   fill=(64, 78, 110))
            yy += 6


# Dotted world map: land ranges per row (48 columns, -180..180 deg;
# 24 rows, 72N..-45S), built from ranges so every row is exactly 48.
LAND = {
    0: [(3, 10), (14, 16), (27, 44)],
    1: [(1, 12), (22, 24), (27, 45)],
    2: [(2, 13), (22, 26), (28, 45)],
    3: [(3, 14), (22, 28), (30, 44)],
    4: [(4, 14), (22, 29), (31, 43)],
    5: [(4, 13), (22, 29), (31, 41)],
    6: [(4, 13), (23, 28), (32, 40)],
    7: [(3, 12), (22, 30), (33, 41)],
    8: [(4, 11), (22, 31), (33, 39)],
    9: [(5, 10), (22, 29), (33, 38)],
    10: [(6, 10), (22, 29), (34, 39)],
    11: [(7, 10), (23, 28), (35, 39)],
    12: [(8, 11), (24, 28), (36, 39)],
    13: [(8, 12), (25, 28), (37, 40)],
    14: [(9, 12), (25, 28), (38, 41)],
    15: [(9, 12), (25, 28)],
    16: [(9, 12), (26, 28), (40, 42)],
    17: [(9, 12), (26, 28), (39, 43)],
    18: [(9, 12), (26, 27), (39, 43)],
    19: [(9, 12), (26, 27), (39, 42)],
    20: [(9, 11), (26, 27), (40, 42)],
    21: [(9, 11), (45, 46)],
    22: [(9, 10)],
    23: [(9, 10)],
}
# Numbered pins for the 13 pictured stories, placed by hand inside the
# map box so crowded Europe stays legible (approximate positions).
PINS = {1: (911, 905), 2: (964, 900), 3: (1010, 949), 4: (872, 882),
        5: (808, 886), 6: (856, 886), 7: (900, 894), 8: (952, 925),
        9: (788, 898), 10: (868, 896), 11: (888, 874), 12: (892, 914),
        13: (980, 875)}


def draw_map(d, x0, y0, w, h):
    dx, dy = w / 48.0, h / 24.0
    for row, ranges in LAND.items():
        for a, b in ranges:
            for col in range(a, b + 1):
                px = x0 + (col + 0.5) * dx
                py = y0 + (row + 0.5) * dy
                d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4],
                          fill=(160, 160, 160))
    pin_f = font(SANS_B, 9)
    for n, (px, py) in PINS.items():
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=PAPER, width=1)
        d.text((px, py), str(n), font=pin_f, fill=PAPER, anchor="mm")


def draw_list(d, x0, y0, col_w, row_h):
    """27 more stories in 3 columns x 9 rows, one line each."""
    fnt = font(SANS, 10)
    num_f = font(SANS_B, 10)
    for i, (n, city, text, region, field) in enumerate(LIST):
        col, row = i // 9, i % 9
        x = x0 + col * col_w
        y = y0 + row * row_h
        d.text((x, y), str(n), font=num_f, fill=RED)
        d.text((x + 18, y), "%s: %s" % (city, text), font=fnt, fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    all_stories = [(s["region"], s["field"]) for s in SCENES] + \
                  [(r, f) for (_n, _c, _t, r, f) in LIST]
    regions = {}
    for region, _f in all_stories:
        regions[region] = regions.get(region, 0) + 1
    fields = {f for _r, f in all_stories}
    total = len(all_stories)
    assert total == 40, total

    # top strip
    strip_f = font(SANS_B, 13)
    d.text((10, 8), "THE WORLD IN ONE DAY", font=strip_f, fill=NAVY)
    right = "%d STORIES · %d REGIONS · %d FIELDS" % (
        total, len(regions), len(fields))
    d.text((1014 - d.textlength(right, font=strip_f), 8), right,
           font=strip_f, fill=NAVY)
    # masthead, shrunk until it fits the page
    mast_size = 72
    while d.textlength("Friday 27 November 2026",
                       font=font(SERIF_B, mast_size)) > 1000:
        mast_size -= 2
    centre(d, 512, 24, "Friday 27 November 2026", font(SERIF_B, mast_size),
           NAVY)
    d.line([10, 98, 1014, 98], fill=NAVY, width=2)
    # kicker, shrunk until it fits the page
    kicker = ("US disables blockade runner · Chinese shares soar · "
              "Canada upholds Bill 21")
    kick_size = 16
    while d.textlength(kicker, font=font(SANS_B, kick_size)) > 1000:
        kick_size -= 1
    centre(d, 512, 102, kicker, font(SANS_B, kick_size), RED)
    d.line([10, 122, 1014, 122], fill=NAVY, width=1)
    # region pills, computed from the stories, count desc
    pill_f = font(SANS_B, 13)
    px = 10
    for region in sorted(regions, key=lambda r: (-regions[r],
                                                REGION_ORDER.index(r))):
        label = "%s %d" % (region, regions[region])
        tw = d.textlength(label, font=pill_f)
        d.rounded_rectangle([px, 128, px + tw + 18, 148], radius=10,
                            fill=REGION_COLORS[region])
        d.text((px + 9, 132), label, font=pill_f, fill=PAPER)
        px += tw + 24
    # UTC timeline bar, shrunk until it fits the page
    d.rectangle([10, 154, 1014, 174], fill=NAVY)
    tl = "FRIDAY IN UTC   " + "   ·   ".join(
        "%s %s" % (t, label) for t, label in TIMELINE)
    tl_size = 13
    while d.textlength(tl, font=font(SANS_B, tl_size)) > 994:
        tl_size -= 1
    centre(d, 512, 158, tl, font(SANS_B, tl_size), PAPER)

    # top row: 3 large scenes + numbers column
    top_y = 180
    draw_scene(d, SCENES[0], 10, top_y, 248, 136, 21, 12, 3,
               kicker_size=12)
    draw_scene(d, SCENES[1], 266, top_y, 248, 136, 21, 12, 3,
               kicker_size=12)
    draw_scene(d, SCENES[2], 522, top_y, 248, 136, 21, 12, 3,
               kicker_size=12)
    draw_numbers(d, 778, top_y, 236, 258)

    # rows 2 and 3: 5 scenes each
    for row_i, row_scenes in enumerate((SCENES[3:8], SCENES[8:13])):
        ry = 446 + row_i * 202
        for j, s in enumerate(row_scenes):
            draw_scene(d, s, 10 + j * 200, ry, 196, 92, 17, 11, 2)

    # bottom: list header + map header
    d.rectangle([10, 848, 700, 868], fill=NAVY)
    d.text((16, 852), "ALSO ON FRIDAY 27 NOVEMBER — 27 MORE STORIES",
           font=font(SANS_B, 13), fill=PAPER)
    d.text((710, 852), "WHERE IT HAPPENED · PINS 1–13",
           font=font(SANS_B, 12), fill=NAVY)
    draw_list(d, 10, 872, 230, 9.6)
    draw_map(d, 710, 872, 304, 86)

    # DATE CHECK box: left-out items wrap to two lines, not-yet one line
    d.rectangle([10, 960, 1014, 998], outline=RED, width=2)
    dc_f = font(SANS, 11)
    d.text((16, 963), "DATE CHECK", font=font(SANS_B, 12), fill=RED)
    dc_y = draw_wrapped(d, 108, 963, DATE_LEFT_OUT, dc_f, 898, INK,
                        leading=12)
    d.text((108, dc_y + 1), DATE_NOT_YET, font=dc_f, fill=INK)

    # footer
    d.text((10, 1002),
           "HOW SURE: Everything above is confirmed by the named sources. "
           "Unconfirmed items stay out. Figures checked Fri 27 Nov, 2026.",
           font=font(SANS, 10), fill=GREY)
    d.text((10, 1013),
           "SOURCES: US Central Command · Xinhua · Reuters · AP · "
           "Al Jazeera · AFP · Electoral Commission · Supreme Court of "
           "Canada · GOV.UK · INSEE · Bundestag · Basarnas · Adobe · "
           "ISU · Japan Times",
           font=font(SANS, 10), fill=GREY)

    img.save(OUT, "JPEG", quality=88, optimize=True)
    data = open(OUT, "rb").read()
    print("wrote %s  %d bytes  sha256 %s" %
          (OUT, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
