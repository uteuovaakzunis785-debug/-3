# -*- coding: utf-8 -*-
"""Аниме стиліндегі кейіпкерлер (ана мен қыз). render.person орнына қолданылады."""
import math
from PIL import ImageDraw

OUT = (58, 34, 40)          # контур
SKIN = (255, 226, 205)
SKIN_SH = (246, 196, 176)
TBL = 780


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


STY = {
    "mom": dict(hr=84, hy=TBL - 505, bw=118, top=TBL - 392, hair=(70, 44, 70), hair_hi=(120, 86, 130),
                iris=(120, 70, 50), iris_lo=(210, 150, 90), dress=(70, 150, 190), dress_d=(50, 118, 160)),
    "girl": dict(hr=80, hy=TBL - 372, bw=90, top=TBL - 268, hair=(176, 96, 60), hair_hi=(225, 150, 100),
                 iris=(60, 120, 200), iris_lo=(140, 210, 255), dress=(250, 140, 175), dress_d=(225, 105, 145)),
}


def face_poly(x, hy, hr):
    pts = []
    for k in range(0, 181, 10):
        a = math.radians(180 + k)
        pts.append((x + math.cos(a) * hr, hy + math.sin(a) * hr))
    pts += [(x + hr * 0.98, hy + hr * 0.3), (x + hr * 0.7, hy + hr * 0.78), (x + hr * 0.25, hy + hr * 1.02),
            (x, hy + hr * 1.06), (x - hr * 0.25, hy + hr * 1.02), (x - hr * 0.7, hy + hr * 0.78), (x - hr * 0.98, hy + hr * 0.3)]
    return pts


def eye(d, cx, cy, hr, st, blink, happy, look, side):
    w, h = hr * 0.30, hr * 0.44
    if happy:
        d.arc([cx - w, cy - h * 0.5, cx + w, cy + h * 0.7], 200, 340, fill=OUT, width=7)
        return
    if blink:
        d.arc([cx - w, cy - h * 0.6, cx + w, cy + h * 0.3], 20, 160, fill=OUT, width=6)
        return
    d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=(255, 255, 255))
    ix = cx + look * w * 0.18
    iw, ih = w * 0.86, h * 0.92
    d.ellipse([ix - iw, cy - ih, ix + iw, cy + ih], fill=st["iris"])
    d.chord([ix - iw, cy - ih * 0.2, ix + iw, cy + ih], 0, 180, fill=st["iris_lo"])
    d.ellipse([ix - iw * 0.45, cy - ih * 0.45, ix + iw * 0.45, cy + ih * 0.35], fill=(30, 20, 30))
    # жылтыр
    d.ellipse([ix - iw * 0.75, cy - ih * 0.8, ix - iw * 0.05, cy - ih * 0.15], fill=(255, 255, 255))
    d.ellipse([ix + iw * 0.25, cy + ih * 0.3, ix + iw * 0.6, cy + ih * 0.62], fill=(255, 255, 255))
    # кірпік сызығы
    d.arc([cx - w * 1.15, cy - h * 1.05, cx + w * 1.15, cy + h * 0.9], 195, 345, fill=OUT, width=9)
    ox = cx + side * w * 1.05
    d.polygon([(ox, cy - h * 0.55), (ox + side * w * 0.55, cy - h * 0.85), (ox + side * w * 0.1, cy - h * 0.25)], fill=OUT)
    d.arc([cx - w * 0.8, cy + h * 0.6, cx + w * 0.8, cy + h * 1.05], 30, 150, fill=(150, 100, 100), width=2)


def bangs(d, x, hy, hr, st, kind):
    top = hy - hr * 1.02
    # бас шашы (қақпақ)
    d.chord([x - hr * 1.12, top - hr * 0.08, x + hr * 1.12, hy + hr * 0.9], 180, 360, fill=st["hair"], outline=OUT, width=4)
    n = 7
    for k in range(n):
        u = (k + 0.5) / n
        bx = x - hr * 0.98 + u * hr * 1.96
        tip = hy - hr * (0.12 if k % 2 else 0.25) + (hr * 0.08 if kind == "girl" and k in (2, 4) else 0)
        lean = (u - 0.5) * hr * 0.35
        hw = hr * 0.2
        d.polygon([(bx - hw, hy - hr * 0.55), (bx + hw, hy - hr * 0.55), (bx + lean, tip)], fill=st["hair"])
    # бет жақтаулары (екі жақ шаш)
    for s in (-1, 1):
        sx = x + s * hr * 0.98
        d.polygon([(sx, hy - hr * 0.6), (sx - s * hr * 0.28, hy - hr * 0.2), (sx - s * hr * 0.12, hy + hr * 0.95),
                   (sx + s * hr * 0.12, hy + hr * 0.5)], fill=st["hair"], outline=OUT)
    # жылтыр сызық
    d.arc([x - hr * 0.8, top + hr * 0.1, x + hr * 0.8, top + hr * 0.9], 200, 340, fill=st["hair_hi"], width=7)


