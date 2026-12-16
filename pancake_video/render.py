# -*- coding: utf-8 -*-
"""«Анаммен бірге құймақ пісіреміз!» — кадрларды салып, MP4 жасайды.

python3 render.py [--frames t1,t2,...] [--from S --preview S --out file.mp4]
"""
import json, math, os, random, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import LINES, INGR, STEPS, GIRL, MOM

W, H = 1920, 1080
FPS = 30
BUILD = os.path.join(HERE, "build")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TBL = 780  # үстел беті

SKIN = (247, 206, 172)
SKIN_D = (226, 170, 135)


@lru_cache(None)
def font(size, bold=True):
    return ImageFont.truetype(FB if bold else FR, max(1, int(size)))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def back(t):
    t = clamp(t)
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def mix(a, b, t):
    return tuple(int(lerp(x, y, t)) for x, y in zip(a, b))


def text(d, xy, s, size, fill=(255, 255, 255), bold=True, stroke=0, sf=(0, 0, 0), anchor="mm"):
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)


def paste_a(img, spr, x, y, alpha=1.0):
    if alpha <= 0:
        return
    m = spr.getchannel("A")
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    img.paste(spr, (int(x), int(y)), m)


def paste_c(img, spr, x, y, alpha=1.0):
    paste_a(img, spr, x - spr.width / 2, y - spr.height / 2, alpha)


# ------------------------------------------------------------------ АС ҮЙ
def kitchen():
    im = Image.new("RGB", (W, H), (255, 236, 214))
    d = ImageDraw.Draw(im)
    # қабырға жолақтары
    for x in range(0, W, 120):
        d.rectangle([x, 0, x + 60, TBL], fill=(255, 241, 224))
    # плитка (фартук)
    for y in range(470, TBL, 50):
        for x in range(0 - (25 if (y // 50) % 2 else 0), W, 50):
            d.rectangle([x + 2, y + 2, x + 48, y + 48], fill=(214, 236, 240), outline=(190, 218, 226))
    d.rectangle([0, 462, W, 470], fill=(180, 140, 110))
    # терезе
    wx0, wy0, wx1, wy1 = 70, 70, 400, 380
    d.rectangle([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], fill=(250, 250, 250))
    sky = Image.new("RGB", (1, 2)); sky.putpixel((0, 0), (120, 190, 250)); sky.putpixel((0, 1), (200, 235, 255))
    im.paste(sky.resize((wx1 - wx0, wy1 - wy0), Image.BILINEAR), (wx0, wy0))
    d.ellipse([wx0 + 40, wy0 + 40, wx0 + 120, wy0 + 120], fill=(255, 230, 90))
    for cx, cy in ((250, 140), (310, 160), (200, 170)):
        d.ellipse([cx - 50, cy - 25, cx + 50, cy + 25], fill=(255, 255, 255))
    d.rectangle([wx0, wy1 - 70, wx1, wy1], fill=(120, 200, 110))
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(250, 250, 250), width=12)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=(250, 250, 250), width=12)
    # перделер
    for side in (0, 1):
        x0 = wx0 - 60 if side == 0 else wx1 - 30
        pts = [(x0, wy0 - 40), (x0 + 90, wy0 - 40), (x0 + 60 + (20 if side else -10), wy1 + 40), (x0, wy1 + 40)]
        if side:
            pts = [(x0, wy0 - 40), (x0 + 90, wy0 - 40), (x0 + 90, wy1 + 40), (x0 + 20, wy1 + 40)]
        d.polygon(pts, fill=(250, 130, 150))
        for k in range(5):
            d.line([(x0 + 15 + k * 16, wy0 - 30), (x0 + 15 + k * 16, wy1 + 30)], fill=(235, 110, 135), width=3)
    d.rectangle([wx0 - 80, wy0 - 52, wx1 + 80, wy0 - 38], fill=(160, 110, 80))
    # гүл
    d.polygon([(wx1 - 110, wy1 + 14), (wx1 - 40, wy1 + 14), (wx1 - 52, wy1 + 70), (wx1 - 98, wy1 + 70)], fill=(210, 110, 70))
    for a in range(-3, 4):
        x2 = wx1 - 75 + a * 18; y2 = wy1 - 40 - abs(a) * -8
        d.line([(wx1 - 75, wy1 + 14), (x2, y2)], fill=(70, 160, 70), width=6)
        d.ellipse([x2 - 14, y2 - 10, x2 + 14, y2 + 10], fill=(90, 180, 80))
    # сөре
    sx0, sy = 1560, 250
    d.rectangle([sx0, sy, W - 40, sy + 18], fill=(160, 110, 80))
    jars = [(1600, (255, 200, 120), "Ұн"), (1700, (250, 250, 250), "Қант"), (1800, (240, 150, 160), "Тұз")]
    for x, col, nm in jars:
        d.rounded_rectangle([x - 38, sy - 110, x + 38, sy], radius=14, fill=(220, 240, 250), outline=(170, 200, 215), width=3)
        d.rounded_rectangle([x - 32, sy - 70, x + 32, sy - 6], radius=10, fill=col)
        d.rectangle([x - 42, sy - 124, x + 42, sy - 108], fill=(200, 80, 70))
        text(d, (x, sy - 40), nm, 22, fill=(110, 70, 50))
    # сағат
    cx, cy = 1110, 140
    d.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], fill=(250, 250, 250), outline=(240, 120, 90), width=10)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        d.ellipse([cx + math.cos(a) * 44 - 3, cy + math.sin(a) * 44 - 3, cx + math.cos(a) * 44 + 3, cy + math.sin(a) * 44 + 3], fill=(120, 90, 80))
    # ілулі қасықтар
    for k, x in enumerate((1460, 1500, 1540)):
        d.line([(x, 380), (x, 440)], fill=(150, 150, 160), width=6)
        d.ellipse([x - 14, 430, x + 14, 460], fill=(170, 170, 180))
    d.rectangle([1430, 370, 1570, 380], fill=(160, 110, 80))
    # үстел
    d.rectangle([0, TBL, W, H], fill=(196, 140, 92))
    d.rectangle([0, TBL, W, TBL + 22], fill=(222, 170, 118))
    for k in range(8):
        y = TBL + 50 + k * 40
        d.line([(0, y), (W, y + 6)], fill=(184, 128, 82), width=3)
    return im


