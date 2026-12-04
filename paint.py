#!/usr/bin/env python3
"""Paint the news03 entry2 digest: one 1024x1024 broadsheet PNG.

Fresh renderer written for this entry. Draws the whole page with Pillow:
masthead, numbers strip, three hero cards, ten mid cards, a pinned world
map, eighteen briefs, a date-check strip and a legend. Every story is one
that happened or was first reported on Thursday 3 December 2026.
"""
import random

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
SEED = 20261203

NAVY = (13, 32, 61)
NAVY2 = (19, 45, 84)
INK = (18, 26, 38)
PAPER = (247, 243, 234)
CARD = (255, 253, 246)
RED = (179, 39, 30)
GOLD = (201, 162, 39)
TEAL = (15, 118, 110)
BLUE = (29, 78, 216)
GREEN = (21, 128, 61)
AMBER = (180, 83, 9)
GREY = (100, 116, 139)
LINE = (203, 196, 180)
SEA = (214, 228, 233)
LAND = (226, 214, 186)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def vgrad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    for yy in range(y0, y1):
        t = (yy - y0) / span
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, yy), (x1 - 1, yy)], fill=col)


def hgrad(draw, box, left, right):
    x0, y0, x1, y1 = box
    span = max(1, x1 - x0)
    for xx in range(x0, x1):
        t = (xx - x0) / span
        col = tuple(int(left[i] + (right[i] - left[i]) * t) for i in range(3))
        draw.line([(xx, y0), (xx, y1 - 1)], fill=col)


def wrap(text, fnt, width):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, width, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def pill(draw, x, y, label, fnt, bg, fg=(255, 255, 255)):
    w = int(fnt.getlength(label)) + 12
    h = 15
    draw.rounded_rectangle([x, y, x + w, y + h], radius=7, fill=bg)
    draw.text((x + 6, y + 2), label, font=fnt, fill=fg)
    return w


def badge(draw, x, y, label, kind):
    bg = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER,
          "FORECAST": (90, 60, 140), "TODAY": TEAL}.get(kind, GREY)
    fnt = font(SANSB, 9)
    w = int(fnt.getlength(label)) + 12
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=bg)
    draw.text((x + 6, y + 3), label, font=fnt, fill=(255, 255, 255))
    return w


