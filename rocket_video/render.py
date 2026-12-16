# -*- coding: utf-8 -*-
"""Кадрларды салып, ffmpeg арқылы MP4 видео жасайды.

Қолдану:  python3 render.py [--preview СЕКУНД] [--from СЕКУНД]
"""
import json, math, os, random, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LANG = os.environ.get("LANG_VIDEO", "kk")
if LANG == "en":
    from script_en import LINES, SECTIONS
else:
    from script import LINES, SECTIONS

TR_EN = {
    "ЗЫМЫРАН": "ROCKETS", "қалай пайда болды": "how did they appear", "және ғарышқа қалай ұшады?": "and how do they fly into space?",
    "★  ҒЫЛЫМИ-ТАНЫМДЫҚ ВИДЕО  ★": "★  SCIENCE FOR CURIOUS MINDS  ★",
    "IX ғ.": "9th c.", "XIII ғ.": "13th c.", "Қытай": "China", "Әлемге тарады": "Spread worldwide",
    "Циолковский": "Tsiolkovsky", "Годдард": "Goddard", "Спутник-1": "Sputnik 1",
    "Оқ-дәрі + отшашу": "Gunpowder + fireworks", "1-саты": "Stage 1", "2-саты": "Stage 2", "3-саты": "Stage 3",
    "К. Э. Циолковский, 1903": "K. E. Tsiolkovsky, 1903", "Роберт Годдард · сұйық отын · 1926": "Robert Goddard · liquid fuel · 1926",
    "«Спутник-1» · 4 қазан 1957": "Sputnik 1 · October 4, 1957",
    "Ұшақ: қанат керек": "Airplane: needs wings", "Зымыран: қанатсыз!": "Rocket: no wings!",
    "ЗЫМЫРАН = ұшу аппараты": "ROCKET = flying vehicle", "Қозғалтқыш": "Engine", "Ыстық газ ↓": "Hot gas ↓",
    "Зымыран ↑": "Rocket ↑", "Ньютонның III заңы": "Newton's Third Law", "Әрекет = − Қарсы әрекет": "Action = − Reaction",
    "★ ҰШУ ҚҰПИЯСЫ ★": "★ THE SECRET OF FLIGHT ★",
    "ОТЫН": "FUEL", "Отын": "Fuel", "Тотықтырғыш (O₂)": "Oxidizer (O₂)", "Қозғалтқыш: жану": "Engine: combustion",
    "Саптама": "Nozzle", "Ғарышта оттегі жоқ  ✕ O₂": "No oxygen in space  ✕ O₂",
    "Отын + Тотықтырғыш = Жану": "Fuel + Oxidizer = Combustion", "ЖОҒАРЫ!": "UP!",
    "1-саты ажырады!": "Stage 1 separated!", "Жердің тартылыс күші": "Earth's gravity", "Тарту күші": "Thrust",
    "Ғарышқа жеттік!": "We reached space!", "Жасанды серіктер": "Satellites", "Теледидар": "TV", "Ауа райы": "Weather",
    "Байланыс": "Communication", "Ғарыш станциясы": "Space station", "Ғылыми тәжірибелер": "Science experiments",
    "Ай": "Moon", "Марс": "Mars", "Сатурн": "Saturn", "ДЕРЕК": "FACT",
    "Сіз қайда барар едіңіз?": "Where would you go?", "Пікір жазыңыз!": "Comment below!", "ЛАЙК": "LIKE",
    "ЖАЗЫЛУ": "SUBSCRIBE", "ЖАЗЫЛДЫҢЫЗ ✓": "SUBSCRIBED ✓", "Келесі видеода кездескенше!": "See you in the next video!",
    "ҒАЛАМ СІЗДІ": "THE UNIVERSE", "КҮТІП ТҰР!": "IS WAITING!",
}


def tr(s):
    return TR_EN.get(s, s) if LANG == "en" else s

W, H = 1920, 1080
FPS = 30
BUILD = os.path.join(HERE, "build_en" if os.environ.get("LANG_VIDEO") == "en" else "build")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


@lru_cache(None)
def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, max(1, int(size)))


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out_back(t):
    t = clamp(t)
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


# ------------------------------------------------------------------ АССЕТТЕР
def radial(size, color, power=2.0):
    im = Image.new("RGBA", (size, size))
    px = im.load()
    r = size / 2
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - r + 0.5, y - r + 0.5) / r
            a = clamp(1 - d) ** power
            px[x, y] = (*color, int(255 * a))
    return im


def make_starfield(w, h, n, seed):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.randrange(w), rnd.randrange(h)
        b = rnd.randint(90, 255)
        c = mix((b, b, b), (170, 200, 255), rnd.random() * 0.5)
        if rnd.random() < 0.07:
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=c)
        else:
            d.point((x, y), fill=c)
            if rnd.random() < 0.3:
                d.point((x + 1, y), fill=c)
    return im


def space_bg():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix((6, 8, 28), (22, 12, 48), y / H))
    # тұмандық
    neb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    nd = ImageDraw.Draw(neb)
    rnd = random.Random(5)
    for _ in range(14):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r = rnd.randint(150, 380)
        c = rnd.choice([(90, 40, 160), (30, 70, 170), (150, 40, 120)])
        nd.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(*c, 38))
    neb = neb.filter(ImageFilter.GaussianBlur(90))
    im.paste(neb, (0, 0), neb)
    return im