# ------------------------------------------------------------------ КЕЙІПКЕРЛЕР
def person(img, x, kind, T, talk=0.0, happy=False, arms=None, look=0.0):
    """kind: 'mom' | 'girl'. arms: {'L': (x,y) | None, 'R': (x,y) | None} — қол ұшы."""
    d = ImageDraw.Draw(img)
    breath = math.sin(T * 2.1 + (0 if kind == "mom" else 1.3)) * 3
    if kind == "mom":
        hr, hy, bw, top = 86, TBL - 500 + breath, 120, TBL - 390 + breath
        dress, dress_d = (64, 160, 170), (46, 130, 140)
        hair = (92, 52, 36)
    else:
        hr, hy, bw, top = 78, TBL - 370 + breath, 92, TBL - 270 + breath
        dress, dress_d = (246, 120, 160), (220, 90, 135)
        hair = (60, 36, 26)
    # шаш артқы бөлігі
    if kind == "mom":
        d.ellipse([x - hr - 12, hy - hr - 14, x + hr + 12, hy + hr + 30], fill=hair)
        d.ellipse([x - 46, hy - hr - 70, x + 46, hy - hr + 16], fill=hair)  # түйін
    else:
        for s in (-1, 1):
            px = x + s * (hr + 22)
            d.ellipse([px - 30, hy - 6, px + 30, hy + 86], fill=hair)
            d.ellipse([px - 22, hy + 60, px + 22, hy + 120], fill=hair)
            d.polygon([(px, hy + 6), (px - 34 * s * -1, hy - 24), (px - 34 * s * -1, hy + 30)], fill=(255, 90, 140))
            d.polygon([(px, hy + 6), (px + 34 * s * -1 * -1, hy - 24), (px + 34 * s, hy + 30)], fill=(255, 90, 140))
            d.ellipse([px - 9, hy - 3, px + 9, hy + 15], fill=(230, 60, 110))
        d.ellipse([x - hr - 8, hy - hr - 10, x + hr + 8, hy + hr * 0.6], fill=hair)
    # дене
    d.rounded_rectangle([x - bw, top, x + bw, TBL + 40], radius=60, fill=dress)
    d.rectangle([x - 22, top - 30, x + 22, top + 14], fill=SKIN_D)
    if kind == "mom":  # алжапқыш
        d.rounded_rectangle([x - bw + 34, top + 70, x + bw - 34, TBL + 40], radius=30, fill=(255, 255, 255), outline=(250, 140, 160), width=6)
        d.rounded_rectangle([x - 40, top + 150, x + 40, top + 210], radius=10, outline=(250, 140, 160), width=5)
        d.line([(x - bw + 40, top + 72), (x - 30, top - 5)], fill=(250, 140, 160), width=6)
        d.line([(x + bw - 40, top + 72), (x + 30, top - 5)], fill=(250, 140, 160), width=6)
    else:
        d.polygon([(x - 34, top + 6), (x, top + 36), (x + 34, top + 6), (x + 22, top - 6), (x, top + 14), (x - 22, top - 6)], fill=(255, 255, 255))
        for k in range(4):
            d.ellipse([x - 60 + k * 36, top + 120, x - 48 + k * 36, top + 132], fill=(255, 220, 235))
    # бас
    d.ellipse([x - hr - 9, hy - 14, x - hr + 13, hy + 22], fill=SKIN_D)
    d.ellipse([x + hr - 13, hy - 14, x + hr + 9, hy + 22], fill=SKIN_D)
    d.ellipse([x - hr, hy - hr, x + hr, hy + hr], fill=SKIN)
    # маңдай шашы
    if kind == "mom":
        d.chord([x - hr - 4, hy - hr - 6, x + hr + 4, hy + hr * 0.5], 180, 360, fill=hair)
        d.ellipse([x - hr + 6, hy - hr * 0.55, x - 6, hy - hr * 0.05], fill=SKIN)
    else:
        d.chord([x - hr - 4, hy - hr - 8, x + hr + 4, hy + hr * 0.3], 180, 360, fill=hair)
        for k in range(5):
            bx = x - hr * 0.7 + k * hr * 0.35
            d.ellipse([bx - 20, hy - hr * 0.42, bx + 20, hy - hr * 0.12], fill=hair)
    # көз
    ex = 30 if kind == "mom" else 28
    ey = hy + (2 if kind == "mom" else 8)
    blink = (T + (0.0 if kind == "mom" else 1.7)) % 3.9 < 0.13
    lx = look * 6
    for s in (-1, 1):
        cx = x + s * ex
        if blink or happy:
            d.arc([cx - 13, ey - 10, cx + 13, ey + 10], 200, 340, fill=(50, 30, 30), width=5)
        else:
            d.ellipse([cx - 11, ey - 14, cx + 11, ey + 14], fill=(50, 30, 30))
            d.ellipse([cx - 5 + lx, ey - 9, cx + 2 + lx, ey - 2], fill=(255, 255, 255))
        if kind == "mom" and not blink:
            d.line([(cx + s * 9, ey - 13), (cx + s * 16, ey - 19)], fill=(50, 30, 30), width=3)
        d.arc([cx - 16, ey - 36, cx + 16, ey - 18], 200, 340, fill=hair, width=5)
        d.ellipse([cx - 18 + s * 4, ey + 20, cx + 14 + s * 4, ey + 38], fill=(255, 160, 160))
    # ауыз
    my = hy + hr * 0.5
    o = clamp(talk)
    if o > 0.08:
        mw, mh = 20 + 6 * o, 6 + 24 * o
        d.ellipse([x - mw, my - mh / 2, x + mw, my + mh / 2], fill=(150, 40, 50))
        d.ellipse([x - mw * 0.6, my + mh * 0.05, x + mw * 0.6, my + mh / 2], fill=(240, 110, 120))
    else:
        d.arc([x - 22, my - 16, x + 22, my + 10], 20, 160, fill=(150, 40, 50), width=5)
    # қолдар
    arms = arms or {}
    sh_y = top + 40
    for side, s in (("L", -1), ("R", 1)):
        sx = x + s * (bw - 16)
        tgt = arms.get(side)
        if tgt is None:
            tgt = (x + s * (bw - 30), TBL - 10)
        sleeve = dress_d
        d.line([(sx, sh_y), tgt], fill=sleeve, width=40 if kind == "mom" else 34)
        mid = ((sx + tgt[0]) / 2, (sh_y + tgt[1]) / 2)
        d.line([mid, tgt], fill=SKIN, width=26 if kind == "mom" else 22)
        d.ellipse([sx - 22, sh_y - 22, sx + 22, sh_y + 22], fill=sleeve)
        r = 22 if kind == "mom" else 19
        d.ellipse([tgt[0] - r, tgt[1] - r, tgt[0] + r, tgt[1] + r], fill=SKIN)