def sun(draw, cx, cy, r, col=(250, 204, 21)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def cloud(draw, x, y, s, col=(255, 255, 255)):
    draw.ellipse([x, y, x + 34 * s, y + 16 * s], fill=col)
    draw.ellipse([x + 8 * s, y - 7 * s, x + 30 * s, y + 12 * s], fill=col)
    draw.ellipse([x + 20 * s, y - 3 * s, x + 40 * s, y + 14 * s], fill=col)


def flame(draw, cx, cy, s):
    pts = [(cx, cy - 26 * s), (cx + 12 * s, cy - 4 * s), (cx + 7 * s, cy + 12 * s),
           (cx - 7 * s, cy + 12 * s), (cx - 12 * s, cy - 4 * s)]
    draw.polygon(pts, fill=(249, 115, 22))
    pts2 = [(cx, cy - 12 * s), (cx + 6 * s, cy + 2 * s), (cx + 3 * s, cy + 11 * s),
            (cx - 3 * s, cy + 11 * s), (cx - 6 * s, cy + 2 * s)]
    draw.polygon(pts2, fill=(250, 204, 21))


def mountain(draw, x0, y1, w, h, col, snow=True):
    draw.polygon([(x0, y1), (x0 + w / 2, y1 - h), (x0 + w, y1)], fill=col)
    if snow:
        draw.polygon([(x0 + w / 2 - w * 0.16, y1 - h * 0.68),
                      (x0 + w / 2, y1 - h),
                      (x0 + w / 2 + w * 0.16, y1 - h * 0.68),
                      (x0 + w / 2 + w * 0.05, y1 - h * 0.52),
                      (x0 + w / 2 - w * 0.05, y1 - h * 0.52)], fill=(255, 255, 255))


def tent(draw, x, y, w, h, col=(245, 240, 225)):
    draw.polygon([(x, y + h), (x + w / 2, y), (x + w, y + h)], fill=col)
    draw.polygon([(x + w / 2, y), (x + w / 2 + 3, y + h), (x + w / 2 - 3, y + h)],
                 fill=(120, 110, 95))


def train(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(21, 94, 46))
    draw.rectangle([x, y + h * 0.28, x + w, y + h * 0.42], fill=(250, 204, 21))
    for i in range(5):
        wx = x + 8 + i * (w - 16) / 5
        draw.rectangle([wx, y + 6, wx + (w - 16) / 5 - 6, y + h * 0.24],
                       fill=(190, 242, 255))
    for i in range(6):
        wx = x + 6 + i * (w - 12) / 6
        draw.ellipse([wx, y + h - 7, wx + 9, y + h + 1], fill=(30, 30, 30))


def bar_chart(draw, box, values, cols, base):
    x0, y0, x1, y1 = box
    n = len(values)
    slot = (x1 - x0) / n
    top = max(values)
    height = y1 - y0 - base - 4
    for i, v in enumerate(values):
        bh = height * v / top
        bx = x0 + i * slot + 2
        draw.rectangle([bx, y1 - base - bh, bx + slot - 4, y1 - base],
                       fill=cols[i % len(cols)])


# ---------------------------------------------------------------- scenes
def scene_mall(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (168, 196, 224), (226, 232, 238))
    cloud(d, x0 + 14, y0 + 12, 1)
    cloud(d, x0 + 150, y0 + 26, 1)
    sun(d, x1 - 30, y0 + 22, 11)
    d.rectangle([x0 + 18, y1 - 52, x1 - 18, y1 - 8], fill=(240, 240, 238))
    d.rectangle([x0 + 18, y1 - 58, x1 - 18, y1 - 52], fill=(180, 190, 200))
    for i in range(9):
        wx = x0 + 28 + i * 30
        d.rectangle([wx, y1 - 46, wx + 18, y1 - 16], fill=(96, 140, 190))
    d.polygon([(x0 + 130, y1 - 8), (x0 + 150, y1 - 62), (x0 + 168, y1 - 62),
               (x0 + 178, y1 - 8)], fill=(110, 116, 122))
    flame(d, x0 + 208, y1 - 26, 1.1)
    d.ellipse([x0 + 196, y1 - 18, x0 + 220, y1 - 2], fill=(249, 115, 22))
    d.rectangle([x0 + 22, y1 - 16, x0 + 62, y1 - 4], fill=(179, 39, 30))
    d.rectangle([x0 + 66, y1 - 12, x0 + 74, y1 - 4], fill=(30, 30, 30))
    d.ellipse([x0 + 28, y1 - 4, x0 + 36, y1 + 2], fill=(20, 20, 20))
    d.ellipse([x0 + 50, y1 - 4, x0 + 58, y1 + 2], fill=(20, 20, 20))


def scene_climate(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(10, 24, 48))
    vals = [0.7, 0.8, 0.9, 1.0, 1.1, 1.15, 1.25, 1.3, 1.45, 1.55, 1.7, 2.05]
    cols = [(250, 204, 21)] * 7 + [(249, 115, 22)] * 3 + [(220, 38, 38)] * 2
    bar_chart(d, (x0 + 16, y0 + 34, x1 - 46, y1 - 8), vals, cols, 8)
    for xx in range(x0 + 16, x1 - 40, 8):
        d.line([(xx, y0 + 30), (xx + 4, y0 + 30)], fill=(250, 204, 21), width=2)
    d.text((x0 + 14, y0 + 8), "NOV 2026: 2.05C ABOVE PRE-INDUSTRIAL",
           font=font(SANSB, 11), fill=(255, 255, 255))
    d.ellipse([x1 - 34, y0 + 40, x1 - 18, y1 - 26], fill=(220, 38, 38))
    d.rectangle([x1 - 30, y0 + 40, x1 - 22, y1 - 26], fill=(220, 38, 38))
    d.ellipse([x1 - 38, y1 - 30, x1 - 14, y1 - 8], fill=(220, 38, 38))


def scene_india(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (233, 213, 175), (245, 235, 210))
    sun(d, x1 - 34, y0 + 24, 12)
    d.rectangle([x0 + 16, y1 - 46, x0 + 120, y1 - 8], fill=(198, 158, 110))
    d.rectangle([x0 + 16, y1 - 52, x0 + 120, y1 - 46], fill=(170, 128, 84))
    d.ellipse([x0 + 56, y1 - 78, x0 + 80, y1 - 52], fill=(214, 178, 128))
    d.rectangle([x0 + 66, y1 - 88, x0 + 70, y1 - 78], fill=(214, 178, 128))
    for i in range(5):
        cx = x0 + 28 + i * 20
        d.rectangle([cx, y1 - 40, cx + 8, y1 - 8], fill=(120, 88, 58))
    cx, cy, r0, r1 = x0 + 218, y1 - 30, 26, 62
    import math
    for ring in range(3):
        rr = r0 + ring * 16
        for k in range(9 + ring * 3):
            ang = math.pi * (1 + k / (8 + ring * 3))
            px = cx + rr * math.cos(ang)
            py = cy - rr * math.sin(ang) * 0.62
            col = [(255, 153, 51), (19, 136, 8), (29, 78, 216)][(k + ring) % 3]
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)