def planet(r, base, dark, bands=None, ring=False, craters=False, earth=False):
    pad = int(r * 0.6) if ring else int(r * 0.25)
    S = 2 * (r + pad)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    c = S // 2
    body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.ellipse([c - r, c - r, c + r, c + r], fill=(*base, 255))
    rnd = random.Random(r)
    if earth:
        for _ in range(9):
            x = c + rnd.randint(-r, r); y = c + rnd.randint(-r, r)
            rr = rnd.randint(r // 6, r // 3)
            bd.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.8], fill=(60, 160, 80, 255))
        for _ in range(8):
            x = c + rnd.randint(-r, r); y = c + rnd.randint(-r, r)
            bd.ellipse([x - r // 3, y - r // 18, x + r // 3, y + r // 18], fill=(240, 245, 255, 200))
    if bands:
        for k, col in enumerate(bands):
            y = c - r + (k + 0.5) * 2 * r / len(bands)
            bd.rectangle([c - r, y - r / len(bands) / 2, c + r, y + r / len(bands) / 2], fill=(*col, 255))
    if craters:
        for _ in range(10):
            x = c + rnd.randint(-r * 2 // 3, r * 2 // 3); y = c + rnd.randint(-r * 2 // 3, r * 2 // 3)
            rr = rnd.randint(r // 12, r // 5)
            bd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(*dark, 255))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([c - r, c - r, c + r, c + r], fill=255)
    # көлеңке
    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shade).ellipse([c - r * 0.55, c - r * 0.75, c + r * 1.6, c + r * 1.4], fill=(0, 0, 20, 150))
    shade = shade.filter(ImageFilter.GaussianBlur(r * 0.25))
    body = Image.alpha_composite(body, shade)
    if earth or ring is False:
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        col = (110, 170, 255) if earth else base
        ImageDraw.Draw(glow).ellipse([c - r - 6, c - r - 6, c + r + 6, c + r + 6], fill=(*col, 120 if earth else 50))
        glow = glow.filter(ImageFilter.GaussianBlur(r * 0.12 + 4))
        im = Image.alpha_composite(im, glow)
    clipped = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    clipped.paste(body, (0, 0), mask)
    if ring:
        back = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        rd = ImageDraw.Draw(back)
        for k, col in enumerate([(210, 190, 140), (180, 160, 120), (230, 210, 170)]):
            rr = r * (1.35 + 0.12 * k)
            rd.ellipse([c - rr, c - rr * 0.3, c + rr, c + rr * 0.3], outline=(*col, 230), width=max(2, r // 14))
        im = Image.alpha_composite(im, back)
        im = Image.alpha_composite(im, clipped)
        front = back.copy()
        fm = Image.new("L", (S, S), 0)
        ImageDraw.Draw(fm).rectangle([0, c, S, S], fill=255)
        im.paste(front, (0, 0), Image.composite(front.getchannel("A"), Image.new("L", (S, S), 0), fm))
    else:
        im = Image.alpha_composite(im, clipped)
    return im


def rocket_parts(scale=1.0):
    """Екі сатылы зымыран: (жоғарғы саты, төменгі саты), ені 240, биіктігі 700 базада."""
    S = 3  # суперсэмплинг
    w, h = 240 * S, 700 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    bw = 44 * S
    white, grey, red, dred, blue = (245, 246, 250), (190, 196, 210), (230, 57, 70), (170, 30, 45), (80, 170, 240)
    # мұрын конусы
    pts = []
    for k in range(41):
        a = k / 40
        y = 150 * S * a
        x = bw * math.sin(a * math.pi / 2) ** 0.8
        pts.append((cx - x, y))
    pts += [(cx + x, y) for (x_, y) in reversed(pts) for x in [cx - x_]]
    d.polygon(pts, fill=red)
    # жоғарғы корпус
    d.rectangle([cx - bw, 150 * S, cx + bw, 360 * S], fill=white)
    d.rectangle([cx + bw * 0.35, 150 * S, cx + bw, 360 * S], fill=grey)
    # иллюминатор
    d.ellipse([cx - 22 * S, 195 * S, cx + 22 * S, 239 * S], fill=(60, 70, 90))
    d.ellipse([cx - 16 * S, 201 * S, cx + 16 * S, 233 * S], fill=blue)
    d.ellipse([cx - 10 * S, 205 * S, cx - 2 * S, 213 * S], fill=(220, 240, 255))
    d.rectangle([cx - bw, 300 * S, cx + bw, 314 * S], fill=red)
    # төменгі корпус
    d.rectangle([cx - bw, 362 * S, cx + bw, 600 * S], fill=white)
    d.rectangle([cx + bw * 0.35, 362 * S, cx + bw, 600 * S], fill=grey)
    for yy in (400, 520):
        d.rectangle([cx - bw, yy * S, cx + bw, (yy + 14) * S], fill=(40, 45, 60))
    d.rectangle([cx - bw, 362 * S, cx + bw, 368 * S], fill=(120, 125, 140))
    # қанаттар
    d.polygon([(cx - bw, 470 * S), (cx - bw - 70 * S, 610 * S), (cx - bw - 70 * S, 650 * S), (cx - bw, 600 * S)], fill=red)
    d.polygon([(cx + bw, 470 * S), (cx + bw + 70 * S, 610 * S), (cx + bw + 70 * S, 650 * S), (cx + bw, 600 * S)], fill=dred)
    d.rectangle([cx - 6 * S, 520 * S, cx + 6 * S, 650 * S], fill=dred)
    # саптама
    d.polygon([(cx - 30 * S, 600 * S), (cx + 30 * S, 600 * S), (cx + 42 * S, 650 * S), (cx - 42 * S, 650 * S)], fill=(70, 75, 90))
    im = im.resize((int(240 * scale), int(700 * scale)), Image.LANCZOS)
    cut = int(361 * scale)
    upper = im.crop((0, 0, im.width, cut))
    lower = im.crop((0, cut, im.width, im.height))
    return upper, lower


@lru_cache(None)
def rocket_sprite(scale):
    up, lo = rocket_parts(scale)
    full = Image.new("RGBA", (up.width, up.height + lo.height), (0, 0, 0, 0))
    full.paste(up, (0, 0)); full.paste(lo, (0, up.height))
    return full, up, lo


@lru_cache(None)
def glow_sprite(size, color):
    return radial(size, color, 1.6)


class Assets:
    pass


A = Assets()


def build_assets():
    A.space = space_bg()
    A.stars = [make_starfield(W, H, n, s) for n, s in ((900, 1), (260, 2), (90, 3))]
    A.earth_small = planet(150, (40, 100, 200), (20, 50, 120), earth=True)
    A.earth_mid = planet(110, (40, 100, 200), (20, 50, 120), earth=True)
    A.moon = planet(70, (200, 200, 205), (150, 150, 158), craters=True)
    A.mars = planet(80, (205, 95, 60), (150, 60, 40), craters=True)
    A.saturn = planet(70, (225, 195, 140), (190, 160, 110),
                      bands=[(225, 195, 140), (205, 175, 120), (230, 205, 155), (200, 170, 115), (225, 195, 140)], ring=True)
    A.big_earth = planet(1500, (40, 100, 200), (20, 50, 120), earth=True)
    A.glow_orange = glow_sprite(260, (255, 150, 40))
    A.glow_small = glow_sprite(120, (255, 190, 80))
    A.vignette = make_vignette()


def make_vignette():
    v = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(v)
    for k in range(60):
        a = int(150 * (k / 60) ** 2)
        d.rectangle([k, k * 0.6, W // 4 - k, H // 4 - k * 0.6], outline=150 - a)
    v = v.filter(ImageFilter.GaussianBlur(10)).resize((W, H))
    black = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    black.putalpha(v)
    return black


# ------------------------------------------------------------------ НЕГІЗГІ СУРЕТТЕР
def draw_space(img, t, speed=0.0, drift=12.0):
    img.paste(A.space, (0, 0))
    for k, layer in enumerate(A.stars):
        par = (k + 1) / 3
        off = int((t * (drift + speed) * par)) % H
        mask = layer.convert("L")
        img.paste(layer, (0, off - H), mask)
        img.paste(layer, (0, off), mask)


def draw_flame(img, x, y, size, t, seed=0, power=1.0):
    """x,y — саптама ортасы. size — масштаб."""
    d = ImageDraw.Draw(img)
    fl = 1 + 0.18 * math.sin(t * 37 + seed) + 0.1 * math.sin(t * 61 + seed * 2)
    L_ = 170 * size * fl * power
    wdt = 40 * size
    g = A.glow_orange.resize((int(260 * size * 1.4), int(260 * size * 1.4)))
    img.paste(g, (int(x - g.width / 2), int(y + L_ * 0.25 - g.height / 2)), g)
    for col, sc in (((255, 90, 30), 1.0), ((255, 170, 40), 0.72), ((255, 240, 160), 0.45), ((255, 255, 240), 0.22)):
        ww, ll = wdt * sc + 4, L_ * sc
        pts = [(x - ww, y), (x + ww, y), (x + ww * 0.55, y + ll * 0.45), (x, y + ll), (x - ww * 0.55, y + ll * 0.45)]
        d.polygon(pts, fill=col)


def paste_c(img, spr, x, y):
    img.paste(spr, (int(x - spr.width / 2), int(y - spr.height / 2)), spr)


def draw_rocket(img, x, y, scale, t, flame=True, power=1.0, stage="full"):
    """x — орта, y — зымыранның төбесі."""
    full, up, lo = rocket_sprite(round(scale, 3))
    spr = {"full": full, "upper": up}[stage]
    if flame:
        nozzle = y + (full.height if stage == "full" else up.height)
        fs = scale * (1.0 if stage == "full" else 0.55)
        draw_flame(img, x, nozzle - 4 * scale, fs, t, power=power)
    img.paste(spr, (int(x - spr.width / 2), int(y)), spr)


def text_c(d, xy, s, size, fill=(255, 255, 255), bold=True, stroke=0, stroke_fill=(0, 0, 0), anchor="mm"):
    s = tr(s)
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=stroke_fill)


def wrap(s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if f.getlength(test) <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines


@lru_cache(None)
def subtitle_img(s):
    f = font(46)
    lines = wrap(s, f, W - 360)
    lh = 60
    bw = int(max(f.getlength(l) for l in lines)) + 80
    bh = lh * len(lines) + 40
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=26, fill=(8, 10, 30, 175), outline=(255, 200, 80, 140), width=3)
    for k, l in enumerate(lines):
        d.text((bw / 2, 20 + lh * k + lh / 2), l, font=f, fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(0, 0, 0))
    return im


@lru_cache(None)
def label_img(s, size=40, fg=(255, 255, 255), bg=(20, 30, 70, 200), border=(120, 180, 255, 220)):
    s = tr(s)
    f = font(size)
    w_ = int(f.getlength(s)) + 50
    h_ = size + 34
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w_ - 1, h_ - 1], radius=h_ // 2, fill=bg, outline=border, width=3)
    d.text((w_ / 2, h_ / 2), s, font=f, fill=fg, anchor="mm")
    return im


def paste_alpha(img, spr, x, y, alpha):
    if alpha <= 0:
        return
    if alpha < 1:
        a = spr.getchannel("A").point(lambda v: int(v * alpha))
        img.paste(spr, (int(x), int(y)), a)
    else:
        img.paste(spr, (int(x), int(y)), spr)


def label(img, s, x, y, alpha=1.0, size=40, **kw):
    spr = label_img(s, size, **kw)
    paste_alpha(img, spr, x - spr.width / 2, y - spr.height / 2, alpha)


def arrow(d, x0, y0, x1, y1, col, width=16):
    d.line([(x0, y0), (x1, y1)], fill=col, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    hl = width * 2.6
    p1 = (x1 + math.cos(ang) * hl * 0.6, y1 + math.sin(ang) * hl * 0.6)
    p2 = (x1 + math.cos(ang + 2.5) * hl, y1 + math.sin(ang + 2.5) * hl)
    p3 = (x1 + math.cos(ang - 2.5) * hl, y1 + math.sin(ang - 2.5) * hl)
    d.polygon([p1, p2, p3], fill=col)


def firework(d, cx, cy, age, seed, color):
    if age < 0 or age > 1.6:
        return
    rnd = random.Random(seed)
    if age < 0.45:  # көтерілу
        yy = cy + 420 * (1 - age / 0.45)
        d.ellipse([cx - 4, yy - 4, cx + 4, yy + 4], fill=(255, 230, 160))
        for k in range(6):
            d.ellipse([cx - 2, yy + k * 10, cx + 2, yy + k * 10 + 4], fill=(255, 160, 60))
        return
    a = (age - 0.45) / 1.15
    r = 190 * (1 - (1 - a) ** 2.5)
    fade = 1 - a
    col = mix((0, 0, 0), color, fade)
    for k in range(28):
        ang = k / 28 * 2 * math.pi + rnd.random() * 0.1
        x = cx + math.cos(ang) * r
        y = cy + math.sin(ang) * r + 60 * a * a
        x2 = cx + math.cos(ang) * r * 0.82
        y2 = cy + math.sin(ang) * r * 0.82 + 60 * a * a
        d.line([(x2, y2), (x, y)], fill=col, width=4)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=mix((0, 0, 0), (255, 255, 220), fade))


def sputnik(img, d, x, y, s=1.0, ang=0.0):
    for k in range(4):
        a = ang + math.pi * 0.75 + k * 0.22 - 0.33
        d.line([(x, y), (x + math.cos(a) * 110 * s, y + math.sin(a) * 110 * s)], fill=(210, 210, 220), width=max(2, int(4 * s)))
    r = 26 * s
    d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 205, 215))
    d.ellipse([x - r * 0.6, y - r * 0.7, x - r * 0.1, y - r * 0.2], fill=(250, 250, 255))


def satellite(d, x, y, s=1.0, col=(255, 210, 90)):
    d.rectangle([x - 70 * s, y - 14 * s, x - 22 * s, y + 14 * s], fill=(50, 90, 200), outline=(150, 190, 255), width=2)
    d.rectangle([x + 22 * s, y - 14 * s, x + 70 * s, y + 14 * s], fill=(50, 90, 200), outline=(150, 190, 255), width=2)
    d.line([(x - 22 * s, y), (x + 22 * s, y)], fill=(200, 200, 200), width=3)
    d.rectangle([x - 18 * s, y - 20 * s, x + 18 * s, y + 20 * s], fill=col)
    d.ellipse([x - 8 * s, y - 34 * s, x + 8 * s, y - 18 * s], outline=(230, 230, 230), width=3)


def station(d, x, y, s=1.0):
    for dx in (-150, -95, 95, 150):
        d.rectangle([x + (dx - 22) * s, y - 70 * s, x + (dx + 22) * s, y + 70 * s], fill=(60, 100, 200), outline=(170, 200, 255), width=2)
    d.line([(x - 150 * s, y), (x + 150 * s, y)], fill=(200, 200, 210), width=int(8 * s))
    d.rounded_rectangle([x - 60 * s, y - 18 * s, x + 60 * s, y + 18 * s], radius=int(12 * s), fill=(230, 230, 236))
    d.rounded_rectangle([x - 18 * s, y - 45 * s, x + 18 * s, y + 45 * s], radius=int(12 * s), fill=(215, 215, 222))


# ------------------------------------------------------------------ САХНАЛАР
def sc_title(img, ln, lt, dur, T):
    draw_space(img, T, speed=40)
    d = ImageDraw.Draw(img)
    # Жер көкжиегі
    e = A.big_earth
    img.paste(e, (W // 2 - e.width // 2, int(H - 230)), e)
    p = ease(lt / dur)
    ry = lerp(H + 50, -560, p)
    draw_rocket(img, W / 2 + 650, ry, 0.9, T, power=1.1)
    a = ease(lt / 0.8)
    s = 0.85 + 0.15 * ease_out_back(lt / 1.0)
    text_c(d, (W / 2 - 160, 370), "ЗЫМЫРАН", int(150 * s), fill=(255, 205, 70), stroke=6, stroke_fill=(90, 20, 0))
    text_c(d, (W / 2 - 160, 520), "қалай пайда болды", int(78 * s), stroke=4)
    text_c(d, (W / 2 - 160, 620), "және ғарышқа қалай ұшады?", int(78 * s), stroke=4)
    text_c(d, (W / 2 - 160, 210), "🚀" if False else "★  ҒЫЛЫМИ-ТАНЫМДЫҚ ВИДЕО  ★", 40, fill=(150, 210, 255), stroke=2)
    del a


def sc_heading(img, ln, lt, dur, T):
    draw_space(img, T, speed=80)
    d = ImageDraw.Draw(img)
    p = ease_out_back(lt / 0.7)
    num = ln["num"]
    if num <= 6:
        circ = 150 * p
        cx, cy = W / 2, 380
        g = A.glow_orange
        img.paste(g, (int(cx - g.width / 2), int(cy - g.height / 2)), g)
        d.ellipse([cx - circ, cy - circ, cx + circ, cy + circ], fill=(255, 196, 60), outline=(255, 240, 200), width=8)
        if p > 0.3:
            text_c(d, (cx, cy - 10), str(num), int(170 * p), fill=(70, 20, 0))
        text_c(d, (W / 2, 590), (f"PART {num}" if LANG == "en" else f"{num}-БӨЛІМ"), int(60 * clamp(p)), fill=(150, 210, 255), stroke=3)
    else:
        text_c(d, (W / 2, 380), "★", int(220 * clamp(p)), fill=(255, 205, 70))
    ty = 720 if num <= 6 else 620
    s = clamp(p)
    text_c(d, (W / 2, ty), ln["title"].upper(), int(84 * s) + 1, fill=(255, 255, 255), stroke=5, stroke_fill=(20, 10, 60))
    # өтіп бара жатқан зымыран
    rx = lerp(-300, W + 300, ease(lt / dur))
    draw_rocket(img, rx, 840, 0.25, T)


def sc_intro(img, ln, lt, dur, T):
    draw_space(img, T, speed=260)
    d = ImageDraw.Draw(img)
    if ln.get("fireworks"):
        cols = [(255, 80, 80), (255, 210, 60), (120, 220, 255), (160, 255, 120), (255, 120, 230)]
        for k in range(7):
            st = k * 0.55
            firework(d, 260 + (k * 263) % 1400, 260 + (k * 97) % 260, (lt - st) % 3.5, k, cols[k % 5])
        return
    if ln.get("planets"):
        a = ease(lt / 1.0)
        paste_alpha(img, A.moon, 230 - A.moon.width / 2, 220 - A.moon.height / 2, a)
        paste_alpha(img, A.mars, W - 260 - A.mars.width / 2, 300 - A.mars.height / 2, a)
        paste_alpha(img, A.saturn, W - 420 - A.saturn.width / 2, 700 - A.saturn.height / 2, a)
    # жылдамдық сызықтары
    rnd = random.Random(int(T * 4))
    for k in range(14):
        x = (k * 151 + 70) % W
        y = (T * 1800 + k * 233) % (H + 400) - 200
        d.line([(x, y), (x, y + 120)], fill=(120, 150, 220), width=2)
    del rnd
    bob = math.sin(T * 2.2) * 18
    draw_rocket(img, W / 2 + math.sin(T * 0.7) * 60, 120 + bob, 0.95, T, power=1.15)


HIST = [("IX ғ.", "Қытай"), ("XIII ғ.", "Әлемге тарады"), ("1903", "Циолковский"),
        ("1926", "Годдард"), ("1957", "Спутник-1")]


def sc_history(img, ln, lt, dur, T):
    draw_space(img, T)
    d = ImageDraw.Draw(img)
    ev = ln["ev"]
    # уақыт шкаласы
    x0, x1, y = 260, W - 260, 170
    d.line([(x0, y), (x1, y)], fill=(90, 110, 170), width=8)
    prog = (ev + ease(lt / 1.0)) / 4 if ev < 4 else 1.0
    prog = min(prog, ev / 4 + ease(lt / 1.0) * 0 + (0 if ev == 0 else 0)) if False else ev / 4
    d.line([(x0, y), (lerp(x0, x1, prog), y)], fill=(255, 196, 60), width=8)
    for k, (yr, nm) in enumerate(HIST):
        x = lerp(x0, x1, k / 4)
        act = k == ev
        past = k <= ev
        r = 22 if not act else 22 + 8 * (1 + math.sin(T * 5)) / 2 + 6
        col = (255, 196, 60) if past else (70, 85, 130)
        if act:
            g = A.glow_small
            img.paste(g, (int(x - g.width / 2), int(y - g.height / 2)), g)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(255, 255, 255) if act else (120, 140, 190), width=4)
        text_c(d, (x, y - 62), yr, 44 if act else 34, fill=(255, 255, 255) if past else (140, 150, 190), stroke=2)
        text_c(d, (x, y + 62), nm, 30, fill=(255, 220, 140) if act else (150, 160, 200), bold=act)
    cy = 560
    a = ease(lt / 0.6)
    if ev == 0:
        cols = [(255, 80, 80), (255, 210, 60), (120, 220, 255), (255, 120, 230)]
        for k in range(5):
            firework(d, 480 + k * 240, 500 + (k % 2) * 80, (lt - k * 0.5) % 3.2, k + 10, cols[k % 4])
        # оқ-дәрі түтігі — «от жебе»
        for k in range(3):
            fx = 700 + k * 260
            fy = 800 - ((lt * 160 + k * 90) % 300)
            d.line([(fx, fy), (fx, fy + 150)], fill=(150, 100, 50), width=6)
            d.rectangle([fx - 10, fy - 40, fx + 10, fy + 10], fill=(200, 40, 40))
            d.polygon([(fx - 10, fy - 40), (fx + 10, fy - 40), (fx, fy - 60)], fill=(240, 200, 60))
            draw_flame(img, fx, fy + 10, 0.18, T + k)
        label(img, "Оқ-дәрі + отшашу", W / 2, 320, a, 42, bg=(80, 20, 20, 200), border=(255, 140, 80, 230))
    elif ev == 1:
        # әлемге тарау: картадағы нүктелер
        cx, cy2 = W / 2, 560
        for k in range(10):
            ang = k / 10 * 2 * math.pi + 0.3
            rr = 340 * ease((lt - 0.2 * k) / 1.4)
            px, py = cx + math.cos(ang) * rr * 1.4, cy2 + math.sin(ang) * rr * 0.6
            d.line([(cx, cy2), (px, py)], fill=(255, 170, 80), width=3)
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(255, 210, 90))
        d.ellipse([cx - 30, cy2 - 30, cx + 30, cy2 + 30], fill=(230, 60, 60))
        text_c(d, (cx, cy2 + 70), "Қытай", 34, fill=(255, 220, 200), stroke=2)
    elif ev == 2:
        # көк сызба (blueprint)
        bx0, by0, bx1, by1 = 460, 290, W - 460, 820
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=20, fill=(20, 60, 130), outline=(160, 200, 255), width=4)
        for gx in range(bx0, bx1, 40):
            d.line([(gx, by0), (gx, by1)], fill=(40, 85, 160), width=1)
        for gy in range(by0, by1, 40):
            d.line([(bx0, gy), (bx1, gy)], fill=(40, 85, 160), width=1)
        draw_len = ease(lt / 2.0)
        cx = (bx0 + bx1) / 2
        segs = [(cx - 40, 760, cx + 40, 640, "1-саты"), (cx - 32, 630, cx + 32, 520, "2-саты"),
                (cx - 24, 510, cx + 24, 420, "3-саты")]
        for k, (a1, b1, a2, b2, nm) in enumerate(segs):
            if draw_len * 3 > k:
                d.rectangle([a1, b2, a2, b1], outline=(230, 240, 255), width=4)
                d.line([(a2 + 10, (b1 + b2) / 2), (a2 + 120, (b1 + b2) / 2)], fill=(230, 240, 255), width=2)
                text_c(d, (a2 + 190, (b1 + b2) / 2), nm, 30, fill=(230, 240, 255), bold=False)
        if draw_len > 0.95:
            d.polygon([(cx - 24, 420), (cx + 24, 420), (cx, 340)], outline=(230, 240, 255), width=4)
        text_c(d, (bx0 + 250, by0 + 50), "К. Э. Циолковский, 1903", 34, fill=(230, 240, 255))
        text_c(d, (bx0 + 220, by1 - 50), "v = u · ln(m₀/m₁)", 34, fill=(255, 230, 150), bold=False)
    elif ev == 3:
        # Годдард: қарлы алаң, кішкентай зымыран
        d.rectangle([0, 830, W, H], fill=(220, 228, 240))
        hop = max(0.0, (lt - 1.0)) % 4.0
        ry = 830 - 260 - 300 * math.sin(clamp(hop / 2.5) * math.pi)
        draw_rocket(img, W / 2, ry, 0.38, T, flame=hop < 2.5 and lt > 1.0)
        # тіректер
        d.line([(W / 2 - 80, 830), (W / 2 - 40, 640)], fill=(90, 90, 100), width=6)
        d.line([(W / 2 + 80, 830), (W / 2 + 40, 640)], fill=(90, 90, 100), width=6)
        label(img, "Роберт Годдард · сұйық отын · 1926", W / 2, 360, a, 40, bg=(20, 50, 30, 210), border=(140, 255, 160, 230))
    elif ev == 4:
        e = A.earth_small
        cx, cy2 = W / 2, 580
        img.paste(e, (int(cx - e.width / 2), int(cy2 - e.height / 2)), e)
        d.ellipse([cx - 330, cy2 - 120, cx + 330, cy2 + 120], outline=(90, 120, 200), width=2)
        ang = T * 1.3
        sx, sy = cx + math.cos(ang) * 330, cy2 + math.sin(ang) * 120
        if math.sin(ang) < 0:  # артта
            pass
        sputnik(img, d, sx, sy, 0.9, ang)
        if math.sin(ang) < -0.2:
            img.paste(e, (int(cx - e.width / 2), int(cy2 - e.height / 2)), e)
        label(img, "«Спутник-1» · 4 қазан 1957", W / 2, 330, a, 40, bg=(60, 20, 60, 210), border=(255, 160, 240, 230))


def sc_what(img, ln, lt, dur, T):
    draw_space(img, T, speed=60)
    d = ImageDraw.Draw(img)
    st = ln["step"]
    rx, ry, sc = W / 2, 140, 0.78
    a = ease(lt / 0.6)
    if st == 1:
        # ұшақ vs зымыран
        px = W / 2 - 520
        py = 520 + math.sin(T * 2) * 12
        d.polygon([(px - 200, py), (px + 170, py - 18), (px + 210, py), (px + 170, py + 18)], fill=(230, 235, 245))
        d.polygon([(px - 20, py), (px + 50, py), (px - 60, py - 170), (px - 100, py - 170)], fill=(180, 190, 210))
        d.polygon([(px - 20, py), (px + 50, py), (px - 60, py + 170), (px - 100, py + 170)], fill=(160, 170, 195))
        d.polygon([(px - 200, py), (px - 160, py), (px - 210, py - 80)], fill=(200, 60, 70))
        label(img, "Ұшақ: қанат керек", px, 760, a, 38, bg=(30, 40, 80, 210))
        draw_rocket(img, W / 2 + 420, 150, 0.7, T)
        label(img, "Зымыран: қанатсыз!", W / 2 + 420, 790, a, 38, bg=(80, 30, 30, 210), border=(255, 150, 120, 230))
        d.line([(px - 140, py - 120), (px + 60, py + 120)], fill=(255, 70, 70), width=0)
        return
    pw = 1.0 if st >= 2 else 0.0
    draw_rocket(img, rx, ry + math.sin(T * 2) * 6, sc, T, flame=st >= 2 or st == 0, power=1.1 + 0.2 * (st >= 3))
    if st == 0:
        label(img, "ЗЫМЫРАН = ұшу аппараты", W / 2 + 470, 420, a, 44)
    if st == 2:
        label(img, "Қозғалтқыш", W / 2 + 360, 640, a, 42, bg=(80, 40, 10, 210), border=(255, 180, 80, 230))
        d.line([(W / 2 + 230, 640), (W / 2 + 60, 640)], fill=(255, 180, 80), width=4)
    if st >= 3:
        # газ төмен
        aa = ease(lt / 0.8) if st == 3 else 1
        arrow(d, W / 2 - 330, 640, W / 2 - 330, 640 + 300 * aa, (255, 90, 60), 18)
        label(img, "Ыстық газ ↓", W / 2 - 560, 780, aa, 40, bg=(90, 20, 10, 210), border=(255, 120, 80, 230))
    if st >= 4:
        aa = ease(lt / 0.8) if st == 4 else 1
        arrow(d, W / 2 + 330, 620, W / 2 + 330, 620 - 340 * aa, (80, 230, 120), 18)
        label(img, "Зымыран ↑", W / 2 + 540, 460, aa, 40, bg=(10, 70, 30, 210), border=(120, 255, 160, 230))
    if st >= 5:
        aa = ease(lt / 0.8) if st == 5 else 1
        label(img, "Ньютонның III заңы", W / 2, 70, aa, 50, fg=(255, 230, 120), bg=(40, 20, 80, 220), border=(255, 210, 90, 240))
    if st >= 6:
        aa = ease(lt / 0.8) if st == 6 else 1
        label(img, "Әрекет = − Қарсы әрекет", W / 2 - 520, 250, aa, 42, bg=(20, 20, 60, 220), border=(200, 200, 255, 230))
    if st == 7:
        s = 1 + 0.06 * math.sin(T * 6)
        label(img, "★ ҰШУ ҚҰПИЯСЫ ★", W / 2 + 520, 250, a, int(44 * s), fg=(255, 230, 120), bg=(80, 20, 20, 220), border=(255, 210, 90, 240))
    del pw


def sc_how(img, ln, lt, dur, T):
    draw_space(img, T)
    d = ImageDraw.Draw(img)
    st = ln["step"]
    a = ease(lt / 0.6)
    cx = W / 2 - 120
    top = 40
    bw = 130
    # корпус (кесілген түрі)
    d.polygon([(cx - bw, top + 170), (cx, top), (cx + bw, top + 170)], fill=(230, 57, 70))
    d.rectangle([cx - bw, top + 170, cx + bw, top + 720], fill=(230, 232, 240), outline=(255, 255, 255), width=6)
    # отын резервуары
    fy0, fy1 = top + 200, top + 390
    oy0, oy1 = top + 420, top + 610
    lvl = 1.0
    d.rounded_rectangle([cx - bw + 20, fy0, cx + bw - 20, fy1], radius=20, fill=(60, 60, 70), outline=(30, 30, 30), width=3)
    d.rounded_rectangle([cx - bw + 20, oy0, cx + bw - 20, oy1], radius=20, fill=(60, 60, 70), outline=(30, 30, 30), width=3)
    if st >= 1:
        lvl = 1 - 0.25 * clamp((T % 30) / 30) if st >= 4 else 1.0
        d.rounded_rectangle([cx - bw + 26, fy1 - (fy1 - fy0 - 12) * lvl, cx + bw - 26, fy1 - 6], radius=16, fill=(255, 150, 40))
        d.rounded_rectangle([cx - bw + 26, oy1 - (oy1 - oy0 - 12) * lvl, cx + bw - 26, oy1 - 6], radius=16, fill=(70, 170, 255))
        text_c(d, (cx, (fy0 + fy1) / 2), "ОТЫН", 40, fill=(60, 20, 0))
        text_c(d, (cx, (oy0 + oy1) / 2), "O₂", 52, fill=(0, 30, 70))
    # қозғалтқыш және саптама
    ey = top + 650
    d.rounded_rectangle([cx - 60, ey, cx + 60, ey + 60], radius=12, fill=(110, 110, 125))
    d.polygon([(cx - 50, ey + 60), (cx + 50, ey + 60), (cx + 95, ey + 150), (cx - 95, ey + 150)], fill=(80, 82, 95))
    # құбырлар
    d.line([(cx - 40, fy1), (cx - 40, oy0)], fill=(255, 150, 40), width=10)
    d.line([(cx - 40, oy0), (cx - bw + 10, oy0 - 10)], fill=(0, 0, 0), width=0)
    d.line([(cx - bw + 8, fy1 - 10), (cx - bw + 8, ey + 20), (cx - 60, ey + 20)], fill=(255, 150, 40), width=10)
    d.line([(cx + 20, oy1), (cx + 20, ey)], fill=(70, 170, 255), width=10)
    if st >= 4:
        # ағын бөлшектері
        for k in range(6):
            p = ((T * 0.9 + k / 6) % 1)
            yy = lerp(fy1 - 10, ey + 20, p)
            d.ellipse([cx - bw + 1, yy - 7, cx - bw + 15, yy + 7], fill=(255, 220, 120))
            yy2 = lerp(oy1, ey, p)
            d.ellipse([cx + 13, yy2 - 7, cx + 27, yy2 + 7], fill=(200, 240, 255))
        g = A.glow_small
        img.paste(g, (int(cx - g.width / 2), int(ey + 30 - g.height / 2)), g)
    if st >= 5:
        draw_flame(img, cx, ey + 150, 1.0, T, power=0.9)
    lx = cx + bw + 300
    items = [(1, "Отын", fy0 + 40, (255, 150, 40)), (1, "Тотықтырғыш (O₂)", oy0 + 60, (70, 170, 255)),
             (4, "Қозғалтқыш: жану", ey + 20, (255, 200, 80)), (5, "Саптама", ey + 120, (200, 200, 220))]
    for need, s, yy, col in items:
        if st >= need:
            aa = ease(lt / 0.6) if st == need else 1.0
            d.line([(cx + bw + 10, yy), (lx - 150, yy)], fill=col, width=4)
            label(img, s, lx + 80, yy, aa, 38, bg=(15, 20, 50, 220), border=(*col, 240))
    if st == 2:
        # ғарыш = оттегі жоқ
        label(img, "Ғарышта оттегі жоқ  ✕ O₂", W - 380, 120, a, 40, bg=(80, 10, 20, 220), border=(255, 100, 100, 240))
    if st == 3:
        label(img, "Отын + Тотықтырғыш = Жану", W - 420, 120, a, 40, bg=(20, 60, 40, 220), border=(120, 255, 160, 240))
    if st >= 6:
        s = ease_out_back(lt / 0.7) if st == 6 else 1
        arrow(d, W - 150, 640, W - 150, 640 - 360 * clamp(s), (80, 230, 120), 22)
        text_c(d, (W - 160, 700), "ЖОҒАРЫ!", 50, fill=(150, 255, 170), stroke=3)


def sc_launch(img, ln, lt, dur, T, ctx):
    ph = ln["phase"]
    t_ign = ctx["t_ign"]; t_lift = ctx["t_lift"]; t_sep = ctx["t_sep"]
    tl = max(0.0, T - t_lift)
    alt = 0.5 * 120 * tl * tl if T > t_lift else 0.0  # пиксель
    # аспан түсі биіктікке байланысты
    sky_t = clamp(alt / 9000)
    if sky_t < 1:
        top = mix((70, 150, 230), (5, 8, 30), sky_t)
        bot = mix((190, 225, 255), (20, 20, 60), sky_t)
        sky = Image.new("RGB", (1, 2))
        sky.putpixel((0, 0), top); sky.putpixel((0, 1), bot)
        img.paste(sky.resize((W, H), Image.BILINEAR), (0, 0))
        if sky_t > 0.4:
            st = A.stars[0].convert("L").point(lambda v: int(v * clamp((sky_t - 0.4) / 0.6)))
            img.paste(A.stars[0], (0, 0), st)
    else:
        draw_space(img, T, speed=min(900, 200 + tl * 30))
    d = ImageDraw.Draw(img)
    ground = 900 + alt * 0.9
    cam_rocket_y = 150
    # зымыранның экрандағы орны: алдымен көтеріледі, кейін камера ереді
    rise = min(alt, 300)
    rocket_top = 900 - 700 * 0.88 + 30 - rise + 0
    sc = 0.88
    # жер / алаң
    if ground < H + 200:
        d.rectangle([0, ground, W, H + 300], fill=(70, 120, 60))
        d.rectangle([W / 2 - 300, ground - 20, W / 2 + 300, ground + 10], fill=(110, 110, 120))
        # мұнара
        tx = W / 2 - 230
        d.rectangle([tx - 30, ground - 720, tx + 30, ground - 20], outline=(220, 80, 50), width=8)
        for k in range(12):
            yy = ground - 20 - k * 58
            d.line([(tx - 30, yy), (tx + 30, yy - 58)], fill=(220, 80, 50), width=5)
        if T < t_lift:
            d.line([(tx + 30, ground - 560), (W / 2 - 40, ground - 560)], fill=(220, 80, 50), width=10)
        # алыстағы таулар
    fire = T >= t_ign
    power = clamp((T - t_ign) / 1.5) * 1.2 if T < t_lift else 1.25
    rx = W / 2
    if ph in ("pad", "ignite") or T < t_lift:
        shake = (random.Random(int(T * 60)).random() - 0.5) * 6 * (1 if fire else 0)
        rx += shake
    # түтін
    if fire:
        rnd = random.Random(7)
        for k in range(70):
            birth = t_ign + k * 0.09
            age = T - birth
            if age < 0:
                continue
            age = age % 6.3
            side = -1 if k % 2 else 1
            px = W / 2 + side * (40 + age * rnd.uniform(90, 230))
            py = ground - 30 - age * rnd.uniform(5, 30)
            r = 40 + age * 38
            g = int(clamp(250 - age * 18, 140, 250))
            if py - r < H:
                d.ellipse([px - r, py - r, px + r, py + r], fill=(g, g, g + 3 if g < 252 else 255))
    if T < t_sep:
        draw_rocket(img, rx, rocket_top, sc, T, flame=fire, power=power)
    else:
        full, up, lo = rocket_sprite(round(sc, 3))
        ts = T - t_sep
        # төменгі саты құлайды
        lx = rx + 40 * ts
        ly = rocket_top + up.height + 120 * ts * ts + 10
        lo2 = lo.rotate(-ts * 25, expand=True, resample=Image.BICUBIC)
        paste_alpha(img, lo2, lx - lo2.width / 2, ly, clamp(1 - ts / 4))
        uy = rocket_top - 0
        draw_rocket(img, rx, uy, sc, T, flame=ts > 0.8, stage="upper", power=1.0)
        if ts < 1.5:
            label(img, "1-саты ажырады!", W / 2 + 360, 520, clamp(ts / 0.4), 42, bg=(80, 30, 10, 220), border=(255, 180, 90, 240))
    if T > t_lift and alt > 200:
        # жылдамдық сызықтары
        for k in range(16):
            x = (k * 131 + 40) % W
            y = (T * 2200 + k * 211) % (H + 300) - 150
            d.line([(x, y), (x, y + 140)], fill=(200, 220, 255), width=2)
    if ln.get("gravity"):
        aa = ease(lt / 0.7)
        arrow(d, W / 2 - 330, 300, W / 2 - 330, 300 + 320 * aa, (255, 80, 80), 20)
        label(img, "Жердің тартылыс күші", W / 2 - 560, 680, aa, 40, bg=(80, 10, 20, 220), border=(255, 110, 110, 240))
        arrow(d, W / 2 + 330, 700, W / 2 + 330, 700 - 400 * aa, (80, 230, 120), 26)
        label(img, "Тарту күші", W / 2 + 530, 260, aa, 40, bg=(10, 60, 30, 220), border=(120, 255, 160, 240))
    # кері санау
    if "nums" in ln:
        parts = ctx["parts"]
        idx = 0
        for k, pt in enumerate(parts):
            if lt >= pt:
                idx = k
        local = lt - parts[idx]
        s = 1.4 - 0.4 * ease(local / 0.4)
        al = clamp(1 - (local - 0.7) / 0.3)
        n = str(ln["nums"][idx])
        f = font(int(300 * s))
        dd = ImageDraw.Draw(img)
        dd.text((W / 2 + 420, H / 2 - 80), n, font=f, anchor="mm",
                fill=mix((0, 0, 0), (255, 220, 70), al) if sky_t > 0.5 else (255, 220, 70),
                stroke_width=10, stroke_fill=(120, 20, 0))
    if ln.get("big"):
        s = ease_out_back(lt / 0.6)
        text_c(d, (W / 2 + 470, 380), ln["big"], int((220 if len(ln["big"]) <= 5 else 150) * s) + 1, fill=(255, 220, 70), stroke=10, stroke_fill=(140, 20, 0))
    # биіктік көрсеткіші
    if T > t_lift:
        km = alt / 120
        alt_word, kmw, mw = ("Altitude", "km", "m") if LANG == "en" else ("Биіктік", "км", "м")
        label(img, f"{alt_word}: {km:,.0f} {kmw}".replace(",", " ") if km >= 1 else f"{alt_word}: {alt * 8:,.0f} {mw}".replace(",", " "),
              190, 140, 1.0, 34, bg=(0, 0, 0, 170), border=(255, 255, 255, 120))
    del cam_rocket_y


def sc_space(img, ln, lt, dur, T):
    draw_space(img, T)
    d = ImageDraw.Draw(img)
    st = ln["step"]
    a = ease(lt / 0.7)
    e = A.earth_small
    ex, ey = W / 2 - 250, 520
    if st == 4:
        ex = 300
    # орбита
    orx, ory = 420, 150
    if st < 4:
        d.ellipse([ex - orx, ey - ory, ex + orx, ey + ory], outline=(90, 120, 200), width=2)
    def orbit_pt(ph):
        return ex + math.cos(ph) * orx, ey + math.sin(ph) * ory
    back_items, front_items = [], []
    if st == 0:
        ang = T * 0.6
        x, y = orbit_pt(ang)
        (front_items if math.sin(ang) >= 0 else back_items).append(("rocket", x, y))
    if st in (1, 2):
        for k in range(4):
            ang = T * 0.5 + k * math.pi / 2
            (front_items if math.sin(ang) >= 0 else back_items).append(("sat", *orbit_pt(ang), k))
    if st == 3:
        ang = T * 0.35
        (front_items if math.sin(ang) >= 0 else back_items).append(("iss", *orbit_pt(ang)))

    def draw_item(it):
        if it[0] == "rocket":
            draw_rocket(img, it[1], it[2] - 70, 0.2, T, power=0.8)
        elif it[0] == "sat":
            cols = [(255, 210, 90), (120, 230, 140), (255, 130, 130), (190, 160, 255)]
            satellite(d, it[1], it[2], 0.7, cols[it[3]])
        elif it[0] == "iss":
            station(d, it[1], it[2], 0.6)

    for it in back_items:
        draw_item(it)
    img.paste(e, (int(ex - e.width / 2), int(ey - e.height / 2)), e)
    for it in front_items:
        draw_item(it)
    if st == 0:
        label(img, "Ғарышқа жеттік!", W / 2 + 520, 220, a, 52, fg=(255, 230, 120), bg=(40, 20, 80, 220), border=(255, 210, 90, 240))
    if st == 1:
        label(img, "Жасанды серіктер", W / 2 + 560, 220, a, 48)
    if st == 2:
        names = ["📺 Теледидар", "GPS", "Ауа райы", "Байланыс"]
        names[0] = "Теледидар"
        cols = [(255, 210, 90), (120, 230, 140), (255, 130, 130), (190, 160, 255)]
        for k, nm in enumerate(names):
            aa = ease((lt - k * 0.8) / 0.5)
            label(img, nm, W - 380, 260 + k * 150, aa, 46, bg=(15, 20, 50, 220), border=(*cols[k], 240))
    if st == 3:
        label(img, "Ғарыш станциясы", W / 2 + 560, 220, a, 48)
        label(img, "Ғылыми тәжірибелер", W / 2 + 560, 860, ease((lt - 1) / 0.6), 40, bg=(10, 50, 40, 220), border=(120, 255, 200, 240))
    if st == 4:
        mx, my = W / 2 + 120, 300
        sx, sy = W - 330, 620
        pts = [(ex + 160, ey), (mx, my), (sx, sy)]
        prog = ease(lt / 3.0)
        for k in range(60):
            p = k / 60
            if p > prog:
                break
            x = (1 - p) ** 2 * pts[0][0] + 2 * (1 - p) * p * (pts[1][0] - 100) + p * p * pts[2][0]
            y = (1 - p) ** 2 * pts[0][1] + 2 * (1 - p) * p * (pts[1][1] - 350) + p * p * pts[2][1]
            if k % 2 == 0:
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 230, 150))
        paste_c(img, A.moon, mx, my)
        paste_c(img, A.mars, sx, sy)
        text_c(d, (mx, my + 110), "Ай", 38, stroke=2)
        text_c(d, (sx, sy + 120), "Марс", 38, stroke=2)
        paste_c(img, A.saturn, W - 180, 200)
        p = prog
        x = (1 - p) ** 2 * pts[0][0] + 2 * (1 - p) * p * (pts[1][0] - 100) + p * p * pts[2][0]
        y = (1 - p) ** 2 * pts[0][1] + 2 * (1 - p) * p * (pts[1][1] - 350) + p * p * pts[2][1]
        satellite(d, x, y, 0.45, (255, 210, 90))


