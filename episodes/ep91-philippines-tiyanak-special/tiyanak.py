"""The tiyanak: a newborn in a dirty white cloth whose face turns into a wrinkled old man's (black eyes, rows of tiny
needle teeth), and its true form, a small grey crawling thing with a huge old head and long clawed fingers.
bundle(face=0..1, eyes=0..1, grin=0..1) -> RGBA 700x760, the baby wrapped in cloth (face 0 = baby, 1 = old man)
head(size, face=1, grin=1, open_=0)     -> RGBA close-up head for jump scares
crawler(phase)                         -> RGBA true form on all fours, 1000x700, hands at the bottom."""
import os, sys, math
os.environ.setdefault("STYLE", "flat21")
_EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_EP, "..", "ep90-myanmar-thaye-special")); sys.path.insert(0, os.path.join(_EP, "..", "..", "toolkit"))
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
import thaye as TH
from art_v import fog_texture

BABY = (178, 150, 150)        # cold, bluish newborn skin
OLD = (104, 104, 92)          # grey-green old skin
CLOTH = (196, 188, 168)
RIM = (170, 210, 230)


def _sh(fn, base, r, size, rim=RIM, rs=1.0, **kw):
    return TH._shade(fn, base, r, size=size, rim=rim, rs=rs, **kw)


def _mix(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))


def _glossy_eye(img, x, y, rx, ry, k=1.0, sg=1):
    """Almond-shaped, completely black eye under a heavy drooping lid, a thin red wet rim below."""
    d = ImageDraw.Draw(img)
    pts_top, pts_bot = [], []
    for i in range(21):
        u = i / 20; xx = x - rx + 2 * rx * u
        tilt = sg * (u - 0.5) * ry * 0.5
        pts_top.append((xx, y - ry * 0.75 * math.sin(math.pi * u) ** 0.8 + tilt))
        pts_bot.append((xx, y + ry * 0.85 * math.sin(math.pi * u) ** 0.9 + tilt * 0.3))
    d.polygon(pts_top + pts_bot[::-1], fill=(150, 40, 40, int(200 * k)))
    inner = [(px, py + 3) for px, py in pts_top] + [(px, py - 6) for px, py in pts_bot[::-1]]
    d.polygon(inner, fill=(3, 2, 3, int(255 * k)))
    d.ellipse([x - rx * 0.3, y - ry * 0.35, x - rx * 0.12, y - ry * 0.15], fill=(190, 200, 210, int(170 * k)))
    d.line(pts_top, fill=(26, 20, 18, int(255 * k)), width=max(3, int(ry * 0.18)), joint="curve")      # heavy lid
    d.line([(px, py - ry * 0.35) for px, py in pts_top[3:-3]], fill=(40, 34, 30, int(200 * k)), width=max(2, int(ry * 0.08)), joint="curve")


