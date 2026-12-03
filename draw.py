#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news summary image (1024x1024 PNG).

Layout (fresh, broadsheet style): a light ink-teal masthead on off-white
paper, then a full-width lead story with a large serif headline, then the
remaining seven stories in two varied rows (three wide columns, then four
narrow columns), and a footer strip with the "Also:" items. All drawing is
PIL shapes and text only; no external images.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: ink-teal broadsheet on off-white paper, red used sparingly
PAPER = (250, 248, 240)
INK = (16, 58, 62)          # deep ink teal
TEAL = (13, 96, 96)         # main accent teal
TEAL_SOFT = (58, 128, 128)
RULE = (16, 58, 62)
RED = (178, 34, 34)         # sparing accent: one rule + kicker
BODY = (52, 58, 60)
MUTED = (110, 108, 98)
CARD = (255, 253, 247)
CARD_LINE = (214, 208, 192)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_MAST = font("DejaVuSerif-Bold.ttf", 46)
F_DATE = font("DejaVuSans-Bold.ttf", 20)
F_KICK = font("DejaVuSans-Bold.ttf", 14)
F_LEAD_HEAD = font("DejaVuSerif-Bold.ttf", 38)
F_LEAD_BODY = font("DejaVuSans.ttf", 19)
F_TAG = font("DejaVuSans-Bold.ttf", 14)
F_HEAD3 = font("DejaVuSans-Bold.ttf", 21)
F_BODY3 = font("DejaVuSans.ttf", 16)
F_HEAD4 = font("DejaVuSans-Bold.ttf", 19)
F_BODY4 = font("DejaVuSans.ttf", 15)
F_SRC = font("DejaVuSans.ttf", 13)
F_FOOT = font("DejaVuSans.ttf", 15)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 15)


