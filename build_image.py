#!/usr/bin/env python3
"""Draw entry.png for the news-image-20261203 bounty.

One 1024x1024 picture summing up Thursday 3 December 2026: a cream
masthead naming the day, a wide hero panel on the tanker that exploded
on a sea mine in the Strait of Hormuz, then the rest of the day's news
in seven colour-coded region panels plus a world-and-markets panel.
Everything is drawn with PIL shapes and TrueType type; no randomness
and no timestamps, so the PNG is byte-for-byte reproducible.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 24

BG = (11, 16, 32)
PANEL = (21, 29, 56)
EDGE = (42, 55, 102)
CREAM = (245, 239, 224)
CREAM_INK = (27, 33, 56)
CREAM_SUB = (96, 92, 74)
BODY = (233, 237, 247)
SUB = (154, 167, 199)
DIM = (107, 119, 153)
HERO_BG = (110, 28, 26)
HERO_EDGE = (168, 74, 54)
HERO_INK = (251, 238, 220)
HERO_SUB = (232, 201, 168)
HERO_KICK = (244, 178, 120)

ACCENT = {
    "MIDDLE EAST": (217, 142, 43),
    "EUROPE": (74, 127, 212),
    "NORTH AMERICA": (201, 79, 79),
    "ASIA": (199, 91, 143),
    "AFRICA": (139, 111, 199),
    "SOUTH AMERICA": (63, 169, 124),
    "OCEANIA": (47, 163, 184),
    "WORLD & MARKETS": (124, 141, 176),
}

FONT_DIRS = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
     "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"),
]
SERIF = SANS = SANS_B = None
for serif, sans, sans_b in FONT_DIRS:
    if os.path.exists(serif) and os.path.exists(sans):
        SERIF, SANS = serif, sans
        SANS_B = sans_b if os.path.exists(sans_b) else sans
        break
if SERIF is None:
    raise SystemExit("no usable TrueType fonts found")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w, max_lines=2):
    """Greedy word wrap; returns at most max_lines lines (last ellipsised)."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines and cur:
        lines.append(cur)
    if len(lines) == max_lines:
        joined = " ".join(lines)
        if joined != text:
            last = lines[-1]
            while last and draw.textlength(last + "…", font=fnt) > max_w:
                last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
            lines[-1] = last + "…"
    return lines


def draw_story(draw, x, y, w, headline, source, fnt, tag_fnt, bullet_rgb):
    """Draw one story: accent bullet, wrapped headline, muted source tag.

    Returns the y just below the story."""
    draw.rectangle([x, y + 5, x + 6, y + 11], fill=bullet_rgb)
    text_x = x + 14
    text_w = w - 14
    lines = wrap(draw, headline, fnt, text_w, max_lines=2)
    if len(lines) > 1:
        print(f"wrap: {headline!r}", flush=True)
    line_h = 15
    for i, line in enumerate(lines):
        draw.text((text_x, y + i * line_h), line, font=fnt, fill=BODY)
    if source:
        last = lines[-1]
        last_w = draw.textlength(last, font=fnt)
        tag = " · " + source
        if text_x + last_w + draw.textlength(tag, font=tag_fnt) <= x + w:
            draw.text((text_x + last_w, y + (len(lines) - 1) * line_h + 1),
                      tag, font=tag_fnt, fill=DIM)
    return y + len(lines) * line_h + 2