def face_detail(img, cx, cy, s, face=1.0, eyes=1.0, grin=1.0, open_=0.0):
    """Draw the features of a head centred at (cx, cy), head radius s (px)."""
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)
    def P(x, y): return (cx + x * s, cy + y * s)
    if face > 0.05:   # wrinkles: forehead, crow's feet, deep nasolabial folds, sagging jowls
        al = int(230 * face)
        for k in range(3):
            d.arc([*P(-0.55, -0.74 + k * 0.13), *P(0.55, -0.4 + k * 0.13)], 215, 325, fill=(40, 36, 30, al), width=max(2, int(s * 0.025)))
        for sg in (-1, 1):
            for k in range(4):
                d.line([P(sg * 0.55, -0.12 + k * 0.06), P(sg * (0.75 + 0.03 * k), -0.2 + k * 0.1)], fill=(40, 36, 30, al), width=max(1, int(s * 0.018)))
            d.line([P(sg * 0.18, 0.1), P(sg * 0.38, 0.38), P(sg * 0.42, 0.62)], fill=(34, 30, 26, al), width=max(2, int(s * 0.03)), joint="curve")
            d.arc([*P(sg * 0.35 - 0.3, 0.45), *P(sg * 0.35 + 0.3, 0.95)], 0 if sg > 0 else 90, 90 if sg > 0 else 180, fill=(34, 30, 26, al), width=max(2, int(s * 0.025)))
        for k in range(18):   # liver spots + a few long wispy hairs
            x, y = rng.uniform(-0.6, 0.6), rng.uniform(-0.9, -0.3)
            r = s * rng.uniform(0.015, 0.035)
            d.ellipse([P(x, y)[0] - r, P(x, y)[1] - r, P(x, y)[0] + r, P(x, y)[1] + r], fill=(70, 66, 50, int(140 * face)))
    if face > 0.5:   # sick purple-black veins crawling from the temples and under the eyes, a wet sheen
        vk = (face - 0.5) * 2
        for k in range(14):
            sg = -1 if k % 2 else 1
            x, y = sg * rng.uniform(0.45, 0.8), rng.uniform(-0.7, 0.3)
            pts = [P(x, y)]
            for j in range(5):
                x -= sg * rng.uniform(0.03, 0.09); y += rng.uniform(-0.08, 0.1)
                pts.append(P(x, y))
            d.line(pts, fill=(58, 30, 62, int(200 * vk)), width=max(1, int(s * 0.014)), joint="curve")
    # eyes: baby = closed slits; old = huge glossy black
    for sg in (-1, 1):
        ex, ey = P(sg * 0.33, -0.12)
        if eyes < 0.5:
            d.arc([ex - s * 0.16, ey - s * 0.05, ex + s * 0.16, ey + s * 0.1], 200, 340, fill=(60, 40, 40, 255), width=max(2, int(s * 0.03)))
        else:
            rx = s * (0.14 + 0.06 * face); ry = s * (0.12 + 0.07 * face)
            d.ellipse([ex - rx * 1.5, ey - ry * 1.3, ex + rx * 1.5, ey + ry * 1.5], fill=(46, 38, 34, int(150 * face)))   # sunken socket
            _glossy_eye(img, ex, ey, rx * 1.25, ry, sg=sg)
    # nose: two dark slits
    for sg in (-1, 1):
        d.ellipse([*P(sg * 0.08 - 0.03, 0.18), *P(sg * 0.08 + 0.03, 0.24)], fill=(30, 20, 20, 255))
    # mouth: baby pout -> a wide grin of tiny needle teeth (two rows), or open screaming
    if grin < 0.2 and open_ < 0.1:
        d.chord([*P(-0.12, 0.38), *P(0.12, 0.52)], 0, 180, fill=(110, 60, 60, 255))
        return
    gw = 0.2 + 0.42 * grin + 0.1 * open_
    top, bot = 0.36 - 0.06 * grin, 0.52 + 0.12 * grin + 0.45 * open_
    d.chord([*P(-gw - 0.03, top - (bot - top) * 0.65), *P(gw + 0.03, bot + 0.04)], 0, 180, fill=(96, 22, 28, 255))
    d.chord([*P(-gw, top - (bot - top) * 0.6), *P(gw, bot)], 0, 180, fill=(14, 4, 6, 255))
    n = int(10 + 14 * grin)
    for row, (y0, y1, dy) in enumerate(((top + 0.02, top + 0.12, 1), (bot - 0.03, bot - 0.12, -1))):
        for k in range(n):
            u = (k + 0.5) / n
            x = -gw * 0.92 + u * 2 * gw * 0.92
            yy0 = y0 + (0.04 * (2 * u - 1) ** 2 if row == 0 else -0.06 * (2 * u - 1) ** 2)
            tw = s * 0.022
            d.polygon([(P(x, yy0)[0] - tw, P(x, yy0)[1]), (P(x, yy0)[0] + tw, P(x, yy0)[1]), P(x, yy0 + (y1 - y0) * (0.7 + 0.3 * rng.random()))],
                      fill=tuple(int(c * f_) for c in (222, 210, 170) for f_ in [0.8 + 0.2 * ((k * 7 + row * 3) % 5) / 4]) + (255,))
    for k in range(3):
        x0 = -gw * 0.5 + k * gw * 0.5
        d.line([P(x0, bot - 0.02), P(x0 + 0.01, bot + 0.12 + 0.08 * k)], fill=(170, 170, 140, 170), width=max(1, int(s * 0.012)))
    d.arc([*P(-gw - 0.04, top - 0.3), *P(gw + 0.04, bot + 0.04)], 10, 170, fill=(40, 30, 28, 230), width=max(2, int(s * 0.03)))