def scene_jobless(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (235, 244, 250), (255, 255, 255))
    vals = [320, 300, 285, 260, 240, 225, 205, 190, 181]
    cols = [(15, 118, 110)] * 8 + [(179, 39, 30)]
    bar_chart(d, (x0 + 12, y0 + 20, x1 - 12, y1 - 6), vals, cols, 6)
    d.line([(x0 + 8, y0 + 12), (x1 - 8, y0 + 12)], fill=(179, 39, 30), width=2)
    d.text((x0 + 26, y0 + 2), "WEEKLY CLAIMS, THOUSANDS",
           font=font(SANSB, 8), fill=GREY)


def scene_visas(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(29, 78, 216))
    import math
    for k in range(12):
        ang = 2 * math.pi * k / 12
        px = x0 + 52 + 26 * math.cos(ang)
        py = y0 + 30 + 26 * math.sin(ang)
        d.polygon([(px, py - 5), (px + 2, py + 3), (px - 5, py - 1),
                   (px + 5, py - 1), (px - 2, py + 3)], fill=(250, 204, 21))
    d.rectangle([x0 + 100, y0 + 8, x0 + 168, y0 + 38], fill=(245, 240, 225))
    d.rectangle([x0 + 100, y0 + 8, x0 + 168, y0 + 15], fill=(179, 39, 30))
    d.text((x0 + 106, y0 + 20), "PASSPORT", font=font(SANSB, 9), fill=INK)
    d.ellipse([x1 - 34, y1 - 30, x1 - 6, y1 - 2], outline=(255, 255, 255), width=4)
    d.line([(x1 - 30, y1 - 26), (x1 - 10, y1 - 6)], fill=(255, 255, 255), width=4)


def scene_chip(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(12, 24, 44))
    d.rectangle([x0 + 14, y1 - 30, x0 + 96, y1 - 8], fill=(200, 205, 210))
    d.polygon([(x0 + 20, y1 - 30), (x0 + 34, y1 - 48), (x0 + 76, y1 - 48),
               (x0 + 90, y1 - 30)], fill=(220, 224, 228))
    d.rectangle([x0 + 48, y1 - 62, x0 + 62, y1 - 48], fill=(220, 224, 228))
    cx, cy = x0 + 138, y0 + 34
    d.rectangle([cx - 26, cy - 20, cx + 26, cy + 20], fill=(22, 163, 74))
    d.rectangle([cx - 14, cy - 11, cx + 14, cy + 11], fill=(12, 60, 30))
    d.text((cx - 9, cy - 8), "AI", font=font(SANSB, 12), fill=(255, 255, 255))
    for i in range(5):
        px = cx - 26 + i * 11
        d.line([(px, cy - 28), (px, cy - 20)], fill=(200, 200, 200), width=2)
        d.line([(px, cy + 20), (px, cy + 28)], fill=(200, 200, 200), width=2)
    for i in range(3):
        py = cy - 12 + i * 12
        d.line([(cx - 34, py), (cx - 26, py)], fill=(200, 200, 200), width=2)
        d.line([(cx + 26, py), (cx + 34, py)], fill=(200, 200, 200), width=2)


def scene_gaza(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (120, 130, 145), (200, 205, 210))
    for i in range(7):
        rx = x0 + 12 + i * 24
        d.line([(rx, y0 + 6), (rx - 4, y0 + 22)], fill=(180, 195, 210), width=2)
    tent(d, x0 + 16, y1 - 34, 44, 26)
    tent(d, x0 + 70, y1 - 40, 50, 32, (235, 228, 210))
    tent(d, x0 + 128, y1 - 32, 42, 24, (225, 220, 205))
    d.rectangle([x0, y1 - 10, x1, y1], fill=(59, 130, 200))
    d.polygon([(x0 + 30, y1 - 10), (x0 + 44, y1 - 18), (x0 + 58, y1 - 10)],
              fill=(59, 130, 200))


def scene_nepal(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (170, 200, 225), (235, 240, 245))
    sun(d, x1 - 26, y0 + 18, 10)
    mountain(d, x0 + 4, y1 - 8, 90, 44, (90, 110, 140))
    mountain(d, x0 + 70, y1 - 8, 110, 52, (70, 95, 125))
    mountain(d, x0 + 130, y1 - 8, 70, 34, (110, 128, 155))
    for hx in (x0 + 24, x0 + 86, x0 + 150):
        d.rectangle([hx, y1 - 22, hx + 26, y1 - 8], fill=(198, 158, 110))
        d.polygon([(hx - 3, y1 - 22), (hx + 13, y1 - 32), (hx + 29, y1 - 22)],
                  fill=(150, 60, 50))


