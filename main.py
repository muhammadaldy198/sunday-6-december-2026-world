#!/usr/bin/env python3
"""THE SUNDAY WORLD — Sunday 6 December 2026 early edition.

Draws a 1024x1024 newspaper front page with Pillow only.
No network, no randomness: the same input always produces the same PNG.
Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png.
"""

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersample factor; final image is downscaled to 1024x1024
W = H = 1024

PAPER = (246, 240, 227)
CARD = (255, 253, 247)
INK = (24, 26, 30)
MUTED = (96, 99, 102)
RULE = (196, 186, 166)
SHADOW = (226, 216, 194)
RED = (178, 34, 24)
TEAL = (17, 101, 92)
NAVY = (27, 58, 88)
GOLD = (176, 124, 36)
CREAM = (250, 243, 220)
PALE = (239, 231, 211)

FONT_CANDIDATES = {
    "serif_black": [
        "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "serif_bold": [
        "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "serif": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ],
    "serif_italic": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "sans_bold": [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "sans_cond": [
        "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "sans_cond_bold": [
        "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
}

_font_cache = {}


def font(kind, size):
    key = (kind, round(size * 2))
    if key not in _font_cache:
        loaded = None
        for path in FONT_CANDIDATES[kind]:
            if os.path.exists(path):
                loaded = ImageFont.truetype(path, int(round(size * SS)))
                break
        if loaded is None:
            loaded = ImageFont.load_default()
        _font_cache[key] = loaded
    return _font_cache[key]


# ---------------------------------------------------------------- drawing kit
class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), PAPER)
        self.d = ImageDraw.Draw(self.img)

    @staticmethod
    def b(box):
        x0, y0, x1, y1 = box
        return [min(x0, x1) * SS, min(y0, y1) * SS,
                max(x0, x1) * SS, max(y0, y1) * SS]

    @staticmethod
    def pts(points):
        return [(x * SS, y * SS) for x, y in points]

    def rect(self, box, fill=None, outline=None, width=1):
        self.d.rectangle(self.b(box), fill=fill, outline=outline,
                         width=max(1, int(round(width * SS))))

    def rrect(self, box, radius, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self.b(box), radius=radius * SS, fill=fill,
                                 outline=outline,
                                 width=max(1, int(round(width * SS))))

    def line(self, points, fill=INK, width=1):
        self.d.line(self.pts(points), fill=fill,
                    width=max(1, int(round(width * SS))), joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse(self.b(box), fill=fill, outline=outline,
                       width=max(1, int(round(width * SS))))

    def polygon(self, points, fill=None, outline=None, width=1):
        self.d.polygon(self.pts(points), fill=fill, outline=outline,
                       width=max(1, int(round(width * SS))))

    def arc(self, box, start, end, fill=INK, width=1):
        self.d.arc(self.b(box), start, end, fill=fill,
                   width=max(1, int(round(width * SS))))

    def pieslice(self, box, start, end, fill=None, outline=None, width=1):
        self.d.pieslice(self.b(box), start, end, fill=fill, outline=outline,
                        width=max(1, int(round(width * SS))))

    def text(self, x, y, s, fnt, fill=INK, anchor="la"):
        self.d.text((x * SS, y * SS), s, font=fnt, fill=fill, anchor=anchor)

    def text_w(self, s, fnt):
        return self.d.textlength(s, font=fnt) / SS

    def tracked_w(self, s, fnt, tracking):
        return sum(self.text_w(ch, fnt) + tracking for ch in s) - tracking

    def tracked(self, x, y, s, fnt, fill=INK, tracking=1.0, align="left"):
        total = self.tracked_w(s, fnt, tracking)
        if align == "center":
            x -= total / 2
        elif align == "right":
            x -= total
        for ch in s:
            self.text(x, y, ch, fnt, fill)
            x += self.text_w(ch, fnt) + tracking
        return total

    def wrap(self, s, fnt, max_w):
        lines, cur = [], ""
        for word in s.split():
            trial = f"{cur} {word}".strip()
            if cur and self.text_w(trial, fnt) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def fit_lines(self, s, kind, size, max_w, max_lines, min_size=9.0):
        """Largest size (stepping down) whose wrap fits max_lines."""
        s_size = size
        while s_size > min_size:
            lines = self.wrap(s, font(kind, s_size), max_w)
            if len(lines) <= max_lines:
                return s_size, lines
            s_size -= 0.5
        return s_size, self.wrap(s, font(kind, s_size), max_w)

    def dashed(self, p1, p2, fill, width=1.4, dash=5, gap=4):
        x1, y1 = p1
        x2, y2 = p2
        length = math.hypot(x2 - x1, y2 - y1)
        if length == 0:
            return
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        t = 0.0
        while t < length:
            t2 = min(length, t + dash)
            self.line([(x1 + ux * t, y1 + uy * t),
                       (x1 + ux * t2, y1 + uy * t2)], fill, width)
            t = t2 + gap

    def waves(self, x, y, w, amp=2.2, period=26, fill=CREAM, width=1.4,
              phase=0.0):
        pts = []
        steps = max(8, int(w / 4))
        for i in range(steps + 1):
            px = x + w * i / steps
            py = y + amp * math.sin(phase + 2 * math.pi * (px - x) / period)
            pts.append((px, py))
        self.line(pts, fill, width)


# ------------------------------------------------------------- illustrations
# Consistent duotone editorial scenes: deep ground, cream forms, one accent,
# a location tag. All geometry is relative to the illustration box.

def scene_base(c, box, bg):
    x, y, w, h = box
    c.rrect([x, y, x + w, y + h], 6, fill=bg)
    # halftone dots, top-right, kept inside the rounded corner
    dot = tuple(min(255, v + 34) for v in bg)
    for row in range(3):
        for col in range(9):
            cx = x + w - 14 - col * 11 - (5 if row % 2 else 0)
            cy = y + 9 + row * 9
            if cx > x + w * 0.45:
                c.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6], fill=dot)


