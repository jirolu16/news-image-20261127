#!/usr/bin/env python3
"""Render the news-image-20261127 front page: one 1024x1024 PNG summing
up the verified world news of Friday 27 November 2026.

Deterministic: no randomness, no timestamps, no network calls. Fonts are
loaded from the fonts/ folder beside this script. Run:
    python3 draw.py
which writes entry.png next to this script.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE, "fonts")
W, H = 1024, 1024
MAX_BYTES = 1048576

PAPER = (250, 246, 236)
INK = (24, 24, 24)
NAVY = (18, 32, 64)
RED = (178, 34, 34)
GREY = (90, 90, 90)
LIGHT_GREY = (220, 216, 206)
CARD = (255, 253, 247)
OCEAN = (214, 231, 240)
LAND = (216, 210, 192)

# Region -> colour (used in the tally bar, panel accents, map pins, legend).
REGIONS = [
    ("MIDDLE EAST", 6, (176, 48, 48)),
    ("EUROPE", 10, (31, 78, 156)),
    ("NORTH AMERICA", 5, (138, 109, 31)),
    ("AFRICA", 6, (46, 125, 50)),
    ("ASIA", 6, (194, 24, 91)),
    ("SOUTH AMERICA", 2, (106, 27, 154)),
    ("OCEANIA", 1, (0, 131, 143)),
    ("GLOBAL", 2, (69, 90, 100)),
    ("CARIBBEAN", 1, (239, 108, 0)),
]
REGION_COLOR = {name: color for name, _n, color in REGIONS}

CERT_COLOR = {
    "OFFICIAL": (31, 78, 156),
    "CONFIRMED": (46, 125, 50),
    "REPORTED": (176, 124, 0),
    "CLAIM": (176, 48, 48),
}


def serif(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf"), size)


def sans(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), size)


def sans_b(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), size)


def tw(draw, text, font):
    """Pixel width of text with the given font."""
    return draw.textlength(text, font=font)


def wrap(draw, text, font, max_w):
    """Wrap text to fit max_w, returning a list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if tw(draw, trial, font) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def wrap_limit(draw, text, font, max_w, max_lines):
    """Wrap text, truncating to max_lines with an ellipsis if needed."""
    lines = wrap(draw, text, font, max_w)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and tw(draw, lines[-1] + " ...", font) > max_w:
        lines[-1] = lines[-1][:-1]
    lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def fit_font(draw, text, start_size, max_w, min_size, bold=True):
    """Largest font size (bold sans unless asked) that fits text on one line."""
    size = start_size
    while size > min_size:
        font = sans_b(size) if bold else sans(size)
        if tw(draw, text, font) <= max_w:
            return font
        size -= 1
    return sans_b(min_size) if bold else sans(min_size)


def center(draw, x0, x1, y, text, font, fill):
    w = tw(draw, text, font)
    draw.text(((x0 + x1 - w) / 2, y), text, font=font, fill=fill)