def draw_tanker(draw, x0, y0, x1, y1):
    """Flat illustration: a tanker ablaze in a strait, mine in the water."""
    # Sky: warm dusk gradient.
    for i in range(y0, y1):
        t = (i - y0) / max(1, (y1 - y0))
        r = int(146 + (88 - 146) * t)
        g = int(58 + (30 - 58) * t)
        b = int(38 + (34 - 38) * t)
        draw.line([(x0, i), (x1, i)], fill=(r, g, b))
    sea_y = y1 - 34
    draw.rectangle([x0, sea_y, x1, y1], fill=(18, 38, 66))
    for wx in range(x0 + 8, x1 - 10, 26):
        draw.arc([wx, sea_y + 8, wx + 18, sea_y + 18], 180, 360,
                 fill=(70, 110, 160), width=2)
    # Smoke column.
    for cx, cy, cr in [(x0 + 52, y0 + 46, 13), (x0 + 44, y0 + 30, 16),
                       (x0 + 58, y0 + 16, 12), (x0 + 40, y0 + 6, 9)]:
        draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(64, 58, 60))
    # Hull and deck.
    hull_y = sea_y - 16
    draw.polygon([(x0 + 14, hull_y), (x1 - 30, hull_y), (x1 - 48, sea_y + 6),
                  (x0 + 34, sea_y + 6)], fill=(24, 26, 34))
    draw.rectangle([x0 + 30, hull_y - 8, x1 - 70, hull_y], fill=(52, 40, 36))
    # Bridge tower and funnel at the stern (right side).
    draw.rectangle([x1 - 66, hull_y - 34, x1 - 44, hull_y - 8],
                   fill=(226, 220, 206))
    draw.rectangle([x1 - 62, hull_y - 30, x1 - 48, hull_y - 24],
                   fill=(30, 40, 60))
    draw.rectangle([x1 - 40, hull_y - 28, x1 - 30, hull_y - 8],
                   fill=(40, 40, 48))
    # Flames at the bow (left side, where the mine struck).
    fx, fy = x0 + 40, hull_y - 6
    draw.polygon([(fx - 18, fy), (fx - 13, fy - 22), (fx - 7, fy - 10),
                  (fx - 2, fy - 34), (fx + 4, fy - 14), (fx + 11, fy - 40),
                  (fx + 17, fy - 16), (fx + 23, fy - 26), (fx + 28, fy)],
                 fill=(232, 106, 32))
    draw.polygon([(fx - 10, fy), (fx - 4, fy - 16), (fx + 2, fy - 7),
                  (fx + 9, fy - 24), (fx + 15, fy - 9), (fx + 20, fy)],
                 fill=(248, 190, 60))
    draw.ellipse([fx - 4, fy - 10, fx + 14, fy + 2], fill=(252, 226, 140))
    # Sea mine bobbing near the bow.
    mx, my = x0 + 30, sea_y + 16
    draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(16, 18, 24))
    for dx, dy in [(-10, 0), (10, 0), (0, -10), (-7, -7), (7, -7)]:
        draw.line([(mx, my), (mx + dx, my + dy)], fill=(16, 18, 24), width=2)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    f_title = font(SERIF, 40)
    f_sub = font(SANS_B, 15)
    f_mast_small = font(SANS, 13)
    f_kick = font(SANS_B, 13)
    f_hero = font(SERIF, 28)
    f_hero_body = font(SANS, 15)
    f_region = font(SANS_B, 15)
    f_story = font(SANS, 13)
    f_tag = font(SANS, 11)
    f_foot = font(SANS, 12)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([MARGIN, 20, W - MARGIN, 100], fill=CREAM)
    title = "THURSDAY 3 DECEMBER 2026"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 30), title, font=f_title, fill=CREAM_INK)
    sub = "THE WORLD IN ONE DAY — 45 STORIES FROM 7 REGIONS"
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 76), sub, font=f_sub, fill=CREAM_SUB)

    # ---- Hero panel -----------------------------------------------------
    hy0, hy1 = 110, 270
    d.rectangle([MARGIN, hy0, W - MARGIN, hy1], fill=HERO_BG,
                outline=HERO_EDGE, width=2)
    d.text((MARGIN + 18, hy0 + 12), "MIDDLE EAST · STRAIT OF HORMUZ · TOP STORY",
           font=f_kick, fill=HERO_KICK)
    hero_lines = wrap(d, "Tanker explodes on a sea mine in the Strait of Hormuz",
                      f_hero, 560, max_lines=2)
    y = hy0 + 36
    for line in hero_lines:
        d.text((MARGIN + 18, y), line, font=f_hero, fill=HERO_INK)
        y += 34
    hero_body = ("Iran's Revolutionary Guards say the tanker hit a mine "
                 "leaving by an unauthorized southern route under US "
                 "aircraft cover.")
    for line in wrap(d, hero_body, f_hero_body, 560, max_lines=2):
        d.text((MARGIN + 18, y + 4), line, font=f_hero_body, fill=HERO_SUB)
        y += 20
    d.text((MARGIN + 18, y + 6), "— Reuters", font=f_tag, fill=HERO_KICK)
    draw_tanker(d, W - MARGIN - 330, hy0 + 14, W - MARGIN - 16, hy1 - 14)

    # ---- Region panels --------------------------------------------------
    regions = [
        ("MIDDLE EAST", [
            ("Israel: Bennett's six allies break ranks to back Eisenkot", "Reuters"),
            ("Houthi missile debris injures four people in Riyadh", "Al Jazeera"),
            ("US Treasury cuts off UBL's UAE branches over Iran evasion", "Reuters"),
            ("Trump makes Syria eligible for US military assistance", "The Hill"),
            ("Gaza storms flood 20,000 makeshift shelters", "wire reports"),
            ("Kuwait attack review: 'every effort' made, Army finds", "AP"),
        ]),
        ("EUROPE", [
            ("Russian strikes kill 25 in Ukraine; German embassy hit", "BBC"),
            ("Kyiv shopping-centre strike kills four, mayor confirms", "BBC"),
            ("Denmark and France sign nuclear-deterrence pact", "Reuters"),
            ("Norway ousts Nobel Peace Prize chair after 125 years", "BBC"),
            ("Vatican review faults Church's care of abuse survivors", "Reuters"),
            ("Ford to end vehicle production at Cologne plant in 2028", "reports"),
            ("London Tube drivers launch pre-Christmas strike wave", "reports"),
        ]),
        ("NORTH AMERICA", [
            ("Warren Buffett, the 'Oracle of Omaha', dies aged 96", "AP"),
            ("Senate unanimously passes Epstein Files Transparency Act II", "reports"),
            ("Nvidia's Huang faces Senate grilling over chips to China", "AP"),
            ("Bitcoin slides 14% to about $52,000 on NSA crypto warning", "CoinDesk"),
            ("Court clears execution of Fort Hood shooter on Saturday", "WSJ"),
            ("Canada takes export permits offline after AI cyberattack", "reports"),
        ]),
        ("ASIA", [
            ("Kim Jong Un in Beijing: Xi hails 'common destiny'", "reports"),
            ("Japan on alert as China flies East China Sea patrols", "Reuters"),
            ("Nepal flood toll nearly doubles to 5,366", "BBC"),
            ("India joins UN high human-development group, 127 of 193", "UN"),
            ("Duterte's ICC trial over drug-war killings opens", "reports"),
            ("UNESCO lists Chinese cuisine as intangible heritage", "UNESCO"),
        ]),
        ("AFRICA", [
            ("Over 100 feared dead on migrant boat reaching Mauritania", "IOM"),
            ("Kenya begins first commercial oil production in Turkana", "reports"),
            ("Gambia votes with marbles as Barrow seeks third term", "reports"),
            ("UN chief: famine signs flashing red across the Horn", "UN"),
            ("Uganda music star Jose Chameleone dies aged 47", "AP"),
        ]),
        ("SOUTH AMERICA", [
            ("Mercosur summit: Lula presses unity as partners go solo", "Reuters"),
            ("Brazil weighs solo trade deal with Canada", "Reuters"),
            ("Argentina beat Brazil 1-0 at the Maracana in qualifying", "reports"),
            ("BHP and Lundin approve $8.7bn Vicuna copper-gold project", "reports"),
            ("El Nino shrinks Lago Grande by 70%, threatens 14 villages", "reports"),
        ]),
        ("OCEANIA", [
            ("Australia's first summer heatwave: every state tops 40C", "reports"),
            ("Hunter Valley coal mine extended to 2045 (429Mt)", "reports"),
            ("Fiji drought leaves 92 communities without water", "reports"),
            ("NZ commits $20m-plus as Pacific battles El Nino drought", "reports"),
            ("Lyon breaks silence on Test snub after 577 wickets", "reports"),
        ]),
        ("WORLD & MARKETS", [
            ("WMO: this El Nino is the strongest since records began", "BBC"),
            ("Google launches Gemini 4 Live, 'three times faster' AI", "reports"),
            ("Spotify Wrapped: Bad Bunny most-streamed a record 5th time", "Spotify"),
            ("Markets slip; Salesforce falls 9% despite earnings beat", "reports"),
        ]),
    ]

    grid_y0 = 280
    grid_y1 = 966
    gap = 12
    col_w = (W - 2 * MARGIN - gap) // 2
    row_h = (grid_y1 - grid_y0 - 3 * gap) // 4
    total = 1  # the hero story
    for idx, (name, stories) in enumerate(regions):
        col, row = idx % 2, idx // 2
        x = MARGIN + col * (col_w + gap)
        y = grid_y0 + row * (row_h + gap)
        accent = ACCENT[name]
        d.rectangle([x, y, x + col_w, y + row_h], fill=PANEL, outline=EDGE,
                    width=1)
        d.rectangle([x, y, x + col_w, y + 27], fill=(17, 24, 48))
        d.rectangle([x, y, x + 5, y + 27], fill=accent)
        d.text((x + 13, y + 5), name, font=f_region, fill=BODY)
        count = str(len(stories))
        cw = d.textlength(count, font=f_region)
        d.text((x + col_w - 12 - cw, y + 5), count, font=f_region, fill=accent)
        sy = y + 33
        for headline, source in stories:
            sy = draw_story(d, x + 12, sy, col_w - 24, headline, source,
                            f_story, f_tag, accent)
            total += 1
            if sy > y + row_h - 6:
                raise SystemExit(f"panel overflow: {name} at y={sy}")

    # ---- Footer ---------------------------------------------------------
    foot = ("Sources: Reuters · BBC · AP · Al Jazeera · CNBC · IOM · WMO · wire reports of 3 Dec 2026"
            "   |   Events reported on 3 December 2026, all time zones")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 976), foot, font=f_foot, fill=DIM)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    print(f"wrote {out}: {os.path.getsize(out)} bytes, {total} stories")


if __name__ == "__main__":
    main()