def scene_tag(c, box, tag, tag_top=False):
    """Location label, drawn over the finished scene."""
    x, y, w, h = box
    fnt = font("sans_cond_bold", 7.5 if h > 44 else 7)
    tw = c.tracked_w(tag, fnt, 0.8) + 12
    if tag_top:
        ty = y + 6
    elif h > 44:
        ty = y + h - 20
    else:
        ty = y + h - 17
    c.rrect([x + 6, ty, x + 6 + tw, ty + (14 if h > 44 else 12)], 3,
            fill=INK)
    c.tracked(x + 12, ty + (2.5 if h > 44 else 2), tag, fnt, CREAM, 0.8)


def illus_ballot(c, box):
    x, y, w, h = box
    scene_base(c, box, NAVY)
    # sun disc + horizon posts (an empty polling place)
    c.ellipse([x + w - 74, y + 34, x + w - 30, y + 78], fill=(214, 164, 65))
    for i, px in enumerate((x + 26, x + 52, x + w - 44)):
        c.line([(px, y + h - 58), (px, y + h - 22)], (120, 150, 178), 3)
    c.line([(x + 14, y + h - 22), (x + w - 14, y + h - 22)],
           (120, 150, 178), 2)
    # ballot paper, slightly tilted, marked with a red cross
    cx, cy = x + w * 0.46, y + h * 0.40
    pw, ph, ang = 104, 128, math.radians(-7)
    corners = []
    for dx, dy in ((-pw / 2, -ph / 2), (pw / 2, -ph / 2),
                   (pw / 2, ph / 2), (-pw / 2, ph / 2)):
        corners.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                        cy + dx * math.sin(ang) + dy * math.cos(ang)))
    c.polygon(corners, fill=CREAM)
    c.text(cx, cy - 52, "6 DEC", font("sans_cond_bold", 17), INK, "ma")
    for i, dy in enumerate((-24, -6, 12)):
        c.line([(cx - 34, cy + dy), (cx + 20 - i * 9, cy + dy)],
               (150, 146, 132), 3)
        c.rect([cx + 28, cy + dy - 5, cx + 38, cy + dy + 5],
               outline=(150, 146, 132), width=1.6)
    c.line([(cx - 40, cy + 22), (cx + 40, cy + 56)], RED, 7)
    c.line([(cx + 40, cy + 22), (cx - 40, cy + 56)], RED, 7)
    # ballot box
    bx, by = x + w * 0.46, y + h - 66
    c.polygon([(bx - 72, by), (bx + 72, by), (bx + 58, by + 46),
               (bx - 58, by + 46)], fill=(196, 138, 44))
    c.rect([bx - 76, by - 10, bx + 76, by + 2], fill=(222, 168, 72))
    c.rect([bx - 34, by - 6, bx + 34, by - 1], fill=INK)
    c.text(bx, by + 13, "VOTE", font("sans_cond_bold", 15), INK, "ma")
    # simplified Africa outline with a west-coast pin
    ax, ay, s = x + 30, y + 44, 1.0
    africa = [(0, 6), (14, 0), (30, 2), (40, 10), (38, 20), (46, 30),
              (40, 44), (34, 62), (26, 76), (18, 62), (12, 44), (4, 34),
              (-4, 22), (-2, 12)]
    c.polygon([(ax + px * s, ay + py * s) for px, py in africa],
              fill=(52, 92, 128), outline=(150, 180, 205), width=1.4)
    c.ellipse([ax - 3, ay + 19, ax + 5, ay + 27], fill=RED,
              outline=CREAM, width=1.4)
    c.text(x + w / 2, y + h - 17, "Election day, called off",
           font("serif_italic", 11.5), CREAM, "ma")
    scene_tag(c, box, "GUINEA-BISSAU", tag_top=True)