# ---------------------------------------------------------------- data ----
# 13 main panels: number, location, region, field, certainty, stat, scene
# kind, headline, summary, sources, map pin (lon, lat).
PANELS = [
    dict(n=1, loc="GULF OF OMAN", region="MIDDLE EAST", field="CONFLICT",
         cert="OFFICIAL", stat="15th VESSEL DISABLED", scene="ship",
         head="US disables second ship trying to breach Iran port blockade",
         summ="US aircraft hit the stern of the Palau-flagged Pacific Archer, killing its propulsion.",
         src="CBS News · Al Jazeera · US Central Command", lon=57, lat=25),
    dict(n=2, loc="PENNSYLVANIA, USA", region="NORTH AMERICA", field="DISASTER",
         cert="CONFIRMED", stat="400 FLIGHTS CANCELLED", scene="storm",
         head="Thanksgiving storms leave hundreds of thousands without power",
         summ="Storms hit both US coasts; Pennsylvania hardest hit. Macy's "
              "moved its 100th parade to Saturday.",
         src="BBC · The Guardian · UPI", lon=-77, lat=41),
    dict(n=3, loc="MADRID, SPAIN", region="EUROPE", field="POLITICS",
         cert="CONFIRMED", stat="8 YEARS AT STAKE", scene="ballot",
         head="Spain votes Sunday as conservatives lead polls",
         summ="Sanchez made a final pitch on Friday, trailing in polls. The People's Party may need Vox.",
         src="BBC · Al Jazeera · RFI", lon=-3.7, lat=40.4),
    dict(n=4, loc="ITURI, DR CONGO", region="AFRICA", field="HEALTH",
         cert="CONFIRMED", stat="12,000 CASES · 5,900 DEAD", scene="virus",
         head="Congo Ebola outbreak passes 12,000 cases",
         summ="Second-largest Ebola outbreak on record. Fighting disrupts containment.",
         src="CBC · UPI · NPR", lon=29.5, lat=1.8),
    dict(n=5, loc="KYIV, UKRAINE", region="EUROPE", field="CONFLICT",
         cert="REPORTED", stat="ELECTRICITY EXPORTS HALTED", scene="pylon",
         head="Russian strikes hit Ukraine's energy as winter sets in",
         summ="Russian drones hit energy, rail sites. Ukraine halted electricity exports.",
         src="Euronews · PBS NewsHour · Le Monde", lon=30.5, lat=50.5),
    dict(n=6, loc="BRUSSELS, BELGIUM", region="EUROPE", field="POLITICS",
         cert="CONFIRMED", stat="$1.7tn BUDGET STALLED", scene="parliament",
         head="EU leaders fail to agree budget; Ukraine loan in limbo",
         summ="No deal on the $1.7tn 2028-2034 budget. Ukraine's extra loan is on hold.",
         src="CNBC · PBS NewsHour · Euronews", lon=4.35, lat=50.85),
    dict(n=7, loc="SHANGHAI, CHINA", region="ASIA", field="MARKETS",
         cert="CONFIRMED", stat="+3.74% SHANGHAI", scene="chart",
         head="Chinese stocks post biggest gain in two years",
         summ="Shanghai rose 3.74% and Hang Seng 3.32%. Factory profits grow again.",
         src="CNBC · France 24", lon=121.5, lat=31.2),
    dict(n=8, loc="WASHINGTON DC", region="NORTH AMERICA", field="SPACE",
         cert="OFFICIAL", stat="1,000,000 SATELLITES", scene="satellite",
         head="FCC approves SpaceX plan for one million satellites",
         summ="FCC authorised SpaceX to launch up to one million satellites for Starmind.",
         src="Al Jazeera · The Guardian · AFP", lon=-77, lat=38.9),
    dict(n=9, loc="MALINDI, KENYA", region="AFRICA", field="JUSTICE",
         cert="CONFIRMED", stat="123 MORE DEATHS", scene="scales",
         head="Kenyan cult leader convicted over further 123 deaths",
         summ="Mackenzie guilty of manslaughter over 123 followers who starved.",
         src="Al Jazeera · BBC · UPI", lon=40.1, lat=-3.2),
    dict(n=10, loc="KUWAIT", region="MIDDLE EAST", field="CONFLICT",
         cert="REPORTED", stat="2 ITALIANS KILLED", scene="drone",
         head="Two Italians killed in drone strike on Kuwaiti military site",
         summ="Two Italian Rheinmetall technicians died maintaining Kuwaiti air defences.",
         src="Euronews · CBS · UPI", lon=48, lat=29.4),
    dict(n=11, loc="GAZA CITY", region="MIDDLE EAST", field="CONFLICT",
         cert="REPORTED", stat="4 KILLED IN GAZA", scene="pin",
         head="Israeli strikes kill 4 in Gaza; Hamas chief's son survives",
         summ="Israeli strikes killed four Palestinians; Hamas chief's son survived.",
         src="Al Jazeera · Middle East Eye", lon=34.5, lat=31.5),
    dict(n=12, loc="BERLIN, GERMANY", region="EUROPE", field="POLITICS",
         cert="CONFIRMED", stat="BIGGEST SINCE COLD WAR", scene="tank",
         head="Germany approves record defense rise in budget",
         summ="Germany's largest defence rise since the Cold War, after a hard fight.",
         src="El Pais · CNBC", lon=13.4, lat=52.5),
    dict(n=13, loc="TOKYO, JAPAN", region="ASIA", field="SPORT",
         cert="OFFICIAL", stat="114.81 WORLD RECORD", scene="skater",
         head="Malinin sets men's short program world record in Tokyo",
         summ="Malinin scored 114.81 at the NHK Trophy, beating Chen's 113.97.",
         src="AFP via France 24 · AP · Reuters", lon=139.7, lat=35.7),
]

# 26 briefs: (number, bold lead, rest of one-liner, source).
BRIEFS = [
    (14, "Zelensky:", "calls Trump-Putin friendship strange; Ukraine offers Black Sea ceasefire", "BBC", "EUROPE"),
    (15, "Mecca pact:", "states condemn Houthi attacks on Saudi Arabia", "Al Jazeera", "MIDDLE EAST"),
    (16, "Baghdad:", "moves to control Kurdish oil exports and borders", "Al Jazeera", "MIDDLE EAST"),
    (17, "US tariffs:", "new plan draws pushback; Japan rates could rise to 15%", "Japan Times", "NORTH AMERICA"),
    (18, "UK economy:", "Norse Atlantic bankrupt; Poundland collapses; bills to rise 26%", "CNBC", "EUROPE"),
    (19, "Oil:", "slips near $91; OPEC+ faces tough talks as Iraq seeks higher quota", "OilPrice", "MIDDLE EAST"),
    (20, "AI shares:", "rebound as Nvidia CEO returns; Sandisk gains 16%", "CNBC", "NORTH AMERICA"),
    (21, "Estonia:", "to close all five road crossings with Russia on 1 Dec", "Euronews", "EUROPE"),
    (22, "Taiwan:", "holds local elections seen as test for Lai government", "The Guardian", "ASIA"),
    (23, "Uganda:", "tests Moderna Ebola vaccine as Congo outbreak grows", "Asharq Al-Awsat", "AFRICA"),
    (24, "Hera:", "reveals stadium-sized crater on asteroid hit by NASA probe", "Phys.org", "GLOBAL"),
    (25, "Climate:", "Earth exceeds 2C of warming for seven straight days, a first", "Phys.org", "GLOBAL"),
    (26, "UN:", "warns of hunger across 16 hotspots; Sudan a top concern", "CBC", "AFRICA"),
    (27, "Canary Is.:", "eight migrants found dead off El Hierro", "Al Jazeera", "EUROPE"),
    (28, "Egypt:", "detains driver after Cairo tanker fire kills 31", "Sky News", "AFRICA"),
    (29, "Bangladesh:", "garment workers clash with police over wage; $254m orders moved", "The Business Standard", "ASIA"),
    (30, "Lula:", "picks banker Trabuco as finance minister", "MercoPress", "SOUTH AMERICA"),
    (31, "Mexico:", "files complaint over DEA tip line", "Al Jazeera", "NORTH AMERICA"),
    (32, "Venezuela:", "to repeal law barring opposition figures", "Al Jazeera", "SOUTH AMERICA"),
    (33, "Australia:", "clears 20% gas reservation for LNG exporters", "Japan Times", "OCEANIA"),
    (34, "Tokyo:", "inflation 2.9% supports BOJ rate hike; yen at 159.5", "Japan Times", "ASIA"),
    (35, "Lukoil:", "consortium agrees to buy its overseas assets", "AP", "EUROPE"),
    (36, "UK migration:", "falls to 77,000, lowest since 1997", "SCMP", "EUROPE"),
    (37, "Africa:", "satellite data shows coastal cities sinking", "BBC Science", "AFRICA"),
    (38, "Kim Jong Un:", "calls for bigger nuclear arsenal", "NPR", "ASIA"),
    (39, "Cuba:", "cargo ship sinks off coast; one dead, three missing", "Asharq Al-Awsat", "CARIBBEAN"),
]