def wrap(d, text, fnt, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
def icon_flags(d, cx, cy, s, color):
    """Two upright flags flanking a capitol dome (diplomacy)."""
    # dome building
    d.polygon([(cx - s * 0.9, cy + s * 0.9), (cx - s * 0.9, cy + s * 0.25),
               (cx - s * 0.55, cy - s * 0.1), (cx, cy - s * 0.45),
               (cx + s * 0.55, cy - s * 0.1), (cx + s * 0.9, cy + s * 0.25),
               (cx + s * 0.9, cy + s * 0.9)], fill=color)
    d.rectangle([cx - s * 1.05, cy + s * 0.9, cx + s * 1.05, cy + s * 1.1],
                fill=color)
    # flag poles with rectangular flags, left red, right teal
    d.line([cx - s * 1.15, cy - s * 1.35, cx - s * 1.15, cy - s * 0.35],
           fill=color, width=5)
    d.rectangle([cx - s * 1.15, cy - s * 1.35, cx - s * 0.6, cy - s * 0.95],
                fill=RED)
    d.line([cx + s * 1.15, cy - s * 1.35, cx + s * 1.15, cy - s * 0.35],
           fill=color, width=5)
    d.rectangle([cx + s * 0.6, cy - s * 1.35, cx + s * 1.15, cy - s * 0.95],
                fill=color)


def icon_seismo(d, cx, cy, s, color):
    """Seismograph zigzag over a cracked ground line."""
    pts = [(cx - s * 1.1, cy - s * 0.2), (cx - s * 0.7, cy - s * 0.2),
           (cx - s * 0.5, cy - s * 0.75), (cx - s * 0.25, cy + s * 0.35),
           (cx, cy - s * 0.9), (cx + s * 0.25, cy + s * 0.2),
           (cx + s * 0.5, cy - s * 0.5), (cx + s * 0.7, cy - s * 0.2),
           (cx + s * 1.1, cy - s * 0.2)]
    d.line(pts, fill=color, width=5, joint="curve")
    d.line([cx - s * 1.1, cy + s * 0.75, cx + s * 1.1, cy + s * 0.75],
           fill=color, width=5)
    d.line([cx - s * 0.2, cy + s * 0.75, cx + s * 0.1, cy + s * 1.15],
           fill=color, width=4)


def icon_capsize(d, cx, cy, s, color):
    """Overturned hull (flat deck up) above wavy water."""
    # capsized hull: wide flat-topped shape, curved underside
    d.polygon([(cx - s * 1.05, cy - s * 0.55), (cx + s * 1.05, cy - s * 0.55),
               (cx + s * 0.75, cy + s * 0.15), (cx - s * 0.75, cy + s * 0.15)],
              fill=color)
    d.rectangle([cx - s * 1.05, cy - s * 0.7, cx + s * 1.05, cy - s * 0.5],
                fill=color)
    # wavy water lines
    for yy in (0.45, 0.85, 1.2):
        pts = []
        for i in range(9):
            x = cx - s * 1.1 + i * s * 0.275
            y = cy + s * yy + (s * 0.12 if i % 2 else -s * 0.12)
            pts.append((x, y))
        d.line(pts, fill=color, width=4, joint="curve")


def icon_parliament(d, cx, cy, s, color):
    """Parliament building: pediment, columns, steps."""
    d.polygon([(cx - s, cy - s * 0.55), (cx, cy - s * 1.05),
               (cx + s, cy - s * 0.55)], fill=color)
    for i in (-2, -1, 0, 1, 2):
        x0 = cx + i * s * 0.36 - s * 0.09
        d.rectangle([x0, cy - s * 0.5, x0 + s * 0.18, cy + s * 0.55],
                    fill=color)
    d.rectangle([cx - s * 1.05, cy + s * 0.55, cx + s * 1.05, cy + s * 0.72],
                fill=color)
    d.rectangle([cx - s * 1.15, cy + s * 0.78, cx + s * 1.15, cy + s * 0.95],
                fill=color)


def icon_folder(d, cx, cy, s, color):
    """Open file folder with document lines."""
    d.polygon([(cx - s, cy - s * 0.5), (cx - s * 0.35, cy - s * 0.5),
               (cx - s * 0.1, cy - s * 0.2), (cx + s, cy - s * 0.2),
               (cx + s, cy + s * 0.85), (cx - s, cy + s * 0.85)],
              fill=color)
    d.rectangle([cx - s * 0.75, cy - s * 0.95, cx + s * 0.75, cy - s * 0.1],
                fill=PAPER, outline=color, width=3)
    for i, yy in enumerate((-0.68, -0.42, -0.16)):
        d.line([cx - s * 0.55, cy + s * yy, cx + s * 0.55, cy + s * yy],
               fill=color, width=3)


def icon_globe(d, cx, cy, s, color):
    """Globe with meridians and a small gavel below."""
    d.ellipse([cx - s * 0.85, cy - s * 1.0, cx + s * 0.85, cy + s * 0.7],
              outline=color, width=4)
    d.ellipse([cx - s * 0.35, cy - s * 1.0, cx + s * 0.35, cy + s * 0.7],
              outline=color, width=3)
    d.line([cx, cy - s * 1.0, cx, cy + s * 0.7], fill=color, width=3)
    d.line([cx - s * 0.85, cy - s * 0.15, cx + s * 0.85, cy - s * 0.15],
           fill=color, width=3)
    d.arc([cx - s * 0.85, cy - s * 0.95, cx + s * 0.85, cy + s * 0.65],
          200, 340, fill=color, width=3)
    d.line([cx - s * 0.7, cy + s * 1.05, cx + s * 0.7, cy + s * 1.05],
           fill=color, width=5)


def icon_cross(d, cx, cy, s, color):
    """Medical cross inside a ring, over a clinic roofline."""
    d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=4)
    d.rectangle([cx - s * 0.18, cy - s * 0.55, cx + s * 0.18, cy + s * 0.55],
                fill=color)
    d.rectangle([cx - s * 0.55, cy - s * 0.18, cx + s * 0.55, cy + s * 0.18],
                fill=color)
    d.line([cx - s * 0.9, cy + s * 1.15, cx + s * 0.9, cy + s * 1.15],
           fill=color, width=4)


