#!/usr/bin/env python3
"""Draw the entry image for make.fun news-image-20261126.

A one-page newspaper front page summing up Thursday 26 November 2026,
built from the full day's news. Lead: the US proposes new tariffs on
14 trading partners after an eight-month Section 301 probe; China
faces 20%, rising to 40% if the trade truce lapses. US markets were
shut for Thanksgiving, so the strip shows Wednesday's close. Grid:
Iranian drones kill two Italians in Kuwait; Israeli strikes kill nine
in Gaza; EU leaders split over the budget and a $49bn Ukraine loan;
Congo's Ebola outbreak passes 12,000 cases; a storm postpones the
100th Macy's parade; Solomon Islands names Australia its top security
partner.

Local build step only: the graded entrypoint is main.py, which copies
the PNG this script produces. Run:  python3 draw.py
Output: entry.png, 1024x1024, deterministic (no randomness, no dates
embedded in the file).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (246, 241, 229)      # warm newsprint
INK = (26, 26, 26)           # near-black
FAINT = (90, 84, 70)         # captions / footer
RED = (179, 38, 30)          # lead kicker, war labels
BLUE = (31, 78, 121)         # section labels
GREEN = (34, 139, 34)        # rising market line
AMBER = (214, 90, 20)        # warning / flame
TILE = (236, 228, 207)       # pictogram tile
TILE_EDGE = (216, 205, 178)  # tile border

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def load_font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, path, text, start_size, max_width, floor=36):
    """Largest bold size at or below start_size whose text fits max_width."""
    size = start_size
    while size > floor:
        fnt = load_font(path, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 2
    return load_font(path, floor)


def wrap_text(draw, text, fnt, max_width):
    """Greedy word wrap; returns lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill=INK):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def rule(draw, x0, x1, y, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# --- pictograms, each drawn inside a 72x72 tile at (x, y) -----------------

def tile_back(d, x, y):
    d.rectangle([x, y, x + 71, y + 71], fill=TILE, outline=TILE_EDGE)


def icon_burst(d, x, y):
    tile_back(d, x, y)
    cx, cy = x + 36, y + 36
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = 26 if i % 2 == 0 else 11
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=AMBER)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=PAPER)


def icon_drone(d, x, y):
    tile_back(d, x, y)
    # quadcopter: central body, four arms, four rotor discs
    d.rectangle([x + 28, y + 30, x + 44, y + 42], fill=INK)
    d.line([(x + 32, y + 34), (x + 20, y + 22)], fill=INK, width=3)
    d.line([(x + 40, y + 34), (x + 52, y + 22)], fill=INK, width=3)
    d.line([(x + 32, y + 38), (x + 20, y + 50)], fill=INK, width=3)
    d.line([(x + 40, y + 38), (x + 52, y + 50)], fill=INK, width=3)
    for cx, cy in ((x + 18, y + 20), (x + 54, y + 20),
                   (x + 18, y + 52), (x + 54, y + 52)):
        d.ellipse([cx - 9, cy - 3, cx + 9, cy + 3], fill=RED)
    d.ellipse([x + 32, y + 32, x + 40, y + 40], fill=PAPER)


def icon_scales(d, x, y):
    tile_back(d, x, y)
    d.line([(x + 36, y + 14), (x + 36, y + 58)], fill=BLUE, width=3)
    d.line([(x + 16, y + 20), (x + 56, y + 20)], fill=BLUE, width=3)
    d.line([(x + 20, y + 20), (x + 20, y + 40)], fill=BLUE, width=2)
    d.line([(x + 52, y + 20), (x + 52, y + 40)], fill=BLUE, width=2)
    d.pieslice([x + 11, y + 40, x + 29, y + 52], 0, 180, fill=BLUE)
    d.pieslice([x + 43, y + 40, x + 61, y + 52], 0, 180, fill=BLUE)
    d.line([(x + 28, y + 58), (x + 44, y + 58)], fill=BLUE, width=3)


def icon_aid(d, x, y):
    tile_back(d, x, y)
    d.ellipse([x + 14, y + 14, x + 58, y + 58], outline=BLUE, width=3)
    d.rectangle([x + 33, y + 22, x + 39, y + 50], fill=BLUE)
    d.rectangle([x + 22, y + 33, x + 50, y + 39], fill=BLUE)


def icon_balloon(d, x, y):
    tile_back(d, x, y)
    # parade balloon: round envelope, basket, strings
    d.ellipse([x + 18, y + 10, x + 54, y + 44], fill=RED,
              outline=(120, 20, 14))
    d.line([(x + 26, y + 44), (x + 30, y + 58)], fill=INK, width=2)
    d.line([(x + 46, y + 44), (x + 42, y + 58)], fill=INK, width=2)
    d.line([(x + 36, y + 44), (x + 36, y + 58)], fill=INK, width=2)
    d.rectangle([x + 28, y + 58, x + 44, y + 64], fill=AMBER)