# UTC timeline: (time, short label). Verified times only.
TIMELINE = [
    ("00:07", "M5.1 Solomon Is."),
    ("02:13", "M5.0 Vanuatu"),
    ("02:44", "M4.0 Aegean Sea"),
    ("03:17", "M4.1 Maluku Sea"),
    ("07:00", "Shanghai +3.74%"),
    ("17:47", "Malinin 114.81 WR"),
    ("21:00", "S&P 500 +1.6%"),
    ("21:54", "M2.5 New Hampshire"),
]

EXCLUDED = ("Left out - other days' news: Spain's election is Sun 29 Nov, "
            "Taiwan votes Sat 28 Nov, Macy's parade moved to Sat 28 Nov, "
            "Estonia border closure takes effect 1 Dec, Cairo tanker crash "
            "was Wed 25 Nov, NASA's DART hit Dimorphos in 2022, Sinner's "
            "Australian Open is Jan 2027.")

LEGEND = ("CONFIRMED = 2+ outlets  ·  OFFICIAL = on the record  ·  "
          "REPORTED = one wire  ·  CLAIM = one side's account")

# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-65, 44), (-75, 35), (-80, 26),
     (-85, 20), (-95, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 64), (-35, 68), (-25, 70), (-20, 74),
     (-30, 76), (-45, 76), (-55, 72), (-58, 64)],
    # South America
    [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40),
     (-73, -25), (-80, -15), (-81, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70),
     (40, 68), (45, 65), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (20, 40), (15, 38), (12, 44), (8, 44), (3, 42), (0, 38), (-5, 36)],
    # Africa
    [(-6, 35), (-10, 31), (-17, 15), (-17, 5), (-12, -5), (-9, -13),
     (8, -18), (12, -26), (20, -35), (26, -34), (33, -26), (35, -18),
     (40, -10), (42, -1), (48, 5), (51, 11), (43, 12), (38, 18), (35, 28),
     (32, 31), (25, 32), (19, 33), (10, 37), (0, 36)],
    # Asia
    [(40, 68), (50, 70), (60, 70), (70, 73), (80, 73), (90, 75), (100, 77),
     (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 45), (135, 43), (130, 40), (127, 38), (122, 32),
     (120, 28), (115, 22), (108, 18), (105, 10), (100, 8), (98, 12),
     (95, 16), (92, 20), (88, 22), (85, 18), (80, 15), (77, 8), (74, 20),
     (70, 23), (66, 25), (62, 25), (57, 26), (52, 27), (48, 30), (44, 29),
     (40, 32), (36, 36), (36, 42), (40, 46), (42, 50), (45, 55), (48, 60),
     (50, 65), (45, 68)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
]

# ------------------------------------------------------- vector scenes ----
# Each painter draws a simple geometric icon inside (x0, y0, x1, y1), which
# is the scene area above the stat strip. cx/cy = centre, s = scale.

def _star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((cx + rr * math.cos(math.radians(ang)),
                    cy + rr * math.sin(math.radians(ang))))
    d.polygon(pts, fill=fill)


def scene_ship(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(52, 96, 140))
    d.rectangle([x0, cy + 12 * s, x1, y1], fill=(30, 70, 110))
    d.polygon([(cx - 52 * s, cy + 2 * s), (cx + 52 * s, cy + 2 * s),
               (cx + 42 * s, cy + 14 * s), (cx - 42 * s, cy + 14 * s)],
              fill=(40, 40, 44))
    for i, col in enumerate([(178, 34, 34), (31, 78, 156), (230, 180, 40)]):
        d.rectangle([cx - 34 * s + i * 20 * s, cy - 12 * s,
                     cx - 18 * s + i * 20 * s, cy + 2 * s], fill=col)
    d.rectangle([cx + 30 * s, cy - 16 * s, cx + 44 * s, cy + 2 * s],
                fill=(240, 240, 235))
    d.line([cx + 44 * s, cy - 16 * s, cx + 44 * s, cy - 26 * s],
           fill=(240, 240, 235), width=2)
    _star(d, cx - 52 * s, cy - 6 * s, 9 * s, (255, 170, 0))