# ------------------------------------------------------------------ ЗАТТАР (спрайттар)
def spr_canvas(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


@lru_cache(None)
def item(kind, s=1.0):
    """Ингредиент суреті, түбі ортасы — (w/2, h). s — масштаб."""
    S = 2
    w, h = 220 * S, 280 * S
    im, d = spr_canvas(w, h)
    c = w // 2
    k = S
    if kind == "milk":
        d.polygon([(c - 60 * k, 90 * k), (c + 60 * k, 90 * k), (c + 60 * k, 270 * k), (c - 60 * k, 270 * k)], fill=(250, 250, 255))
        d.polygon([(c - 60 * k, 90 * k), (c - 30 * k, 40 * k), (c + 30 * k, 40 * k), (c + 60 * k, 90 * k)], fill=(230, 235, 250))
        d.rectangle([c - 30 * k, 22 * k, c + 30 * k, 40 * k], fill=(90, 150, 240))
        d.rectangle([c - 60 * k, 140 * k, c + 60 * k, 220 * k], fill=(90, 150, 240))
        text(d, (c, 180 * k), "СҮТ", 34 * k)
        d.ellipse([c + 20 * k, 230 * k, c + 50 * k, 260 * k], fill=(90, 150, 240))
    elif kind == "egg":
        for dx in (-45, 45):
            d.ellipse([c + dx * k - 40 * k, 130 * k, c + dx * k + 40 * k, 270 * k], fill=(250, 240, 225), outline=(220, 200, 180), width=3 * k)
            d.ellipse([c + dx * k - 22 * k, 150 * k, c + dx * k - 6 * k, 180 * k], fill=(255, 255, 255))
    elif kind == "flour":
        d.rounded_rectangle([c - 75 * k, 70 * k, c + 75 * k, 275 * k], radius=24 * k, fill=(245, 235, 215), outline=(210, 190, 160), width=3 * k)
        d.polygon([(c - 75 * k, 80 * k), (c - 50 * k, 40 * k), (c + 50 * k, 40 * k), (c + 75 * k, 80 * k)], fill=(235, 222, 200))
        d.ellipse([c - 50 * k, 140 * k, c + 50 * k, 220 * k], fill=(240, 180, 70))
        text(d, (c, 180 * k), "ҰН", 34 * k, fill=(120, 70, 20))
    elif kind == "sugar":
        d.rounded_rectangle([c - 70 * k, 140 * k, c + 70 * k, 275 * k], radius=30 * k, fill=(255, 140, 120))
        d.ellipse([c - 74 * k, 120 * k, c + 74 * k, 165 * k], fill=(255, 255, 255))
        for j in range(9):
            d.rectangle([c - 50 * k + j * 11 * k, 128 * k - (j % 3) * 6 * k, c - 40 * k + j * 11 * k, 138 * k - (j % 3) * 6 * k], fill=(240, 240, 245))
        text(d, (c, 220 * k), "ҚАНТ", 30 * k)
    elif kind == "salt":
        d.rounded_rectangle([c - 45 * k, 120 * k, c + 45 * k, 275 * k], radius=20 * k, fill=(225, 240, 250), outline=(170, 200, 215), width=3 * k)
        d.rounded_rectangle([c - 45 * k, 95 * k, c + 45 * k, 135 * k], radius=14 * k, fill=(200, 200, 210))
        for j in range(3):
            d.ellipse([c - 22 * k + j * 18 * k, 105 * k, c - 14 * k + j * 18 * k, 113 * k], fill=(90, 90, 100))
        text(d, (c, 210 * k), "ТҰЗ", 30 * k, fill=(60, 90, 120))
    elif kind == "oil":
        d.rounded_rectangle([c - 45 * k, 110 * k, c + 45 * k, 275 * k], radius=26 * k, fill=(255, 215, 70))
        d.polygon([(c - 45 * k, 130 * k), (c - 18 * k, 60 * k), (c + 18 * k, 60 * k), (c + 45 * k, 130 * k)], fill=(255, 215, 70))
        d.rectangle([c - 18 * k, 30 * k, c + 18 * k, 62 * k], fill=(60, 160, 80))
        d.rounded_rectangle([c - 38 * k, 170 * k, c + 38 * k, 240 * k], radius=10 * k, fill=(255, 255, 255))
        text(d, (c, 205 * k), "МАЙ", 28 * k, fill=(200, 140, 0))
    elif kind == "kettle":
        d.ellipse([c - 85 * k, 120 * k, c + 85 * k, 280 * k], fill=(230, 80, 80))
        d.rectangle([c - 85 * k, 200 * k, c + 85 * k, 270 * k], fill=(230, 80, 80))
        d.polygon([(c + 70 * k, 200 * k), (c + 130 * k, 140 * k), (c + 140 * k, 150 * k), (c + 85 * k, 240 * k)], fill=(210, 60, 60))
        d.arc([c - 60 * k, 60 * k, c + 60 * k, 180 * k], 200, 340, fill=(60, 60, 70), width=12 * k)
        d.ellipse([c - 20 * k, 112 * k, c + 20 * k, 132 * k], fill=(60, 60, 70))
        d.ellipse([c - 50 * k, 170 * k, c - 10 * k, 200 * k], fill=(255, 170, 170))
    elif kind == "bowl":
        d.chord([c - 100 * k, 150 * k, c + 100 * k, 270 * k], 0, 180, fill=(110, 180, 230))
        d.ellipse([c - 100 * k, 190 * k, c + 100 * k, 230 * k], fill=(250, 230, 160))
    elif kind == "pan":
        d.ellipse([c - 100 * k, 180 * k, c + 100 * k, 260 * k], fill=(60, 60, 70))
        d.ellipse([c - 80 * k, 186 * k, c + 80 * k, 246 * k], fill=(245, 190, 90))
        d.rectangle([c + 90 * k, 206 * k, c + 200 * k, 222 * k], fill=(40, 40, 45))
    elif kind == "ladle":
        d.line([(c + 60 * k, 20 * k), (c + 10 * k, 200 * k)], fill=(170, 170, 180), width=12 * k)
        d.chord([c - 60 * k, 160 * k, c + 40 * k, 260 * k], 0, 180, fill=(180, 180, 190))
        d.ellipse([c - 60 * k, 190 * k, c + 40 * k, 230 * k], fill=(200, 200, 210))
    im = im.resize((int(w * s / S), int(h * s / S)), Image.LANCZOS)
    return im


@lru_cache(None)
def item_rot(kind, s, ang):
    return item(kind, s).rotate(ang, expand=True, resample=Image.BICUBIC)


# ------------------------------------------------------------------ ЫДЫС, ТАБА
BX, BRIM = 960, TBL - 190  # ыдыс ортасы мен ернеуі
BRX, BRY = 250, 62


def bowl_back(d):
    d.ellipse([BX - BRX, BRIM - BRY, BX + BRX, BRIM + BRY], fill=(80, 140, 200))


def bowl_content(d, level, col, T, lumps=0.0, shine=False, swirl=0.0):
    if level <= 0:
        return
    rx = BRX * (0.6 + 0.34 * level)
    ry = BRY * (0.55 + 0.38 * level)
    cy = BRIM + (1 - level) * 22
    d.ellipse([BX - rx, cy - ry, BX + rx, cy + ry], fill=col)
    if swirl > 0:
        for k in range(3):
            a0 = T * 300 * swirl + k * 120
            d.arc([BX - rx * (0.3 + 0.2 * k), cy - ry * (0.3 + 0.2 * k), BX + rx * (0.3 + 0.2 * k), cy + ry * (0.3 + 0.2 * k)],
                  a0, a0 + 90, fill=mix(col, (255, 255, 255), 0.35), width=5)
    if lumps > 0:
        rnd = random.Random(4)
        for k in range(int(16 * lumps) + 1):
            a = rnd.random() * 2 * math.pi; rr = rnd.random() * 0.8
            px, py = BX + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr
            r = 9 * lumps + 3
            d.ellipse([px - r, py - r * 0.7, px + r, py + r * 0.7], fill=(255, 250, 235))
    if shine:
        d.ellipse([BX - rx * 0.55, cy - ry * 0.55, BX - rx * 0.1, cy - ry * 0.25], fill=mix(col, (255, 255, 255), 0.55))


def bowl_front(d):
    pts = [(BX + BRX * math.cos(math.radians(a)), BRIM + BRY * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    pts += [(BX + BRX * math.cos(math.radians(a)), BRIM + 180 * math.sin(math.radians(a))) for a in range(180, -1, -6)]
    d.polygon(pts, fill=(110, 180, 230))
    d.arc([BX - BRX, BRIM - BRY, BX + BRX, BRIM + BRY], 0, 180, fill=(235, 245, 255), width=10)
    d.arc([BX - BRX, BRIM - BRY, BX + BRX, BRIM + BRY], 180, 360, fill=(200, 225, 245), width=10)
    for k in range(5):
        a = math.radians(30 + k * 30)
        px = BX + math.cos(a) * BRX * 0.85
        py = BRIM + 30 + math.sin(a) * 120
        d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(255, 255, 255))
    d.ellipse([BX - 120, TBL - 18, BX + 120, TBL + 8], fill=(90, 150, 200))


def whisk(d, T, active):
    ang = T * 9 if active else 0.4
    bx = BX + math.cos(ang) * 70
    by = BRIM + 8 + math.sin(ang) * 18
    hx, hy = bx + 70, BRIM - 190
    d.line([(hx, hy), (bx + 22, by - 70)], fill=(200, 80, 60), width=18)
    for k in range(-2, 3):
        d.ellipse([bx - 26 + k * 6, by - 90, bx + 26 + k * 6, by + 14], outline=(200, 205, 215), width=4)
    return (hx + 6, hy + 10)


PX, PY = 900, TBL - 70  # таба ортасы
PRX, PRY = 250, 72


def stove(d, img, T, heat=0.0):
    d.rounded_rectangle([PX - 330, TBL - 40, PX + 330, TBL + 30], radius=14, fill=(70, 72, 80))
    d.rectangle([PX - 300, TBL - 20, PX + 300, TBL - 12], fill=(50, 50, 58))
    for k in range(9):
        fx = PX - 160 + k * 40
        fl = 26 + 8 * math.sin(T * 30 + k)
        d.polygon([(fx - 12, TBL - 40), (fx + 12, TBL - 40), (fx, TBL - 40 - fl)], fill=(80, 140, 255))
        d.polygon([(fx - 6, TBL - 40), (fx + 6, TBL - 40), (fx, TBL - 40 - fl * 0.5)], fill=(200, 230, 255))
    d.ellipse([PX + 220, TBL - 8, PX + 260, TBL + 22], fill=(200, 200, 210))
    d.ellipse([PX - 260, TBL - 8, PX - 220, TBL + 22], fill=(200, 200, 210))


def pan(d, T, heat):
    col = mix((60, 60, 70), (95, 62, 60), heat)
    d.rectangle([PX - PRX - 230, PY - 16, PX - PRX + 10, PY + 12], fill=(40, 40, 46))
    d.rounded_rectangle([PX - PRX - 250, PY - 20, PX - PRX - 120, PY + 16], radius=14, fill=(30, 30, 34))
    d.chord([PX - PRX, PY - PRY, PX + PRX, PY + PRY + 40], 0, 180, fill=(45, 45, 52))
    d.ellipse([PX - PRX, PY - PRY, PX + PRX, PY + PRY], fill=(45, 45, 52))
    d.ellipse([PX - PRX + 16, PY - PRY + 10, PX + PRX - 16, PY + PRY - 10], fill=col)
    if heat > 0.3:
        for k in range(5):
            x = PX - 150 + k * 75
            ph = T * 3 + k
            for j in range(4):
                y = PY - 90 - j * 30 - (T * 60 + k * 20) % 30
                d.arc([x - 14 + 8 * math.sin(ph + j), y - 15, x + 14 + 8 * math.sin(ph + j), y + 15], 270, 90 if j % 2 else 270,
                      fill=(255, 255, 255) if j < 3 else (250, 240, 230), width=3)


def pancake(d, x, y, r, done=0.0, flip=1.0, T=0):
    """r — радиус, done — қызару дәрежесі, flip — тік масштаб (аудару)."""
    rx, ry = r, r * 0.29 * abs(flip) + 2
    col = mix((250, 228, 160), (235, 160, 60), done)
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col, outline=mix(col, (180, 100, 30), 0.6), width=3)
    if done > 0.3 and abs(flip) > 0.3:
        rnd = random.Random(int(r))
        for k in range(14):
            a = rnd.random() * 2 * math.pi; rr = rnd.random() * 0.8
            px, py = x + math.cos(a) * rx * rr, y + math.sin(a) * ry * rr
            s = 6 + rnd.random() * 8
            d.ellipse([px - s, py - s * 0.35, px + s, py + s * 0.35], fill=mix(col, (170, 90, 30), done * 0.8))


def plate_stack(d, x, y, n, T, big=1.0):
    pw = 190 * big
    d.ellipse([x - pw - 20, y - 26 * big, x + pw + 20, y + 30 * big], fill=(245, 245, 250), outline=(200, 205, 220), width=4)
    d.ellipse([x - pw * 0.7, y - 14 * big, x + pw * 0.7, y + 18 * big], fill=(230, 232, 240))
    for k in range(n):
        yy = y - 6 * big - k * 16 * big
        pancake(d, x, yy, pw * 0.92, done=0.85, T=T)


# ------------------------------------------------------------------ UI
def wrap(s, f, maxw):
    out, cur = [], ""
    for w_ in s.split():
        t = (cur + " " + w_).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w_
    if cur:
        out.append(cur)
    return out


@lru_cache(None)
def subtitle(s, spk):
    f = font(46)
    name = GIRL if spk == "g" else MOM
    ncol = (230, 60, 120) if spk == "g" else (30, 130, 140)
    lines = wrap(s, f, W - 520)
    lh = 60
    bw = int(max(f.getlength(l) for l in lines)) + 90
    bh = lh * len(lines) + 44
    im = Image.new("RGBA", (bw, bh + 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 34, bw - 1, bh + 33], radius=28, fill=(255, 255, 255, 235), outline=ncol, width=5)
    for k, l in enumerate(lines):
        d.text((bw / 2, 34 + 22 + lh * k + lh / 2), l, font=f, fill=(60, 40, 40), anchor="mm")
    nf = font(30)
    nw = int(nf.getlength(name)) + 40
    d.rounded_rectangle([30, 0, 30 + nw, 54], radius=27, fill=ncol)
    d.text((30 + nw / 2, 27), name, font=nf, fill=(255, 255, 255), anchor="mm")
    return im


@lru_cache(None)
def badge(s, size=40, bg=(255, 255, 255, 240), fg=(80, 50, 40), border=(250, 140, 160, 255)):
    f = font(size)
    w_ = int(f.getlength(s)) + 60
    h_ = size + 36
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w_ - 1, h_ - 1], radius=h_ // 2, fill=bg, outline=border, width=5)
    d.text((w_ / 2, h_ / 2), s, font=f, fill=fg, anchor="mm")
    return im