def illus_f1(c, box):
    x, y, w, h = box
    scene_base(c, box, (20, 74, 78))
    # chequered strip
    for i in range(8):
        for j in range(2):
            if (i + j) % 2 == 0:
                c.rect([x + 8 + i * 9, y + 5 + j * 6,
                        x + 17 + i * 9, y + 11 + j * 6], fill=CREAM)
    c.text(x + w - 10, y + 3, "P1", font("serif_black", 16), CREAM, "ra")
    gy = y + h - 7
    c.line([(x + 10, gy), (x + w - 10, gy)], CREAM, 2)
    # car profile
    car_y = gy - 13
    c.polygon([(x + 66, car_y + 8), (x + 118, car_y + 2),
               (x + 168, car_y - 2), (x + 226, car_y + 5),
               (x + 258, car_y + 10), (x + 262, car_y + 14),
               (x + 70, car_y + 14)], fill=RED)
    c.polygon([(x + 128, car_y + 1), (x + 146, car_y - 11),
               (x + 172, car_y - 11), (x + 184, car_y + 1)], fill=INK)
    c.ellipse([x + 148, car_y - 10, x + 162, car_y + 2], fill=(240, 196, 90))
    c.rect([x + 58, car_y - 4, x + 68, car_y + 12], fill=INK)      # rear wing
    c.rect([x + 252, car_y + 8, x + 272, car_y + 14], fill=INK)    # front wing
    for wx in (x + 96, x + 222):
        c.ellipse([wx - 10, gy - 19, wx + 10, gy + 1], fill=INK)
        c.ellipse([wx - 4, gy - 13, wx + 4, gy - 5], fill=CREAM)
    scene_tag(c, box, "YAS MARINA")


def ship(c, sx, sy, length, hull, flip=False):
    d = -1 if flip else 1
    c.polygon([(sx, sy), (sx + d * length, sy),
               (sx + d * (length - 12), sy + 11), (sx + d * 12, sy + 11)],
              fill=hull)
    c.rect([sx + d * length * 0.18, sy - 9, sx + d * length * 0.42, sy],
           fill=hull)
    c.line([(sx + d * length * 0.62, sy), (sx + d * length * 0.62, sy - 14)],
           hull, 3)
    c.line([(sx + d * length * 0.62, sy - 14),
            (sx + d * length * 0.80, sy - 6)], hull, 2)


def illus_sea(c, box):
    x, y, w, h = box
    scene_base(c, box, (38, 74, 104))
    sea_y = y + h - 8
    ship(c, x + 28, sea_y - 10, 88, CREAM)
    ship(c, x + w - 28, sea_y - 10, 88, (16, 34, 52), flip=True)
    # water-cannon spray arcing between the vessels
    for k in range(3):
        pts = []
        for i in range(21):
            t = i / 20
            px = x + 112 + t * (w - 224)
            py = sea_y - 16 - math.sin(t * math.pi) * (7 - k * 2) + k * 2.5
            pts.append((px, py))
        c.line(pts, (168, 214, 232), 1.8)
    c.waves(x + 12, sea_y + 4, w - 24, 1.6, 30, (120, 178, 205), 1.6)
    scene_tag(c, box, "RESEARCH SHIP")


def illus_village(c, box):
    x, y, w, h = box
    scene_base(c, box, (96, 58, 48))
    gy = y + h - 10
    c.line([(x + 10, gy), (x + w - 10, gy)], (214, 178, 150), 2)
    houses = [(24, 40, 20), (78, 50, 24), (140, 42, 21), (196, 54, 25),
              (262, 38, 19)]
    for i, (hx, hw, hh) in enumerate(houses):
        base = x + hx
        c.rect([base, gy - hh, base + hw, gy], fill=CREAM if i % 2 else
               (232, 210, 182))
        c.polygon([(base - 4, gy - hh), (base + hw / 2, gy - hh - 9),
                   (base + hw + 4, gy - hh)], fill=INK)
        c.rect([base + hw / 2 - 4, gy - 13, base + hw / 2 + 4, gy], fill=INK)
        if i in (1, 3):  # muted flame + smoke, kept abstract
            fx, fy = base + hw / 2, gy - hh - 9
            c.polygon([(fx - 6, fy + 5), (fx, fy - 8), (fx + 6, fy + 5)],
                      fill=(232, 126, 44))
            c.polygon([(fx - 3, fy + 5), (fx, fy - 3), (fx + 3, fy + 5)],
                      fill=(246, 196, 84))
    scene_tag(c, box, "PLATEAU")