def scene_storm(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(58, 68, 88))
    for dx, dy, r in [(-30, -8, 16), (-8, -12, 19), (16, -8, 15), (34, -4, 11)]:
        d.ellipse([cx + (dx - r) * s, cy + (dy - r) * s,
                   cx + (dx + r) * s, cy + (dy + r) * s], fill=(200, 205, 212))
    d.polygon([(cx + 4 * s, cy + 2 * s), (cx - 4 * s, cy + 14 * s),
               (cx + 1 * s, cy + 14 * s), (cx - 4 * s, cy + 26 * s),
               (cx + 8 * s, cy + 10 * s), (cx + 3 * s, cy + 10 * s)],
              fill=(255, 214, 0))
    for dx in (-28, -14, 0, 14, 28):
        d.line([cx + dx * s, cy + 16 * s, cx + (dx - 3) * s, cy + 24 * s],
               fill=(140, 170, 210), width=2)


def scene_ballot(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(240, 234, 220))
    d.polygon([(cx - 8 * s, cy - 26 * s), (cx + 14 * s, cy - 26 * s),
               (cx + 10 * s, cy - 4 * s), (cx - 12 * s, cy - 4 * s)],
              fill=(255, 255, 255), outline=(24, 24, 24))
    d.line([cx - 4 * s, cy - 18 * s, cx + 2 * s, cy - 12 * s,
            cx + 10 * s, cy - 22 * s], fill=(46, 125, 50), width=3)
    d.rectangle([cx - 30 * s, cy - 4 * s, cx + 30 * s, cy + 22 * s],
                fill=(31, 78, 156))
    d.rectangle([cx - 18 * s, cy - 4 * s, cx + 18 * s, cy - 1 * s],
                fill=(24, 24, 24))
    d.rectangle([cx - 22 * s, cy + 22 * s, cx + 22 * s, cy + 26 * s],
                fill=(24, 24, 24))


def scene_virus(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    import math
    d.rectangle([x0, y0, x1, y1], fill=(30, 70, 50))
    for i in range(12):
        ang = math.radians(i * 30)
        d.line([cx + 13 * s * math.cos(ang), cy + 13 * s * math.sin(ang),
                cx + 21 * s * math.cos(ang), cy + 21 * s * math.sin(ang)],
               fill=(120, 200, 120), width=3)
        d.ellipse([cx + 21 * s * math.cos(ang) - 3 * s,
                   cy + 21 * s * math.sin(ang) - 3 * s,
                   cx + 21 * s * math.cos(ang) + 3 * s,
                   cy + 21 * s * math.sin(ang) + 3 * s],
                  fill=(120, 200, 120))
    d.ellipse([cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s],
              fill=(46, 125, 50), outline=(120, 200, 120), width=2)
    for dx, dy in [(-6, -4), (5, -6), (0, 5), (7, 4), (-7, 6)]:
        d.ellipse([cx + dx * s - 2.5 * s, cy + dy * s - 2.5 * s,
                   cx + dx * s + 2.5 * s, cy + dy * s + 2.5 * s],
                  fill=(180, 230, 180))


def scene_pylon(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(226, 232, 238))
    d.line([cx - 18 * s, cy + 24 * s, cx, cy - 24 * s], fill=(60, 60, 60), width=3)
    d.line([cx + 18 * s, cy + 24 * s, cx, cy - 24 * s], fill=(60, 60, 60), width=3)
    d.line([cx - 12 * s, cy + 8 * s, cx + 12 * s, cy + 8 * s],
           fill=(60, 60, 60), width=2)
    d.line([cx - 6 * s, cy - 8 * s, cx + 6 * s, cy - 8 * s],
           fill=(60, 60, 60), width=2)
    d.line([cx - 26 * s, cy - 18 * s, cx + 26 * s, cy - 18 * s],
           fill=(60, 60, 60), width=3)
    d.polygon([(cx + 30 * s, cy - 14 * s), (cx + 24 * s, cy - 2 * s),
               (cx + 29 * s, cy - 2 * s), (cx + 24 * s, cy + 10 * s),
               (cx + 34 * s, cy - 6 * s), (cx + 29 * s, cy - 6 * s)],
              fill=(255, 180, 0))
    d.line([x0, cy - 18 * s, cx - 26 * s, cy - 18 * s], fill=(90, 90, 90), width=1)
    d.line([cx + 26 * s, cy - 18 * s, x1, cy - 18 * s], fill=(90, 90, 90), width=1)


def scene_parliament(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 214))
    d.polygon([(cx - 34 * s, cy - 6 * s), (cx, cy - 24 * s),
               (cx + 34 * s, cy - 6 * s)], fill=(120, 90, 50))
    d.ellipse([cx - 5 * s, cy - 17 * s, cx + 5 * s, cy - 7 * s],
              fill=(240, 240, 235))
    for i in range(5):
        dx = -28 * s + i * 14 * s
        d.rectangle([dx - 3 * s, cy - 6 * s, dx + 3 * s, cy + 18 * s],
                    fill=(250, 248, 240), outline=(120, 90, 50))
    d.rectangle([cx - 38 * s, cy + 18 * s, cx + 38 * s, cy + 24 * s],
                fill=(120, 90, 50))
    d.line([cx, cy - 24 * s, cx, cy - 32 * s], fill=(60, 60, 60), width=2)
    d.polygon([(cx, cy - 32 * s), (cx, cy - 26 * s), (cx + 10 * s, cy - 29 * s)],
              fill=(31, 78, 156))