FACT_COL = [(255, 120, 90), (255, 196, 60), (120, 220, 140), (90, 180, 255), (200, 140, 255)]


def sc_facts(img, ln, lt, dur, T):
    draw_space(img, T)
    d = ImageDraw.Draw(img)
    n = ln["fact"]
    # жоғарыдағы 5 нүкте
    for k in range(5):
        x = W / 2 + (k - 2) * 90
        col = FACT_COL[k] if k < n else (60, 70, 110)
        r = 26 if k == n - 1 else 18
        d.ellipse([x - r, 80 - r, x + r, 80 + r], fill=col)
        text_c(d, (x, 80), str(k + 1), 24 if k != n - 1 else 30, fill=(20, 20, 40))
    col = FACT_COL[n - 1]
    p = ease_out_back(lt / 0.6)
    if ln.get("wow") or ln["text"].startswith("Ғажап"):
        p = 1.0
    cw, ch = 1300 * clamp(p, 0.01, 1.2), 560 * clamp(p, 0.01, 1.2)
    cx, cy = W / 2, 470
    d.rounded_rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], radius=40,
                        fill=(18, 22, 55), outline=col, width=8)
    if p > 0.6:
        d.ellipse([cx - cw / 2 + 60, cy - ch / 2 + 60, cx - cw / 2 + 220, cy - ch / 2 + 220], fill=col)
        text_c(d, (cx - cw / 2 + 140, cy - ch / 2 + 140), str(n), 110, fill=(20, 20, 40))
        text_c(d, (cx - cw / 2 + 300, cy - ch / 2 + 110), "ДЕРЕК", 44, fill=col, anchor="lm")
        text_c(d, (cx + 80, cy + 10), ln["head"], 110, fill=(255, 255, 255), stroke=4, stroke_fill=(10, 10, 30))
        text_c(d, (cx + 80, cy + 150), ln["sub"], 50, fill=col, bold=False)
        # белгіше
        ix, iy = cx + cw / 2 - 170, cy - ch / 2 + 130
        if n == 1:
            firework(d, ix, iy + 40, (lt % 2.2) + 0.45, 3, (255, 120, 90))
        elif n == 2:
            draw_rocket(img, ix, iy - 70 - 30 * abs(math.sin(T * 2)), 0.22, T)
        elif n == 3:
            sputnik(img, d, ix, iy, 0.7, T)
        elif n == 4:
            text_c(d, (ix, iy), "🔥" if False else "O₂", 80, fill=(120, 200, 255))
        elif n == 5:
            # қону
            ph = (lt % 4) / 4
            yy = lerp(iy - 230, iy - 120, ease(ph * 1.3))
            d.rectangle([ix - 60, iy + 36, ix + 60, iy + 46], fill=(200, 200, 210))
            draw_rocket(img, ix, yy - 10, 0.22, T, flame=ph < 0.75, power=0.6)


