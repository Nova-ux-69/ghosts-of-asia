"""The thayé: a detailed, very tall, gaunt ghost (flat21 shading + hand-drawn detail lines).
thaye_body(reach=0)  -> RGBA full body, feet at the bottom centre. reach 0..1 lifts the right arm forward.
thaye_face()         -> RGBA close-up of the head (for scares and windows)."""
import os, sys, math
os.environ.setdefault("STYLE", "flat21")
_EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_EP, "..", "..", "toolkit"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from depth import inflate_shade
from art_v import fog_texture

SKIN = (62, 52, 50)
RIM = (150, 215, 230)          # cold moonlight rim
LIGHT = (-0.45, -0.75, 0.5)
W0, H0 = 1500, 2300
CX = 700


def _shade(fn, base, radius, size=(W0, H0), rim=RIM, rs=1.0, **kw):
    w, h = size
    m = Image.new("L", (w * 2, h * 2), 0)
    fn(ImageDraw.Draw(m), 2)
    m = m.resize((w, h), Image.LANCZOS)
    import cv2
    a = np.asarray(m, np.float32)
    rng = np.random.default_rng(int(radius * 7) % 97)
    nx = cv2.resize(rng.normal(0, 1, (h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 4
    ny = cv2.resize(rng.normal(0, 1, (h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = Image.fromarray(cv2.remap(a, xx + nx, yy + ny, cv2.INTER_LINEAR).astype(np.uint8))
    return inflate_shade(m, base, light=LIGHT, rim=rim, radius=radius, rim_strength=rs, **kw)


def _P(pts, s):
    return [(x * s, y * s) for x, y in pts]


def _texture(img, seed, k=0.35):
    a = np.asarray(img, np.float32).copy()
    t = fog_texture(img.width, img.height, seed)
    n = np.random.default_rng(seed).random((img.height, img.width)).astype(np.float32)
    a[..., :3] *= (1 - k / 2 + k * t + 0.12 * (n - 0.5))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def _head(d, s, ox=0, oy=0, sc=1.0):
    def T(pts): return [((CX + ox + (x - CX) * sc) * s, (oy + y * sc) * s) for x, y in pts]
    # long bald skull leaning forward, hollow cheeks, narrow jaw
    pts = [(CX - 105, 170), (CX - 95, 110), (CX - 60, 70), (CX, 55), (CX + 60, 70), (CX + 100, 115), (CX + 112, 190),
           (CX + 100, 290), (CX + 80, 360), (CX + 50, 430), (CX, 455), (CX - 50, 430), (CX - 82, 360), (CX - 98, 280)]
    d.polygon(T(pts), fill=255)


def _ears(d, s, ox=0, oy=0, sc=1.0):
    def T(pts): return [((CX + ox + (x - CX) * sc) * s, (oy + y * sc) * s) for x, y in pts]
    for sg in (-1, 1):
        pts = []
        for k in range(28):            # a long droopy leaf shape, widest low down, curling outward at the lobe
            u = k / 27
            y = 150 + u * 520
            wdt = 30 + 70 * math.sin(math.pi * min(1, u * 1.15)) ** 0.8
            x_out = CX + sg * (110 + 30 * u + 45 * u * u + wdt)
            pts.append((x_out, y))
        for k in range(27, -1, -1):
            u = k / 27
            y = 150 + u * 520 + 10 * math.sin(u * 9)
            x_in = CX + sg * (100 + 25 * u + 45 * u * u)
            pts.append((x_in, y))
        d.polygon(T(pts), fill=255)


def _ear_detail(dr, ox=0, oy=0, sc=1.0):
    def T(x, y): return (CX + ox + (x - CX) * sc, oy + y * sc)
    for sg in (-1, 1):   # inner fold of the ear and heavy lobe
        dr.line([T(CX + sg * 150, 200), T(CX + sg * 185, 330), T(CX + sg * 200, 480), T(CX + sg * 215, 610)], fill=(22, 16, 16, 230), width=max(2, int(9 * sc)), joint="curve")
        for k in range(5):     # wrinkles across the heavy lobe
            y = 470 + k * 38
            dr.line([T(CX + sg * (150 + k * 8), y), T(CX + sg * (225 + k * 10), y + 12)], fill=(30, 22, 22, 180), width=max(1, int(3 * sc)))
        dr.line([T(CX + sg * 130, 230), T(CX + sg * 150, 380)], fill=(120, 104, 100, 150), width=max(1, int(3 * sc)))


def _face_detail(img, ox=0, oy=0, sc=1.0, eyes=1.0, grin=1.0):
    d = ImageDraw.Draw(img)
    def T(x, y): return (CX + ox + (x - CX) * sc, oy + y * sc)
    def E(x0, y0, x1, y1): return [*T(x0, y0), *T(x1, y1)]
    # brow ridge + deep sunken sockets
    d.line([T(CX - 85, 200), T(CX - 20, 185), T(CX + 20, 185), T(CX + 85, 200)], fill=(20, 14, 14, 255), width=max(2, int(10 * sc)), joint="curve")
    for sg in (-1, 1):
        d.ellipse(E(CX + sg * 48 - 34, 205, CX + sg * 48 + 34, 265), fill=(6, 4, 4, 255))
        d.arc(E(CX + sg * 48 - 40, 262, CX + sg * 48 + 40, 300), 200, 340, fill=(30, 22, 22, 220), width=max(1, int(4 * sc)))   # eye bags
    # nose: two slits
    for sg in (-1, 1):
        d.line([T(CX + sg * 8, 285), T(CX + sg * 14, 310)], fill=(10, 6, 6, 255), width=max(2, int(6 * sc)))
    # wrinkles on the forehead
    for k in range(3):
        d.arc(E(CX - 70, 120 + k * 20, CX + 70, 160 + k * 20), 200, 340, fill=(35, 28, 28, 200), width=max(1, int(3 * sc)))
    # the grin: wide, dark, full of small teeth, two lower tusks curving up past the lip
    gw = 80 + 10 * grin
    d.chord(E(CX - gw, 315, CX + gw, 405), 0, 180, fill=(14, 6, 8, 255))
    for k in range(13):
        x = CX - gw + 12 + k * (2 * gw - 24) / 12
        d.polygon([T(x - 6, 340), T(x + 6, 340), T(x, 362)], fill=(215, 205, 175, 255))
    for sg in (-1, 1):
        d.polygon([T(CX + sg * 46, 392), T(CX + sg * 62, 392), T(CX + sg * 72, 330), T(CX + sg * 66, 300), T(CX + sg * 58, 335)], fill=(225, 215, 185, 255))
    if eyes > 0:   # tiny glowing pupils deep inside the sockets
        for sg in (-1, 1):
            x, y = T(CX + sg * 48, 238)
            r = max(3, 10 * sc)
            gl = Image.new("RGBA", (int(r * 12), int(r * 12)), (0, 0, 0, 0))
            ImageDraw.Draw(gl).ellipse([r * 5, r * 5, r * 7, r * 7], fill=(255, 210, 120, int(255 * eyes)))
            g2 = gl.filter(ImageFilter.GaussianBlur(r * 1.5))
            img.alpha_composite(g2, (int(x - r * 6), int(y - r * 6))); img.alpha_composite(g2, (int(x - r * 6), int(y - r * 6)))
            img.alpha_composite(gl, (int(x - r * 6), int(y - r * 6)))


def _tongue(d, s, ox=0, oy=0, sc=1.0, length=1.0, sway=0.0):
    def T(x, y): return ((CX + ox + (x - CX) * sc) * s, (oy + y * sc) * s)
    pts_l, pts_r = [], []
    n = 14
    for i in range(n + 1):
        u = i / n
        y = 360 + u * 640 * length
        x = CX - 6 + math.sin(u * 2.6 + sway) * 26 * u
        w = 30 * (1 - u) + 6
        pts_l.append(T(x - w, y)); pts_r.append(T(x + w, y))
    d.polygon(pts_l + pts_r[::-1], fill=255)


def thaye_body(reach=0.0, tongue=1.0, sway=0.0):
    img = Image.new("RGBA", (W0, H0), (0, 0, 0, 0))
    hr = Image.new("RGBA", (W0, H0), (0, 0, 0, 0)); hd = ImageDraw.Draw(hr)
    rng = np.random.default_rng(5)
    for k in range(26):                 # thin wet strands of hair hanging from the back of the skull
        x0 = CX + rng.uniform(-90, 90); y0 = rng.uniform(70, 160)
        L_ = rng.uniform(380, 820); bend = rng.uniform(-60, 60)
        pts = [(x0 + bend * (i / 8) ** 2 + (35 if x0 > CX else -35) * (i / 8), y0 + L_ * i / 8) for i in range(9)]
        hd.line(pts, fill=(10, 8, 8, 235), width=int(rng.uniform(3, 7)), joint="curve")
    img.alpha_composite(hr)
    def legs(d, s):
        for sg in (-1, 1):
            hx, hy = CX + sg * 55, 1180
            kx, ky = CX + sg * 85, 1680
            fx, fy = CX + sg * 70, 2150
            d.polygon(_P([(hx - 60, hy), (hx + 60, hy), (kx + 34, ky), (kx - 34, ky)], s), fill=255)
            d.polygon(_P([(kx - 34, ky), (kx + 34, ky), (fx + 18, fy - 20), (fx - 18, fy - 20)], s), fill=255)
            d.ellipse([(kx - 34) * s, (ky - 30) * s, (kx + 34) * s, (ky + 30) * s], fill=255)          # knobbly knee
            d.polygon(_P([(fx - 40, fy - 30), (fx + 20, fy - 40), (fx + sg * 130, fy + 10), (fx + sg * 120, fy + 40), (fx - 50, fy + 30)], s), fill=255)
    def torso(d, s):
        d.polygon(_P([(CX - 30, 470), (CX + 30, 470), (CX + 50, 540), (CX + 200, 580), (CX + 190, 700), (CX + 120, 900), (CX + 95, 1120),
                      (CX + 90, 1220), (CX - 90, 1220), (CX - 95, 1120), (CX - 120, 900), (CX - 190, 700), (CX - 200, 580), (CX - 50, 540)], s), fill=255)
    def arm_l(d, s):
        sx, sy = CX - 190, 600
        pts = [(sx, sy), (CX - 250, 1000), (CX - 230, 1420)]
        d.line(_P(pts, s), fill=255, width=int(40 * s), joint="curve")
        d.ellipse([(CX - 250 - 30) * s, (1000 - 30) * s, (CX - 250 + 30) * s, (1000 + 30) * s], fill=255)
    def arm_r(d, s):
        sx, sy = CX + 190, 600
        a = reach
        ex, ey = CX + 250 + 120 * a, 1000 - 320 * a
        wx, wy = CX + 230 + 380 * a, 1420 - 640 * a
        d.line(_P([(sx, sy), (ex, ey), (wx, wy)], s), fill=255, width=int(40 * s), joint="curve")
        d.ellipse([(ex - 30) * s, (ey - 30) * s, (ex + 30) * s, (ey + 30) * s], fill=255)
    def hands(d, s):
        for (wx, wy, ang) in ((CX - 230, 1420, math.pi / 2), (CX + 230 + 380 * reach, 1420 - 640 * reach, math.pi / 2 - 1.2 * reach)):
            d.ellipse([(wx - 38) * s, (wy - 30) * s, (wx + 38) * s, (wy + 40) * s], fill=255)
            for k in range(5):   # long jointed fingers with claws
                a = ang + (k - 2) * 0.22
                L = 190 + 30 * (k in (1, 2, 3))
                mx_, my_ = wx + math.cos(a) * L * 0.55, wy + math.sin(a) * L * 0.55
                tx, ty = wx + math.cos(a + 0.15) * L, wy + math.sin(a + 0.15) * L
                d.line([(wx * s, wy * s), (mx_ * s, my_ * s), (tx * s, ty * s)], fill=255, width=int(13 * s), joint="curve")
    def neck(d, s):
        d.polygon(_P([(CX - 42, 380), (CX + 42, 380), (CX + 55, 560), (CX - 55, 560)], s), fill=255)
    def rags(d, s):
        hem = [(CX + 150 - i * 300 / 12, 1480 + (70 if i % 2 else 0) + 30 * math.sin(i * 2.1)) for i in range(13)]
        d.polygon(_P([(CX - 110, 1120), (CX + 110, 1120), (CX + 150, 1480), *hem[1:-1], (CX - 150, 1480)], s), fill=255)
    def head(d, s): _head(d, s)
    def ears(d, s): _ears(d, s)
    def tng(d, s): _tongue(d, s, length=tongue, sway=sway)
    img.alpha_composite(_texture(_shade(legs, SKIN, 22), 3))
    img.alpha_composite(_texture(_shade(arm_l, SKIN, 18), 4))
    img.alpha_composite(_texture(_shade(torso, SKIN, 70), 5))
    rg = _texture(_shade(rags, (34, 28, 26), 40, rs=0.6), 6, 0.6)
    img.alpha_composite(rg)
    img.alpha_composite(_texture(_shade(neck, SKIN, 20), 7))
    img.alpha_composite(_texture(_shade(ears, (70, 58, 56), 30), 8))
    img.alpha_composite(_texture(_shade(head, SKIN, 60), 9))
    img.alpha_composite(_texture(_shade(arm_r, SKIN, 18), 10))
    img.alpha_composite(_texture(_shade(hands, (58, 48, 46), 8, rs=1.2), 11))
    img.alpha_composite(_shade(tng, (120, 92, 104), 18, rim=(230, 160, 170), rs=0.8, spec=0.4))
    d = ImageDraw.Draw(img)
    # ribs, collarbones, sunken belly, neck tendons
    for k in range(6):
        y = 650 + k * 52
        for sg in (-1, 1):
            d.arc([CX + sg * 10 - (140 - k * 8) if sg > 0 else CX - 140 + k * 8 - 10, y - 30, CX + (140 - k * 8) + 10 if sg > 0 else CX + 10, y + 40], 200 if sg < 0 else 270, 270 if sg < 0 else 340, fill=(28, 22, 22, 220), width=6)
    for sg in (-1, 1):
        d.line([(CX + sg * 20, 560), (CX + sg * 170, 590)], fill=(105, 92, 90, 200), width=5)
        d.line([(CX + sg * 18, 420), (CX + sg * 28, 550)], fill=(30, 24, 24, 220), width=5)
    d.line([(CX, 600), (CX, 1000)], fill=(30, 24, 24, 160), width=4)
    _ear_detail(d)
    _face_detail(img)
    # hunch: bend the whole figure into a slight S-curve, head forward and down
    import cv2
    a = np.asarray(img, np.float32)
    yy, xx = np.mgrid[0:H0, 0:W0].astype(np.float32)
    u = yy / H0
    dx = -38 * np.sin(np.pi * u) + 30 * np.clip(0.3 - u, 0, 1) / 0.3
    dy = -40 * np.clip(0.35 - u, 0, 1) / 0.35
    img = Image.fromarray(cv2.remap(a, xx + dx, yy + dy, cv2.INTER_LINEAR).astype(np.uint8), "RGBA")
    # rag tears
    for k in range(7):
        x = CX - 120 + k * 40
        d.line([(x, 1160), (x + 8, 1440 + (k % 3) * 30)], fill=(18, 14, 14, 200), width=4)
    return img


def thaye_face(size=1100, eyes=1.0, tongue=1.0, grin=1.0):
    """Close-up of the head and the tongue, scaled to `size` px wide."""
    global CX
    _cx = CX; CX = 550
    sc = 2.0
    w, h = 1100, 1500
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    oy = -60 * sc
    def ears(d, s): _ears(d, s, oy=oy, sc=sc)
    def head(d, s): _head(d, s, oy=oy, sc=sc)
    def tng(d, s): _tongue(d, s, oy=oy, sc=sc, length=tongue * 0.6)
    img.alpha_composite(_texture(_shade(ears, (70, 58, 56), 50, size=(w, h)), 8))
    img.alpha_composite(_texture(_shade(head, SKIN, 110, size=(w, h)), 9))
    img.alpha_composite(_shade(tng, (120, 92, 104), 30, size=(w, h), rim=(230, 160, 170), rs=0.8, spec=0.4))
    d = ImageDraw.Draw(img)
    _ear_detail(d, oy=oy, sc=sc)
    _face_detail(img, oy=oy, sc=sc, eyes=eyes, grin=grin)
    CX = _cx
    if size != w:
        img = img.resize((size, int(h * size / w)), Image.LANCZOS)
    return img


if __name__ == "__main__":
    b = thaye_body(reach=0.0)
    bg = Image.new("RGBA", b.size, (16, 18, 22, 255)); bg.alpha_composite(b)
    bg.convert("RGB").save("/tmp/thaye_body.jpg", quality=90)
    f = thaye_face()
    bg2 = Image.new("RGBA", f.size, (16, 18, 22, 255)); bg2.alpha_composite(f)
    bg2.convert("RGB").save("/tmp/thaye_face.jpg", quality=90)
    r = thaye_body(reach=1.0)
    bg3 = Image.new("RGBA", r.size, (16, 18, 22, 255)); bg3.alpha_composite(r)
    bg3.convert("RGB").save("/tmp/thaye_reach.jpg", quality=90)