def icon_skyline(d, cx, cy, s, color):
    """City skyline with a starburst above it."""
    d.rectangle([cx - s * 1.05, cy + s * 0.1, cx - s * 0.55, cy + s * 0.9],
                fill=color)
    d.rectangle([cx - s * 0.45, cy - s * 0.35, cx + s * 0.05, cy + s * 0.9],
                fill=color)
    d.rectangle([cx + s * 0.15, cy + s * 0.3, cx + s * 0.65, cy + s * 0.9],
                fill=color)
    d.rectangle([cx + s * 0.75, cy - s * 0.05, cx + s * 1.05, cy + s * 0.9],
                fill=color)
    pts = []
    for i in range(12):
        ang = math.pi * i / 6
        r = s * (0.55 if i % 2 == 0 else 0.22)
        pts.append((cx + r * math.cos(ang), cy - s * 0.75 + r * math.sin(ang)))
    d.polygon(pts, fill=RED)


ICONS = {
    "flags": icon_flags, "seismo": icon_seismo, "capsize": icon_capsize,
    "parliament": icon_parliament, "folder": icon_folder,
    "globe": icon_globe, "cross": icon_cross, "skyline": icon_skyline,
}

# (tag, accent, headline, summary, source, icon)
LEAD = ("CHINA  ·  DIPLOMACY", TEAL,
        "Kim Jong Un in Beijing for first state visit in 15 years",
        "North Korea's leader meets Xi Jinping in Beijing; the two pledge "
        "closer ties.",
        "Reuters", "flags")

ROW3 = [
    ("ALASKA  ·  DISASTER", (24, 90, 120),
     "M7.5 quake strikes off Alaska's Aleutians",
     "A magnitude 7.5 earthquake rattles the Aleutian Islands and a tsunami "
     "warning is issued.",
     "AP", "seismo"),
    ("MAURITANIA  ·  TRAGEDY", (150, 82, 20),
     "Hundreds feared dead as migrant boat capsizes",
     "At least 224 migrants die after a boat capsizes off Mauritania's coast.",
     "Reuters", "capsize"),
    ("INDIA  ·  POLITICS", (90, 110, 30),
     "Lok Sabha passes Delimitation Bill",
     "India's lower house votes 363 in favour; parliament grows to 850 seats "
     "with a 33% women's quota.",
     "PTI", "parliament"),
]

ROW4 = [
    ("USA  ·  POLITICS", (120, 40, 110),
     "House votes to force release of Epstein files",
     "The U.S. House approves a bill compelling the release of more Epstein "
     "files.",
     "AP", "folder"),
    ("LEBANON  ·  CONFLICT", (160, 60, 40),
     "UN: Israel committed war crimes in Lebanon",
     "A UN report finds Israel committed war crimes in Lebanon.",
     "UN", "globe"),
    ("GAZA  ·  CONFLICT", (178, 34, 34),
     "Two MSF staff killed in Gaza clinic strike",
     "An Israeli strike on a Gaza clinic kills two Médecins Sans Frontières "
     "staff.",
     "MSF", "cross"),
    ("UKRAINE  ·  WAR", (30, 70, 110),
     "25 killed as Russian strikes hit Kyiv",
     "Germany's embassy is damaged; Rubio warns the war risks spreading "
     "beyond Ukraine.",
     "Reuters", "skyline"),
]

FOOTER = ("M6.8 quake rattles southern Mexico  ·  India–New Zealand Test "
          "ends in a draw  ·  Brent crude tops $96  ·  Oxford Word of the "
          "Year: \u2018slopaganda\u2019")


# ---------------------------------------------------------------- cards
def draw_lead(d, x, y, w, h, story):
    tag, accent, head, body, src, icon = story
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=accent)
    # kicker + tag
    d.rectangle([x + 28, y + 24, x + 40, y + 36], fill=RED)
    d.text((x + 48, y + 21), "TOP STORY", font=F_KICK, fill=RED)
    d.text((x + 28, y + 48), tag, font=F_TAG, fill=accent)
    # big serif headline, wrapped to the text column (icon zone on right)
    text_w = w - 300
    lines = wrap(d, head, F_LEAD_HEAD, text_w)
    yy = y + 76
    for ln in lines:
        d.text((x + 28, yy), ln, font=F_LEAD_HEAD, fill=INK)
        yy += 46
    # summary
    yy += 8
    for ln in wrap(d, body, F_LEAD_BODY, text_w):
        d.text((x + 28, yy), ln, font=F_LEAD_BODY, fill=BODY)
        yy += 25
    # source, bottom left
    d.text((x + 28, y + h - 32), "Source: " + src, font=F_SRC, fill=MUTED)
    # large pictogram, right side, inside a thin teal frame
    ix, iy = x + w - 150, y + h // 2 + 6
    d.ellipse([ix - 108, iy - 108, ix + 108, iy + 108], outline=TEAL, width=2)
    d.ellipse([ix - 100, iy - 100, ix + 100, iy + 100], outline=CARD_LINE,
              width=1)
    ICONS[icon](d, ix, iy, 62, accent)