def illus_tanker(c, box):
    x, y, w, h = box
    scene_base(c, box, (24, 62, 84))
    sea_y = y + h - 11
    hx, hw = x + 52, 218
    c.polygon([(hx, sea_y - 14), (hx + hw, sea_y - 14),
               (hx + hw - 22, sea_y), (hx + 16, sea_y)], fill=INK)
    c.rect([hx + 12, sea_y - 34, hx + 40, sea_y - 14], fill=CREAM)
    for i in range(4):
        tx = hx + 58 + i * 42
        c.rrect([tx, sea_y - 27, tx + 34, sea_y - 14], 5,
                fill=(196, 138, 44) if i % 2 else (222, 208, 182))
    c.line([(hx + hw - 30, sea_y - 14), (hx + hw - 30, sea_y - 36)],
           CREAM, 3)
    # projectile arc ending in a smoke puff (fire extinguished)
    pts = []
    for i in range(21):
        t = i / 20
        pts.append((x + w - 26 - t * 64,
                    y + 7 + t * (h - 38) - math.sin(t * math.pi) * 5))
    for i in range(0, 20, 2):
        c.line([pts[i], pts[i + 1]], (246, 196, 84), 2.2)
    px, py = pts[-1]
    for dx, dy, r in ((0, 0, 8), (9, -4, 6), (-9, -3, 6), (3, -9, 5)):
        c.ellipse([px + dx - r, py + dy - r, px + dx + r, py + dy + r],
                  fill=(205, 205, 198))
    c.waves(x + 12, sea_y + 4, w - 24, 1.8, 30, (120, 178, 205), 1.6)
    scene_tag(c, box, "18 NM EAST")


def illus_flags(c, box):
    x, y, w, h = box
    scene_base(c, box, (74, 56, 84))
    flag_cols = [CREAM, (214, 164, 65), (198, 84, 70), CREAM, (214, 164, 65)]
    for i in range(5):
        fx = x + 44 + i * 56
        top = y + 9 + (i % 2) * 5
        c.line([(fx, top), (fx, y + h - 16)], CREAM, 2.4)
        wave = 4 if i % 2 else -2
        c.polygon([(fx, top), (fx + 34, top + 4 + wave),
                   (fx + 34, top + 17 + wave), (fx, top + 14)],
                  fill=flag_cols[i])
    for i in range(13):  # crowd silhouettes
        cx = x + 24 + i * 22
        cy = y + h - 15 + (i % 2) * 2
        c.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=INK)
        c.pieslice([cx - 9, cy + 2, cx + 9, cy + 15], 180, 360, fill=INK)
    scene_tag(c, box, "LEBANON")


def illus_globe(c, box):
    x, y, w, h = box
    scene_base(c, box, TEAL)
    gx, gy, r = x + 86, y + h / 2 + 2, 21
    c.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(52, 140, 128),
              outline=CREAM, width=2)
    for f in (0.35, 0.7):
        c.ellipse([gx - r * f, gy - r, gx + r * f, gy + r],
                  outline=CREAM, width=1.3)
    for f in (-0.5, 0, 0.5):
        yy = gy + r * f
        half = r * math.sqrt(max(0.0, 1 - f * f))
        c.line([(gx - half, yy), (gx + half, yy)], CREAM, 1.3)
    # rising coin arc
    for i, (cx, cy, cr) in enumerate([(168, 38, 11), (202, 28, 13),
                                      (240, 20, 15)]):
        c.ellipse([x + cx - cr, y + cy - cr, x + cx + cr, y + cy + cr],
                  fill=(222, 172, 72), outline=CREAM, width=1.6)
        c.text(x + cx, y + cy - cr * 0.62, "$",
               font("sans_bold", cr * 1.15), INK, "ma")
    c.dashed((x + 118, y + h - 14), (x + 252, y + 12), CREAM, 1.6, 4, 4)
    scene_tag(c, box, "TASHKENT")


def illus_plant(c, box):
    x, y, w, h = box
    scene_base(c, box, (44, 92, 70))
    gy = y + h - 9
    c.line([(x + 10, gy), (x + w - 10, gy)], CREAM, 2)
    for tx, tw, th in ((52, 34, 34), (100, 26, 26)):  # cooling towers
        c.polygon([(x + tx, gy), (x + tx + 5, gy - th),
                   (x + tx + tw - 5, gy - th), (x + tx + tw, gy)],
                  fill=CREAM)
        c.ellipse([x + tx + 5, gy - th - 4, x + tx + tw - 5, gy - th + 4],
                  fill=(180, 205, 188))
    for i in range(3):  # storage tanks + pipework
        tx = x + 152 + i * 40
        c.rrect([tx, gy - 22, tx + 30, gy], 6, fill=(222, 208, 182))
        c.line([(tx + 15, gy - 22), (tx + 15, gy - 30)], CREAM, 3)
    c.line([(x + 140, gy - 30), (x + 278, gy - 30)], CREAM, 3)
    # leaf badge for green ammonia
    lx, ly = x + w - 32, y + 18
    c.pieslice([lx - 14, ly - 14, lx + 14, ly + 14], 300, 130,
               fill=(140, 210, 120))
    c.line([(lx - 8, ly + 9), (lx + 8, ly - 9)], INK, 1.8)
    c.text(x + 207, gy - 19, "NH3", font("sans_cond_bold", 10), INK, "ma")
    scene_tag(c, box, "NAGAPATTINAM")