def person(img, x, kind, T, talk=0.0, happy=False, arms=None, look=0.0, emote=None):
    d = ImageDraw.Draw(img)
    st = STY[kind]
    br = math.sin(T * 2.1 + (0 if kind == "mom" else 1.3)) * 3
    hr, bw = st["hr"], st["bw"]
    hy, top = st["hy"] + br, st["top"] + br
    # артқы шаш
    if kind == "mom":
        d.polygon([(x - hr * 1.12, hy - hr * 0.2), (x + hr * 1.12, hy - hr * 0.2), (x + hr * 1.3, TBL - 230),
                   (x + hr * 0.6, TBL - 190), (x, TBL - 220), (x - hr * 0.6, TBL - 190), (x - hr * 1.3, TBL - 230)],
                  fill=st["hair"], outline=OUT)
        d.ellipse([x - hr * 1.15, hy - hr * 1.12, x + hr * 1.15, hy + hr * 0.6], fill=st["hair"], outline=OUT, width=4)
    else:
        sw = math.sin(T * 2.4) * 10
        for s in (-1, 1):
            px = x + s * hr * 1.08
            d.polygon([(px - hr * 0.22, hy - hr * 0.55), (px + hr * 0.22, hy - hr * 0.55),
                       (px + s * hr * 0.55 + sw, hy + hr * 1.4), (px + s * hr * 0.2 + sw, hy + hr * 2.3),
                       (px - s * hr * 0.15 + sw * 0.5, hy + hr * 1.2)], fill=st["hair"], outline=OUT)
        d.ellipse([x - hr * 1.12, hy - hr * 1.1, x + hr * 1.12, hy + hr * 0.6], fill=st["hair"], outline=OUT, width=4)
    # дене
    d.rounded_rectangle([x - bw, top, x + bw, TBL + 40], radius=60, fill=st["dress"], outline=OUT, width=4)
    d.rectangle([x - 18, top - 34, x + 18, top + 10], fill=SKIN_SH)
    if kind == "mom":
        d.rounded_rectangle([x - bw + 32, top + 70, x + bw - 32, TBL + 40], radius=30, fill=(255, 255, 255), outline=OUT, width=3)
        d.line([(x - bw + 40, top + 72), (x - 28, top - 4)], fill=(250, 250, 250), width=8)
        d.line([(x + bw - 40, top + 72), (x + 28, top - 4)], fill=(250, 250, 250), width=8)
        d.polygon([(x - 26, top + 150), (x + 26, top + 150), (x, top + 185)], fill=(250, 140, 170))
    else:
        # теңізші жаға
        d.polygon([(x - 70, top + 4), (x + 70, top + 4), (x + 40, top + 70), (x, top + 40), (x - 40, top + 70)],
                  fill=(255, 255, 255), outline=OUT)
        d.line([(x - 55, top + 18), (x - 30, top + 54)], fill=(250, 140, 175), width=4)
        d.line([(x + 55, top + 18), (x + 30, top + 54)], fill=(250, 140, 175), width=4)
        d.polygon([(x, top + 44), (x - 26, top + 64), (x - 18, top + 82), (x, top + 62)], fill=(230, 60, 100))
        d.polygon([(x, top + 44), (x + 26, top + 64), (x + 18, top + 82), (x, top + 62)], fill=(230, 60, 100))
    # бет
    d.polygon(face_poly(x, hy, hr), fill=SKIN, outline=OUT)
    d.line([(x - hr * 0.6, hy + hr * 0.82), (x - hr * 0.2, hy + hr * 1.0)], fill=SKIN_SH, width=4)
    bangs(d, x, hy, hr, st, kind)
    blink = (T + (0.0 if kind == "mom" else 1.7)) % 3.6 < 0.12
    ey = hy + hr * 0.2
    for s in (-1, 1):
        eye(d, x + s * hr * 0.44, ey, hr, st, blink, happy, look, s)
        bx = x + s * hr * 0.44
        d.arc([bx - hr * 0.22, ey - hr * 0.78, bx + hr * 0.22, ey - hr * 0.5], 200 if s < 0 else 210, 330 if s < 0 else 340, fill=OUT, width=3)
    # ұялу (қызару)
    for s in (-1, 1):
        cx = x + s * hr * 0.55
        cy = ey + hr * 0.45
        d.ellipse([cx - hr * 0.2, cy - hr * 0.08, cx + hr * 0.2, cy + hr * 0.1], fill=(255, 180, 185))
        for j in range(3):
            d.line([(cx - hr * 0.12 + j * hr * 0.1, cy + hr * 0.05), (cx - hr * 0.06 + j * hr * 0.1, cy - hr * 0.05)], fill=(240, 120, 140), width=2)
    # мұрын, ауыз (сөйлемейді)
    d.line([(x + 2, hy + hr * 0.55), (x - 2, hy + hr * 0.62)], fill=SKIN_SH, width=3)
    my = hy + hr * 0.8
    if happy:
        d.chord([x - hr * 0.16, my - hr * 0.08, x + hr * 0.16, my + hr * 0.2], 0, 180, fill=(170, 50, 60), outline=OUT)
        d.chord([x - hr * 0.09, my + hr * 0.04, x + hr * 0.09, my + hr * 0.18], 0, 180, fill=(250, 120, 130))
    else:
        d.arc([x - hr * 0.12, my - hr * 0.1, x + hr * 0.12, my + hr * 0.06], 20, 160, fill=OUT, width=3)
    # таспа (қыз)
    if kind == "girl":
        for s in (-1, 1):
            rx, ry = x + s * hr * 1.0, hy - hr * 0.6
            d.polygon([(rx, ry), (rx - 34, ry - 26), (rx - 34, ry + 26)], fill=(240, 70, 110), outline=OUT)
            d.polygon([(rx, ry), (rx + 34, ry - 26), (rx + 34, ry + 26)], fill=(240, 70, 110), outline=OUT)
            d.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], fill=(255, 120, 150), outline=OUT)
    # қолдар
    arms = arms or {}
    sh_y = top + 40
    for side, s in (("L", -1), ("R", 1)):
        sx = x + s * (bw - 16)
        tgt = arms.get(side) or (x + s * (bw - 30), TBL - 10)
        draw_arm(d, sx, sh_y, tgt, st, kind)
    # эмоция белгілері
    if emote == "notes":
        for j in range(2):
            ph = (T * 0.7 + j * 0.5) % 1
            nx = x + 120 + j * 40 + math.sin(ph * 6) * 10
            ny = hy - 60 - ph * 120
            d.ellipse([nx - 10, ny - 7, nx + 10, ny + 7], fill=(250, 100, 150))
            d.line([(nx + 9, ny), (nx + 9, ny - 40)], fill=(250, 100, 150), width=4)
            d.line([(nx + 9, ny - 40), (nx + 24, ny - 30)], fill=(250, 100, 150), width=4)
    elif emote == "sparkle":
        for j in range(3):
            ph = (T * 1.1 + j / 3) % 1
            sx_, sy_ = x - 130 + j * 120, hy - hr * 1.3 - 20 * math.sin(ph * math.pi)
            s_ = 16 * math.sin(ph * math.pi)
            d.polygon([(sx_, sy_ - s_ * 1.6), (sx_ + s_ * 0.4, sy_), (sx_, sy_ + s_ * 1.6), (sx_ - s_ * 0.4, sy_)], fill=(255, 200, 60))
            d.polygon([(sx_ - s_ * 1.6, sy_), (sx_, sy_ + s_ * 0.4), (sx_ + s_ * 1.6, sy_), (sx_, sy_ - s_ * 0.4)], fill=(255, 200, 60))