def scene_chart(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255))
    for i, h in enumerate([8, 13, 11, 18, 24]):
        bx = cx - 34 * s + i * 13 * s
        d.rectangle([bx, cy + 16 * s - h * s, bx + 9 * s, cy + 16 * s],
                    fill=(46, 125, 50) if i != 2 else (200, 60, 60))
    pts = [(cx - 34 * s, cy + 10 * s), (cx - 18 * s, cy + 2 * s),
           (cx - 4 * s, cy + 6 * s), (cx + 12 * s, cy - 8 * s),
           (cx + 30 * s, cy - 20 * s)]
    d.line(pts, fill=(31, 78, 156), width=3)
    d.polygon([(cx + 30 * s, cy - 20 * s), (cx + 20 * s, cy - 20 * s),
               (cx + 30 * s, cy - 10 * s)], fill=(31, 78, 156))


def scene_satellite(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(16, 24, 48))
    for dx, dy in [(-40, -18), (-20, -22), (30, -20), (42, 6), (-42, 12), (10, -26)]:
        d.ellipse([cx + dx * s - 1.5 * s, cy + dy * s - 1.5 * s,
                   cx + dx * s + 1.5 * s, cy + dy * s + 1.5 * s],
                  fill=(255, 255, 255))
    d.ellipse([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=(90, 120, 180), width=1)
    d.rectangle([cx - 34 * s, cy - 6 * s, cx - 10 * s, cy + 6 * s],
                fill=(31, 78, 156), outline=(120, 170, 220))
    d.rectangle([cx + 10 * s, cy - 6 * s, cx + 34 * s, cy + 6 * s],
                fill=(31, 78, 156), outline=(120, 170, 220))
    d.rectangle([cx - 10 * s, cy - 9 * s, cx + 10 * s, cy + 9 * s],
                fill=(230, 180, 40), outline=(255, 255, 255))
    d.line([cx, cy - 9 * s, cx + 8 * s, cy - 18 * s], fill=(255, 255, 255), width=2)
    d.ellipse([cx + 5 * s, cy - 21 * s, cx + 11 * s, cy - 15 * s],
              outline=(255, 255, 255), width=2)


def scene_scales(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 214))
    d.rectangle([cx - 2 * s, cy - 22 * s, cx + 2 * s, cy + 22 * s],
                fill=(120, 90, 50))
    d.line([cx - 30 * s, cy - 14 * s, cx + 30 * s, cy - 14 * s],
           fill=(120, 90, 50), width=3)
    d.ellipse([cx - 4 * s, cy - 26 * s, cx + 4 * s, cy - 18 * s],
              fill=(230, 180, 40))
    for side in (-1, 1):
        px = cx + side * 30 * s
        d.line([px, cy - 14 * s, px - 10 * s, cy + 2 * s], fill=(120, 90, 50), width=2)
        d.line([px, cy - 14 * s, px + 10 * s, cy + 2 * s], fill=(120, 90, 50), width=2)
        d.pieslice([px - 11 * s, cy - 2 * s, px + 11 * s, cy + 10 * s],
                   0, 180, fill=(230, 180, 40))
    d.rectangle([cx - 14 * s, cy + 22 * s, cx + 14 * s, cy + 26 * s],
                fill=(120, 90, 50))


def scene_drone(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(214, 226, 238))
    d.line([cx - 26 * s, cy - 12 * s, cx + 26 * s, cy + 12 * s],
           fill=(60, 60, 60), width=3)
    d.line([cx - 26 * s, cy + 12 * s, cx + 26 * s, cy - 12 * s],
           fill=(60, 60, 60), width=3)
    d.ellipse([cx - 10 * s, cy - 7 * s, cx + 10 * s, cy + 7 * s],
              fill=(40, 40, 44))
    d.ellipse([cx - 4 * s, cy - 3 * s, cx + 4 * s, cy + 3 * s],
              fill=(178, 34, 34))
    for dx, dy in [(-26, -12), (26, -12), (-26, 12), (26, 12)]:
        d.ellipse([cx + dx * s - 8 * s, cy + dy * s - 2 * s,
                   cx + dx * s + 8 * s, cy + dy * s + 2 * s],
                  outline=(60, 60, 60), width=2)
    _star(d, cx + 40 * s, cy - 14 * s, 7 * s, (255, 170, 0))