def heart(d, x, y, s, col):
    d.ellipse([x - s, y - s, x, y], fill=col)
    d.ellipse([x, y - s, x + s, y], fill=col)
    d.polygon([(x - s, y - s / 2), (x + s, y - s / 2), (x, y + s)], fill=col)


def sparkles(d, T, n=10, seed=1, area=(300, 100, 1620, 700)):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(area[0], area[2]); y = rnd.uniform(area[1], area[3])
        ph = (T * 0.8 + rnd.random()) % 1
        s = 14 * math.sin(ph * math.pi)
        if s > 1:
            d.polygon([(x, y - s * 1.6), (x + s * 0.4, y), (x, y + s * 1.6), (x - s * 0.4, y)], fill=(255, 210, 80))
            d.polygon([(x - s * 1.6, y), (x, y + s * 0.4), (x + s * 1.6, y), (x, y - s * 0.4)], fill=(255, 210, 80))


# ------------------------------------------------------------------ КҮЙ (ыдыс ішіндегі қамыр)
STEP_COL = {0: (0, 0, 0), 1: (250, 205, 80), 2: (250, 225, 150), 3: (246, 220, 160), 4: (248, 228, 175),
            5: (248, 230, 180), 6: (246, 222, 160), 7: (246, 222, 160)}