def draw_arm(d, sx, sy, tgt, st, kind, only_fore=False):
    mid = ((sx + tgt[0]) / 2, (sy + tgt[1]) / 2)
    sw, aw = (40, 24) if kind == "mom" else (34, 20)
    if not only_fore:
        d.line([(sx, sy), mid], fill=OUT, width=sw + 6)
        d.line([(sx, sy), mid], fill=st["dress_d"], width=sw)
        d.ellipse([sx - sw / 2, sy - sw / 2, sx + sw / 2, sy + sw / 2], fill=st["dress_d"])
    d.line([mid, tgt], fill=OUT, width=aw + 6)
    d.line([mid, tgt], fill=SKIN, width=aw)
    if not only_fore:
        d.line([((sx + mid[0]) / 2 * 0.15 + mid[0] * 0.85, (sy + mid[1]) / 2 * 0.15 + mid[1] * 0.85), mid], fill=(255, 255, 255), width=sw)
    r = 21 if kind == "mom" else 18
    d.ellipse([tgt[0] - r, tgt[1] - r, tgt[0] + r, tgt[1] + r], fill=SKIN, outline=OUT, width=3)


def redraw_arm(img, x, kind, T, tgt):
    st = STY[kind]
    br = math.sin(T * 2.1 + (0 if kind == "mom" else 1.3)) * 3
    s = 1 if kind == "mom" else -1
    sx = x + s * (st["bw"] - 16)
    sy = st["top"] + br + 40
    draw_arm(ImageDraw.Draw(img), sx, sy, tgt, st, kind, only_fore=True)