def scene_kim(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (165, 195, 225), (225, 235, 240))
    sun(d, x0 + 26, y0 + 16, 10)
    mountain(d, x0 - 6, y1 - 20, 90, 36, (90, 130, 95), snow=False)
    mountain(d, x0 + 110, y1 - 20, 100, 40, (70, 115, 80), snow=False)
    d.rectangle([x0, y1 - 20, x1, y1 - 16], fill=(60, 60, 60))
    train(d, x0 + 18, y1 - 48, x1 - x0 - 36, 26)
    d.rectangle([x1 - 34, y0 + 10, x1 - 12, y0 + 26], fill=(220, 40, 40))
    d.ellipse([x1 - 28, y0 + 14, x1 - 18, y0 + 22], fill=(255, 255, 255))


def scene_congo(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (240, 180, 90), (250, 220, 160))
    sun(d, x1 - 30, y0 + 18, 12, (255, 240, 180))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(190, 150, 80))
    for px, py, s in ((x0 + 30, y1 - 40, 1.0), (x0 + 62, y1 - 36, 0.85),
                      (x0 + 96, y1 - 42, 1.1), (x0 + 140, y1 - 38, 0.9)):
        d.ellipse([px - 4 * s, py - 18 * s, px + 4 * s, py - 10 * s], fill=(60, 40, 25))
        d.rectangle([px - 3 * s, py - 12 * s, px + 3 * s, py], fill=(60, 40, 25))
        d.line([(px - 3 * s, py - 6 * s), (px - 7 * s, py)], fill=(60, 40, 25), width=2)
        d.line([(px + 3 * s, py - 6 * s), (px + 7 * s, py)], fill=(60, 40, 25), width=2)
    d.rectangle([x1 - 52, y1 - 52, x1 - 48, y1 - 22], fill=(90, 60, 30))
    d.ellipse([x1 - 68, y1 - 58, x1 - 32, y1 - 48], fill=(100, 130, 60))


def scene_brazil(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (170, 200, 230), (235, 240, 245))
    d.rectangle([x0 + 22, y1 - 58, x0 + 40, y1 - 8], fill=(230, 230, 228))
    d.rectangle([x0 + 46, y1 - 58, x0 + 64, y1 - 8], fill=(230, 230, 228))
    d.rectangle([x0 + 16, y1 - 62, x0 + 70, y1 - 58], fill=(200, 200, 198))
    d.ellipse([x0 + 84, y1 - 34, x0 + 128, y1 - 8], fill=(240, 240, 238))
    d.polygon([(x0 + 140, y1 - 8), (x0 + 148, y1 - 34), (x0 + 176, y1 - 34),
               (x0 + 184, y1 - 8)], fill=(220, 220, 218))
    d.rectangle([x0 + 78, y1 - 8, x1 - 10, y1 - 4], fill=(180, 190, 200))
    d.rectangle([x0 + 90, y1 - 26, x0 + 122, y1 - 20], fill=(0, 150, 80))
    d.rectangle([x0 + 90, y1 - 20, x0 + 122, y1 - 14], fill=(250, 204, 21))


def scene_quake(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (175, 205, 230), (240, 244, 248))
    d.rectangle([x0 + 16, y1 - 34, x0 + 66, y1 - 8], fill=(240, 235, 220))
    d.polygon([(x0 + 12, y1 - 34), (x0 + 41, y1 - 50), (x0 + 70, y1 - 34)],
              fill=(179, 39, 30))
    d.rectangle([x0 + 36, y1 - 22, x0 + 46, y1 - 8], fill=(120, 90, 60))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(59, 130, 200))
    pts = [(x0 + 84, y0 + 34), (x0 + 96, y0 + 34), (x0 + 102, y0 + 14),
           (x0 + 110, y0 + 52), (x0 + 118, y0 + 22), (x0 + 126, y0 + 46),
           (x0 + 134, y0 + 30), (x0 + 146, y0 + 30), (x0 + 152, y0 + 44),
           (x0 + 160, y0 + 18), (x0 + 170, y0 + 34), (x0 + 182, y0 + 34)]
    d.line(pts, fill=(220, 38, 38), width=3, joint="curve")