def scene_pin(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(226, 236, 226))
    d.ellipse([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=(180, 190, 180), width=1)
    d.ellipse([cx - 15 * s, cy - 24 * s, cx + 15 * s, cy + 6 * s],
              fill=(178, 34, 34))
    d.polygon([(cx - 13 * s, cy - 2 * s), (cx + 13 * s, cy - 2 * s),
               (cx, cy + 22 * s)], fill=(178, 34, 34))
    d.ellipse([cx - 6 * s, cy - 15 * s, cx + 6 * s, cy - 3 * s],
              fill=(255, 255, 255))


def scene_tank(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(232, 226, 210))
    d.line([x0, cy + 20 * s, x1, cy + 20 * s], fill=(120, 110, 90), width=2)
    d.rectangle([cx - 34 * s, cy + 2 * s, cx + 30 * s, cy + 16 * s],
                fill=(70, 90, 50))
    d.rectangle([cx - 16 * s, cy - 10 * s, cx + 10 * s, cy + 2 * s],
                fill=(90, 110, 66))
    d.line([cx + 10 * s, cy - 7 * s, cx + 38 * s, cy - 7 * s],
           fill=(60, 60, 60), width=4)
    for i in range(4):
        wx = cx - 26 * s + i * 16 * s
        d.ellipse([wx - 5 * s, cy + 12 * s, wx + 5 * s, cy + 22 * s],
                  fill=(40, 40, 40))
    _star(d, cx - 42 * s, cy - 16 * s, 6 * s, (230, 180, 40))


def scene_skater(d, x0, y0, x1, y1):
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 44.0
    d.rectangle([x0, y0, x1, y1], fill=(190, 220, 240))
    d.rectangle([x0, cy + 18 * s, x1, y1], fill=(220, 238, 248))
    d.ellipse([cx - 6 * s, cy - 24 * s, cx + 6 * s, cy - 12 * s],
              fill=(24, 24, 24))
    d.line([cx, cy - 12 * s, cx + 2 * s, cy + 2 * s], fill=(178, 34, 34), width=4)
    d.line([cx, cy - 8 * s, cx - 12 * s, cy + 2 * s], fill=(178, 34, 34), width=3)
    d.line([cx, cy - 8 * s, cx + 12 * s, cy - 12 * s], fill=(178, 34, 34), width=3)
    d.line([cx + 2 * s, cy + 2 * s, cx - 8 * s, cy + 18 * s],
           fill=(24, 24, 24), width=3)
    d.line([cx + 2 * s, cy + 2 * s, cx + 14 * s, cy + 18 * s],
           fill=(24, 24, 24), width=3)
    d.line([cx - 12 * s, cy + 18 * s, cx - 2 * s, cy + 18 * s],
           fill=(120, 120, 120), width=2)
    d.line([cx + 10 * s, cy + 18 * s, cx + 20 * s, cy + 18 * s],
           fill=(120, 120, 120), width=2)
    for dx in (-30, 28):
        d.line([cx + dx * s, cy + 8 * s, cx + (dx + 8) * s, cy + 8 * s],
               fill=(255, 255, 255), width=2)


SCENES = {
    "ship": scene_ship, "storm": scene_storm, "ballot": scene_ballot,
    "virus": scene_virus, "pylon": scene_pylon, "parliament": scene_parliament,
    "chart": scene_chart, "satellite": scene_satellite, "scales": scene_scales,
    "drone": scene_drone, "pin": scene_pin, "tank": scene_tank,
    "skater": scene_skater,
}

# ------------------------------------------------------------- layout -----
MARGIN = 10
CONTENT_W = W - 2 * MARGIN


def draw_cert_badge(d, x1, y, text):
    """Right-aligned certainty badge ending at x1, top at y. Returns its x0."""
    font = sans_b(9)
    w = tw(d, text, font) + 12
    x0 = x1 - w
    col = CERT_COLOR[text]
    d.rounded_rectangle([x0, y, x1, y + 14], radius=3, fill=col)
    d.text((x0 + 6, y + 2), text, font=font, fill=(255, 255, 255))
    return x0


def draw_panel(d, p, x, y, w, h, big):
    """One numbered story panel. big=True for the 3 wide top-row panels."""
    accent = REGION_COLOR[p["region"]]
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=accent, width=2)
    d.rectangle([x, y, x + w, y + 3], fill=accent)
    px, py = x + 6, y + 7
    # Number badge
    r = 11 if big else 10
    d.ellipse([px, py, px + 2 * r, py + 2 * r], fill=accent)
    num_font = sans_b(12 if big else 11)
    num = str(p["n"])
    d.text((px + r - tw(d, num, num_font) / 2, py + r - 7), num,
           font=num_font, fill=(255, 255, 255))
    # Location + field tag: shrink, then drop the field, then truncate
    tag_x = px + 2 * r + 6
    badge_w = 78 if big else 72
    avail = x + w - 6 - badge_w - tag_x - 4
    tag_size = 10 if big else 9
    tag = "%s · %s" % (p["loc"], p["field"])
    while tag_size > 7 and tw(d, tag, sans_b(tag_size)) > avail:
        tag_size -= 1
    if tw(d, tag, sans_b(tag_size)) > avail:
        tag = p["loc"]
        while tag_size > 7 and tw(d, tag, sans_b(tag_size)) > avail:
            tag_size -= 1
    if tw(d, tag, sans_b(tag_size)) > avail:
        while (tw(d, tag + "...", sans_b(tag_size)) > avail
               and len(tag) > 4):
            tag = tag[:-1]
        tag = tag.rstrip() + "..."
    d.text((tag_x, py + 2), tag, font=sans_b(tag_size), fill=accent)
    draw_cert_badge(d, x + w - 6, py, p["cert"])
    # Scene + stat strip
    scene_y0 = y + 28 if big else y + 26
    scene_h = 54 if big else 42
    scene_y1 = scene_y0 + scene_h
    stat_h = 20 if big else 17
    SCENES[p["scene"]](d, x + 6, scene_y0, x + w - 6, scene_y1 - stat_h)
    d.rectangle([x + 6, scene_y1 - stat_h, x + w - 6, scene_y1],
                fill=(24, 24, 24))
    stat_font = fit_font(d, p["stat"], 15 if big else 12,
                         w - 16, 9 if big else 8)
    center(d, x + 6, x + w - 6, scene_y1 - stat_h + (4 if big else 3),
           p["stat"], stat_font, (255, 255, 255))
    # Headline
    head_y = scene_y1 + 4
    head_size = 15 if big else 12
    head_font = sans_b(head_size)
    head_lines = wrap(d, p["head"], head_font, w - 12)
    while len(head_lines) > 2 and head_size > 10:
        head_size -= 1
        head_font = sans_b(head_size)
        head_lines = wrap(d, p["head"], head_font, w - 12)
    for i, line in enumerate(head_lines[:2]):
        d.text((x + 6, head_y + i * (head_size + 2)), line,
               font=head_font, fill=INK)
    head_h = len(head_lines[:2]) * (head_size + 2)
    # Summary
    summ_y = head_y + head_h + 1
    summ_font = sans(11 if big else 9)
    max_summ = 2
    summ_lines = wrap_limit(d, p["summ"], summ_font, w - 12, max_summ)
    for i, line in enumerate(summ_lines):
        d.text((x + 6, summ_y + i * (12 if big else 11)), line,
               font=summ_font, fill=(50, 50, 50))
    # Source credit at the bottom
    src_font = sans(8 if big else 8)
    d.text((x + 6, y + h - 12), p["src"], font=src_font, fill=GREY)