def sc_outro(img, ln, lt, dur, T):
    draw_space(img, T, speed=120)
    d = ImageDraw.Draw(img)
    st = ln["step"]
    a = ease(lt / 0.7)
    if st == 0:
        # отшашудан ғарыш кемесіне дейін
        firework(d, 400, 380, (lt % 3) , 1, (255, 200, 80))
        firework(d, 560, 300, ((lt + 1.2) % 3), 2, (255, 100, 120))
        arrow(d, 720, 470, 1100, 470, (255, 255, 255), 10)
        draw_rocket(img, 1430, 90 + math.sin(T * 2) * 10, 0.85, T)
    elif st == 1:
        items = [(A.moon, "Ай", 460), (A.mars, "Марс", W / 2), (A.saturn, "Сатурн", W - 460)]
        for k, (sp, nm, x) in enumerate(items):
            aa = ease((lt - 0.4 * k) / 0.6)
            yb = 440 + math.sin(T * 1.5 + k) * 15
            paste_alpha(img, sp, x - sp.width / 2, yb - sp.height / 2, aa)
            label(img, nm, x, 680, aa, 52)
        if ln.get("ask") or ln["text"].startswith("Ал сіз"):
            label(img, "Сіз қайда барар едіңіз?", W / 2, 160, a, 56, fg=(255, 230, 120), bg=(40, 20, 80, 220), border=(255, 210, 90, 240))
    elif st == 2:
        s = 1 + 0.05 * math.sin(T * 5)
        bx, by = W / 2, 440
        d.rounded_rectangle([bx - 420 * s, by - 200 * s, bx + 420 * s, by + 160 * s], radius=50, fill=(245, 245, 255))
        d.polygon([(bx - 200, by + 150 * s), (bx - 80, by + 150 * s), (bx - 240, by + 300)], fill=(245, 245, 255))
        text_c(d, (bx, by - 20), "Пікір жазыңыз! 💬" if False else "Пікір жазыңыз!", int(80 * s), fill=(40, 40, 90))
        for k in range(3):
            d.ellipse([bx - 70 + k * 70 - 16, by + 80 - 16, bx - 70 + k * 70 + 16, by + 80 + 16],
                      fill=(150, 150, 200) if int(T * 3) % 3 != k else (60, 60, 140))
    elif st == 3:
        # лайк және жазылу батырмалары
        p1 = ease_out_back(lt / 0.6)
        p2 = ease_out_back((lt - 1.2) / 0.6)
        bx, by = W / 2 - 330, 450
        w1 = 420 * clamp(p1, 0, 1.2)
        if w1 > 170: d.rounded_rectangle([bx - w1 / 2, by - 85, bx + w1 / 2, by + 85], radius=85, fill=(60, 140, 255))
        if p1 > 0.5:
            # бас бармақ
            hx, hy = bx - 110, by
            d.rounded_rectangle([hx - 38, hy - 10, hx + 38, hy + 52], radius=12, fill=(255, 255, 255))
            d.rounded_rectangle([hx - 14, hy - 60, hx + 12, hy], radius=10, fill=(255, 255, 255))
            d.rectangle([hx - 58, hy - 6, hx - 44, hy + 52], fill=(255, 255, 255))
            text_c(d, (bx + 60, by), "ЛАЙК", 60, fill=(255, 255, 255))
        sx = W / 2 + 300
        w2 = 560 * clamp(p2, 0, 1.2)
        clicked = lt > 3.0
        if w2 > 170:
            d.rounded_rectangle([sx - w2 / 2, by - 85, sx + w2 / 2, by + 85], radius=85,
                                fill=(110, 110, 120) if clicked else (230, 40, 50))
        if p2 > 0.5:
            text_c(d, (sx, by), "ЖАЗЫЛДЫҢЫЗ ✓" if clicked else "ЖАЗЫЛУ", 56, fill=(255, 255, 255))
        if lt > 2.0:
            # қоңырау
            bx2, by2 = sx + 360, by
            sw = math.sin(T * 14) * 12 if lt < 3.5 else 0
            d.pieslice([bx2 - 50 + sw / 2, by2 - 60, bx2 + 50 + sw / 2, by2 + 40], 180, 360, fill=(255, 210, 60))
            d.rectangle([bx2 - 50 + sw / 2, by2 - 10, bx2 + 50 + sw / 2, by2 + 30], fill=(255, 210, 60))
            d.ellipse([bx2 - 12 + sw, by2 + 30, bx2 + 12 + sw, by2 + 54], fill=(255, 210, 60))
        # курсор
        if lt > 2.2:
            cxp = lerp(W / 2 + 600, sx + 40, ease((lt - 2.2) / 0.7))
            cyp = lerp(800, by + 20, ease((lt - 2.2) / 0.7))
            d.polygon([(cxp, cyp), (cxp, cyp + 70), (cxp + 18, cyp + 54), (cxp + 34, cyp + 88),
                       (cxp + 46, cyp + 82), (cxp + 30, cyp + 50), (cxp + 52, cyp + 50)], fill=(255, 255, 255), outline=(0, 0, 0))
    elif st == 4:
        draw_rocket(img, lerp(-200, W + 200, ease(lt / dur)), 260, 0.5, T)
        text_c(d, (W / 2, 820), "Келесі видеода кездескенше!", 64, fill=(255, 255, 255), stroke=4)