def _headshape(d, s, cx, cy, r, face):
    # newborn: round; old: bigger bulging skull, sagging cheeks, pointed chin
    pts = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        rr = r * (1 + 0.12 * face * max(0, -math.sin(a)) ** 2 + 0.06 * face * math.cos(3 * a) * (math.sin(a) > 0.3))
        yk = math.sin(a) * rr * (1.0 + 0.12 * face * (math.sin(a) > 0))
        pts.append(((cx + math.cos(a) * rr * (1 - 0.1 * face * max(0, math.sin(a)) ** 3)) * s, (cy + yk) * s))
    d.polygon(pts, fill=255)
    for sg in (-1, 1):   # small ears
        d.ellipse([(cx + sg * r * 0.98 - r * 0.14) * s, (cy - r * 0.05) * s, (cx + sg * r * 0.98 + r * 0.14) * s, (cy + r * 0.3) * s], fill=255)


def bundle(face=0.0, eyes=0.0, grin=0.0, open_=0.0):
    w, h = 700, 760
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, cy, r = 350, 262, 150
    def cloth_back(d, s):
        d.ellipse([110 * s, 90 * s, 590 * s, 470 * s], fill=255)                                   # hood behind the head
        d.polygon([(110 * s, 280 * s), (590 * s, 280 * s), (620 * s, 560 * s), (520 * s, 740 * s), (180 * s, 740 * s), (80 * s, 560 * s)], fill=255)
    img.alpha_composite(TH._texture(_sh(cloth_back, CLOTH, 60, (w, h), rs=0.6), 31, 0.18))
    skin = _mix(BABY, OLD, face)
    img.alpha_composite(TH._texture(_sh(lambda d, s: _headshape(d, s, cx, cy, r, face), skin, 70, (w, h)), 32, 0.1 + 0.25 * face))
    face_detail(img, cx, cy, r, face, eyes, grin, open_)
    def cloth_front(d, s):   # the wrap folded over the chest, up to the chin
        d.polygon([(130 * s, 380 * s), (350 * s, 340 * s), (570 * s, 380 * s), (600 * s, 560 * s), (500 * s, 730 * s), (200 * s, 730 * s), (100 * s, 560 * s)], fill=255)
    img.alpha_composite(TH._texture(_sh(cloth_front, CLOTH, 50, (w, h), rs=0.7), 33, 0.2))
    d = ImageDraw.Draw(img)
    for k in range(7):   # folds and old brown stains in the cloth
        d.line([(170 + k * 50, 420 + 10 * (k % 2)), (210 + k * 44, 700)], fill=(130, 120, 100, 150), width=4)
    rng = np.random.default_rng(3)
    stains = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(stains)
    for k in range(9):
        x, y, rr = rng.uniform(160, 540), rng.uniform(420, 700), rng.uniform(14, 40)
        sd.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=(90, 70, 50, 110))
    stains = stains.filter(ImageFilter.GaussianBlur(6))
    m = img.split()[3]; st_a = np.minimum(np.asarray(stains.split()[3]), np.asarray(m)); stains.putalpha(Image.fromarray(st_a))
    img.alpha_composite(stains)
    if face > 0.5:   # a tiny grey clawed hand pushing out of the wrap
        hx, hy = 470, 430
        hand = Image.new("RGBA", (w, h), (0, 0, 0, 0)); hd = ImageDraw.Draw(hand)
        hd.ellipse([hx - 30, hy - 24, hx + 30, hy + 24], fill=OLD + (255,))
        for k in range(4):
            a = -0.9 + k * 0.35
            hd.line([(hx, hy), (hx + math.cos(a) * 70, hy + math.sin(a) * 70), (hx + math.cos(a + 0.4) * 100, hy + math.sin(a + 0.4) * 100)], fill=OLD + (255,), width=9, joint="curve")
            hd.line([(hx + math.cos(a + 0.4) * 100, hy + math.sin(a + 0.4) * 100), (hx + math.cos(a + 0.55) * 120, hy + math.sin(a + 0.55) * 120)], fill=(30, 26, 22, 255), width=5)
        img.alpha_composite(with_a(hand, (face - 0.5) * 2))
    return img


