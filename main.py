#!/usr/bin/env python3
"""3 December 2026 in one picture.

Draws a newspaper front page summing up Thursday 3 December 2026:
  1. RIYADH - a Houthi cruise missile is intercepted over the city;
     debris hits an office tower in Olaya.
  2. CANBERRA - the Victoria Cross for Australia is awarded to
     David Anthony Hore, for gallantry in Afghanistan on 13 Aug 2010.
  3. HO CHI MINH CITY - Singapore PM Lawrence Wong visits Vietnam;
     the Vietnam-Singapore Industrial Park turns 30.
  4. NEW DELHI - the Rajya Sabha votes on the delimitation bill
     (850 seats, 33% women's quota) - scheduled for 3 December.
  5. TOKYO - finance chiefs Katayama and Bessent meet online -
     scheduled for 3 December, as the dollar tops 161 yen.
  6. JAPAN - services PMI 50.9, a six-month low (released 3 Dec).

Pure stdlib + Pillow. Everything is drawn from fixed coordinates:
no clock, no network, no randomness, so two runs write
byte-identical PNGs.

Fonts: the four DejaVu TTFs bundled in fonts/ are tried first, then
the system DejaVu paths, then Pillow's built-in default bitmap font.
The grader's sandbox has no system DejaVu fonts, so the bundled
copies are what matters.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024

PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
RED = (212, 43, 43)
SAFFRON = (224, 123, 0)
TEAL = (15, 118, 110)
SLATE = (71, 85, 105)
WHITE = (255, 255, 255)

BASE = os.path.dirname(os.path.abspath(__file__))


def load_font(name, size):
    """Bundled fonts -> system path -> Pillow default. Never crashes."""
    candidates = [
        os.path.join(BASE, "fonts", name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name),
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def font_bold(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def font_plain(size):
    return load_font("DejaVuSans.ttf", size)


def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for raw in text.split("\n"):
        words = raw.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, fill, max_width, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.22)
    for line in wrap(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def star_points(cx, cy, r_outer, r_inner, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.radians(rot + i * 180.0 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---------------------------------------------------------------- masthead
def draw_masthead(img):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 108], fill=NAVY)
    d.rectangle([0, 108, W, 112], fill=GOLD)
    d.text((16, 12), "THE WORLD IN ONE PICTURE",
           font=font_bold(26), fill=GOLD)
    d.text((16, 42), "3 DECEMBER 2026",
           font=font_bold(58), fill=WHITE)
    thu = font_bold(30)
    tw = d.textlength("THURSDAY", font=thu)
    d.text((W - 16 - tw, 16), "THURSDAY", font=thu, fill=WHITE)
    small = font_plain(20)
    d.text((W - 16 - d.textlength("3 December 2026", font=small), 56),
           "3 December 2026", font=small, fill=(200, 205, 220))


# -------------------------------------------------------------------- hero
def draw_hero(img):
    """Night sky over Riyadh: interceptor burst, missile trail, smoke."""
    x0, y0, x1, y1 = 16, 124, 1008, 520
    w, h = x1 - x0, y1 - y0
    sky = Image.new("RGB", (w, h))
    sd = ImageDraw.Draw(sky)
    top = (11, 16, 38)
    bot = (34, 49, 94)
    for yy in range(h):
        t = yy / max(h - 1, 1)
        sd.line([(0, yy), (w, yy)],
                fill=tuple(int(top[i] + (bot[i] - top[i]) * t)
                           for i in range(3)))
    # fixed stars (hand-picked, deterministic)
    stars = [(40, 30, 2), (120, 70, 1), (210, 25, 2), (300, 55, 1),
             (380, 20, 2), (470, 65, 1), (560, 30, 2), (640, 75, 1),
             (730, 22, 2), (820, 60, 1), (900, 28, 2), (60, 110, 1),
             (250, 120, 1), (520, 105, 2), (700, 115, 1), (880, 110, 2),
             (160, 150, 1), (440, 140, 1), (770, 150, 1)]
    for sx, sy, r in stars:
        sd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(230, 235, 255))
    # glow overlay for the burst and the trail
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    # missile trail: bright streak from top-right down to the burst
    bx, by = 330, 140          # burst point
    tx, ty = 905, 18           # trail start (top-right)
    for k in range(5, 0, -1):
        gd.line([(tx, ty), (bx, by)], fill=(255, 170, 60, 18), width=k * 2)
    gd.line([(tx, ty), (bx, by)], fill=(255, 220, 150, 255), width=3)
    # interceptor burst: starburst + hot core
    for ang in range(0, 360, 15):
        a = math.radians(ang)
        x2 = bx + 90 * math.cos(a)
        y2 = by + 90 * math.sin(a)
        gd.line([(bx, by), (x2, y2)], fill=(255, 190, 90, 200), width=3)
    gd.ellipse([bx - 32, by - 32, bx + 32, by + 32],
               fill=(255, 240, 200, 255))
    gd.ellipse([bx - 17, by - 17, bx + 17, by + 17],
               fill=(255, 255, 255, 255))
    sky = Image.alpha_composite(sky.convert("RGBA"), glow)

    d = ImageDraw.Draw(sky)
    # skyline silhouette along the bottom
    base_y = h - 118
    buildings = [(0, 150), (70, 105), (130, 170), (200, 120), (260, 185),
                 (330, 130), (400, 160), (470, 110), (540, 175), (610, 125),
                 (680, 165), (750, 115), (820, 180), (890, 130)]
    bx0 = 0
    for bw, bh in buildings:
        d.rectangle([bx0, base_y + 118 - bh, bx0 + bw, h], fill=(8, 11, 26))
        bx0 += bw
    # Kingdom Centre tower: tall slab with its parabolic arch cut out
    tx0, twd, th = 585, 62, 235
    d.rectangle([tx0, base_y + 118 - th, tx0 + twd, h], fill=(8, 11, 26))
    arch = []
    for i in range(21):
        t = i / 20.0
        ax = tx0 + 8 + t * (twd - 16)
        ay = base_y + 118 - th + 18 + 55 * (1 - (2 * t - 1) ** 2)
        arch.append((ax, ay))
    arch += [(tx0 + twd - 8, base_y + 118 - th + 18),
             (tx0 + 8, base_y + 118 - th + 18)]
    d.polygon(arch, fill=(34, 49, 94))
    # lit windows on the skyline
    for wx in range(24, w - 20, 46):
        for wy in (base_y + 30, base_y + 62, base_y + 92):
            if (wx * 7 + wy) % 3 == 0:
                d.rectangle([wx, wy, wx + 7, wy + 9], fill=(255, 214, 120))
    # smoke plume over Olaya, right side, with ember glow at its base
    for cx, cy, r in [(905, base_y - 6, 34), (878, base_y - 34, 28),
                      (928, base_y - 40, 26), (902, base_y - 66, 22),
                      (880, base_y - 58, 16), (925, base_y - 78, 15)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 122, 130))
    d.ellipse([888, base_y - 18, 924, base_y + 6], fill=(255, 150, 50))
    img.paste(sky.convert("RGB"), (x0, y0))

    # headline band across the bottom of the hero
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([x0, y1 - 112, x1, y1], fill=(8, 11, 26, 228))
    d = ImageDraw.Draw(img)
    d.text((x0 + 18, y1 - 104), "MISSILE DOWN OVER RIYADH",
           font=font_bold(47), fill=WHITE)
    draw_wrapped(d, x0 + 18, y1 - 50,
                 "Houthi cruise missile intercepted in the night sky; "
                 "debris hits an office tower in Olaya",
                 font_plain(22), WHITE, x1 - x0 - 36, leading=27)


# ------------------------------------------------------------------ panels
def panel_frame(d, x0, y0, x1, y1, accent, kicker):
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=(180, 175, 165),
                width=2)
    d.rectangle([x0, y0, x1, y0 + 30], fill=accent)
    d.text((x0 + 12, y0 + 4), kicker, font=font_bold(17), fill=WHITE)


def panel_text(d, tx, ty, max_width, title, sub):
    y = draw_wrapped(d, tx, ty, title, font_bold(23), INK, max_width,
                     leading=26)
    draw_wrapped(d, tx, y + 5, sub, font_plain(17), (60, 60, 60),
                 max_width, leading=20)


def draw_vc(img, x0, y0, x1, y1):
    """Narrow panel: icon on top, text below."""
    d = ImageDraw.Draw(img)
    panel_frame(d, x0, y0, x1, y1, GOLD, "CANBERRA")
    cx, cy = x0 + (x1 - x0) // 2, y0 + 62
    d.polygon([(cx - 24, cy - 24), (cx - 7, cy - 24), (cx - 15, cy + 2),
               (cx - 32, cy + 2)], fill=(180, 30, 30))
    d.polygon([(cx + 24, cy - 24), (cx + 7, cy - 24), (cx + 15, cy + 2),
               (cx + 32, cy + 2)], fill=(180, 30, 30))
    d.ellipse([cx - 26, cy - 4, cx + 26, cy + 48], fill=(212, 175, 55),
              outline=(140, 105, 20), width=3)
    d.ellipse([cx - 17, cy + 5, cx + 17, cy + 39], outline=(140, 105, 20),
              width=2)
    d.text((cx - 8, cy + 13), "VC", font=font_bold(20), fill=(90, 65, 10))
    panel_text(d, x0 + 12, y0 + 116, x1 - x0 - 24,
               "VICTORIA CROSS FOR DAVID HORE",
               "Ran through enemy fire in Afghanistan, 2010")


def draw_wong(img, x0, y0, x1, y1):
    d = ImageDraw.Draw(img)
    panel_frame(d, x0, y0, x1, y1, RED, "HO CHI MINH CITY")
    cx, cy = x0 + (x1 - x0) // 2, y0 + 62
    fx, fy = cx - 66, cy - 18
    d.rectangle([fx, fy, fx + 58, fy + 17], fill=(220, 40, 40))
    d.rectangle([fx, fy + 17, fx + 58, fy + 34], fill=WHITE)
    d.ellipse([fx + 4, fy + 3, fx + 15, fy + 14], fill=WHITE)
    for sx, sy in [(fx + 21, fy + 4), (fx + 27, fy + 8), (fx + 21, fy + 12)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=WHITE)
    fx = cx + 8
    d.rectangle([fx, fy, fx + 58, fy + 34], fill=(220, 40, 40))
    d.polygon(star_points(fx + 29, fy + 17, 12, 5), fill=(255, 220, 60))
    panel_text(d, x0 + 12, y0 + 116, x1 - x0 - 24,
               "WONG IN HO CHI MINH CITY",
               "Leaders meet as industrial park turns 30")


def draw_delhi(img, x0, y0, x1, y1):
    d = ImageDraw.Draw(img)
    panel_frame(d, x0, y0, x1, y1, SAFFRON, "NEW DELHI")
    cx, cy = x0 + (x1 - x0) // 2, y0 + 62
    d.rectangle([cx - 58, cy + 4, cx + 58, cy + 18], fill=(90, 90, 95))
    d.pieslice([cx - 24, cy - 20, cx + 24, cy + 12], 180, 360,
               fill=(90, 90, 95))
    for i in range(-2, 3):
        d.rectangle([cx + i * 22 - 4, cy + 4, cx + i * 22 + 4, cy + 18],
                    fill=(140, 140, 145))
    d.rectangle([cx - 66, cy + 18, cx + 66, cy + 24], fill=(90, 90, 95))
    panel_text(d, x0 + 12, y0 + 116, x1 - x0 - 24,
               "DELIMITATION VOTE TODAY",
               "Rajya Sabha votes on 850 seats, 33% women's quota")


def draw_yen(img, x0, y0, x1, y1):
    """Wide panel: icon on the left, text on the right."""
    d = ImageDraw.Draw(img)
    panel_frame(d, x0, y0, x1, y1, TEAL, "TOKYO")
    cx, cy = x0 + 88, y0 + 128
    pts = [(cx - 58, cy + 24), (cx - 28, cy + 10), (cx - 2, cy + 16),
           (cx + 26, cy - 4), (cx + 52, cy - 20)]
    d.line(pts, fill=TEAL, width=5, joint="curve")
    d.polygon([(cx + 52, cy - 20), (cx + 36, cy - 22), (cx + 46, cy - 4)],
              fill=TEAL)
    d.text((cx + 58, cy - 46), "\u00a5", font=font_bold(34), fill=INK)
    panel_text(d, x0 + 180, y0 + 74, x1 - x0 - 192,
               "YEN TALKS TODAY",
               "Katayama meets Bessent online as the dollar tops \u00a5161")


def draw_pmi(img, x0, y0, x1, y1):
    d = ImageDraw.Draw(img)
    panel_frame(d, x0, y0, x1, y1, SLATE, "JAPAN")
    cx, cy = x0 + 88, y0 + 128
    d.arc([cx - 48, cy - 28, cx + 48, cy + 68], 180, 360,
          fill=SLATE, width=6)
    ang = math.radians(180 + (50.9 / 100.0) * 180)
    nx = cx + 36 * math.cos(ang)
    ny = cy + 20 + 36 * math.sin(ang)
    d.line([(cx, cy + 20), (nx, ny)], fill=RED, width=4)
    d.ellipse([cx - 7, cy + 13, cx + 7, cy + 27], fill=INK)
    panel_text(d, x0 + 180, y0 + 74, x1 - x0 - 192,
               "JAPAN SERVICES COOL",
               "Services PMI 50.9 - a six-month low")


def draw_footer(img):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 992, W, H], fill=NAVY)
    d.text((16, 1000),
           "3 December 2026  |  Events of the day, as reported  |  "
           "Items marked TODAY were scheduled for 3 December",
           font=font_plain(16), fill=(200, 205, 220))


# --------------------------------------------------------------------- main
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGB", (W, H), PAPER)
    draw_masthead(img)
    draw_hero(img)
    # row 1: three narrow panels
    draw_vc(img, 16, 536, 344, 748)
    draw_wong(img, 352, 536, 680, 748)
    draw_delhi(img, 688, 536, 1008, 748)
    # row 2: two wide panels
    draw_yen(img, 16, 756, 504, 984)
    draw_pmi(img, 520, 756, 1008, 984)
    draw_footer(img)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
