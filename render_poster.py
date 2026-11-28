"""Draw the 27 November 2026 front page and write entry.png.

Original flat artwork only: rectangles, type, and simple shapes.
Run once while building; the committed PNG is what the grader copies.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (243, 236, 224)
INK = (26, 22, 18)
MUTED = (90, 82, 72)
RULE = (36, 30, 24)
RED = (166, 32, 32)
CARD = (252, 248, 241)
LINE = (214, 202, 184)
NAVY = (22, 48, 82)
GOLD = (212, 168, 62)
SEA = (46, 96, 132)
SAND = (214, 176, 122)
STORM = (74, 86, 102)
CREAM = (255, 250, 242)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap(draw: ImageDraw.ImageDraw, text: str, face: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = word if not current else f"{current} {word}"
        if draw.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    message: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    draw.text(xy, message, font=face, fill=fill)


def center(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    message: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    dy: int = 0,
) -> None:
    x0, y0, x1, y1 = box
    tw = draw.textlength(message, font=face)
    th = face.size
    text(draw, (int(x0 + (x1 - x0 - tw) / 2), int(y0 + (y1 - y0 - th) / 2) + dy), message, face, fill)


def kicker(draw: ImageDraw.ImageDraw, x: int, y: int, label: str) -> None:
    face = font(SANS_B, 15)
    text(draw, (x, y), label, face, RED)


def headline(draw: ImageDraw.ImageDraw, x: int, y: int, message: str, size: int, width: int) -> int:
    face = font(SERIF, size)
    lines = wrap(draw, message, face, width)
    for line in lines:
        text(draw, (x, y), line, face, INK)
        y += size + 4
    return y


def deck(draw: ImageDraw.ImageDraw, x: int, y: int, message: str, width: int, size: int = 20) -> int:
    face = font(SANS, size)
    lines = wrap(draw, message, face, width)
    for line in lines:
        text(draw, (x, y), line, face, MUTED)
        y += size + 5
    return y


def card(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    draw.rounded_rectangle(box, radius=14, fill=CARD, outline=LINE, width=2)


def paste_art(image: Image.Image, box: tuple[int, int, int, int], painter, bg: tuple[int, int, int]) -> None:
    """Draw on a tile the size of the box so marks cannot spill into the type."""
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    tile = Image.new("RGB", (width, height), bg)
    painter(ImageDraw.Draw(tile), width, height)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius=12, fill=255)
    image.paste(tile, (x0, y0), mask)


def eu_picture(art: ImageDraw.ImageDraw, w: int, h: int) -> None:
    art.rectangle((0, 0, w, h), fill=NAVY)
    cx, cy = w // 2, int(h * 0.42)
    radius = min(w, h) // 3
    # Twelve stars. The three dim stars are the states that blocked the loan.
    for i in range(12):
        ang = -math.pi / 2 + i * (2 * math.pi / 12)
        sx = cx + int(radius * math.cos(ang))
        sy = cy + int(radius * math.sin(ang))
        dim = i in (4, 5, 6)
        art.regular_polygon((sx, sy, 8), 5, rotation=0, fill=(90, 104, 124) if dim else GOLD)
    stamp = font(SANS_B, 26)
    art.rounded_rectangle((cx - 72, cy - 20, cx + 72, cy + 22), radius=6, fill=RED)
    center(art, (cx - 72, cy - 20, cx + 72, cy + 22), "NO DEAL", stamp, CREAM, dy=-1)
    note = font(SANS_B, 14)
    center(art, (8, h - 32, w - 8, h - 6), "24 OF 27  ·  DECEMBER", note, (232, 220, 190))


def city_alert(art: ImageDraw.ImageDraw, w: int, h: int) -> None:
    ground = int(h * 0.78)
    art.rectangle((0, 0, w, ground), fill=(176, 190, 204))
    art.rectangle((0, ground, w, h), fill=(214, 200, 180))
    roofs = (0.32, 0.58, 0.4, 0.86, 0.48, 0.7, 0.36)
    gap = 4
    block = (w - 16 - gap * (len(roofs) - 1)) // len(roofs)
    x = 8
    for index, frac in enumerate(roofs):
        top = ground - int((ground - 28) * frac)
        struck = index == 3
        art.rectangle((x, top, x + block, ground), fill=(120, 42, 32) if struck else INK)
        if struck:
            art.rectangle((x + 3, top + 8, x + block - 3, top + 16), fill=GOLD)
        x += block + gap
    cx = w // 2
    for rad in (18, 30, 42):
        art.arc((cx - rad, 4, cx + rad, 4 + rad), 210, 330, fill=RED, width=3)
    art.polygon([(cx, 14), (cx - 7, 28), (cx + 7, 28)], fill=RED)


def yemen_picture(art: ImageDraw.ImageDraw, w: int, h: int) -> None:
    art.rectangle((0, 0, w, h), fill=(86, 118, 146))
    art.polygon(
        [
            (8, h - 14),
            (18, int(h * 0.46)),
            (int(w * 0.42), int(h * 0.18)),
            (w - 14, int(h * 0.26)),
            (w - 10, int(h * 0.58)),
            (int(w * 0.58), h - 10),
        ],
        fill=SAND,
    )
    for mx, my in (
        (int(w * 0.36), int(h * 0.34)),
        (int(w * 0.58), int(h * 0.30)),
        (int(w * 0.50), int(h * 0.50)),
    ):
        art.line((mx - 7, my, mx + 7, my), fill=RED, width=3)
        art.line((mx, my - 7, mx, my + 7), fill=RED, width=3)


def hormuz_picture(art: ImageDraw.ImageDraw, w: int, h: int) -> None:
    art.rectangle((0, 0, w, h), fill=SEA)
    art.polygon([(0, 0), (w, 0), (w - 10, int(h * 0.26)), (0, int(h * 0.20))], fill=SAND)
    art.polygon([(0, h), (int(w * 0.28), int(h * 0.74)), (w, int(h * 0.70)), (w, h)], fill=(186, 146, 96))
    hull_y = int(h * 0.40)
    hull_x = int(w * 0.14)
    hull_w = int(w * 0.58)
    art.rounded_rectangle((hull_x, hull_y, hull_x + hull_w, hull_y + 16), radius=3, fill=(240, 236, 228))
    cabin = hull_x + int(hull_w * 0.62)
    art.rectangle((cabin, hull_y - 12, cabin + 18, hull_y + 2), fill=(52, 56, 62))
    art.polygon(
        [(cabin + 16, hull_y - 4), (cabin + 26, hull_y - 18), (cabin + 30, hull_y - 12), (cabin + 20, hull_y)],
        fill=(220, 84, 36),
    )
    mx, my = hull_x + int(hull_w * 0.28), hull_y + 32
    art.ellipse((mx - 5, my - 5, mx + 5, my + 5), fill=INK)
    for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9)):
        art.line((mx, my, mx + dx, my + dy), fill=INK, width=2)


def hunger_picture(art: ImageDraw.ImageDraw, w: int, h: int) -> None:
    art.rectangle((0, 0, w, h), fill=(232, 222, 204))
    # Sixteen hotspots. Five filled marks are the report's highest concern.
    highest = {0, 1, 2, 5, 6}
    pad = 14
    cell_w = (w - pad * 2) // 4
    cell_h = (h - pad * 2) // 4
    dot = min(cell_w, cell_h) - 8
    for n in range(16):
        col, row = n % 4, n // 4
        cx = pad + col * cell_w + (cell_w - dot) // 2
        cy = pad + row * cell_h + (cell_h - dot) // 2
        art.ellipse((cx, cy, cx + dot, cy + dot), fill=RED if n in highest else (168, 152, 128))


def stat_block(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    region: str,
    figure: str,
    label: str,
) -> None:
    card(draw, box)
    x0, y0, x1, _ = box
    kicker(draw, x0 + 14, y0 + 10, region)
    text(draw, (x0 + 14, y0 + 32), figure, font(SERIF, 34), INK)
    deck(draw, x0 + 14, y0 + 74, label, x1 - x0 - 28, size=16)


def story(
    image: Image.Image,
    box: tuple[int, int, int, int],
    picture: tuple[int, int, int, int],
    painter,
    region: str,
    title: str,
    body: str,
) -> None:
    draw = ImageDraw.Draw(image)
    card(draw, box)
    paste_art(image, picture, painter, CARD)
    draw = ImageDraw.Draw(image)
    x0, y0, x1, _ = box
    text_x = picture[2] + 16
    text_w = x1 - text_x - 16
    kicker(draw, text_x, y0 + 14, region)
    y = headline(draw, text_x, y0 + 38, title, 28, text_w)
    deck(draw, text_x, y + 6, body, text_w, 17)


def render() -> Image.Image:
    image = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, W, 8), fill=RED)
    mast = font(SANS_B, 16)
    text(draw, (28, 18), "THE WORLD TODAY", mast, INK)
    right = "ONE DAY'S NEWS, FROM EVERY REGION"
    text(draw, (W - 28 - int(draw.textlength(right, font=mast)), 18), right, mast, MUTED)

    date_face = font(SERIF, 42)
    date = "FRIDAY  27 NOVEMBER  2026"
    text(draw, (int((W - draw.textlength(date, font=date_face)) / 2), 40), date, date_face, RED)
    sub = font(SANS, 16)
    subline = "Events that happened, or were first reported, on this day"
    text(draw, (int((W - draw.textlength(subline, font=sub)) / 2), 90), subline, sub, MUTED)
    draw.line((24, 116, W - 24, 116), fill=INK, width=2)

    card(draw, (24, 128, 1000, 372))
    paste_art(image, (40, 144, 292, 356), eu_picture, NAVY)
    draw = ImageDraw.Draw(image)
    kicker(draw, 312, 142, "EUROPE  ·  BRUSSELS SUMMIT")
    y = headline(draw, 312, 166, "EU leaders leave with no budget deal", 36, 660)
    deck(
        draw,
        312,
        y + 4,
        "António Costa, early Friday: \"We didn't reach an agreement.\" No 2028-34 budget. A €45bn loan for Ukraine has 24 of 27. Czechia, Hungary and Slovakia stay out. Bulgaria would fund only the civilian part. The council returns in December.",
        660,
        20,
    )

    story(
        image,
        (24, 384, 500, 620),
        (40, 400, 196, 604),
        city_alert,
        "UKRAINE",
        "Kyiv warned of a mass strike",
        "Overnight air-raid alerts. Friday morning drones hit Dnipro and Kharkiv. Zelenskyy says a new mass Russian strike is being prepared.",
    )
    story(
        image,
        (524, 384, 1000, 620),
        (540, 400, 696, 604),
        yemen_picture,
        "YEMEN",
        "Both sides report new strikes",
        "The Saudi-led coalition says 50 Houthi targets were hit. Houthis say a Taiz strike killed 11, most of them children.",
    )
    story(
        image,
        (24, 632, 500, 868),
        (40, 648, 196, 852),
        hormuz_picture,
        "HORMUZ",
        "Guards say a tanker hit a mine",
        "Iran's IRGC: one tanker exploded off Oman's Ghanam Island; a second turned back. Unnamed, and not independently verified.",
    )
    story(
        image,
        (524, 632, 1000, 868),
        (540, 648, 696, 852),
        hunger_picture,
        "HUNGER",
        "UN names 16 food hotspots",
        "FAO and WFP on Friday. Worst: Sudan, South Sudan, Somalia, parts of Nigeria, Yemen. Famine risk in Sudan and South Sudan.",
    )

    draw = ImageDraw.Draw(image)
    stat_block(
        draw,
        (24, 880, 340, 1008),
        "NEW ZEALAND",
        "65 of 130",
        "Hung parliament. One seat short. Opportunity Party holds the balance.",
    )
    stat_block(
        draw,
        (354, 880, 670, 1008),
        "UNITED STATES",
        "480,000+",
        "East Coast power still out after the storm. Over 1,100 flights delayed.",
    )
    stat_block(
        draw,
        (684, 880, 1000, 1008),
        "SPAIN",
        "29 Nov",
        "Last campaign day. Sánchez still expects a left majority on Sunday.",
    )
    return image


def main() -> None:
    image = render()
    image.save("entry.png", "PNG", optimize=True)
    print(f"wrote entry.png {image.size}")


if __name__ == "__main__":
    main()