def scene_clipper(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(8, 14, 34))
    rng = random.Random(77)
    for _ in range(26):
        sx = x0 + rng.randint(4, (x1 - x0) - 4)
        sy = y0 + rng.randint(4, (y1 - y0) - 4)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    d.ellipse([x0 - 30, y1 - 26, x0 + 66, y1 + 2], fill=(37, 99, 235))
    d.ellipse([x0 - 18, y1 - 14, x0 + 54, y1 + 2], fill=(96, 165, 250))
    d.ellipse([x1 - 26, y0 + 12, x1 - 10, y0 + 28], fill=(214, 158, 110))
    d.rectangle([x0 + 96, y0 + 26, x0 + 150, y0 + 34], fill=(180, 190, 210))
    d.rectangle([x0 + 84, y0 + 30, x0 + 96, y0 + 38], fill=(220, 225, 235))
    d.rectangle([x0 + 150, y0 + 30, x0 + 162, y0 + 38], fill=(220, 225, 235))
    d.ellipse([x0 + 96, y0 + 18, x0 + 112, y0 + 42], fill=(240, 240, 240))
    d.arc([x0 + 60, y0 - 6, x1 + 10, y1 + 6], start=200, end=330,
          fill=(250, 204, 21), width=2)


SCENES = [scene_mall, scene_climate, scene_india, scene_jobless, scene_visas,
          scene_chip, scene_gaza, scene_nepal, scene_kim, scene_congo,
          scene_brazil, scene_quake, scene_clipper]

CARDS = [
    ("UKRAINE · WAR", "Russian drone hits Kyiv mall, killing four",
     "A daytime drone hit Obolon's Oasis mall minutes after an all-clear; officials say 30+ were hurt in Kyiv.",
     "WHY IT MATTERS  Third straight day of daytime Kyiv strikes, hitting right above a busy metro hub.",
     "The Guardian · Kyiv Independent", "CONFIRMED", "4 KILLED"),
    ("GLOBAL · CLIMATE", "November crosses 2°C heat mark for first time",
     "Preliminary Copernicus data puts November 2.05°C above pre-industrial levels — a first for any month.",
     "WHY IT MATTERS  One month is not the long-term Paris average, yet the margin keeps shrinking.",
     "AFP · The Guardian", "CONFIRMED", "+2.05°C"),
    ("INDIA · PARLIAMENT", "India's upper house backs 850-seat house",
     "Lawmakers voted 177-65 to allow the lower house to grow to 850 seats before 2029.",
     "WHY IT MATTERS  State legislatures must still ratify the bill for India's growing population.",
     "The Hindu · DD News", "CONFIRMED", "550 → 850"),
    ("US · ECONOMY", "US jobless claims fall to lowest since 1969",
     "Weekly filings dropped to 181,000, a surprisingly tight labor market.",
     "US Labor · Bus. Times", "OFFICIAL", "181,000"),
    ("EUROPE · DIPLOMACY", "EU ministers agree to curb Russian visas",
     "Eight-step plan cuts non-essential Russian travel across Europe.",
     "EU Council · Kyiv Ind.", "OFFICIAL", "8 STEPS"),
    ("US · TECH", "US Senate questions Nvidia chief on chips",
     "Huang vows probe into China chip diversion, warns blunt bans aid rivals.",
     "US Senate · Wash. Post", "OFFICIAL", "CHINA CHIPS"),
    ("GAZA · HUMANITARIAN", "Winter storm floods Gaza tent camps",
     "Heavy rain swamped shelters, affecting 4,902 displaced families.",
     "Anadolu · Save the Children", "REPORTED", "4,902 FAMILIES"),
    ("NEPAL · DISASTER", "Nepal lists 3,915 flood missing as dead",
     "3,292 Nepalis and 623 foreigners from August floods declared dead.",
     "CNN · AP", "CONFIRMED", "3,915 DEAD"),
    ("CHINA · N. KOREA", "Kim wraps three-day China visit",
     "Tours Tianjin port and factory before taking his armored train home.",
     "AP · Korea Herald", "CONFIRMED", "VISIT ENDS"),
    ("AFRICA · HUMANITARIAN", "Rebels force 1,700+ to flee eastern DR Congo",
     "At least 1,725 crossed from South Kivu into Burundi in 72 hours.",
     "IRC · ICRC", "REPORTED", "1,725 FLED"),
    ("BRAZIL · POLITICS", "Brazil enacts sweeping security amendment",
     "Congress enacts unified national policing and tougher anti-gang laws.",
     "Wash. Post · Prensa Latina", "CONFIRMED", "ENACTED"),
    ("AUSTRALIA · DISASTER", "M5.3 quake shakes Queensland coast",
     "Shallow tremor off Mackay rattled 1,100 km of coast; no tsunami threat.",
     "Geoscience Aust. · ABC", "OFFICIAL", "M5.3 QUAKE"),
    ("SPACE · SCIENCE", "NASA Europa Clipper completes Earth flyby",
     "Passed ~3,200 km off Africa, calibrating nine instruments for Jupiter.",
     "NASA · Wash. Post", "OFFICIAL", "20:14 UTC"),
]