def illus_factory(c, box):
    x, y, w, h = box
    scene_base(c, box, (62, 64, 70))
    gy = y + h - 9
    c.line([(x + 10, gy), (x + w - 10, gy)], CREAM, 2)
    # sawtooth factory
    pts = [(x + 34, gy), (x + 34, gy - 24)]
    for i in range(3):
        bx = x + 34 + i * 44
        pts += [(bx + 30, gy - 33), (bx + 44, gy - 24)]
    pts.append((x + 166, gy))
    c.polygon(pts, fill=CREAM)
    for i in range(6):
        c.rect([x + 44 + i * 20, gy - 16, x + 56 + i * 20, gy - 6],
               fill=NAVY)
    c.rect([x + 176, gy - 36, x + 188, gy], fill=(222, 208, 182))
    c.rect([x + 174, gy - 40, x + 190, gy - 36], fill=RED)
    # car silhouette leaving the plant
    car_y = gy - 12
    c.polygon([(x + 206, car_y + 8), (x + 222, car_y - 4),
               (x + 252, car_y - 6), (x + 272, car_y + 4),
               (x + 284, car_y + 8), (x + 284, car_y + 12),
               (x + 206, car_y + 12)], fill=(214, 164, 65))
    for wx in (x + 222, x + 266):
        c.ellipse([wx - 7, gy - 13, wx + 7, gy + 1], fill=INK)
        c.ellipse([wx - 2.6, gy - 8.6, wx + 2.6, gy - 3.4], fill=CREAM)
    scene_tag(c, box, "GERMAN PLANTS")


def illus_lock(c, box):
    x, y, w, h = box
    scene_base(c, box, (30, 36, 58))
    # chip behind the lock
    chx, chy, chs = x + 168, y + 8, 38
    for i in range(4):
        px = chx + 5 + i * 10
        c.line([(px, chy - 4), (px, chy)], CREAM, 2.4)
        c.line([(px, chy + chs), (px, chy + chs + 4)], CREAM, 2.4)
        py = chy + 5 + i * 10
        c.line([(chx - 4, py), (chx, py)], CREAM, 2.4)
        c.line([(chx + chs, py), (chx + chs + 4, py)], CREAM, 2.4)
    c.rrect([chx, chy, chx + chs, chy + chs], 5, fill=(52, 74, 110),
            outline=CREAM, width=1.8)
    c.rrect([chx + 10, chy + 10, chx + chs - 10, chy + chs - 10], 3,
            outline=(150, 190, 220), width=1.6)
    # padlock
    lx, ly = x + 92, y + h - 8
    c.arc([lx - 17, ly - 44, lx + 17, ly - 10], 180, 360, CREAM, 6)
    c.rrect([lx - 26, ly - 28, lx + 26, ly], 6, fill=(222, 172, 72))
    c.ellipse([lx - 6, ly - 21, lx + 6, ly - 9], fill=INK)
    c.rect([lx - 2.6, ly - 14, lx + 2.6, ly - 5], fill=INK)
    # circuit traces
    for i, (sx, sy, ex, ey) in enumerate([
            (222, 16, 262, 16), (262, 16, 262, 34), (222, 40, 282, 40),
            (40, 14, 40, 30), (40, 14, 62, 14)]):
        c.line([(x + sx, y + sy), (x + ex, y + ey)], (120, 170, 210), 2)
        c.ellipse([x + ex - 3, y + ey - 3, x + ex + 3, y + ey + 3],
                  fill=(246, 196, 84))
    scene_tag(c, box, "NSA + TECH FIRMS")


def illus_swim(c, box):
    x, y, w, h = box
    scene_base(c, box, (24, 96, 140))
    for i in range(3):  # lane ropes
        ly = y + 14 + i * 15
        c.line([(x + 12, ly), (x + w - 12, ly)], (150, 205, 232), 1.6)
        for j in range(14):
            cx = x + 20 + j * 20
            col = RED if j % 2 else CREAM
            c.ellipse([cx - 3, ly - 3, cx + 3, ly + 3], fill=col)
    # swimmer: head, reaching arm, splash
    hx, hy = x + 150, y + 29
    c.ellipse([hx - 8, hy - 8, hx + 8, hy + 8], fill=(240, 196, 150))
    c.arc([hx - 9, hy - 10, hx + 9, hy + 8], 180, 360, RED, 5)
    c.line([(hx + 4, hy + 4), (hx + 34, hy - 12)], (240, 196, 150), 6)
    c.line([(hx - 4, hy + 5), (hx - 40, hy + 9)], (240, 196, 150), 7)
    for dx, dy in ((-52, 2), (-44, -4), (42, -6), (50, 2), (36, 6)):
        c.ellipse([hx + dx - 3, hy + dy - 3, hx + dx + 3, hy + dy + 3],
                  fill=CREAM)
    c.line([(x + w - 16, y + 7), (x + w - 16, y + h - 7)], CREAM, 3)
    scene_tag(c, box, "400M MEDLEY")