def icon_globe(d, x, y):
    tile_back(d, x, y)
    d.ellipse([x + 14, y + 14, x + 58, y + 58], outline=BLUE, width=3)
    d.ellipse([x + 28, y + 14, x + 44, y + 58], outline=BLUE, width=2)
    d.line([(x + 14, y + 36), (x + 58, y + 36)], fill=BLUE, width=2)


ICONS = {
    "burst": icon_burst,
    "drone": icon_drone,
    "scales": icon_scales,
    "aid": icon_aid,
    "balloon": icon_balloon,
    "globe": icon_globe,
}

STORIES = [
    ("drone", "WAR · KUWAIT", RED,
     "Iranian drones kill two Italians in Kuwait",
     "Rheinmetall technicians die at an air-defence post; Tehran denies blame."),
    ("burst", "WAR · GAZA", RED,
     "Israeli strikes kill nine in Gaza",
     "Deputy education minister and his wife die in Deir al-Balah; third night of raids."),
    ("scales", "EUROPE · BRUSSELS", BLUE,
     "EU leaders split over budget and Ukraine loan",
     "No deal after 12 hours on a $49bn loan; Macron sets a year-end deadline."),
    ("aid", "HEALTH · CONGO", BLUE,
     "Ebola outbreak passes 12,000 cases",
     "Fastest outbreak ever; nearly half of 12,021 confirmed cases have died."),
    ("balloon", "WEATHER · NEW YORK", BLUE,
     "Storm postpones Macy's parade",
     "100th parade moves to Saturday; first weather delay in the parade's history."),
    ("globe", "PACIFIC · CANBERRA", BLUE,
     "Solomon Islands names Australia top security partner",
     "Treaty rules out foreign bases; signed in Canberra on Wednesday."),
]


def draw_cell(d, x, y, w, story):
    key, kicker, colour, headline, body = story
    ICONS[key](d, x, y + 6)
    tx = x + 88
    tw = w - 88
    kf = load_font(SANS_BOLD, 15)
    d.text((tx, y + 6), kicker, font=kf, fill=colour)
    hf = load_font(SANS_BOLD, 24)
    lines = wrap_text(d, headline, hf, tw)[:2]
    ly = y + 28
    for line in lines:
        d.text((tx, ly), line, font=hf, fill=INK)
        ly += 30
    bf = load_font(SANS, 18)
    blines = wrap_text(d, body, bf, tw)[:2]
    by = ly + 4
    for line in blines:
        d.text((tx, by), line, font=bf, fill=INK)
        by += 23


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 40
    cx = W // 2
    right = W - mx

    rule(d, mx, right, 30, 3)
    rule(d, mx, right, 36, 1)
    mast = fit_font(d, SERIF_BOLD, "The World in One Page", 56, right - mx)
    draw_centered(d, cx, 52, "The World in One Page", mast)
    draw_centered(d, cx, 128, "—  THURSDAY, 26 NOVEMBER 2026  —",
                  load_font(SANS_BOLD, 22), fill=FAINT)
    rule(d, mx, right, 168, 2)

    # Lead story: US proposes new tariffs on 14 trading partners.
    d.text((mx, 190), "TRADE · WASHINGTON",
           font=load_font(SANS_BOLD, 20), fill=RED)
    lead_head = "US proposes tariffs on 14 partners"
    lead_font = fit_font(d, SANS_BOLD, lead_head, 54, right - mx)
    d.text((mx, 216), lead_head, font=lead_font, fill=INK)
    stand = ("China faces 20%, rising to 40% if the trade truce lapses; "
             "Vietnam up to 35%, India 25%. Hearing Jan 25; Beijing and "
             "Brussels push back.")
    sf = load_font(SANS, 23)
    ly = 292
    for line in wrap_text(d, stand, sf, right - mx):
        d.text((mx, ly), line, font=sf, fill=INK)
        ly += 31

    # Markets strip: Wednesday close; US markets shut Thursday.
    rule(d, mx, right, 372, 1)
    draw_centered(d, cx, 384,
                  "S&P 500 -0.3%  ·  NASDAQ -0.6%  ·  DOW +0.3%  ·  "
                  "MARKETS CLOSED THU",
                  load_font(SANS_BOLD, 20))
    rule(d, mx, right, 416, 1)

    # Grid: 2 columns x 3 rows of stories.
    gx, gy = mx, 436
    col_w = (right - mx - 20) // 2
    row_h, gap = 168, 14
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        draw_cell(d, gx + col * (col_w + 20), gy + row * (row_h + gap),
                  col_w, story)

    # Footer.
    rule(d, mx, right, 972, 1)
    draw_centered(d, cx, 984,
                  "The day's news, Thursday 26 November 2026 · Drawn from wire reports",
                  load_font(SANS, 15), fill=FAINT)

    img.save(OUT, format="PNG")
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