STEP_LVL = {0: 0, 1: 0.25, 2: 0.45, 3: 0.6, 4: 0.78, 5: 0.86, 6: 0.9, 7: 0.9}

MOM_X, GIRL_X = 470, 1460


class Ctx:
    pass


def scene_kitchen_people(img, T, talk_m, talk_g, arms_m=None, arms_g=None, happy=False, people=True):
    img.paste(C.kitchen, (0, 0))
    if people:
        person(img, MOM_X, "mom", T, talk_m, happy, arms_m, look=0.6)
        person(img, GIRL_X, "girl", T, talk_g, happy, arms_g, look=-0.6)


def draw_pour(img, d, kind, p, T):
    """p — құю прогресі 0..1 (кіру → құю → шығу). Қол ұшының орнын қайтарады."""
    tilt_in = ease(p / 0.25)
    out = ease((p - 0.8) / 0.2)
    ang = 115 * tilt_in * (1 - out) if kind != "egg" else 0
    x = lerp(MOM_X + 160, BX - 150, tilt_in) + lerp(0, -250, out)
    y = lerp(TBL - 160, BRIM - 300, tilt_in) + lerp(0, 120, out)
    pouring = 0.25 < p < 0.8
    if kind == "egg":
        # жұмыртқа жарылып, сарысы түседі
        if pouring:
            q = (p - 0.25) / 0.55
            for j in range(2):
                qq = clamp(q * 2 - j * 0.6)
                if 0 < qq < 1:
                    yy = lerp(BRIM - 230, BRIM - 10, qq)
                    xx = BX - 40 + j * 80
                    d.ellipse([xx - 26, yy - 22, xx + 26, yy + 22], fill=(255, 255, 240))
                    d.ellipse([xx - 15, yy - 13, xx + 15, yy + 13], fill=(255, 185, 30))
        # қабық
        ex, ey = x + 120, y + 80
        sep = 30 * ease((p - 0.2) / 0.2) * (1 - out)
        d.chord([ex - 40 - sep, ey - 50, ex + 40 - sep, ey + 60], 90, 270, fill=(250, 240, 225), outline=(220, 200, 180), width=3)
        d.chord([ex - 40 + sep, ey - 50, ex + 40 + sep, ey + 60], 270, 90, fill=(250, 240, 225), outline=(220, 200, 180), width=3)
        return (ex - 40 - sep, ey + 10)
    spr = item_rot(kind, 0.8, int(-ang) // 3 * 3)
    paste_c(img, spr, x, y)
    sx = x + 60 * math.sin(math.radians(ang))
    sy = y + 10
    if pouring:
        if kind == "flour":
            rnd = random.Random(int(T * 20))
            for k in range(40):
                fy = lerp(sy, BRIM - 20, rnd.random())
                fx = sx + rnd.uniform(-20, 20) + (fy - sy) * 0.05
                d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(255, 252, 240))
            d.ellipse([BX - 70, BRIM - 40, BX + 70, BRIM + 10], fill=(255, 250, 238))
        else:
            col = {"milk": (255, 255, 255), "oil": (255, 210, 60), "kettle": (200, 230, 255),
                   "sugar": (250, 250, 250), "salt": (240, 240, 240)}.get(kind, (255, 255, 255))
            w_ = 14 if kind != "oil" else 9
            d.line([(sx, sy), (sx + 8, BRIM)], fill=col, width=w_)
            d.ellipse([sx - 30, BRIM - 14, sx + 46, BRIM + 14], fill=col)
            if kind == "kettle":
                for k in range(5):
                    ph = (T * 0.7 + k / 5) % 1
                    yy = BRIM - 40 - ph * 260
                    xx = BX + 60 + math.sin(ph * 8 + k) * 30
                    r = 16 + 20 * ph
                    d.ellipse([xx - r, yy - r, xx + r, yy + r], outline=(255, 255, 255), width=4)
    return (x - 40, y + 40)