def draw_card3(d, x, y, w, h, story):
    tag, accent, head, body, src, icon = story
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=accent)
    d.text((x + 16, y + 18), tag, font=F_TAG, fill=accent)
    ICONS[icon](d, x + w - 40, y + 52, 22, accent)
    lines = wrap(d, head, F_HEAD3, w - 32 - 46)[:3]
    yy = y + 46
    for ln in lines:
        d.text((x + 16, yy), ln, font=F_HEAD3, fill=INK)
        yy += 26
    yy += 6
    for ln in wrap(d, body, F_BODY3, w - 32)[:4]:
        d.text((x + 16, yy), ln, font=F_BODY3, fill=BODY)
        yy += 21
    d.text((x + w - 16 - d.textlength(src, font=F_SRC), y + h - 28),
           src, font=F_SRC, fill=MUTED)


def draw_card4(d, x, y, w, h, story):
    tag, accent, head, body, src, icon = story
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=accent)
    d.text((x + 14, y + 16), tag, font=F_TAG, fill=accent)
    ICONS[icon](d, x + w - 30, y + 46, 17, accent)
    lines = wrap(d, head, F_HEAD4, w - 28 - 34)[:4]
    yy = y + 44
    for ln in lines:
        d.text((x + 14, yy), ln, font=F_HEAD4, fill=INK)
        yy += 23
    yy += 4
    for ln in wrap(d, body, F_BODY4, w - 28)[:5]:
        d.text((x + 14, yy), ln, font=F_BODY4, fill=BODY)
        yy += 19
    d.text((x + w - 14 - d.textlength(src, font=F_SRC), y + h - 26),
           src, font=F_SRC, fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead: light, centred, double rule with one thin red line ---
    title = "THE WORLD IN ONE IMAGE"
    d.text(((W - d.textlength(title, font=F_MAST)) / 2, 16),
           title, font=F_MAST, fill=INK)
    date = "Thursday, 3 December 2026"
    d.text(((W - d.textlength(date, font=F_DATE)) / 2, 70),
           date, font=F_DATE, fill=TEAL)
    d.text((MARGIN, 74), "MAKE.FUN", font=F_KICK, fill=MUTED)
    right = "No. 20261203"
    d.text((W - MARGIN - d.textlength(right, font=F_KICK), 74),
           right, font=F_KICK, fill=MUTED)
    d.line([MARGIN, 106, W - MARGIN, 106], fill=RULE, width=3)
    d.line([MARGIN, 112, W - MARGIN, 112], fill=RED, width=1)

    # --- lead story, full width -----------------------------------------
    content_w = W - 2 * MARGIN
    draw_lead(d, MARGIN, 130, content_w, 270, LEAD)

    # --- row of three ----------------------------------------------------
    gap3 = 14
    col3 = (content_w - 2 * gap3) // 3
    for i, story in enumerate(ROW3):
        draw_card3(d, MARGIN + i * (col3 + gap3), 414, col3, 262, story)

    # --- row of four -----------------------------------------------------
    gap4 = 12
    col4 = (content_w - 3 * gap4) // 4
    for i, story in enumerate(ROW4):
        draw_card4(d, MARGIN + i * (col4 + gap4), 690, col4, 260, story)

    # --- footer strip ----------------------------------------------------
    d.line([MARGIN, 966, W - MARGIN, 966], fill=RULE, width=2)
    label = "ALSO: "
    lx, ly = MARGIN, 976
    d.text((lx, ly), label, font=F_FOOT_B, fill=RED)
    foot_w = content_w - d.textlength(label, font=F_FOOT_B)
    flines = wrap(d, FOOTER, F_FOOT, foot_w)
    yy = ly
    for ln in flines:
        d.text((lx + d.textlength(label, font=F_FOOT_B), yy), ln,
               font=F_FOOT, fill=BODY)
        yy += 19

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