def sc_end(img, ln, lt, dur, T):
    draw_space(img, T, speed=40)
    d = ImageDraw.Draw(img)
    e = A.big_earth
    img.paste(e, (W // 2 - e.width // 2, int(H - 200 + 40 * ease(lt / dur))), e)
    ry = lerp(H - 50, -700, ease(lt / dur))
    draw_rocket(img, W / 2 + 680, ry, 0.7, T)
    s = ease_out_back(lt / 0.8)
    text_c(d, (W / 2, 420), "ҒАЛАМ СІЗДІ", int(130 * s) + 1, fill=(255, 205, 70), stroke=7, stroke_fill=(90, 20, 0))
    text_c(d, (W / 2, 580), "КҮТІП ТҰР!", int(130 * s) + 1, fill=(255, 205, 70), stroke=7, stroke_fill=(90, 20, 0))


SCENES = {"title": sc_title, "heading": sc_heading, "intro": sc_intro, "history": sc_history,
          "what": sc_what, "how": sc_how, "space": sc_space, "facts": sc_facts, "outro": sc_outro,
          "end": sc_end}


# ------------------------------------------------------------------ ТАЙМЛАЙН
def main():
    args = sys.argv[1:]
    preview = None; t_from = 0.0; out = os.path.join(HERE, "zymyran_en.mp4" if LANG == "en" else "zymyran.mp4")
    if "--preview" in args:
        preview = float(args[args.index("--preview") + 1])
    if "--from" in args:
        t_from = float(args[args.index("--from") + 1])
    if "--out" in args:
        out = args[args.index("--out") + 1]
    if "--frames" in args:  # тек жеке кадрлар (тексеру үшін)
        times = [float(x) for x in args[args.index("--frames") + 1].split(",")]
    else:
        times = None
    tl = json.load(open(os.path.join(BUILD, "timeline.json")))
    total = tl["total"]
    lines = tl["lines"]
    # әр жолдың көрсетілу аралығы: келесі жолдың басталуына дейін
    spans = []
    for k, l in enumerate(lines):
        s = 0.0 if k == 0 else lines[k]["start"] - (lines[k]["start"] - lines[k - 1]["end"])
        s = lines[k - 1]["end"] if k else 0.0
        e = l["end"] if k + 1 < len(lines) else total
        spans.append((s, e))
    ctx = {}
    for k, ln in enumerate(LINES):
        if ln.get("phase") == "ignite" and "t_ign" not in ctx:
            ctx["t_ign"] = lines[k]["start"]
        if ln.get("phase") == "liftoff":
            ctx["t_lift"] = lines[k]["start"] + 0.3
        if ln.get("phase") == "sep" and "t_sep" not in ctx:
            ctx["t_sep"] = lines[k]["start"] + 0.8

    build_assets()
    print("assets ok")

    def frame_at(T):
        k = 0
        for j, (s, e) in enumerate(spans):
            if s <= T < e:
                k = j; break
        else:
            k = len(spans) - 1
        ln = LINES[k]
        s, e = spans[k]
        lt = T - s
        dur = e - s
        img = Image.new("RGB", (W, H))
        scene = ln["scene"]
        if scene == "launch":
            c = dict(ctx); c["parts"] = [p + (lines[k]["start"] - s) for p in lines[k]["parts"]]
            sc_launch(img, ln, lt, dur, T, c)
        else:
            SCENES[scene](img, ln, lt, dur, T)
        img.paste(A.vignette, (0, 0), A.vignette)
        # бөлім белгісі
        if scene not in ("title", "heading", "end"):
            sec = SECTIONS[ln["section"]]
            label(img, sec, 40 + label_img(sec, 30).width / 2, 50, 1.0, 30, bg=(0, 0, 0, 150), border=(255, 200, 80, 180))
        # субтитр
        if ln.get("text"):
            sub = subtitle_img(ln["text"])
            sa = clamp(lt / 0.25)
            paste_alpha(img, sub, W / 2 - sub.width / 2, H - 50 - sub.height, sa)
        # прогресс сызығы
        ImageDraw.Draw(img).rectangle([0, H - 8, W * T / total, H], fill=(255, 196, 60))
        # сахна ауысқанда қараңғылану
        fade = 1.0
        prev_scene = LINES[k - 1]["scene"] if k else None
        if k and scene != prev_scene and not (scene == prev_scene):
            fade = min(fade, clamp(lt / 0.35))
        nxt = LINES[k + 1]["scene"] if k + 1 < len(LINES) else None
        if nxt != scene:
            fade = min(fade, clamp((e - T) / 0.35))
        if T < 0.6:
            fade = min(fade, T / 0.6)
        if fade < 1:
            img = Image.blend(Image.new("RGB", (W, H)), img, fade)
        return img

    if times:
        for T in times:
            frame_at(T).save(os.path.join(BUILD, f"frame_{T:07.2f}.png"))
        return

    t_end = total if preview is None else min(total, t_from + preview)
    n0 = int(t_from * FPS); n1 = int(t_end * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-ss", f"{t_from}", "-t", f"{t_end - t_from}", "-i", os.path.join(BUILD, "voice.wav"),
           "-ss", f"{t_from}", "-t", f"{t_end - t_from}", "-i", os.path.join(BUILD, "music.wav"),
           "-filter_complex", "[2:a]volume=0.13[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        T = n / FPS
        p.stdin.write(frame_at(T).tobytes())
        if n % 300 == 0:
            print(f"{T:6.1f}/{t_end:.1f}s", flush=True)
    p.stdin.close()
    p.wait()
    print("done", out)


if __name__ == "__main__":
    main()