def illus_agenda(c, box):
    x, y, w, h = box
    scene_base(c, box, (150, 92, 30))
    # calendar page
    cx, cy = x + 34, y + 6
    c.rrect([cx, cy, cx + 40, cy + 34], 4, fill=CREAM)
    c.rect([cx, cy, cx + 40, cy + 10], fill=RED)
    for rx in (cx + 9, cx + 31):
        c.ellipse([rx - 3, cy - 3, rx + 3, cy + 3], fill=INK)
    c.text(cx + 20, cy + 12, "6", font("serif_black", 21), INK, "ma")
    # clock
    kx, ky, kr = x + 122, y + h / 2, 16
    c.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=CREAM,
              outline=INK, width=2)
    c.line([(kx, ky), (kx, ky - 11)], INK, 3)
    c.line([(kx, ky), (kx + 8, ky + 5)], RED, 3)
    c.ellipse([kx - 2.5, ky - 2.5, kx + 2.5, ky + 2.5], fill=INK)
    # route with three pins
    pts = [(x + 168, y + h - 16), (x + 208, y + 16), (x + 246, y + h - 18),
           (x + 284, y + 15)]
    for i in range(len(pts) - 1):
        c.dashed(pts[i], pts[i + 1], CREAM, 2, 5, 4)
    for px, py in pts[1:]:
        c.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=CREAM, width=1.6)


ILLUSTRATIONS = {
    "ballot": illus_ballot,
    "f1": illus_f1,
    "sea": illus_sea,
    "village": illus_village,
    "tanker": illus_tanker,
    "flags": illus_flags,
    "globe": illus_globe,
    "plant": illus_plant,
    "factory": illus_factory,
    "lock": illus_lock,
    "swim": illus_swim,
    "agenda": illus_agenda,
}