def render_frame(T):
    k = 0
    for j, (s, e) in enumerate(C.spans):
        if s <= T < e:
            k = j; break
    else:
        k = len(C.spans) - 1
    ln = LINES[k]
    s, e = C.spans[k]
    C.ln = ln
    lt, dur = T - s, e - s
    tl = C.tl[k]
    fi = min(len(C.env) - 1, int(T * FPS))
    talking = tl["start"] - 0.05 <= T <= tl["voice_end"] + 0.05
    amp = float(C.env[fi]) if talking else 0.0
    mouth = clamp(amp * 1.1) * (0.75 + 0.25 * math.sin(T * 40))
    tm = mouth if ln["speaker"] == "m" else 0
    tg = mouth if ln["speaker"] == "g" else 0
    if ln["scene"] == "end":
        tm = tg = mouth  # екеуі бірге
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    sc = ln["scene"]

    if sc in ("title", "intro"):
        arms_g = None
        if ln.get("wave"):
            a = math.sin(T * 8) * 0.4
            arms_g = {"R": (GIRL_X + 150 + math.sin(a) * 40, TBL - 470 - math.cos(a) * 20)}
        scene_kitchen_people(img, T, tm, tg, None, arms_g, happy=sc == "title")
        d = ImageDraw.Draw(img)
        plate_stack(d, BX, TBL - 20, 6 if sc == "title" else 4, T)
        d.ellipse([BX - 60, TBL - 140, BX + 60, TBL - 110], fill=(230, 150, 40))  # бал
        if sc == "title":
            p = back(lt / 0.8)
            bw = 820 * clamp(p, 0, 1.1)
            d.rounded_rectangle([W / 2 - bw / 2, 30, W / 2 + bw / 2, 230], radius=50, fill=(255, 255, 255), outline=(250, 120, 150), width=10)
            if p > 0.6:
                text(d, (W / 2, 88), "Анаммен бірге", 56, fill=(40, 140, 150))
                text(d, (W / 2, 170), "ҚҰЙМАҚ ПІСІРЕМІЗ!", 70, fill=(240, 90, 130), stroke=3, sf=(255, 255, 255))
            sparkles(d, T, 14, 2)
    elif sc == "heading":
        scene_kitchen_people(img, T, 0, tg, happy=True)
        ov = Image.new("RGBA", (W, H), (255, 240, 245, 150))
        img.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(img)
        p = back(lt / 0.7)
        icon = {"milk": item("milk", 1.2), "bowl": item("bowl", 1.6), "pan": item("pan", 1.6)}[ln["icon"]]
        paste_c(img, icon, W / 2, 330 + 20 * math.sin(T * 3), clamp(p))
        bw = 1100 * clamp(p, 0, 1.1)
        d.rounded_rectangle([W / 2 - bw / 2, 540, W / 2 + bw / 2, 700], radius=80, fill=(250, 120, 150), outline=(255, 255, 255), width=10)
        if p > 0.6:
            text(d, (W / 2, 620), ln["title"].upper(), 74, fill=(255, 255, 255), stroke=3, sf=(200, 70, 110))
        sparkles(d, T, 16, 5)
    elif sc == "ingr":
        scene_kitchen_people(img, T, tm, tg)
        d = ImageDraw.Draw(img)
        cx0, cy0, cx1, cy1 = 600, 70, 1320, 760
        d.rounded_rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], radius=30, fill=(200, 160, 130))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=30, fill=(255, 253, 245), outline=(250, 140, 160), width=8)
        text(d, ((cx0 + cx1) / 2, cy0 + 55), "Қажетті ингредиенттер", 40, fill=(230, 90, 130))
        n = ln["n"]
        for j, (kind, nm, qty) in enumerate(INGR):
            y = cy0 + 130 + j * 88
            shown = j < n
            cur = j == n - 1 and not ln.get("done")
            if not shown:
                d.line([(cx0 + 60, y + 30), (cx1 - 60, y + 30)], fill=(235, 225, 215), width=2)
                continue
            a = ease(lt / 0.4) if cur else 1.0
            if cur:
                d.rounded_rectangle([cx0 + 20, y - 38, cx1 - 20, y + 40], radius=20, fill=(255, 235, 240))
            ic = item(kind, 0.3)
            paste_c(img, ic, cx0 + 80 + (1 - a) * -40, y - 5, a)
            text(d, (cx0 + 130, y), nm, 34, fill=(70, 50, 40), anchor="lm")
            text(d, (cx1 - 100, y), qty, 30, fill=(40, 140, 150), anchor="rm")
            cs = back((lt - 0.4) / 0.4) if cur else 1.0
            if cs > 0.05:
                ccx = cx1 - 60
                r = 22 * cs
                d.ellipse([ccx - r, y - r, ccx + r, y + r], fill=(90, 200, 120))
                d.line([(ccx - r * 0.5, y), (ccx - r * 0.1, y + r * 0.4), (ccx + r * 0.55, y - r * 0.45)], fill=(255, 255, 255), width=6)
        if ln.get("done"):
            sparkles(d, T, 12, 9, (600, 70, 1320, 760))
    elif sc == "step":
        st = ln["step"]
        prev_st = st - 1
        pour = ln.get("pour")
        first_of_step = LINES[k - 1].get("step") != st
        # қамыр деңгейі: құю кезінде алдыңғы → жаңа
        if pour:
            q = ease((lt - 0.4) / max(0.5, dur - 1.2))
            lvl = lerp(STEP_LVL[prev_st], STEP_LVL[st], q)
            col = mix(STEP_COL[prev_st] if prev_st else STEP_COL[st], STEP_COL[st], q)
        else:
            lvl, col = STEP_LVL[st], STEP_COL[st]
        lumps = 0.0
        if st == 3:
            lumps = 1.0 if pour else (1 - ease(lt / max(1, dur - 0.5)) if ln.get("lumps") else 0.0)
        stir = bool(ln.get("stir"))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        bowl_back(ld)
        bowl_content(ld, lvl, col, T, lumps=lumps, shine=st >= 6, swirl=1.0 if stir else 0.0)
        if st == 7:
            cov = ease(lt / 1.0) if first_of_step else 1.0
            off = (1 - cov) * -200
            ld.ellipse([BX - BRX - 20, BRIM - BRY - 20 + off, BX + BRX + 20, BRIM + BRY + 30 + off], fill=(250, 120, 140))
            for j in range(-5, 6):
                xx = BX + j * 44
                ld.line([(xx, BRIM - BRY - 10 + off), (xx, BRIM + BRY + 20 + off)], fill=(255, 255, 255), width=6)
        bowl_front(ld)
        hand_g = (GIRL_X - 150, TBL - 30)
        hand_m = (MOM_X + 150, TBL - 30)
        if stir:
            hand_g = whisk(ld, T, True)
        if pour:
            pp = clamp(lt / max(1.5, dur))
            if ln.get("girl_pours"):
                hand_g = draw_pour_girl(layer, ld, pour, pp, T)
            else:
                hand_m = draw_pour(layer, ld, pour, pp, T)
        img.paste(C.kitchen, (0, 0))
        person(img, MOM_X, "mom", T, tm, False, {"R": hand_m}, look=0.6)
        person(img, GIRL_X, "girl", T, tg, ln["text"].startswith("Қараңызшы"), {"L": hand_g}, look=-0.6)
        img.paste(layer, (0, 0), layer)
        redraw_arm(img, MOM_X, "mom", T, hand_m)
        redraw_arm(img, GIRL_X, "girl", T, hand_g)
        d = ImageDraw.Draw(img)
        # қадам белгісі
        b = badge(f"{st}-қадам", 40, bg=(250, 120, 150, 255), fg=(255, 255, 255), border=(255, 255, 255, 255))
        bb = badge(STEPS[st - 1], 36)
        pa = back(lt / 0.5) if first_of_step else 1
        paste_c(img, b, W / 2 - bb.width / 2 - b.width / 2 + 20, 70, clamp(pa))
        paste_c(img, bb, W / 2 + b.width / 2 - 20 + 0, 70, clamp(pa))
        if st == 7:
            clock(d, 1290, 420, T, lt)
    elif sc == "fry":
        f = ln["fry"]
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        img_main = img
        img = layer
        order = ["heat", "oil", "pour", "spread", "cook", "flip", "cook2", "plate", "more"]
        idx = order.index(f)
        heat = clamp(lt / 2) if f == "heat" and LINES[k - 1].get("fry") != "heat" else 1.0
        hand_m = (MOM_X + 160, TBL - 30)
        hand_g = (GIRL_X - 150, TBL - 30)
        # тәрелке (қыздың алдында)
        n_done = 0
        if f == "plate":
            n_done = 1
        if f == "more":
            n_done = 1 + int(clamp(lt / max(1, dur)) * 4)
        tmp_layer = []
        # таба
        pan(d, T, heat)
        stove(d, img, T, heat)
        pan(d, T, heat)
        # құймақ табада
        if f == "oil":
            q = clamp(lt / max(1, dur - 0.3))
            bxp = PX - 150 + 300 * (0.5 + 0.5 * math.sin(q * math.pi * 3))
            for j in range(int(q * 12)):
                rnd = random.Random(j)
                ox, oy = PX + rnd.uniform(-180, 180), PY + rnd.uniform(-45, 45)
                d.ellipse([ox - 12, oy - 5, ox + 12, oy + 5], fill=(170, 120, 90))
            # қылқалам
            d.line([(bxp + 110, PY - 160), (bxp + 10, PY - 10)], fill=(200, 140, 80), width=14)
            d.rounded_rectangle([bxp - 16, PY - 34, bxp + 26, PY + 2], radius=8, fill=(255, 220, 150))
            hand_m = (bxp + 110, PY - 160)
        if f in ("pour", "spread"):
            q = clamp(lt / max(1, dur - 0.2))
            r = (60 + 120 * ease(q)) if f == "pour" else (180 + 40 * ease(q))
            if f == "pour":
                lx, ly = PX + 40, PY - 260
                spr = item_rot("ladle", 0.9, int(-60 * ease(q / 0.3)) // 3 * 3)
                paste_c(img, spr, lx, ly)
                if 0.15 < q < 0.95:
                    d.line([(lx - 40, ly + 40), (PX, PY)], fill=(250, 228, 160), width=16)
                hand_m = (lx + 50, ly - 90)
            pancake(d, PX, PY, r, 0.0)
            if f == "spread":
                hand_m = (PX - PRX - 200, PY - 4 + 30 * math.sin(T * 4))
        if f in ("cook", "flip", "cook2", "plate", "more"):
            done = clamp(lt / max(1, dur)) * 0.6 if f == "cook" else 0.6
            if f == "flip":
                q = clamp((lt - 0.3) / 1.2)
                hgt = math.sin(q * math.pi) * 220
                fl = math.cos(q * math.pi)
                done = 0.6
                pancake(d, PX, PY - hgt, 220, done if fl > 0 else 0.85, fl if abs(fl) > 0.05 else 0.05)
                hand_m = (PX - PRX - 200, PY - 4 - hgt * 0.15)
            elif f == "cook2":
                pancake(d, PX, PY, 220, 0.85)
            elif f == "plate":
                q = clamp(lt / 1.2)
                if q < 1:
                    x = lerp(PX, 1330, ease(q)); y = lerp(PY, TBL - 40, ease(q)) - math.sin(q * math.pi) * 160
                    pancake(d, x, y, 200, 0.85)
                else:
                    n_done = 1
            elif f == "more":
                pancake(d, PX, PY, 220, clamp((lt % 2.0) / 2.0) * 0.85)
            else:
                pancake(d, PX, PY, 220, done)
            if f in ("cook", "cook2") or (f == "more"):
                for j in range(4):
                    ph = (T * 0.6 + j / 4) % 1
                    xx = PX - 120 + j * 80 + math.sin(ph * 6 + j) * 12
                    yy = PY - 40 - ph * 200
                    rr = 10 + ph * 20
                    d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], outline=(255, 255, 255), width=3)
        # тәрелке
        plate_stack(d, 1330, TBL - 30, n_done, T, 0.9)
        if f == "plate" and n_done:
            sparkles(d, T, 8, 3, (1150, 450, 1500, 700))
        # кейіпкерлер
        img = img_main
        img.paste(C.kitchen, (0, 0))
        person(img, MOM_X, "mom", T, tm, False, {"R": hand_m}, look=0.6)
        person(img, GIRL_X, "girl", T, tg, f in ("plate", "more"), {"L": hand_g}, look=-0.6)
        img.paste(layer, (0, 0), layer)
        redraw_arm(img, MOM_X, "mom", T, hand_m)
        d = ImageDraw.Draw(img)
        titles = {"heat": "Табаны қыздыр", "oil": "Аздап майла", "pour": "Қамырды жұқалап құй", "spread": "Қамырды жұқалап құй",
                  "cook": "Екі жағын қызарт", "flip": "Аудар!", "cook2": "Екі жағын қызарт", "plate": "Дайын!", "more": "Дайын!"}
        paste_c(img, badge(titles[f], 40, bg=(255, 160, 60, 255), fg=(255, 255, 255), border=(255, 255, 255, 255)), W / 2, 70)
        if f == "heat" and heat < 1:
            pass
    elif sc in ("outro", "end"):
        st = ln.get("step", 3)
        scene_kitchen_people(img, T, tm, tg, None, None, happy=sc == "end")
        d = ImageDraw.Draw(img)
        # үлкен тәрелке
        plate_stack(d, BX, TBL - 20, 8, T, 1.15)
        top_y = TBL - 20 - 8 * 16 * 1.15 - 6
        d.ellipse([BX - 120, top_y - 26, BX + 120, top_y + 26], fill=(240, 160, 40))
        for j in range(5):
            xx = BX - 140 + j * 70
            ln_ = 40 + 30 * ((j * 37) % 3)
            d.line([(xx, top_y), (xx, top_y + ln_ + 6 * math.sin(T * 2 + j))], fill=(240, 160, 40), width=12)
        for xx, yy in ((BX - 60, top_y - 30), (BX + 50, top_y - 36), (BX, top_y - 50)):
            d.ellipse([xx - 26, yy - 30, xx + 26, yy + 24], fill=(230, 40, 60))
            d.polygon([(xx - 14, yy - 28), (xx + 14, yy - 28), (xx, yy - 44)], fill=(60, 170, 70))
        for j in range(8):
            ph = (T * 0.4 + j / 8) % 1
            hx = 300 + j * 190 + math.sin(T + j) * 20
            hy = 760 - ph * 650
            heart(d, hx, hy, 22 + 6 * math.sin(j), mix((255, 120, 150), (255, 240, 245), ph))
        if st == 2:
            likes(img, d, lt)
        if st == 1:
            paste_c(img, badge("Сіз де көріңіз! ❤" if False else "Сіз де пісіріп көріңіз!", 46), W / 2, 330)
        if sc == "end":
            p = back(lt / 0.6) if ln["speaker"] == "g" else 1.0
            text(d, (W / 2, 210), "Ас болсын!", int(150 * clamp(p, 0.01, 1.2)), fill=(240, 90, 130), stroke=8, sf=(255, 255, 255))
            sparkles(d, T, 18, 7)
    # субтитр
    if ln.get("text") and sc not in ("title", "heading") and not ANIME:
        sub = subtitle(ln["text"], ln["speaker"])
        paste_a(img, sub, W / 2 - sub.width / 2, H - 40 - sub.height, clamp(lt / 0.2))
    # өту (fade)
    fade = 1.0
    if k and LINES[k - 1]["scene"] != sc:
        fade = min(fade, clamp(lt / 0.3))
    if k + 1 < len(LINES) and LINES[k + 1]["scene"] != sc:
        fade = min(fade, clamp((e - T) / 0.3))
    if T < 0.5:
        fade = min(fade, T / 0.5)
    if T > C.total - 1.2:
        fade = min(fade, (C.total - T) / 1.2)
    if fade < 1:
        img = Image.blend(Image.new("RGB", (W, H), (255, 255, 255) if T > 1 else (0, 0, 0)), img, clamp(fade))
    return img