def draw_map(d, x, y, w, h):
    """World map with numbered pins 1-13 plus a region colour legend."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=NAVY, width=1)
    d.text((x + 6, y + 5), "WHERE IT HAPPENED · PINS 1-13",
           font=sans_b(10), fill=NAVY)
    mx0, my0 = x + 6, y + 22
    mx1, my1 = x + w - 6, y + h - 100
    d.rectangle([mx0, my0, mx1, my1], fill=OCEAN, outline=LIGHT_GREY)
    # Graticule
    for lon in range(-150, 181, 30):
        gx = mx0 + (lon + 180) / 360.0 * (mx1 - mx0)
        d.line([gx, my0, gx, my1], fill=(200, 216, 226), width=1)
    for lat in (-30, 0, 30, 60):
        gy = my0 + (85 - lat) / 145.0 * (my1 - my0)
        d.line([mx0, gy, mx1, gy], fill=(200, 216, 226), width=1)

    def to_xy(lon, lat):
        return (mx0 + (lon + 180) / 360.0 * (mx1 - mx0),
                my0 + (85 - lat) / 145.0 * (my1 - my0))

    for poly in CONTINENTS:
        d.polygon([to_xy(lon, lat) for lon, lat in poly],
                  fill=LAND, outline=(150, 144, 128))
    # Pins (drawn in panel order so later pins sit on top)
    PIN_NUDGE = {2: (-9, 7), 8: (10, -8), 10: (0, -8), 11: (-7, 8)}
    for p in PANELS:
        px, py = to_xy(p["lon"], p["lat"])
        dx, dy = PIN_NUDGE.get(p["n"], (0, 0))
        px, py = px + dx, py + dy
        col = REGION_COLOR[p["region"]]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col,
                  outline=(255, 255, 255), width=1)
        num = str(p["n"])
        nf = sans_b(8)
        d.text((px - tw(d, num, nf) / 2, py - 5), num, font=nf,
               fill=(255, 255, 255))
    # Legend: two columns of region colours + counts
    ly = my1 + 8
    d.text((x + 6, ly), "REGIONS:", font=sans_b(9), fill=INK)
    ly += 13
    leg_font = sans(9)
    for i, (name, count, col) in enumerate(REGIONS):
        col_x = x + 6 + (i % 2) * 148
        row_y = ly + (i // 2) * 13
        d.rectangle([col_x, row_y + 1, col_x + 9, row_y + 10], fill=col)
        d.text((col_x + 13, row_y),
               "%s %d" % (name.title(), count), font=leg_font, fill=INK)
    d.text((x + 6, y + h - 13),
           "Pins 1-13 locate the illustrated panels above.",
           font=sans(8), fill=GREY)

# ------------------------------------------------------------- header -----
def draw_header(d):
    # Counter strip
    d.rectangle([MARGIN, 8, W - MARGIN, 30], fill=NAVY)
    center(d, MARGIN, W - MARGIN, 12,
           "39 DATED STORIES · 9 REGIONS · 14 FIELDS · ALL FROM FRI 27 NOV 2026",
           sans_b(14), (255, 255, 255))
    # Giant serif date masthead
    mast = serif(56)
    center(d, MARGIN, W - MARGIN, 34, "Friday 27 November 2026",
           mast, NAVY)
    # Red sub-headline: the day's four biggest threads
    center(d, MARGIN, W - MARGIN, 98,
           "US disables second ship in Iran blockade · Thanksgiving storms cut "
           "power · Spain votes Sunday · Ebola passes 12,000",
           sans_b(12), RED)
    # Region tally bar: nine equal coloured segments with counts
    seg_w = CONTENT_W / len(REGIONS)
    y = 118
    for i, (name, count, col) in enumerate(REGIONS):
        x0 = MARGIN + i * seg_w
        d.rectangle([x0, y, x0 + seg_w - 1, y + 24], fill=col)
        label = "%s %d" % (name, count)
        rsize = 11
        while rsize > 9 and tw(d, label, sans_b(rsize)) > seg_w - 4:
            rsize -= 1
        center(d, x0, x0 + seg_w, y + 6, label,
               sans_b(rsize), (255, 255, 255))
    # UTC timeline strip
    y = 146
    d.rectangle([MARGIN, y, W - MARGIN, y + 22], fill=(24, 24, 24))
    d.rectangle([MARGIN, y, MARGIN + 66, y + 22], fill=RED)
    center(d, MARGIN, MARGIN + 66, y + 5, "FRI UTC", sans_b(11),
           (255, 255, 255))
    size = 9
    while size >= 8:
        font = sans(size)
        bfont = sans_b(size)
        parts = []
        total = 0
        for t, label in TIMELINE:
            total += tw(d, t + " ", bfont) + tw(d, label, font)
        total += 7 * tw(d, "  •  ", font)
        if total <= CONTENT_W - 76:
            break
        size -= 1
    tx = MARGIN + 74
    for i, (t, label) in enumerate(TIMELINE):
        d.text((tx, y + 5), t + " ", font=bfont, fill=(255, 214, 0))
        tx += tw(d, t + " ", bfont)
        d.text((tx, y + 5), label, font=font, fill=(255, 255, 255))
        tx += tw(d, label, font)
        if i < len(TIMELINE) - 1:
            d.text((tx, y + 5), "  •  ", font=font, fill=(150, 150, 150))
            tx += tw(d, "  •  ", font)


# ------------------------------------------------------------- briefs -----
def draw_briefs(d, x, y, w, h):
    d.text((x, y), "ALSO ON FRIDAY 27 NOVEMBER — 26 MORE DATED BRIEFS",
           font=sans_b(11), fill=RED)
    col_w = (w - 12) // 2
    row_h = 21
    top = y + 18
    font = sans(9)
    bfont = sans_b(9)
    for idx, (n, lead, rest, src, region) in enumerate(BRIEFS):
        col = idx // 13
        row = idx % 13
        bx = x + col * (col_w + 12)
        by = top + row * row_h
        colr = REGION_COLOR[region]
        # Number badge
        d.rectangle([bx, by, bx + 17, by + 14], fill=colr)
        ns = str(n)
        d.text((bx + 8.5 - tw(d, ns, sans_b(8)) / 2, by + 2), ns,
               font=sans_b(8), fill=(255, 255, 255))
        # One-liner, wrapped to at most two lines, bold lead on line 1
        text = "%s %s — %s" % (lead, rest, src)
        text_w = col_w - 21
        lines = wrap_limit(d, text, font, text_w - 8, 2)
        for li, line in enumerate(lines):
            ly = by + li * 11
            if li == 0 and line.startswith(lead):
                bold_part = lead
                d.text((bx + 21, ly), bold_part, font=bfont, fill=INK)
                rest_part = line[len(bold_part):]
                d.text((bx + 21 + tw(d, bold_part, bfont), ly), rest_part,
                       font=font, fill=INK)
            else:
                d.text((bx + 21, ly), line, font=font, fill=INK)


# --------------------------------------------------------- date check -----
def draw_date_check(d, y, h):
    d.rectangle([MARGIN, y, W - MARGIN, y + h], fill=(255, 250, 244),
                outline=RED, width=2)
    d.rectangle([MARGIN, y, MARGIN + 96, y + h], fill=RED)
    d.text((MARGIN + 48 - tw(d, "DATE", sans_b(14)) / 2, y + 24),
           "DATE", font=sans_b(14), fill=(255, 255, 255))
    d.text((MARGIN + 48 - tw(d, "CHECK", sans_b(14)) / 2, y + 42),
           "CHECK", font=sans_b(14), fill=(255, 255, 255))
    tx = MARGIN + 106
    tw_max = W - MARGIN - tx - 6
    font = sans(10)
    lines = wrap(d, EXCLUDED, font, tw_max)
    for i, line in enumerate(lines[:2]):
        d.text((tx, y + 7 + i * 13), line, font=font, fill=INK)
    d.line([tx, y + 38, W - MARGIN - 6, y + 38], fill=LIGHT_GREY, width=1)
    d.text((tx, y + 44), LEGEND, font=sans_b(9), fill=INK)
    times = "Times UTC · pictures drawn in code, not photos"
    d.text((W - MARGIN - 6 - tw(d, times, sans(9)), y + 44), times,
           font=sans(9), fill=GREY)
    d.text((tx, y + 62),
           "All 39 stories happened or were first reported on Friday "
           "27 November 2026 (UTC).",
           font=sans(10), fill=INK)


# --------------------------------------------------------------- main -----
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    # Row 1: three wide panels
    row1_y, row1_h, row1_w = 172, 162, 330
    for i, p in enumerate(PANELS[:3]):
        draw_panel(d, p, MARGIN + i * (row1_w + 7), row1_y, row1_w, row1_h,
                   big=True)
    # Rows 2-3: five panels each
    row_w = 196
    for r, row in enumerate((PANELS[3:8], PANELS[8:13])):
        ry = 338 + r * 144
        for i, p in enumerate(row):
            draw_panel(d, p, MARGIN + i * (row_w + 6), ry, row_w, 140,
                       big=False)
    # Map (left) + briefs (right)
    draw_map(d, MARGIN, 626, 300, 300)
    draw_briefs(d, 320, 626, W - MARGIN - 320, 300)
    # Date-check footer
    draw_date_check(d, 930, 84)
    return img


if __name__ == "__main__":
    out = os.path.join(BASE, "entry.png")
    img = render()
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%dx%d, %d bytes, limit %d)" % (out, W, H, size, MAX_BYTES))
    assert size <= MAX_BYTES, "entry.png exceeds the 1,048,576 byte limit"