def with_a(im, k):
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * max(0, min(1, k))).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def head(size=900, face=1.0, grin=1.0, open_=0.0, eyes=1.0):
    w = h = 1000
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, cy, r = 500, 500, 360
    hr = Image.new("RGBA", (w, h), (0, 0, 0, 0)); hd = ImageDraw.Draw(hr)
    rng = np.random.default_rng(9)
    for k in range(22):   # thin wet strands of hair stuck to the skull
        a = rng.uniform(-2.6, -0.5); L = rng.uniform(120, 380)
        x0, y0 = cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 1.05
        hd.line([(x0, y0), (x0 + math.cos(a) * L * 0.4 + rng.uniform(-40, 40), y0 + L * 0.6)], fill=(16, 14, 12, 200), width=int(rng.uniform(1, 3)))
    img.alpha_composite(_sh(lambda d, s: _headshape(d, s, cx, cy, r, face), _mix(BABY, OLD, face), 160, (w, h)))
    img = TH._texture(img, 44, 0.28)
    img.alpha_composite(hr)
    face_detail(img, cx, cy, r, face, eyes, grin, open_)
    return img.resize((size, size), Image.LANCZOS) if size != w else img


def crawler(phase=0.0):
    """True form on all fours, seen from the front-side: a huge old head, a tiny bony body, long thin arms and claws."""
    w, h = 1000, 760
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sw = math.sin(2 * math.pi * phase)
    def body(d, s):
        d.ellipse([380 * s, 330 * s, 700 * s, 520 * s], fill=255)                     # hunched little back
        d.ellipse([620 * s, 400 * s, 760 * s, 520 * s], fill=255)                     # rump
        for (sx, sy, ex, ey, fx, fy) in ((450, 450, 330 + 40 * sw, 300, 270 + 60 * sw, 740), (560, 450, 640 - 40 * sw, 290, 560 - 60 * sw, 740),
                                         (690, 470, 800 + 30 * sw, 360, 740 + 30 * sw, 740), (730, 480, 900 - 30 * sw, 380, 880 - 30 * sw, 740)):
            d.line([(sx * s, sy * s), (ex * s, ey * s), (fx * s, fy * s)], fill=255, width=int(18 * s), joint="curve")
            d.ellipse([(ex - 18) * s, (ey - 18) * s, (ex + 18) * s, (ey + 18) * s], fill=255)
    img.alpha_composite(TH._texture(_sh(body, OLD, 40, (w, h)), 51, 0.5))
    d = ImageDraw.Draw(img)
    for k in range(6):   # ribs + spine bumps
        d.arc([420 + k * 30, 360, 520 + k * 30, 470], 200, 330, fill=(40, 38, 32, 200), width=4)
        d.ellipse([480 + k * 34, 330 - 6 * math.sin(k), 492 + k * 34, 342 - 6 * math.sin(k)], fill=(140, 140, 124, 255))
    for fx in (270 + 60 * sw, 560 - 60 * sw):   # long clawed fingers spread on the ground
        for k in range(5):
            a = math.pi * (0.95 + 0.12 * (k - 2)) if fx < 450 else math.pi * (0.05 + 0.12 * (k - 2))
            a = math.pi / 2 + (k - 2) * 0.32
            x1, y1 = fx + math.cos(a + 1.2) * 70, 740 + math.sin(a) * 6
            d.line([(fx, 735), (fx + (k - 2) * 34, 748)], fill=OLD + (255,), width=10)
            d.line([(fx + (k - 2) * 34, 748), (fx + (k - 2) * 46, 756)], fill=(24, 20, 18, 255), width=6)
    hd_ = head(470, face=1.0, grin=1.0)
    img.alpha_composite(hd_, (120, 150))
    return img


if __name__ == "__main__":
    out = Image.new("RGBA", (2900, 1000), (16, 18, 22, 255))
    for i, (f, e, g) in enumerate(((0, 0, 0), (0.5, 1, 0.3), (1, 1, 1))):
        out.alpha_composite(bundle(f, e, g), (i * 720, 0))
    out.alpha_composite(head(700, 1, 1, 0.6), (2170, 0))
    out.convert("RGB").resize((1450, 500)).save("/tmp/tiy1.jpg", quality=88)
    c = Image.new("RGBA", (1000, 760), (16, 18, 22, 255)); c.alpha_composite(crawler(0.2)); c.convert("RGB").save("/tmp/tiy2.jpg")