def redraw_arm(img, x, kind, T, tgt):
    """Қолды ыдыс/табаның үстінен қайта салу."""
    d = ImageDraw.Draw(img)
    breath = math.sin(T * 2.1 + (0 if kind == "mom" else 1.3)) * 3
    if kind == "mom":
        bw, top, dress_d = 120, TBL - 390 + breath, (46, 130, 140)
        s = 1
    else:
        bw, top, dress_d = 92, TBL - 270 + breath, (220, 90, 135)
        s = -1
    sx = x + s * (bw - 16)
    sh_y = top + 40
    mid = ((sx + tgt[0]) / 2, (sh_y + tgt[1]) / 2)
    d.line([mid, tgt], fill=dress_d if False else SKIN, width=26 if kind == "mom" else 22)
    # жеңнің бір бөлігі
    q = ((sx + mid[0]) / 2, (sh_y + mid[1]) / 2)
    d.line([q, mid], fill=dress_d, width=40 if kind == "mom" else 34)
    r = 22 if kind == "mom" else 19
    d.ellipse([tgt[0] - r, tgt[1] - r, tgt[0] + r, tgt[1] + r], fill=SKIN)


def draw_pour_girl(img, d, kind, p, T):
    tilt_in = ease(p / 0.25)
    out = ease((p - 0.8) / 0.2)
    ang = -115 * tilt_in * (1 - out)
    x = lerp(GIRL_X - 160, BX + 150, tilt_in) + lerp(0, 250, out)
    y = lerp(TBL - 160, BRIM - 300, tilt_in) + lerp(0, 120, out)
    spr = item_rot(kind, 0.8, int(-ang) // 3 * 3)
    paste_c(img, spr, x, y)
    sx = x - 60 * math.sin(math.radians(-ang))
    if 0.25 < p < 0.8:
        d.line([(sx, y + 10), (sx - 8, BRIM)], fill=(255, 255, 255), width=14)
        d.ellipse([sx - 46, BRIM - 14, sx + 30, BRIM + 14], fill=(255, 255, 255))
    return (x + 40, y + 40)


def clock(d, x, y, T, lt):
    r = 90
    d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(250, 120, 150))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    d.rectangle([x - 18, y - r - 34, x + 18, y - r - 8], fill=(250, 120, 150))
    a = lt * 2.0
    d.pieslice([x - r + 10, y - r + 10, x + r - 10, y + r - 10], -90, -90 + (math.degrees(a) % 360), fill=(255, 220, 230))
    d.line([(x, y), (x + math.cos(a - math.pi / 2) * 70, y + math.sin(a - math.pi / 2) * 70)], fill=(80, 50, 50), width=8)
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(80, 50, 50))
    text(d, (x, y + r + 50), "10–15 мин", 40, fill=(230, 80, 120), stroke=4, sf=(255, 255, 255))


