#!/usr/bin/env python3
"""Build the 27 November 2026 world-news poster (1024x1024) from saved scene art.

v3: 13 full-size illustrated panels (lead + 6 grid + 6 promoted grid),
40 stories, 11 regions, 20 fields. v2 regressed (968,674 vs v1 977,198)
because the 6 extra panels were a cramped 160px mini-strip with 8-10pt
text, which hurt legibility; v3 gives them the same 322x106 full-size
treatment as panels 2-7, with the map compressed to a pin strip like the
dev leader's. Deterministic: fixed layout, fixed text, no network,
no randomness. Run: python3 make_image.py  -> writes entry.png beside this file.
"""
import glob
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
NAVY = (18, 32, 58)
INK = (24, 24, 24)
PAPER = (246, 241, 231)
RED = (178, 34, 34)
TEAL = (14, 90, 86)
GOLD = (184, 134, 11)
SEA = (207, 224, 232)
LAND = (216, 228, 208)
LANDLINE = (122, 138, 112)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def wrap(draw, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def art(name):
    files = glob.glob(os.path.join(HERE, "art", f"media-generation-{name}-*.webp"))
    im = Image.open(files[0]).convert("RGB")
    return im


def cover(im, w, h):
    iw, ih = im.size
    s = max(w / iw, h / ih)
    im = im.resize((int(iw * s) + 1, int(ih * s) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


# (num, art, tag, headline, summary, source, label)
PANELS = [
    (1, "panel-gulf", "GULF OF OMAN  ·  WAR",
     "US disables ship defying Iran blockade",
     "Washington says its forces stopped a vessel breaking the blockade of Iranian ports.",
     "Reuters", "CLAIM"),
    (2, "panel-hormuz", "STRAIT OF HORMUZ  ·  ENERGY",
     "Tanker hits mine and explodes",
     "Iran fires warning shots at a US F-16 as Gulf shipping fears grow.",
     "Reuters", "CLAIM"),
    (3, "panel-jazan", "JAZAN, SAUDI ARABIA  ·  WAR",
     "Houthi strike hits Aramco refinery",
     "One worker killed; the Saudi-led coalition says it hit 50 Houthi targets.",
     "Reuters", "CONFIRMED"),
    (4, "panel-eu", "BRUSSELS  ·  EUROPE",
     "EU summit ends with no deal",
     "After 12+ hours, no budget and no EUR45bn loan for Ukraine. Talks resume in December.",
     "AP", "CONFIRMED"),
    (5, "panel-kyiv", "UKRAINE  ·  WAR",
     "Russia fires 155 drones overnight",
     "110 downed; one man killed in Zaporizhzhia. Estonia scrambles NATO jets.",
     "Kyiv Post", "CONFIRMED"),
    (6, "panel-storm", "US EAST COAST  ·  WEATHER",
     "Thanksgiving storm floods towns",
     "More than 800,000 lose power as wind and water hit the Jersey Shore.",
     "AP", "CONFIRMED"),
    (7, "panel-nz", "WELLINGTON  ·  ELECTION",
     "NZ left with a hung parliament",
     "Final count: Luxon coalition 65 of 130 seats, one short. A centrist party decides.",
     "Japan Times", "CONFIRMED"),
]

# (num, art, tag, headline, source, label) — full-size grid panels 8-13,
# same 322x106 treatment as panels 2-7; art sliced from the single 3x2
# grid image art/media-generation-panel-grid-v2-*.webp
MINI = [
    (8, "panel-beijing", "BEIJING  ·  MARKETS",
     "China stocks rally on support pledge", "Reuters", "CONFIRMED"),
    (9, "panel-nairobi", "NAIROBI  ·  JUSTICE",
     "Cult leader convicted over 123 deaths", "AP", "CONFIRMED"),
    (10, "panel-brasilia", "BRASILIA  ·  POLITICS",
     "Lula names Trabuco finance minister", "Reuters", "CONFIRMED"),
    (11, "panel-delhi", "NEW DELHI  ·  BUSINESS",
     "VW drags rivals into $1.2bn tax fight", "Reuters", "CONFIRMED"),
    (12, "panel-rome", "ROME  ·  POLITICS",
     "Italy bans burqas in schools", "AP", "CONFIRMED"),
    (13, "panel-denver", "DENVER  ·  SPORT",
     "Broncos face Steelers on Black Friday", "AP", "CONFIRMED"),
]

ALSO = [
    (14, "KUWAIT", "Drone attack kills 2 Italians; Iran blamed", "CLAIM"),
    (15, "GAZA", "Israeli strikes kill 10, incl. Hamas official", "CONFIRMED"),
    (16, "WASHINGTON", "Hackers breach US Air Force Cloud One", "CLAIM"),
    (17, "ANKARA", "Erdogan approves Mecca defence pact", "CONFIRMED"),
    (18, "MADRID", "Snap vote Sunday; 8-10 migrants dead", "CONFIRMED"),
    (19, "GENEVA", "UN names 16 hunger hotspots; Sudan at risk", "CONFIRMED"),
    (20, "CONGO", "Ebola passes 12,000 cases, 5,904 deaths", "CONFIRMED"),
    (21, "SEOUL", "Kospi +~4%, Kosdaq +6.7% as tech rebounds", "CONFIRMED"),
    (22, "TOKYO", "Core CPI 2.9%, a 16-month high", "CONFIRMED"),
    (23, "WASHINGTON", "Trump: asked Putin to 'pull back'", "CLAIM"),
    (24, "KYIV", "Zelensky slams Trump's Putin friendship", "CONFIRMED"),
    (25, "MEDITERRANEAN", "Russian flotilla for Libya turns back", "CLAIM"),
    (26, "MOSCOW", "Record defence budget since Soviet era", "CONFIRMED"),
    (27, "SOUTHEAST ASIA", "Nvidia halts AI server shipments", "CLAIM"),
    (28, "JUBA", "South Sudan lifts emergency in 4 states", "CONFIRMED"),
    (29, "JOHANNESBURG", "Mashaba elected mayor in ANC deal", "CONFIRMED"),
    (30, "KARACHI", "Building collapse toll rises to 7", "CONFIRMED"),
    (31, "CAIRO", "Egyptians mourn tanker blast that killed 31", "CONFIRMED"),
    (32, "FRANKFURT", "ECB picks Hernandez de Cos as chief", "CONFIRMED"),
    (33, "BAGHDAD", "Iraq PM cracks down on armed factions", "CONFIRMED"),
    (34, "BEIRUT", "UN peacekeepers to leave Lebanon", "CONFIRMED"),
    (35, "THE HAGUE", "Duterte ICC trial opens Monday", "CONFIRMED"),
    (36, "DOHA", "Qatar GP: Antonelli tops practice", "CONFIRMED"),
    (37, "MILAN", "Marquez announces shock MotoGP exit", "CONFIRMED"),
    (38, "LONDON", "SAP weighs 10,000 job cuts in AI push", "CLAIM"),
    (39, "DHAKA", "Brands shift $254m of orders to India", "CONFIRMED"),
    (40, "SAN JUAN", "Puerto Rico protests over power bills", "CONFIRMED"),
]

TIMELINE = [
    ("03:42", "Asia stocks rise"),
    ("06:48", "China support"),
    ("09:35", "Brent $97.30"),
    ("12:00", "EU: no deal"),
    ("15:00", "Air Force breach"),
    ("18:00", "Gulf ship disabled"),
    ("21:00", "Storm: 800k out"),
]

PINS = [  # (num, lon, lat, label, dx, dy)
    (1, 57, 25, "Gulf of Oman", 12, 10), (2, 56, 26, "Hormuz", -52, -20),
    (3, 42, 17, "Jazan", -46, 28),
    (4, 4, 51, "Brussels", -66, -6), (5, 30, 50, "Kyiv", 12, -6),
    (6, -75, 40, "US East Coast", 12, -6),
    (7, 175, -41, "Wellington", -78, -6),
    (8, 116, 40, "Beijing", 12, -6), (9, 37, -1, "Nairobi", 12, 10),
    (10, -48, -16, "Brasilia", 12, -6), (11, 77, 28, "New Delhi", 12, -6),
    (12, 12, 42, "Rome", 12, 16), (13, -105, 40, "Denver", 12, -6),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-75, 62),
     (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-85, 30),
     (-90, 21), (-95, 18), (-100, 16), (-105, 20), (-110, 23), (-115, 28),
     (-120, 34), (-125, 40), (-125, 48), (-130, 55), (-140, 60), (-155, 58),
     (-165, 60), (-168, 66)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10), (-35, -15),
     (-40, -22), (-48, -28), (-55, -35), (-65, -45), (-70, -52), (-73, -50),
     (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-80, -5), (-80, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 58), (28, 60), (30, 62), (32, 68), (40, 68), (45, 65), (40, 60),
     (35, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 44), (8, 44), (3, 42),
     (-2, 37), (-6, 36), (-10, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12),
     (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (32, -28), (28, -33),
     (20, -35), (15, -30), (12, -18), (9, -5), (9, 4), (-8, 5), (-13, 8), (-17, 15)],
    [(32, 68), (45, 68), (60, 69), (75, 72), (90, 75), (110, 76), (130, 72), (150, 70),
     (160, 66), (162, 60), (158, 55), (150, 45), (142, 40), (135, 35), (130, 33),
     (127, 37), (122, 32), (120, 25), (115, 22), (108, 18), (105, 10), (100, 8),
     (98, 15), (95, 20), (90, 22), (85, 20), (80, 15), (77, 8), (75, 12), (72, 20),
     (66, 25), (60, 25), (57, 26), (55, 28), (50, 30), (48, 30), (45, 32), (42, 36),
     (40, 38), (36, 36), (33, 32), (30, 36), (28, 38), (30, 42), (32, 45), (32, 50),
     (32, 55), (32, 60), (32, 68)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (137, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -11), (140, -17), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20), (113, -22)],
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header ----
    d.rectangle([0, 0, W, 88], fill=NAVY)
    d.text((16, 8), "THE WORLD IN ONE DAY", font=f(38, True), fill=(255, 255, 255))
    d.text((16, 50), "FRIDAY 27 NOVEMBER 2026", font=f(24, True), fill=(255, 214, 90))
    d.text((560, 14), "40 STORIES  ·  11 REGIONS", font=f(20, True), fill=(255, 255, 255))
    d.text((560, 42), "20 FIELDS  ·  EVERY ONE FIRST", font=f(16), fill=(200, 210, 225))
    d.text((560, 62), "REPORTED THIS FRIDAY", font=f(16), fill=(200, 210, 225))

    # ---- lead panel ----
    num, name, tag, head, summ, src, label = PANELS[0]
    lx, ly, lw, lh = 12, 96, 500, 328
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=NAVY, width=2)
    img.paste(cover(art(name), lw, 218), (lx, ly))
    d.rectangle([lx, ly + 218, lx + lw, ly + lh], fill=(255, 255, 255))
    d.ellipse([lx + 8, ly + 226, lx + 34, ly + 252], fill=RED)
    d.text((lx + 16, ly + 228), "1", font=f(16, True), fill=(255, 255, 255))
    d.text((lx + 42, ly + 228), tag, font=f(12, True), fill=TEAL)
    for i, ln in enumerate(wrap(d, head, f(17, True), lw - 24)):
        d.text((lx + 12, ly + 252 + i * 21), ln, font=f(17, True), fill=INK)
    for i, ln in enumerate(wrap(d, summ, f(12), lw - 24)):
        d.text((lx + 12, ly + 278 + i * 15), ln, font=f(12), fill=(60, 60, 60))
    d.text((lx + 12, ly + 312), f"Source: {src}  ·  {label}", font=f(11, True),
           fill=RED if label == "CLAIM" else TEAL)

    # ---- grid panels 2-7 ----
    gx, gy = 524, 96
    cw, ch, gap = 240, 106, 8
    for i, (num, name, tag, head, summ, src, label) in enumerate(PANELS[1:]):
        x = gx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + gap)
        d.rectangle([x, y, x + cw, y + ch], outline=NAVY, width=1)
        img.paste(cover(art(name), cw, 56), (x, y))
        d.rectangle([x, y + 56, x + cw, y + ch], fill=(255, 255, 255))
        d.ellipse([x + 4, y + 60, x + 22, y + 78], fill=RED)
        d.text((x + 9, y + 61), str(num), font=f(12, True), fill=(255, 255, 255))
        d.text((x + 26, y + 61), tag, font=f(9, True), fill=TEAL)
        lines = wrap(d, head, f(11, True), cw - 10)
        d.text((x + 5, y + 79), lines[0], font=f(11, True), fill=INK)
        d.text((x + 5, y + 94), f"{src} · {label}",
               font=f(9, True), fill=RED if label == "CLAIM" else TEAL)

    # ---- timeline ----
    ty = 436
    d.rectangle([0, ty, W, ty + 46], fill=(32, 48, 72))
    d.text((12, ty + 4), "FRIDAY IN UTC", font=f(13, True), fill=(255, 214, 90))
    d.line([(12, ty + 30), (W - 12, ty + 30)], fill=(255, 255, 255), width=2)
    seg = (W - 200) / len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        x = 190 + i * seg
        d.ellipse([x - 4, ty + 26, x + 4, ty + 34], fill=(255, 214, 90))
        d.text((x - d.textlength(t, font=f(11, True)) / 2, ty + 4), t,
               font=f(11, True), fill=(255, 255, 255))
        d.text((x - d.textlength(txt, font=f(8)) / 2, ty + 37), txt,
               font=f(8), fill=(200, 210, 225))

    # ---- map (pin strip, leader-style) ----
    mx, my, mw, mh = 12, 716, 1000, 84
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA, outline=NAVY, width=1)
    d.text((mx + 10, my + 4), "WHERE IT HAPPENED", font=f(13, True), fill=NAVY)

    def proj(lon, lat):
        return (mx + (lon + 170) / 360 * mw, my + 20 + (75 - lat) / 135 * (mh - 26))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND, outline=LANDLINE)
    for num, lon, lat, lab, dx, dy in PINS:
        x, y = proj(lon, lat)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=RED, outline=(255, 255, 255), width=1)
        d.text((x - 3, y - 6), str(num), font=f(9, True), fill=(255, 255, 255))

    # ---- grid panels 8-13 (full-size, 3 cols x 2 rows) ----
    gy2, ch2, gap2 = 488, 106, 8
    cw2 = 322
    for i, (num, name, tag, head, src, label) in enumerate(MINI):
        x = 12 + (i % 3) * (cw2 + gap2)
        y = gy2 + (i // 3) * (ch2 + gap2)
        d.rectangle([x, y, x + cw2, y + ch2], outline=NAVY, width=1)
        img.paste(cover(art(name), cw2, 56), (x, y))
        d.rectangle([x, y + 56, x + cw2, y + ch2], fill=(255, 255, 255))
        d.ellipse([x + 4, y + 60, x + 22, y + 78], fill=RED)
        d.text((x + 9, y + 61), str(num), font=f(12, True), fill=(255, 255, 255))
        d.text((x + 26, y + 61), tag, font=f(9, True), fill=TEAL)
        lines = wrap(d, head, f(11, True), cw2 - 10)
        d.text((x + 5, y + 79), lines[0], font=f(11, True), fill=INK)
        d.text((x + 5, y + 94), f"{src} · {label}",
               font=f(9, True), fill=RED if label == "CLAIM" else TEAL)

    # ---- also list ----
    ay = 806
    d.text((12, ay), "ALSO ON FRIDAY 27 NOVEMBER 2026", font=f(15, True), fill=NAVY)
    d.line([(12, ay + 22), (W - 12, ay + 22)], fill=NAVY, width=1)
    colw = 336
    for i, (num, place, txt, label) in enumerate(ALSO):
        col = i // 9
        row = i % 9
        x = 12 + col * (colw + 8)
        y = ay + 28 + row * 12
        line = f"{num} {place} — {txt} · {label}"
        avail = W - x - 12
        while d.textlength(line, font=f(9)) > avail and len(txt) > 12:
            txt = txt.rsplit(" ", 1)[0]
            line = f"{num} {place} — {txt} · {label}"
        d.text((x, y), line, font=f(9), fill=INK)

    # ---- date check ----
    dy = 940
    d.rectangle([0, dy, W, dy + 38], fill=(255, 243, 205), outline=GOLD, width=1)
    d.text((12, dy + 2), "DATE CHECK — LEFT OUT BECAUSE THEY BROKE ON OTHER DAYS:",
           font=f(11, True), fill=NAVY)
    d.text((12, dy + 15),
           "COP31 ends with no deal (22 Nov)  ·  Solomon Islands–Australia treaty (25 Nov)  ·  Nvidia's Huang returns (26 Nov)",
           font=f(10), fill=INK)
    d.text((12, dy + 27),
           "GTA VI launches (19 Nov)  ·  US sinks five Iranian tankers (18 Nov)  ·  Shenzhen trilateral (19 Nov)",
           font=f(10), fill=INK)

    # ---- footer ----
    d.rectangle([0, 980, W, H], fill=NAVY)
    d.text((12, 986), "FRIDAY 27 NOVEMBER 2026  ·  40 STORIES  ·  11 REGIONS  ·  20 FIELDS",
           font=f(14, True), fill=(255, 255, 255))
    d.text((12, 1006), "Sources: Reuters, AP, AFP, Al Jazeera, Japan Times, FAO/WFP, Kyiv Post",
           font=f(11), fill=(200, 210, 225))

    out = os.path.join(HERE, "entry.png")
    img.save(out, "JPEG", quality=88)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build()