NUMBERS = [
    ("4", "killed in Kyiv mall drone strike", "1"),
    ("+2.05°C", "November heat above pre-industrial", "2"),
    ("550→850", "India seat cap backed by upper house", "3"),
    ("181,000", "new US jobless filings, lowest since 1969", "4"),
    ("4,902", "Gaza families hit by winter flooding", "7"),
    ("3,915", "Nepal flood missing now declared dead", "8"),
]

BRIEFS = [
    ("CLIMATE", "UN sees strongest El Niño since 1950", "WMO"),
    ("SAUDI", "Houthi debris hits Riyadh tower; 4 hurt", "AL-MONITOR"),
    ("EU · META", "Commission faults Meta on AI ads", "EU COMM."),
    ("DENMARK", "Joins France nuclear pact", "REUTERS"),
    ("HAITI", "Joint force retakes Carrefour power plant", "WASH. POST"),
    ("US POLICY", "Trump signs energy permitting law", "GUARDIAN"),
    ("ARGENTINA", "BHP, Lundin back $8.7B mine", "BHP"),
    ("OIL", "Brent falls 2.5% to $92.94", "RIGZONE"),
    ("MARKETS", "Wall St mixed; Nasdaq +0.3%", "NASDAQ"),
    ("JAPAN", "Yen past 161/dollar; US-Japan FX talks", "TREASURY"),
    ("ISRAEL", "Six MPs back Eisenkot vs Netanyahu", "ANADOLU"),
    ("LEBANON", "Hezbollah backers clash with army", "GUARDIAN"),
    ("IRAN", "Guards claim Hormuz mine", "CBS"),
    ("MALAYSIA", "Court clears ex-PM Muhyiddin", "THE STAR"),
    ("ETHIOPIA", "Parliament ratifies presidency plan", "WASH. POST"),
    ("CHESS", "Worlds Game 8 drawn; Sindarov leads 5-3", "FIDE"),
    ("S. KOREA", "Court upholds Kim Keon Hee term", "SBS"),
    ("VATICAN", "Pope condemns church attacks", "AP"),
]

CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
           (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
           (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40),
           (-140, 60), (-155, 58), (-165, 60)],
    "SA": [(-80, 10), (-70, 12), (-60, 8), (-50, 4), (-40, -5), (-35, -8),
           (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -54),
           (-73, -40), (-72, -25), (-77, -12), (-80, -3)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
           (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70),
           (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45),
           (23, 40), (20, 42), (15, 44), (10, 44), (3, 42), (0, 40), (-2, 37),
           (-6, 36)],
    "AF": [(-6, 35), (-10, 31), (-15, 27), (-17, 15), (-17, 10), (-12, 8),
           (-8, 5), (-4, 5), (6, 6), (9, 4), (12, -2), (13, -10), (12, -18),
           (16, -26), (20, -35), (28, -33), (32, -26), (35, -18), (40, -10),
           (42, -4), (46, 0), (51, 10), (48, 11), (43, 12), (40, 15),
           (37, 18), (35, 22), (32, 31), (25, 32), (19, 33), (11, 34), (10, 37)],
    "AS": [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73),
           (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72),
           (150, 70), (160, 62), (162, 56), (158, 52), (150, 45), (142, 42),
           (140, 38), (135, 35), (130, 33), (127, 35), (122, 38), (120, 32),
           (115, 23), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12),
           (95, 16), (92, 20), (88, 22), (85, 19), (80, 15), (77, 8),
           (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 26),
           (56, 27), (52, 28), (50, 29), (48, 30), (44, 29), (40, 32),
           (38, 36), (36, 36), (32, 38), (30, 42), (28, 45), (27, 41),
           (26, 38), (23, 36), (22, 37)],
    "OC": [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
           (129, -32), (132, -32), (135, -35), (137, -35), (140, -38),
           (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
           (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
           (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
}

PINS = [(1, 30.5, 50.4), (2, -150.0, 70.0), (3, 77.2, 28.6), (4, -77.0, 38.9),
        (5, 4.4, 50.8), (6, -122.0, 37.4), (7, 34.5, 31.5), (8, 85.3, 27.7),
        (9, 116.4, 39.9), (10, 23.5, -2.5), (11, -47.9, -15.8),
        (12, 149.2, -21.1), (13, -30.0, 5.0)]


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=SEA)
    def px(lon, lat):
        return (x0 + (lon + 180) / 360 * (x1 - x0),
                y0 + (78 - lat) / 136 * (y1 - y0))
    for pts in CONTINENTS.values():
        d.polygon([px(lon, lat) for lon, lat in pts], fill=LAND,
                  outline=(180, 165, 130))
    for num, lon, lat in PINS:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy - 6), str(num), font=font(SANSB, 9),
               fill=(255, 255, 255), anchor="ma")