def likes(img, d, lt):
    p1 = back(lt / 0.5)
    p2 = back((lt - 0.8) / 0.5)
    by = 300
    if p1 > 0.3:
        w1 = 400 * clamp(p1, 0, 1.15)
        bx = W / 2 - 280
        d.rounded_rectangle([bx - w1 / 2, by - 80, bx + w1 / 2, by + 80], radius=80, fill=(60, 140, 255))
        if p1 > 0.7:
            hx, hy = bx - 100, by
            d.rounded_rectangle([hx - 36, hy - 10, hx + 36, hy + 50], radius=12, fill=(255, 255, 255))
            d.rounded_rectangle([hx - 13, hy - 56, hx + 11, hy], radius=10, fill=(255, 255, 255))
            d.rectangle([hx - 56, hy - 6, hx - 42, hy + 50], fill=(255, 255, 255))
            text(d, (bx + 60, by), "ЛАЙК", 56)
    if p2 > 0.3:
        w2 = 520 * clamp(p2, 0, 1.15)
        sx = W / 2 + 300
        clicked = lt > 2.4
        d.rounded_rectangle([sx - w2 / 2, by - 80, sx + w2 / 2, by + 80], radius=80, fill=(120, 120, 130) if clicked else (230, 40, 50))
        if p2 > 0.7:
            text(d, (sx, by), "ЖАЗЫЛДЫҢЫЗ ✓" if clicked else "ЖАЗЫЛУ", 52)
        if lt > 1.6:
            q = ease((lt - 1.6) / 0.7)
            cx, cy = lerp(W / 2 + 700, sx + 40, q), lerp(700, by + 20, q)
            d.polygon([(cx, cy), (cx, cy + 70), (cx + 18, cy + 54), (cx + 34, cy + 88), (cx + 46, cy + 82),
                       (cx + 30, cy + 50), (cx + 52, cy + 50)], fill=(255, 255, 255), outline=(0, 0, 0))


C = Ctx()

ANIME = os.environ.get("ANIME") == "1"
if ANIME:
    import anime as _an

    def person(img, x, kind, T, talk=0.0, happy=False, arms=None, look=0.0):
        ln = getattr(C, "ln", {}) or {}
        spk = "m" if kind == "mom" else "g"
        me = ln.get("speaker") == spk or ln.get("scene") in ("end", "title")
        hp = happy or (me and ln.get("text", "").rstrip().endswith("!"))
        emote = None
        if kind == "girl" and ln.get("stir"):
            emote = "notes"
        elif hp:
            emote = "sparkle"
        _an.person(img, x, kind, T, 0.0, hp, arms, look, emote)

    def redraw_arm(img, x, kind, T, tgt):
        _an.redraw_arm(img, x, kind, T, tgt)


def main():
    args = sys.argv[1:]
    tl = json.load(open(os.path.join(BUILD, "timeline.json")))
    C.total = tl["total"]
    C.tl = tl["lines"]
    C.env = np.load(os.path.join(BUILD, "env.npy"))
    C.spans = []
    for k, l in enumerate(C.tl):
        s = C.tl[k - 1]["end"] if k else 0.0
        e = l["end"] if k + 1 < len(C.tl) else C.total
        C.spans.append((s, e))
    C.kitchen = kitchen()
    if "--frames" in args:
        for t in [float(x) for x in args[args.index("--frames") + 1].split(",")]:
            render_frame(t).save(os.path.join(BUILD, f"frame_{t:07.2f}.png"))
        return
    t0 = float(args[args.index("--from") + 1]) if "--from" in args else 0.0
    dur = float(args[args.index("--preview") + 1]) if "--preview" in args else C.total
    out = args[args.index("--out") + 1] if "--out" in args else os.path.join(HERE, "quymaq_anime.mp4" if ANIME else "quymaq.mp4")
    t1 = min(C.total, t0 + dur)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(t0 * FPS), int(t1 * FPS)):
        p.stdin.write(render_frame(n / FPS).tobytes())
        if n % 300 == 0:
            print(f"{n / FPS:.1f}/{t1:.1f}", flush=True)
    p.stdin.close(); p.wait()
    print("done", out)


if __name__ == "__main__":
    main()