# ------------------------------------------------------------------- cards
def card_shell(c, box, accent):
    x, y, w, h = box
    c.rect([x + 3, y + 3, x + w + 3, y + h + 3], fill=SHADOW)
    c.rect([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    c.rect([x, y, x + w, y + 3], fill=accent)


def source_pill(c, right_x, y, text, size=8):
    fnt = font("sans_cond_bold", size)
    tw = c.tracked_w(text, fnt, 0.6)
    while tw + 22 > 210 and size > 6.5:
        size -= 0.5
        fnt = font("sans_cond_bold", size)
        tw = c.tracked_w(text, fnt, 0.6)
    x0 = right_x - tw - 22
    c.rrect([x0, y, right_x, y + 15], 7, fill=PALE)
    c.ellipse([x0 + 6, y + 5, x0 + 11, y + 10], fill=RED)
    c.tracked(x0 + 15, y + 3, text, fnt, INK, 0.6)
    return x0


def kicker_row(c, x, y, right_x, number, kicker, accent, source=None):
    c.text(x, y, number, font("sans_cond_bold", 10), accent)
    kx = x + c.text_w(number, font("sans_cond_bold", 10)) + 7
    c.tracked(kx, y + 0.5, kicker, font("sans_cond_bold", 9), INK, 1.1)
    if source:
        source_pill(c, right_x, y - 2, source)


def story_card(c, box, number, kicker, headline, deck, source, kind, accent,
               illus_h=52, headline_size=17, deck_size=11, deck_lines=3,
               tight=False):
    x, y, w, h = box
    card_shell(c, box, accent)
    top = 8 if tight else 9
    ILLUSTRATIONS[kind](c, (x + 6, y + top, w - 12, illus_h))
    tx, tw = x + 11, w - 22
    ky = y + top + illus_h + (6 if tight else 7)
    kicker_row(c, tx, ky, x + w - 11, number, kicker, accent, source)
    hy = ky + (16 if tight else 17)
    size, lines = c.fit_lines(headline, "serif_bold", headline_size, tw, 2,
                              min_size=13)
    lh = size * 1.16
    for line in lines:
        c.text(tx, hy, line, font("serif_bold", size), INK)
        hy += lh
    dy = hy + 3
    dsize, dlines = c.fit_lines(deck, "sans", deck_size, tw, deck_lines,
                                min_size=9.2)
    for line in dlines:
        c.text(tx, dy, line, font("sans", dsize), (52, 55, 58))
        dy += dsize * (1.15 if tight else 1.24)
    return dy


def agenda_card(c, box):
    x, y, w, h = box
    card_shell(c, box, GOLD)
    ILLUSTRATIONS["agenda"](c, (x + 6, y + 9, w - 12, 44))
    tx, tw = x + 11, w - 22
    ky = y + 59
    kicker_row(c, tx, ky, x + w - 11, "12", "SUNDAY AGENDA", GOLD)
    c.text(tx, ky + 15, "Still to come today",
           font("serif_bold", 16.5), INK)
    items = [
        ("08:15 local", "Valencia Marathon"),
        ("16:30 IST", "Baroda v Andhra — Syed Mushtaq Ali"),
        ("", "final, Nagpur"),
        ("6 Dec", "Serbia presidential nominations close"),
    ]
    iy = ky + 39
    for when, what in items:
        if when:
            c.text(tx, iy, when, font("sans_cond_bold", 10.5), RED)
        c.text(tx + 76, iy, what, font("sans", 10.5), (52, 55, 58))
        iy += 12.8
    # long multi-source line, set as a full-width badge
    text = "EVENTCOMPLETION / KHELNOW / DIPLOMAT COURIER • 6 DEC 2026"
    size = 8
    fnt = font("sans_cond_bold", size)
    while c.tracked_w(text, fnt, 0.4) + 22 > tw and size > 6:
        size -= 0.5
        fnt = font("sans_cond_bold", size)
    by = y + h - 19
    c.rrect([tx, by, tx + tw, by + 15], 7, fill=PALE)
    c.ellipse([tx + 6, by + 5, tx + 11, by + 10], fill=RED)
    c.tracked(tx + 15, by + 3, text, fnt, INK, 0.4)


# -------------------------------------------------------------------- page
def render():
    c = Canvas()
    # page frame
    c.rect([13, 9, 1011, 1015], outline=(150, 140, 118), width=1.2)

    # masthead
    c.rect([26, 14, 998, 17], fill=INK)
    c.tracked(26, 26, "12 STORIES", font("sans_cond_bold", 10), RED, 1.4)
    c.tracked(26, 41, "2 DATES, LABELLED", font("sans_cond_bold", 10),
              MUTED, 1.4)
    c.tracked(998, 26, "SOURCES ON", font("sans_cond_bold", 10), RED, 1.4,
              align="right")
    c.tracked(998, 41, "EVERY CARD", font("sans_cond_bold", 10), MUTED, 1.4,
              align="right")
    size = 54
    while c.tracked_w("THE SUNDAY WORLD", font("serif_black", size), 1.5) > 640:
        size -= 1
    c.tracked(512, 19, "THE SUNDAY WORLD", font("serif_black", size), INK,
              1.5, align="center")
    c.tracked(512, 78,
              "Sunday 6 December 2026  •  Early edition  •  "
              "Filed for 15:35 UTC close",
              font("sans_cond_bold", 12.5), (70, 72, 74), 1.2,
              align="center")
    c.rect([26, 98, 998, 101], fill=INK)
    c.rect([26, 103, 998, 104], fill=INK)

    # date-check strip
    c.rect([26, 110, 998, 136], fill=(242, 230, 198))
    c.rect([26, 110, 32, 136], fill=RED)
    c.rrect([42, 115, 132, 131], 3, fill=RED)
    c.tracked(87, 118.5, "DATE CHECK", font("sans_cond_bold", 10), CREAM,
              1.2, align="center")
    msg = ("Sunday fixtures are dated 6 Dec. Overnight reports keep their "
           "5 Dec source dates—nothing is backdated.")
    msize = 12
    while c.text_w(msg, font("sans", msize)) > 848 and msize > 9:
        msize -= 0.25
    c.text(144, 116.5, msg, font("sans", msize), INK)

    # lead story
    lead = (26, 144, 645, 244)
    card_shell(c, lead, RED)
    ILLUSTRATIONS["ballot"](c, (404, 153, 259, 226))
    tx, tw = 42, 344
    kicker_row(c, tx, 158, tx + tw, "01", "GUINEA-BISSAU • TRANSITION", RED)
    c.rect([tx, 176, tx + 44, 179], fill=RED)
    hy = 186
    for line in ("A Sunday vote", "that will not", "happen"):
        c.text(tx, hy, line, font("serif_black", 37), INK)
        hy += 40
    deck = ("Guinea-Bissau's junta has said the 6 Dec presidential and "
            "legislative elections cannot go ahead, leaving the post-coup "
            "transition unresolved.")
    dy = hy + 4
    for line in c.wrap(deck, font("sans", 12.8), tw):
        c.text(tx, dy, line, font("sans", 12.8), (52, 55, 58))
        dy += 16.5
    source_pill(c, tx + 196, 362, "DIPLOMAT COURIER • 6 DEC 2026", 8.5)
    c.tracked(tx + 208, 365, "LEAD STORY", font("sans_cond_bold", 9),
              MUTED, 1.2)

    # right rail: stories 02-03, panorama illustrations
    story_card(c, (680, 144, 318, 118), "02", "ABU DHABI • FORMULA 1",
               "Hadjar's first pole for the finale",
               "Isack Hadjar starts first in the season finale.",
               "REUTERS/FIA • 6 DEC 2026", "f1", TEAL,
               illus_h=30, headline_size=15.5, deck_size=10.4, deck_lines=2,
               tight=True)
    for chip_x, chip in ((691, "RACE 17:00 LOCAL"), (812, "58 LAPS")):
        fnt = font("sans_cond_bold", 9)
        cw = c.tracked_w(chip, fnt, 0.9) + 18
        c.rrect([chip_x, 238, chip_x + cw, 255], 8, outline=TEAL, width=1.2)
        c.tracked(chip_x + cw / 2, 242, chip, fnt, TEAL, 0.9, align="center")
    story_card(c, (680, 270, 318, 118), "03", "SOUTH CHINA SEA",
               "Water cannon near research ship",
               "China Coast Guard said it used warnings, route control and "
               "water cannon against a Philippine Coast Guard vessel near "
               "TAN SUO ER HAO.",
               "REUTERS • 5 DEC 2026", "sea", NAVY,
               illus_h=30, headline_size=15.5, deck_size=10.2, deck_lines=3,
               tight=True)

    # three rows of three
    rows = [
        [("04", "NIGERIA • PLATEAU",
          "At least 30 killed in Plateau village attacks",
          "Dozens of houses were burned in attacks on several villages, a "
          "youth group and the state government said.",
          "REUTERS • 5 DEC 2026", "village", RED),
         ("05", "FUJAIRAH • TANKER",
          "Projectile strikes tanker off Fujairah",
          "An unidentified projectile struck a tanker 18 nautical miles "
          "east of Fujairah. UKMTO said the fire was extinguished.",
          "REUTERS • 5 DEC 2026", "tanker", NAVY),
         ("06", "LEBANON • HEZBOLLAH",
          "Qassem vows protests and civil action",
          "Naim Qassem vowed protests and civil action against Lebanese "
          "government efforts to undermine the movement.",
          "REUTERS • 5 DEC 2026", "flags", (110, 72, 120))],
        [("07", "WORLD BANK • IDA22",
          "$100bn aim for the poorest nations",
          "The bank aims to match its record $100bn funding round for "
          "the poorest nations; IDA22, July 2028–June 2031, was "
          "discussed in Tashkent.",
          "REUTERS • 5 DEC 2026", "globe", TEAL),
         ("08", "INDIA • IOC",
          "IOC approves $1.79bn of projects in India",
          "The approved package includes a 500,000-tonne-a-year green "
          "ammonia plant at Nagapattinam.",
          "REUTERS • 5 DEC 2026", "plant", (44, 116, 72)),
         ("09", "GERMANY • MERCEDES",
          "Labour deal prevents plant closures",
          "A labour deal prevents German plant closures, pairing €7bn "
          "of investment with concessions from workers.",
          "REUTERS • 5 DEC 2026", "factory", GOLD)],
        [("10", "ENCRYPTION • AI THREAT",
          "Upgrade encryption fast, agencies warn",
          "NSA and Google, Apple and OpenAI warn AI discoveries pose a "
          "significant threat, pushing a fast encryption upgrade.",
          "REUTERS • 5 DEC 2026", "lock", NAVY),
         ("11", "SWIMMING • RECORDS",
          "Marchand and Douglass set records in the pool",
          "Marchand set a 400m medley world record of 3:52.23. Douglass "
          "swam 50m freestyle in 22.65, after 22.69.",
          "REUTERS • 5 DEC 2026", "swim", (24, 96, 140)),
         None],
    ]
    col_x = [26, 353, 680]
    row_y = [396, 574, 752]
    for r, row in enumerate(rows):
        for col, item in enumerate(row):
            box = (col_x[col], row_y[r], 318, 170)
            if item is None:
                agenda_card(c, box)
            else:
                number, kicker, headline, deck, source, kind, accent = item
                story_card(c, box, number, kicker, headline, deck, source,
                           kind, accent)

    # in-numbers strip
    ny = 930
    c.rect([26, ny, 998, ny + 46], fill=INK)
    c.tracked(40, ny + 8, "IN", font("sans_cond_bold", 13), (246, 196, 84),
              1.6)
    c.tracked(40, ny + 24, "NUMBERS", font("sans_cond_bold", 13),
              (246, 196, 84), 1.6)
    numbers = [
        ("30+", "killed in Plateau"),
        ("18 nm", "off Fujairah"),
        ("$100bn", "World Bank aim"),
        ("€7bn", "Mercedes deal"),
        ("3:52.23", "Marchand record"),
    ]
    cell_w = (998 - 128) / 5
    for i, (big, label) in enumerate(numbers):
        cx = 128 + i * cell_w
        if i:
            c.line([(cx, ny + 8), (cx, ny + 38)], (90, 94, 100), 1)
        c.text(cx + cell_w / 2, ny + 5, big, font("serif_black", 20),
               CREAM, "ma")
        c.tracked(cx + cell_w / 2, ny + 30, label.upper(),
                  font("sans_cond_bold", 8.5), (196, 200, 204), 0.9,
                  align="center")

    # footer
    c.tracked(26, 988, "THE SUNDAY WORLD • EARLY EDITION",
              font("sans_cond_bold", 9), MUTED, 1.2)
    c.text(998, 988,
           "Illustrations are editorial diagrams drawn for this page — "
           "not photographs.",
           font("sans", 9.5), MUTED, "ra")

    return c.img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.png"
    render().save(out, format="PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