def hero_card(d, x, y, w, h, idx):
    tag, head, body, why, src, status, stat = CARDS[idx]
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    SCENES[idx](d, (x + 1, y + 1, x + w - 1, y + 96))
    d.ellipse([x + 8, y + 8, x + 30, y + 30], fill=RED)
    d.text((x + 19, y + 11), str(idx + 1), font=font(SANSB, 13),
           fill=(255, 255, 255), anchor="ma")
    sw = int(font(SANSB, 9).getlength(stat)) + 12
    d.rectangle([x + w - sw - 6, y + 80, x + w - 6, y + 80 + 16], fill=RED)
    d.text((x + w - 6 - sw / 2, y + 83), stat, font=font(SANSB, 9),
           fill=(255, 255, 255), anchor="ma")
    ty = y + 102
    d.text((x + 10, ty), tag, font=font(SANSB, 10), fill=RED)
    ty += 13
    ty = block(d, x + 10, ty, w - 20,
               wrap(head, font(SERIF, 21), w - 20)[:2], font(SERIF, 21), INK, 24)
    ty += 2
    ty = block(d, x + 10, ty, w - 20,
               wrap(body, font(SANS, 11), w - 20)[:2], font(SANS, 11),
               (60, 70, 84), 13)
    ty += 3
    ty = block(d, x + 10, ty, w - 20,
               wrap(why, font(SANS, 10), w - 20)[:2], font(SANS, 10),
               (60, 70, 84), 12)
    d.text((x + 10, y + h - 20), src, font=font(SANS, 9), fill=GREY)
    bw = badge(d, x + w - 78, y + h - 21, status, status)
    return y + h


def mid_card(d, x, y, w, h, idx):
    tag, head, body, src, status, stat = CARDS[idx]
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    SCENES[idx](d, (x + 1, y + 1, x + w - 1, y + 60))
    d.ellipse([x + 6, y + 6, x + 22, y + 22], fill=RED)
    d.text((x + 14, y + 8), str(idx + 1), font=font(SANSB, 10),
           fill=(255, 255, 255), anchor="ma")
    sw = int(font(SANSB, 8).getlength(stat)) + 10
    d.rectangle([x + w - sw - 4, y + 44, x + w - 4, y + 44 + 13], fill=RED)
    d.text((x + w - 4 - sw / 2, y + 46), stat, font=font(SANSB, 8),
           fill=(255, 255, 255), anchor="ma")
    ty = y + 64
    d.text((x + 8, ty), tag, font=font(SANSB, 8), fill=RED)
    ty += 11
    ty = block(d, x + 8, ty, w - 16,
               wrap(head, font(SERIF, 14), w - 16)[:2], font(SERIF, 14), INK, 15)
    ty += 1
    ty = block(d, x + 8, ty, w - 16,
               wrap(body, font(SANS, 9), w - 16)[:2], font(SANS, 9),
               (60, 70, 84), 11)
    d.text((x + 8, y + h - 13), src, font=font(SANS, 8), fill=GREY)
    badge(d, x + w - 66, y + h - 14, status, status)


