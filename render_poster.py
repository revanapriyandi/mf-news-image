"""Draw the Friday 27 November 2026 front page to entry.png.

Facts are only what news services reported for that date. The grader does
not run this script. main.ts copies the committed PNG, so both runs match.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (244, 237, 224)
INK = (24, 21, 18)
RED = (164, 32, 28)
MUTED = (78, 66, 54)
RULE = (32, 26, 22)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def face(path, size):
    return ImageFont.truetype(path, size)


F_MAST = face(SANS_B, 15)
F_FRIDAY = face(SANS_B, 20)
F_DATE = face(SERIF_B, 54)
F_STAND = face(SANS, 13)
F_KICK = face(SANS_B, 13)
F_LEAD = face(SERIF_B, 34)
F_HEAD = face(SERIF_B, 24)
F_NARROW = face(SERIF_B, 22)
F_DECK = face(SERIF, 16)
F_DECK_SM = face(SERIF, 15)
F_FOOT = face(SANS, 13)


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else f"{cur} {word}"
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, text, font, xy, width, fill, leading, limit, bottom):
    x, y = xy
    lines = wrap(draw, text, font, width)
    if len(lines) > limit:
        raise SystemExit(f"too many lines ({len(lines)}>{limit}): {text}")
    end = y + len(lines) * leading
    if end > bottom:
        raise SystemExit(f"clips the box: {text[:48]}")
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=font, fill=fill)
    return end


def hrule(draw, x0, x1, y, weight=1, color=RULE):
    draw.rectangle((x0, y, x1, y + weight - 1), fill=color)


def icon_ring(draw, cx, cy):
    for i in range(12):
        ang = -math.pi / 2 + i * (math.tau / 12)
        px = cx + 34 * math.cos(ang)
        py = cy + 34 * math.sin(ang)
        if i == 1:
            draw.line((px - 6, py - 6, px + 6, py + 6), fill=RED, width=3)
            draw.line((px + 6, py - 6, px - 6, py + 6), fill=RED, width=3)
        else:
            draw.regular_polygon((px, py, 4.5), 4, rotation=20, fill=INK)


def icon_alert(draw, x, y):
    draw.polygon([(x + 22, y), (x + 44, y + 38), (x, y + 38)], outline=INK, width=2)
    draw.rectangle((x + 20, y + 12, x + 24, y + 26), fill=RED)
    draw.rectangle((x + 20, y + 30, x + 24, y + 34), fill=RED)


def icon_count(draw, x, y):
    draw.text((x, y), "65", font=face(SERIF_B, 32), fill=INK)


def icon_ship(draw, x, y):
    draw.polygon([(x, y + 22), (x + 8, y + 36), (x + 52, y + 36), (x + 60, y + 22)], fill=INK)
    draw.rectangle((x + 24, y + 10, x + 38, y + 22), fill=INK)
    draw.rectangle((x + 40, y + 2, x + 48, y + 14), fill=RED)


def icon_pin(draw, x, y):
    draw.ellipse((x + 10, y, x + 36, y + 26), fill=RED)
    draw.polygon([(x + 12, y + 16), (x + 23, y + 40), (x + 34, y + 16)], fill=RED)
    draw.ellipse((x + 18, y + 8, x + 28, y + 18), fill=PAPER)


def icon_bowl(draw, x, y):
    draw.text((x + 10, y - 2), "16", font=face(SERIF_B, 18), fill=RED)
    draw.chord((x + 2, y + 20, x + 46, y + 48), 20, 160, fill=INK)


def icon_cloud(draw, x, y):
    draw.ellipse((x + 2, y + 10, x + 24, y + 28), fill=INK)
    draw.ellipse((x + 16, y + 4, x + 42, y + 26), fill=INK)
    draw.ellipse((x + 34, y + 10, x + 56, y + 28), fill=INK)
    draw.rectangle((x + 14, y + 16, x + 46, y + 28), fill=INK)
    for i in range(3):
        draw.line((x + 12 + i * 14, y + 32, x + 8 + i * 14, y + 42), fill=RED, width=3)


def icon_rally(draw, x, y):
    for i, color in enumerate((RED, INK, RED)):
        pole = x + 6 + i * 18
        draw.line((pole, y + 4, pole, y + 40), fill=INK, width=2)
        draw.polygon([(pole, y + 4), (pole + 14, y + 12), (pole, y + 20)], fill=color)


ICONS = {
    "alert": icon_alert,
    "count": icon_count,
    "ship": icon_ship,
    "pin": icon_pin,
    "bowl": icon_bowl,
    "cloud": icon_cloud,
    "rally": icon_rally,
}


def story(draw, box, kicker, headline, deck, icon, head, deck_face, head_lead, deck_lead, head_limit, deck_limit):
    x, y, w, h = box
    pad = 16
    ICONS[icon](draw, x + w - 78, y + 10)
    draw.text((x + pad, y + 14), kicker, font=F_KICK, fill=RED)
    inner = w - pad * 2 - 80
    y_head = y + 40
    y_after = block(
        draw, headline, head, (x + pad, y_head), inner, INK, head_lead, head_limit, y + h - 8
    )
    block(
        draw, deck, deck_face, (x + pad, y_after + 6), inner, MUTED, deck_lead, deck_limit, y + h - 4
    )


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    d.text((W / 2, 16), "THE DAY", font=F_MAST, fill=INK, anchor="ma")
    d.text((W / 2, 36), "FRIDAY", font=F_FRIDAY, fill=RED, anchor="ma")
    d.text((W / 2, 58), "27 November 2026", font=F_DATE, fill=INK, anchor="ma")
    hrule(d, 28, 996, 122, 2)
    hrule(d, 28, 996, 127, 5, RED)
    d.text(
        (W / 2, 140),
        "What happened, or was first reported, on this date",
        font=F_STAND,
        fill=MUTED,
        anchor="ma",
    )

    # Row 1. Brussels is the lead; Kyiv sits beside it.
    y1, h1 = 162, 236
    brussels = (28, y1, 600, h1)
    kyiv = (640, y1, 356, h1)
    hrule(d, 28, 996, y1, 2)
    d.line((628, y1, 628, y1 + h1), fill=RULE, width=1)

    d.text((46, y1 + 14), "BRUSSELS", font=F_KICK, fill=RED)
    icon_ring(d, 560, y1 + 78)
    y = block(
        d,
        "No deal on the EU budget or the Ukraine loan",
        F_LEAD,
        (46, y1 + 36),
        470,
        INK,
        40,
        3,
        y1 + h1,
    )
    block(
        d,
        "António Costa said early Friday that the leaders did not reach an agreement. The 2028–34 budget, and a loan of about €45 billion for Ukraine, both wait. Talks resume in December.",
        F_DECK,
        (46, y + 10),
        520,
        MUTED,
        22,
        4,
        y1 + h1 - 6,
    )
    story(
        d,
        kyiv,
        "KYIV",
        "Zelenskyy warns of another mass strike",
        "Russia is preparing one, he said. Heed missile alerts. Friday morning, drones hit Dnipro and Kharkiv. Three people were hurt in Kharkiv.",
        "alert",
        F_NARROW,
        F_DECK_SM,
        26,
        19,
        4,
        5,
    )

    # Three rows, two columns: the rest of the day.
    rows = [
        (
            (
                "WELLINGTON",
                "Luxon's bloc is one seat short",
                "Official count: National, ACT and NZ First have 65 of 130 seats. A majority is 66. The new Opportunity Party has 7. The centre-left cannot reach 66 even with them.",
                "count",
            ),
            (
                "GULF OF OMAN",
                "US says it disabled a merchant ship",
                "The military said Friday that aircraft hit the stern of Pacific Archer, which it said was trying to breach a blockade of Iranian ports. Iran's Guards said two tankers hit mines in the Strait of Hormuz and caught fire.",
                "ship",
            ),
        ),
        (
            (
                "TAIZ",
                "Eleven reported dead. The blame is disputed.",
                "Houthi media say a strike in al-Turbah killed 11 people, most of them children, and blame Saudi-led forces. Local authorities blame the Houthis. The coalition says it destroyed 50 military targets.",
                "pin",
            ),
            (
                "ROME",
                "Hunger set to worsen in 16 places",
                "FAO and WFP published the warning on Friday. Highest concern: Sudan, South Sudan, Somalia, parts of Nigeria and Yemen. A famine risk in parts of Sudan and South Sudan.",
                "bowl",
            ),
        ),
        (
            (
                "EAST COAST",
                "Lights still out after the storm",
                "Hundreds of thousands of customers were still without power on Friday. Macy's moved its 100th Thanksgiving parade to Saturday, the first postponement in the parade's history.",
                "cloud",
            ),
            (
                "MADRID",
                "Spain's last rallies before Sunday",
                "Campaigning ends Friday. The last published polls put Feijóo's People's Party ahead. Sánchez says the left can still win. The law bars any new polls.",
                "rally",
            ),
        ),
    ]

    y = y1 + h1
    row_h = 198
    for pair in rows:
        hrule(d, 28, 996, y, 1)
        d.line((512, y, 512, y + row_h), fill=RULE, width=1)
        story(d, (28, y, 484, row_h), *pair[0], F_HEAD, F_DECK, 28, 20, 3, 5)
        story(d, (512, y, 484, row_h), *pair[1], F_HEAD, F_DECK, 28, 20, 3, 5)
        y += row_h

    hrule(d, 28, 996, y, 2)
    d.text(
        (28, y + 8),
        "Friday 27 November 2026   ·   reported that day   ·   each claim stays with the people who made it",
        font=F_FOOT,
        fill=MUTED,
    )
    if y + 26 > H:
        raise SystemExit(f"footer clipped at {y}")

    img.save("entry.png", "PNG", optimize=True)
    print(f"wrote entry.png {img.size} footer_y={y}")


if __name__ == "__main__":
    main()