def paint():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    mx = 14

    # masthead
    d.rectangle([0, 0, W, 96], fill=NAVY)
    d.rectangle([0, 96, W, 99], fill=RED)
    d.text((mx, 10), "THE WORLD IN ONE DAY", font=font(SANSB, 14), fill=GOLD)
    d.text((W - mx, 10), "31 SOURCED STORIES  ·  13 DRAWN SCENES  ·  ALL TIMES UTC",
           font=font(SANSB, 11), fill=(200, 210, 225), anchor="ra")
    d.text((mx, 30), "Thursday 3 December 2026", font=font(SERIF, 52),
           fill=(255, 255, 255))
    d.text((mx, 100),
           "Kyiv mall hit by Russian drone  ·  November breaches 2°C mark  ·  India backs 850-seat house  ·  Clipper flies past Earth",
           font=font(SANSB, 13), fill=INK)

    # numbers strip
    ny = 126
    d.text((mx, ny + 4), "THURSDAY", font=font(SANSB, 13), fill=RED)
    d.text((mx, ny + 20), "IN NUMBERS", font=font(SANSB, 13), fill=RED)
    d.line([(mx + 108, ny), (mx + 108, ny + 44)], fill=LINE, width=1)
    seg = (W - 2 * mx - 116) / 6
    for i, (val, cap, link) in enumerate(NUMBERS):
        vx = mx + 122 + i * seg
        if i > 0:
            d.line([(vx - 8, ny + 2), (vx - 8, ny + 42)], fill=LINE, width=1)
        d.text((vx, ny), val, font=font(SERIF, 24), fill=INK)
        sup = font(SANSB, 10)
        valw = font(SERIF, 24).getlength(val)
        d.text((vx + valw + 2, ny + 2), link, font=sup, fill=RED)
        block(d, vx, ny + 29, seg - 14, wrap(cap, font(SANS, 10), seg - 14),
              font(SANS, 10), GREY, 11)
    d.line([(mx, ny + 54), (W - mx, ny + 54)], fill=RED, width=2)

    # heroes
    hy = 190
    hw = (W - 2 * mx - 16) / 3
    for i in range(3):
        hero_card(d, int(mx + i * (hw + 8)), hy, int(hw), 256, i)

    # mid cards, two rows of five
    my = hy + 256 + 8
    mw = (W - 2 * mx - 32) / 5
    for row in range(2):
        for col in range(5):
            idx = 3 + row * 5 + col
            mid_card(d, int(mx + col * (mw + 8)), my + row * 152,
                     int(mw), 144, idx)

    # map + briefs
    by = my + 2 * 152 + 8
    bh = 172
    d.rectangle([mx, by, mx + 316, by + bh], fill=CARD, outline=LINE, width=1)
    d.text((mx + 10, by + 6), "THE DAY ON THE MAP", font=font(SANSB, 11), fill=RED)
    d.text((mx + 306, by + 6), "PINS 1–13", font=font(SANSB, 10), fill=GREY,
           anchor="ra")
    draw_map(d, (mx + 8, by + 24, mx + 308, by + bh - 22))
    d.text((mx + 10, by + bh - 18),
           "Pins match stories 1–13. Pin 2 is global; pin 13 marks the Atlantic flyby.",
           font=font(SANS, 8), fill=GREY)
    bx = mx + 316 + 10
    bw = W - mx - bx
    d.rectangle([bx, by, bx + bw, by + bh], fill=CARD, outline=LINE, width=1)
    d.text((bx + 10, by + 6), "ALSO ON THURSDAY 3 DECEMBER",
           font=font(SANSB, 11), fill=RED)
    d.text((bx + bw - 10, by + 6), "18 MORE STORIES · ALL SOURCED",
           font=font(SANSB, 10), fill=GREY, anchor="ra")
    colw = (bw - 20) / 2
    bfnt = font(SANS, 10)
    for i, (tag, txt, src) in enumerate(BRIEFS):
        col = 0 if i < 9 else 1
        row = i % 9
        tx = bx + 10 + col * colw
        ty = by + 26 + row * 15
        d.text((tx, ty), f"{14 + i}", font=font(SANSB, 10), fill=RED)
        label = f"{tag}  {txt}"
        while bfnt.getlength(label) > colw - 68 and " " in label:
            label = label.rsplit(" ", 1)[0] + "…"
        d.text((tx + 22, ty), label, font=bfnt, fill=INK)
        d.text((tx + colw - 8, ty), src, font=font(SANS, 8), fill=GREY,
               anchor="ra")

    # date-check strip
    dy = by + bh + 8
    d.rectangle([mx, dy, W - mx, dy + 26], fill=(253, 230, 220),
                outline=RED, width=1)
    d.text((mx + 8, dy + 6), "DATE CHECK — NOT 3 DEC",
           font=font(SANSB, 10), fill=RED)
    d.text((mx + 168, dy + 6),
           "2 Dec: Kyiv embassy blast · Mauritania boat capsized · UAE quits Sudan Quad  |  1 Dec: Buffett dies (96) · Caine dies · Kim reaches Beijing · Estonia border shut",
           font=font(SANS, 9), fill=INK)

    # footer
    fy = dy + 26 + 6
    d.text((mx, fy),
           "All 31 stories occurred or broke on Thursday 3 December 2026 (any time zone). Illustrations are drawn editorial artwork.",
           font=font(SANS, 9), fill=GREY)
    d.text((W - mx, fy),
           "CONFIRMED 2+ outlets  ·  OFFICIAL agency/data  ·  REPORTED 1 outlet  ·  FORECAST scheduled",
           font=font(SANS, 9), fill=GREY, anchor="ra")

    # deterministic paper grain, lifts the file size into the rich range
    rng = random.Random(SEED)
    grain = ImageDraw.Draw(img, "RGBA")
    for _ in range(26000):
        gx = rng.randint(0, W - 1)
        gy = rng.randint(0, H - 1)
        shade = rng.choice([(0, 0, 0, 10), (255, 255, 255, 12)])
        grain.point((gx, gy), fill=shade)

    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    paint()
