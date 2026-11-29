"""Ep22 Sri Lanka / Mohini - art: the world, the people and the woman in white (2.1D flat21 style).
New world: a monsoon night on an old estate road near Kurunegala - deep green-black sky with a low amber moon behind
torn clouds, the great whale-backed rock of Ethagala on the horizon, coconut palms, rows of slim grey rubber trees with
diagonal tapping cuts and little coconut-shell cups, a white kilometre post, puddles; a maroon Bajaj-style tuk-tuk
(front view: one round headlight, curved windscreen, black canvas roof with a fringe); the driver's POV through the
windscreen (handlebar, meter box, a hanging jasmine garland, the mirror) onto an old bridge with white parapets
striped black; the back seat (red tufted vinyl, rolled canvas sides, rain outside); hiding behind the closed canvas
curtain (her shadow and fingers on it); Aachchi's village house (lime-washed walls, red cement floor, a half door,
wooden window bars, a clay oil lamp on a brass stand); a village temple at dawn (white dagoba, white wall and gate,
a bo tree hung with Buddhist flags, a loudspeaker horn on a pole). Hero: Kasun (blue checked shirt, dark trousers).
Aachchi (white jacket and cloth, grey bun). Spirit: Mohini - tall, in a white sari with the end over her shoulder,
long loose wavy black hair with jasmine in it, a pale face, ember eyes, a white bundle (the baby) in her arms (no
face of the baby is ever shown; no gore)."""
import os, sys, math
os.environ["STYLE"] = "flat21"
_EP = os.path.dirname(os.path.abspath(__file__)); _TK = os.path.join(_EP, "..", "..", "toolkit")
sys.path.insert(0, _TK)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from art_v import W, H, font, text_img, with_alpha, ease, glow_sprite, add_glow, fog_texture, vignette, INTER_SB, INTER_M, LORA
from depth import inflate_shade, dof, bokeh_particles, god_rays
import demo25_myanmar as D5
from scenes_v import series_header, header_layers, pill

VIG = vignette(0.85)
VIG_H = vignette(1.05)
GR = [np.random.default_rng(i).normal(0, 5, (H, W, 1)).astype(np.float32) for i in range(6)]
FOGT = fog_texture(W + 700, H, 214)

def ss(t, a, b):
    return ease((t - a) / max(1e-3, b - a))


def inflate21(mask, base, light=(-0.55, -0.7, 0.5), rim=(255, 55, 40), radius=40, rim_strength=0.9, **_):
    """2.1D: flat colour, one clear shadow side (55%), a thin bright red edge light, darker edges."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    m = np.asarray(mask, np.float32)
    if m.max() > 1.5:
        m = m / 255.0
    inside = m > 0.5
    d = gaussian_filter(distance_transform_edt(inside).astype(np.float32), max(1.5, radius * 0.05))
    u = np.clip(d / radius, 0, 1)
    h = gaussian_filter(np.sqrt(1 - (1 - u) ** 2) * radius, max(2.0, radius * 0.04))
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array(light, np.float32); L /= np.linalg.norm(L)
    diff = np.clip((n * L).sum(2), 0, 1)
    tone = np.where(diff > 0.32, 1.0, 0.55)
    rd = np.array((0.8, -0.2), np.float32); rd /= np.linalg.norm(rd)
    rimv = (1 - n[..., 2]) ** 2.0 * np.clip(n[..., 0] * rd[0] + n[..., 1] * rd[1], 0, 1)
    rimv = gaussian_filter((rimv > 0.1).astype(np.float32), 0.8)
    ao = 0.8 + 0.2 * np.clip(d / 6.0, 0, 1)
    col = np.array(base, np.float32)[None, None] * tone[..., None] * ao[..., None]
    col += np.array(rim, np.float32)[None, None] * (rimv * rim_strength * 0.95)[..., None]
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), "RGBA")


def shade(draw_fn, size, base, radius, **kw):
    m = D5.smooth_mask(draw_fn, size)
    return inflate21(m, base, light=kw.pop("light", (-0.55, -0.7, 0.5)), rim=kw.pop("rim", (255, 55, 40)), radius=radius,
                     rim_strength=kw.pop("rim_strength", 0.9))


def to_arr(img):
    return np.asarray(img.convert("RGB")).astype(np.float32)


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def finish(img, t, vig=VIG, push=1.0, cx=W / 2, cy=H * 0.45, shake=0.0, flash=0.0, flash_col=(255, 255, 255), rotate=0.0):
    push = max(1.0, push)
    if rotate:
        img = img.rotate(rotate, resample=Image.BICUBIC, center=(cx, cy), fillcolor=(4, 1, 2, 255))
        push = max(push, 1.0 + abs(math.radians(rotate)) * 1.6)
    if push != 1.0 or shake:
        sx = shake * math.sin(t * 91) * 14; sy = shake * math.cos(t * 77) * 14
        cw, ch = W / push, H / push
        x0 = min(max(cx - cw / 2 + sx, 0), W - cw); y0 = min(max(cy - ch / 2 + sy, 0), H - ch)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    a = to_arr(img) * vig + GR[int(t * 30) % 6]
    if flash > 0:
        a = a * (1 - flash) + np.array(flash_col, np.float32) * flash
    return a


def fog(img, t, k, y0, y1, speed=18, col=(150, 50, 40), off=0):
    o = int((t * speed + off) % 700)
    f = FOGT[:, o:o + W]
    yy = np.arange(H)[:, None]
    band = np.clip(np.minimum((yy - y0) / 150, (y1 - yy) / 150), 0, 1)
    a = f * band * k
    lay = np.dstack([np.full((H, W), col[0], np.float32), np.full((H, W), col[1], np.float32),
                     np.full((H, W), col[2], np.float32), a * 255]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(lay, "RGBA"))


_GLOW = {}


def gsp(r, col=(255, 90, 70), p=1.6):
    k = (int(r), col, p)
    if k not in _GLOW:
        _GLOW[k] = glow_sprite(int(r), col, p)
    return _GLOW[k]


def glow_on(img, spr, x, y, k):
    a = to_arr(img); add_glow(a, spr, x, y, k)
    return to_img(a)


def eye(img, x, y, k, sc=1.0):
    r = max(4, 11 * sc); R = int(64 * max(sc, 0.35))
    spr = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(spr).ellipse([R - r, R - r * 0.75, R + r, R + r * 0.75], fill=(255, 40, 30, int(255 * min(1, k))))
    g = spr.filter(ImageFilter.GaussianBlur(R / 6))
    img.alpha_composite(g, (int(x - R), int(y - R))); img.alpha_composite(g, (int(x - R), int(y - R)))
    img.alpha_composite(spr, (int(x - R), int(y - R)))
    if k > 0.6:
        ImageDraw.Draw(img).ellipse([x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3], fill=(255, 230, 200, int(255 * min(1, k))))


def P_(*p, s=1):
    return [(x * s, y * s) for x, y in p]


def rot(pts, ang, cx, cy):
    c, s_ = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c) for x, y in pts]


def texmul(im, fn):
    a = np.asarray(im, np.float32).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    a[..., :3] *= fn(xx, yy)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def tint(im, mul, alpha=1.0, blur=0):
    a = np.asarray(im, np.float32).copy()
    a[..., :3] *= np.array(mul, np.float32)
    a[..., 3] *= alpha
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return out.filter(ImageFilter.GaussianBlur(blur)) if blur else out


def vgrad(top, mid, bot, ym=0.5, w=W, h=H):
    y = np.linspace(0, 1, h)[:, None]
    top, mid, bot = (np.array(c, np.float32) for c in (top, mid, bot))
    k1 = np.clip(y / ym, 0, 1); k2 = np.clip((y - ym) / (1 - ym), 0, 1)
    col = np.where(y < ym, top * (1 - k1) + mid * k1, mid * (1 - k2) + bot * k2)
    return np.broadcast_to(col[:, None, :], (h, w, 3)).astype(np.float32).copy()


class Persp:
    """One-point perspective: side (+ right), hgt (+ down from the eye), z (depth)."""
    def __init__(self, vx, vy, f):
        self.vx, self.vy, self.f = vx, vy, f

    def p(self, side, hgt, z):
        return (self.vx + side * self.f / z, self.vy + hgt * self.f / z)

    def scale_at(self, z, units, px):
        return units * self.f / z / px




def moon_sky(moon=(720, 430), r=120, top=(5, 1, 3), mid=(46, 6, 12), bot=(120, 22, 24), ym=0.45, h=H, w=W):
    a = vgrad(top, mid, bot, ym=ym, h=h, w=w)
    yy, xx = np.mgrid[0:h, 0:w]
    mx, my = moon
    dd = np.sqrt((xx - mx) ** 2 + (yy - my) ** 2)
    a += np.exp(-dd / (r * 3.2))[..., None] * np.array([150, 26, 20], np.float32) * 0.9
    disc = np.clip((r - dd) / 2.5, 0, 1)[..., None]
    mcol = np.array([232, 72, 50], np.float32) * (0.9 + 0.1 * np.clip(1 - dd / r, 0, 1))[..., None]
    a = a * (1 - disc) + mcol * disc
    r2 = np.random.default_rng(7)
    for _ in range(90):
        x, y = int(r2.uniform(0, w)), int(r2.uniform(0, h * 0.4))
        a[y:y + 2, x:x + 2] += r2.uniform(30, 90)
    return a


def weave(w, h, cell=22, seed=0):
    """Woven split-bamboo wall (2/2 twill): a brightness map 0.6..1.1."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx + yy) / cell; v = (xx - yy) / cell
    a = np.floor(u).astype(int); b = np.floor(v).astype(int)
    horiz = ((a // 2 + b // 2) % 2) == 0
    fu = u - np.floor(u); fv = v - np.floor(v)
    strip = np.where(horiz, np.sin(np.pi * fu), np.sin(np.pi * fv))
    r = np.random.default_rng(seed)
    noise = r.normal(0, 0.04, (h // 8 + 1, w // 8 + 1)).repeat(8, 0).repeat(8, 1)[:h, :w]
    return (0.62 + 0.42 * strip ** 0.6 + noise).astype(np.float32)


def light_map(w, h, x, y, r, amb=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - x) ** 2 + ((yy - y) * 1.1) ** 2)
    return (amb + np.exp(-(d / r) ** 1.4)).astype(np.float32)


def colorize(mask, col):
    lay = Image.new("RGBA", mask.size, tuple(col) + (0,)); lay.putalpha(mask)
    return lay



def put_sprite(img, spr, x, y, fx, fy, alpha=1.0):
    if alpha < 1:
        spr = with_alpha(spr, alpha)
    img.alpha_composite(spr, (int(x - fx), int(y - fy)))
    return img


def sc_spr(spr, sc):
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)





# ============================================================ palette
KSKIN = (150, 100, 72)          # Kasun
SHIRT = (52, 86, 140)           # blue checked shirt
TROUS = (30, 30, 38)
HAIR = (12, 10, 12)
ASKIN = (140, 96, 70)           # Aachchi
AWHITE = (226, 220, 206)
MSKIN = (228, 218, 206)         # Mohini: pale ivory
MSARI = (236, 232, 222)
MSARI2 = (206, 200, 188)
EMBER = (255, 120, 50)
MRIM = (255, 190, 120)          # warm edge light from the headlight
TUK = (128, 20, 28)             # maroon tuk-tuk
CANVAS = (22, 24, 22)


# ============================================================ flag + UI
_FLAG = None


def _lion(d, x0, y0, w, h, col):
    """A simple heraldic lion passant, facing the hoist, a sword raised in its right forepaw (Sri Lanka)."""
    def P(u, v):
        return (x0 + u * w, y0 + v * h)
    d.polygon([P(.30, .38), P(.62, .34), P(.78, .40), P(.86, .52), P(.80, .66), P(.86, .86), P(.78, .86), P(.70, .66), P(.52, .68),
               P(.44, .88), P(.36, .88), P(.38, .66), P(.26, .62), P(.24, .86), P(.16, .86), P(.18, .58), P(.12, .46), P(.10, .32),
               P(.18, .24), P(.26, .26)], fill=col)
    d.ellipse([P(.06, .10)[0], P(.06, .10)[1], P(.32, .42)[0], P(.32, .42)[1]], fill=col)                    # head + mane
    for k in range(5):
        d.ellipse([P(.04 + k * .05, .06)[0], P(.04 + k * .05, .06)[1], P(.12 + k * .05, .18)[0], P(.12 + k * .05, .18)[1]], fill=col)
    d.line([P(.86, .52), P(.98, .30), P(.94, .18)], fill=col, width=max(2, int(w * .035)))                     # tail
    d.line([P(.28, .40), P(.20, .30)], fill=col, width=max(2, int(w * .04)))                                   # raised paw
    d.line([P(.20, .32), P(.20, .02)], fill=col, width=max(2, int(w * .025)))                                  # sword
    d.line([P(.14, .28), P(.26, .28)], fill=col, width=max(2, int(w * .02)))


def flag_base():
    """Sri Lanka: a gold border; at the hoist a green and a saffron vertical stripe; a maroon panel with a gold lion
    holding a sword and four gold bo leaves in the corners. 1:2."""
    global _FLAG
    if _FLAG is None:
        w, h, s = 300, 150, 3
        G = (255, 190, 41, 255)
        im = Image.new("RGBA", (w * s, h * s), G); d = ImageDraw.Draw(im)
        b = 6 * s
        d.rectangle([b, b, b + 34 * s, h * s - b], fill=(0, 114, 74, 255))
        d.rectangle([b + 40 * s, b, b + 74 * s, h * s - b], fill=(255, 116, 0, 255))
        mx0 = b + 80 * s
        d.rectangle([mx0, b, w * s - b, h * s - b], fill=(141, 32, 41, 255))
        _lion(d, mx0 + 40 * s, b + 22 * s, 120 * s, 90 * s, G)
        for (cx, cy) in ((mx0 + 14 * s, b + 14 * s), (w * s - b - 14 * s, b + 14 * s), (mx0 + 14 * s, h * s - b - 14 * s), (w * s - b - 14 * s, h * s - b - 14 * s)):
            d.polygon([(cx, cy - 10 * s), (cx + 8 * s, cy), (cx, cy + 10 * s), (cx - 8 * s, cy)], fill=G)
        _FLAG = im.resize((w, h), Image.LANCZOS)
    return _FLAG


def flag_wave(t, width=230):
    fb = flag_base()
    a = np.asarray(fb, np.float32)
    h, w = a.shape[:2]
    out = np.zeros((h + 24, w, 4), np.float32)
    for x in range(w):
        ph = x / 34 - t * 5.5
        dy = int(round(7 * math.sin(ph) * (x / w + 0.15)))
        lum = 1.0 + 0.12 * math.cos(ph) - 0.06
        col = a[:, x].copy(); col[:, :3] *= lum
        out[12 + dy:12 + dy + h, x] = col
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    im2 = Image.new("RGBA", (w + 14, h + 24), (0, 0, 0, 0)); im2.alpha_composite(im, (14, 0))
    ImageDraw.Draw(im2).rectangle([0, 0, 7, h + 23], fill=(200, 190, 170, 255))
    sc = width / im2.width
    return im2.resize((width, int(im2.height * sc)), Image.LANCZOS)


def put_header(out, hdr, t, flag=True):
    for im, (x, y), al in header_layers(hdr, t):
        if al > 0.01:
            out.alpha_composite(with_alpha(im, al), (int(x), int(y)))
    if flag:
        fw = flag_wave(t, 190)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 50))


def road_ui(now, right, t, k=1.0, danger=False, label="HOME"):
    """The ticking clock: time NOW vs the temple's dawn PIRITH 04:30 + the distance HOME / to the TEMPLE (str)."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24); f3 = font(INTER_SB, 38)
    w, h = 820, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2) if danger else True
    oc = (255, 60, 40) if danger else (240, 200, 120)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(190 * k)), outline=oc + (int(220 * k),), width=3)
    cx, cy = 58, 56
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=(240, 236, 226, A), width=4)
    ang = t * 1.5
    d.line([(cx, cy), (cx + 20 * math.sin(ang), cy - 20 * math.cos(ang))], fill=(255, 80, 60, A), width=4)
    d.line([(cx, cy), (cx + 12, cy + 4)], fill=(240, 236, 226, A), width=4)
    d.text((110, 32), "NOW", font=f2, fill=(240, 210, 150, A), anchor="lm")
    d.text((110, 76), now, font=f1, fill=(248, 240, 228, A), anchor="lm")
    d.text((250, 32), "DAWN PIRITH", font=f2, fill=(240, 210, 150, A), anchor="lm")
    d.text((250, 76), "04:30", font=f3, fill=(200, 200, 190, A), anchor="lm")
    d.line([(450, 22), (450, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((490, 32), label, font=f2, fill=(240, 210, 150, A), anchor="lm")
    col = ((255, 70, 55) if (danger and blink) else (255, 240, 228)) + (A,)
    d.text((490, 76), right, font=f3, fill=col, anchor="lm")
    # a little tuk-tuk icon
    x, y = 740, 60
    d.rounded_rectangle([x - 34, y - 30, x + 34, y + 20], 14, fill=(170, 40, 40, A))
    d.rectangle([x - 26, y - 22, x + 26, y - 4], fill=(30, 30, 34, A))
    d.ellipse([x - 8, y + 2, x + 8, y + 16], fill=(255, 230, 150, A))
    for wx in (-28, 28):
        d.ellipse([x + wx - 9, y + 14, x + wx + 9, y + 32], fill=(20, 20, 20, A))
    return im


def put_ui(out, now, right, t, k=1.0, y=200, danger=False, label="HOME"):
    if k <= 0.01:
        return
    ui = road_ui(now, right, t, k, danger, label)
    out.alpha_composite(ui, (int(W / 2 - ui.width / 2), int(y)))


def big_text(img, s, x, y, k, red=False, sc=1.0):
    if k <= 0:
        return img
    f = font(INTER_SB, int(104 * sc))
    col = (255, 60, 50) if red else (250, 240, 225)
    ti = text_img(s, f, fill=col + (255,), glow=(200, 20, 20, 220) if red else (0, 0, 0, 220), pad=20)
    s2 = 0.6 + 0.4 * ease(min(1, k * 1.5))
    ti = ti.resize((max(1, int(ti.width * s2)), max(1, int(ti.height * s2))), Image.LANCZOS)
    img.alpha_composite(with_alpha(ti, min(1, k)), (int(x - ti.width / 2), int(y - ti.height / 2)))
    return img


def ember_eye(img, x, y, k, sc=1.0):
    """A small glowing ember eye: dark red outer glow, hot orange iris, a pale pin of light."""
    r = max(4, 11 * sc); R = int(64 * max(sc, 0.35))
    spr = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(spr).ellipse([R - r, R - r * 0.62, R + r, R + r * 0.62], fill=(255, 90, 30, int(255 * min(1, k))))
    g = spr.filter(ImageFilter.GaussianBlur(R / 5))
    img.alpha_composite(g, (int(x - R), int(y - R))); img.alpha_composite(g, (int(x - R), int(y - R)))
    img.alpha_composite(spr, (int(x - R), int(y - R)))
    if k > 0.5:
        ImageDraw.Draw(img).ellipse([x - r * 0.35, y - r * 0.3, x + r * 0.35, y + r * 0.3], fill=(255, 236, 190, int(255 * min(1, k))))


# ============================================================ rain + mist
_RN = {}


def rainfall(img, t, n=260, seed=0, k=1.0, area=None, speed=1.0, slant=0.18, col=(190, 200, 210), length=46, alpha=120):
    """Monsoon rain: thin slanted streaks falling fast, looping."""
    if k <= 0:
        return img
    key = (n, seed)
    if key not in _RN:
        r = np.random.default_rng(seed)
        _RN[key] = (r.uniform(0, 1, n), r.uniform(0, 1, n), r.uniform(0.6, 1.4, n))
    xs, ys, zs = _RN[key]
    x0, y0, x1, y1 = area or (0, 0, W, H)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hh = y1 - y0
    for i in range(int(n * min(1, k))):
        z = zs[i]
        y = y0 + ((ys[i] * hh + t * 1900 * speed * z) % hh)
        x = x0 + ((xs[i] * (x1 - x0) + (y - y0) * slant) % (x1 - x0))
        L = length * z
        d.line([(x, y), (x - L * slant, y - L)], fill=col + (int(alpha * z * 0.8),), width=2 if z > 1.1 else 1)
    img.alpha_composite(lay)
    return img


def mist(img, x, y, t, k, dirx=1.0, diry=-0.2, length=260, seed=0, col=(225, 230, 228)):
    if k <= 0:
        return img
    r = np.random.default_rng(seed)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ln = math.hypot(dirx, diry) + 1e-6; ux, uy = dirx / ln, diry / ln
    for i in range(26):
        u = ((i / 26) + t * 0.6) % 1.0
        u = u * min(1.0, k * 1.3)
        sp = r.uniform(-1, 1)
        px = x + ux * length * u - uy * sp * 50 * u + 10 * math.sin(t * 3 + i)
        py = y + uy * length * u + ux * sp * 50 * u
        rr = 10 + 46 * u
        a = int(150 * k * (1 - u) ** 0.8)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col + (a,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
    return img


def jasmine(d, x, y, r, col=(250, 248, 236, 255)):
    """A small five-petal jasmine flower."""
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        px, py = x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9
        d.ellipse([px - r * 0.55, py - r * 0.55, px + r * 0.55, py + r * 0.55], fill=col)
    d.ellipse([x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3], fill=(240, 210, 120, 255))


# ============================================================ Kasun (front / back view)
_KS = {}


def checks(img, box, col, step=30, seed=0):
    """Draw a checked-shirt pattern clipped to the shirt alpha inside box."""
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(int(x0), int(x1), step):
        d.line([(x, y0), (x, y1)], fill=col + (150,), width=6)
    for y in range(int(y0), int(y1), step):
        d.line([(x0, y), (x1, y)], fill=col + (150,), width=6)
    a = np.asarray(lay).copy(); m = np.asarray(img)[..., 3]
    a[..., 3] = (a[..., 3].astype(np.float32) * (m > 200)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a, "RGBA"))


def kasun(pose="stand", look=0.0, gasp=0.0, scale=1.0, phase=0.0, dark=0.0, back=False, bundle=False, wet=0.0):
    """Kasun from the front (back=True: from behind). pose: "stand", "run" (phase), "sit" (on the driver's seat, hands on
    the bar). bundle=True: he holds the white bundle against his chest. Returns (RGBA, feet_x, feet_y)."""
    q = (pose, round(look, 1), round(gasp, 1), round(scale, 2), round(phase * 12) % 12, round(dark, 1), back, bundle, round(wet, 1))
    if q in _KS:
        return _KS[q]
    w, h = 560, 980
    cx = w / 2
    ph = 2 * math.pi * q[4] / 12
    run = pose == "run"
    sw = math.sin(ph) if run else 0.0
    hy, by = 150, 236
    bob = -12 * abs(math.sin(ph)) if run else 0

    def legs(d, s):
        for sg in (-1, 1):
            up = max(0, sg * sw) * (110 if run else 0)
            d.line([((cx + sg * 34) * s, (540 + bob) * s), ((cx + sg * 40) * s, (720 - up * .7 + bob) * s), ((cx + sg * 34) * s, (880 - up + bob) * s)],
                   fill=255, width=int(58 * s), joint="curve")

    def feet(d, s):
        for sg in (-1, 1):
            y = 890 - max(0, sg * sw) * (110 if run else 0) + bob
            d.ellipse([(cx + sg * 36 - 36) * s, (y - 22) * s, (cx + sg * 36 + 38) * s, (y + 14) * s], fill=255)

    def body(d, s):
        d.polygon(P_((cx - 104, by + bob), (cx + 104, by + bob), (cx + 112, by + 170 + bob), (cx + 100, 570 + bob), (cx - 100, 570 + bob), (cx - 112, by + 170 + bob), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 84 - 38) * s, (by - 14 + bob) * s, (cx + sg * 84 + 38) * s, (by + 62 + bob) * s], fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 100, by + 30 + bob
        if bundle:
            arms[sg] = ((sx, sy), (cx + sg * 120, sy + 150), (cx - sg * 30, sy + 190))
        elif pose == "sit":
            arms[sg] = ((sx, sy), (cx + sg * 150, sy + 110), (cx + sg * 190, sy + 150))
        elif run:
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 46, sy + 110 + a * 30), (sx + sg * 26, sy + 150 - a * 90))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 22, sy + 140), (sx + sg * 18, sy + 270))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(52 * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 24) * s, (y - 22) * s, (x + 24) * s, (y + 24) * s], fill=255)

    def head(d, s):
        d.rectangle([(cx - 24) * s, (hy + 50 + bob) * s, (cx + 24) * s, (by + 10 + bob) * s], fill=255)
        d.ellipse([(cx - 58) * s, (hy - 74 + bob) * s, (cx + 58) * s, (hy + 72 + bob) * s], fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 58 - 11) * s, (hy - 4 + bob) * s, (cx + sg * 58 + 11) * s, (hy + 26 + bob) * s], fill=255)

    def hairm(d, s):
        if back:
            d.ellipse([(cx - 62) * s, (hy - 82 + bob) * s, (cx + 62) * s, (hy + 56 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 62) * s, (hy - 86 + bob) * s, (cx + 62) * s, (hy + 30 + bob) * s], 180, 360, fill=255)
            d.polygon(P_((cx - 62, hy - 28 + bob), (cx - 60, hy + 4 + bob), (cx - 40, hy - 30 + bob), (cx + 10, hy - 40 + bob), (cx + 50, hy - 30 + bob), (cx + 62, hy + 2 + bob), (cx + 62, hy - 28 + bob), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if pose != "sit":
        img.alpha_composite(shade(legs, (w, h), TROUS, 22, rim=MRIM, rim_strength=1.0))
        img.alpha_composite(shade(feet, (w, h), (60, 40, 30), 10, rim=MRIM))
    if not bundle:
        img.alpha_composite(shade(armf, (w, h), SHIRT, 22, rim=MRIM, rim_strength=1.0))
    sh = shade(body, (w, h), SHIRT, 46, rim=MRIM, rim_strength=1.0)
    checks(sh, (cx - 120, by - 20, cx + 120, 580), (160, 190, 220), 34)
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    if not back:
        d.polygon([(cx - 34, by - 6 + bob), (cx, by + 40 + bob), (cx + 34, by - 6 + bob)], fill=(40, 60, 100, 255))     # collar
        for k in range(4):
            d.ellipse([cx - 5, by + 70 + k * 100 + bob, cx + 5, by + 80 + k * 100 + bob], fill=(220, 220, 220, 255))
    img.alpha_composite(shade(head, (w, h), KSKIN, 26, rim=MRIM))
    img.alpha_composite(shade(hairm, (w, h), HAIR, 14, rim=MRIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        lk = look
        for sg in (-1, 1):
            ex_, ey_ = cx + sg * 23, hy + 10 + bob
            r_ = 11 + 4 * max(0, gasp)
            d.ellipse([ex_ - r_, ey_ - r_ * .8, ex_ + r_, ey_ + r_ * .8], fill=(240, 234, 226, 255))
            px = ex_ + (-5 if lk < 0 else (5 if lk > 0.6 else 0))
            py = ey_ - 5 * max(0, lk)
            d.ellipse([px - 5, py - 6, px + 5, py + 4], fill=(15, 10, 10, 255))
            d.line([(ex_ - 15, ey_ - 21 - 6 * max(0, gasp)), (ex_ + 15, ey_ - 19 - 3 * sg - 6 * max(0, gasp))], fill=(14, 10, 10, 255), width=6)
        d.line([(cx - 20, hy + 36 + bob), (cx + 20, hy + 36 + bob)], fill=(20, 14, 12, 255), width=5)             # moustache
        if gasp > 0.3:
            d.ellipse([cx - 12, hy + 44 + bob, cx + 12, hy + 44 + 26 * gasp + bob], fill=(50, 16, 16, 255))
        else:
            d.line([(cx - 11, hy + 50 + bob), (cx + 11, hy + 50 + bob)], fill=(80, 40, 34, 255), width=4)
    if bundle:
        bimg, bfx, bfy = baby_bundle(wiggle=0.0)
        bs = 0.62
        bb = sc_spr(bimg, bs)
        img.alpha_composite(bb, (int(cx - bb.width / 2 + 10), int(by + 120 + bob)))
        img.alpha_composite(shade(armf, (w, h), SHIRT, 22, rim=MRIM, rim_strength=1.0))
    img.alpha_composite(shade(hands, (w, h), KSKIN, 10, rim=MRIM))
    if pose == "sit":
        img = img.crop((0, 0, w, 600)); img2 = Image.new("RGBA", (w, h), (0, 0, 0, 0)); img2.alpha_composite(img); img = img2
    if wet > 0:
        img = texmul(img, lambda xx, yy: 1 - 0.18 * wet * (np.sin(xx / 9.0 + yy / 31.0) > 0.7))
    if dark > 0:
        img = tint(img, (1 - dark, 1 - dark * 0.95, 1 - dark * 0.85))
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    out = (img, cx * scale, 900 * scale)
    _KS[q] = out
    return out


def put_kasun(img, x, y, sc, pose="stand", alpha=1.0, **kw):
    spr, fx, fy = kasun(pose, **kw)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ the baby bundle
_BB = {}


def baby_bundle(wiggle=0.0, empty=False):
    """The white bundle: a swaddled shape of white cotton with a deep fold at the top where a face would be - only
    darkness inside (the baby is never shown). wiggle -1..1 shifts the top (it cries / moves)."""
    key = (round(wiggle, 1), empty)
    if key in _BB:
        return _BB[key]
    w, h = 420, 320
    wg = wiggle * 14

    def bod(d, s):
        d.ellipse([20 * s, 70 * s, 400 * s, 300 * s], fill=255)
        d.ellipse([(250 + wg) * s, 30 * s, (410 + wg) * s, 200 * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(bod, (w, h), MSARI, 60, rim=MRIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    for k in range(4):                                                  # swaddle folds
        d.arc([40 + k * 50, 80, 300 + k * 30, 320], 200, 300, fill=(170, 166, 156, 255), width=5)
    if not empty:
        hole = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(hole).ellipse([296 + wg, 76, 368 + wg, 146], fill=(8, 6, 6, 255))      # the dark fold (no face)
        img.alpha_composite(hole.filter(ImageFilter.GaussianBlur(5)))
        d = ImageDraw.Draw(img)
        d.arc([280 + wg, 58, 384 + wg, 162], 100, 340, fill=(214, 210, 200, 255), width=14)
        d.arc([276 + wg, 54, 388 + wg, 166], 120, 300, fill=(160, 156, 146, 255), width=4)
    else:
        jasmine(d, 330, 110, 16); jasmine(d, 290, 150, 13); jasmine(d, 360, 160, 12)
    _BB[key] = (img, 210, 300)
    return _BB[key]


def put_bundle(img, x, y, sc, t, cry=0.0, alpha=1.0, empty=False):
    wg = cry * math.sin(t * 9) if cry > 0 else 0.0
    spr, fx, fy = baby_bundle(round(wg * 2) / 2, empty)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ Aachchi (seated, upper body)
_GM = None


def aachchi():
    """Aachchi on a low cane chair (upper body): grey hair in a knot, a white lace-edged jacket (hatte) over a white
    cloth, a thin gold chain, a kind lined face. Returns (RGBA, x, y_bottom)."""
    global _GM
    if _GM is None:
        w, h = 520, 720
        cx, hy = 260, 200

        def body(d, s):
            d.polygon(P_((cx - 118, 360), (cx + 118, 360), (cx + 170, 720), (cx - 170, 720), s=s), fill=255)
            for sg in (-1, 1):
                d.ellipse([(cx + sg * 100 - 50) * s, 330 * s, (cx + sg * 100 + 50) * s, 420 * s], fill=255)

        def head(d, s):
            d.rectangle([(cx - 26) * s, (hy + 60) * s, (cx + 26) * s, 380 * s], fill=255)
            d.ellipse([(cx - 68) * s, (hy - 84) * s, (cx + 68) * s, (hy + 88) * s], fill=255)

        def hairm(d, s):
            d.pieslice([(cx - 74) * s, (hy - 94) * s, (cx + 74) * s, (hy + 36) * s], 180, 360, fill=255)
            d.ellipse([(cx + 30) * s, (hy - 120) * s, (cx + 110) * s, (hy - 50) * s], fill=255)       # knot at the back
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        img.alpha_composite(shade(hairm, (w, h), (176, 172, 170), 18, rim=(255, 150, 100)))
        img.alpha_composite(shade(body, (w, h), AWHITE, 50, rim=(255, 140, 80)))
        d = ImageDraw.Draw(img)
        for k in range(9):                                              # lace edge on the jacket
            d.ellipse([cx - 160 + k * 38, 540, cx - 136 + k * 38, 564], outline=(190, 180, 160, 255), width=3)
        d.polygon([(cx - 48, 366), (cx + 48, 366), (cx, 440)], fill=ASKIN + (255,))
        d.arc([cx - 50, 360, cx + 50, 452], 20, 160, fill=(220, 180, 80, 255), width=3)              # gold chain
        img.alpha_composite(shade(head, (w, h), ASKIN, 34, rim=(255, 140, 80)))
        hf = D5.smooth_mask(lambda d_, s: d_.pieslice([(cx - 72) * s, (hy - 92) * s, (cx + 72) * s, (hy + 10) * s], 180, 360, fill=255), (w, h))
        img.alpha_composite(shade(lambda d_, s: d_.pieslice([(cx - 72) * s, (hy - 92) * s, (cx + 72) * s, (hy + 10) * s], 180, 360, fill=255), (w, h), (176, 172, 170), 14, rim=(255, 150, 100)))
        d = ImageDraw.Draw(img)
        d.line([(cx, hy - 90), (cx, hy - 40)], fill=(120, 116, 116, 255), width=3)                     # parting
        for sg in (-1, 1):
            d.arc([cx + sg * 28 - 14, hy + 4, cx + sg * 28 + 14, hy + 22], 200, 340, fill=(30, 20, 16, 255), width=4)
            d.line([(cx + sg * 28 - 16, hy - 12), (cx + sg * 28 + 16, hy - 14)], fill=(150, 146, 146, 255), width=4)
            d.arc([cx + sg * 44 - 10, hy + 26, cx + sg * 44 + 10, hy + 40], 0, 180, fill=(110, 70, 50, 255), width=2)
        d.arc([cx - 24, hy + 44, cx + 24, hy + 66], 20, 160, fill=(110, 50, 44, 255), width=4)
        _GM = (img, cx, 700)
    return _GM


# ============================================================ Mohini
_MH = {}


def mohini(pose="stand", tilt=0.0, mode="still", hair_over=0.4, baby=True, reach=0.0):
    """Mohini from the front, very tall: a white sari wrapped to the ground with the end (pallu) over her left shoulder
    and hanging down her back and arm, long loose WAVY black hair to her hips with jasmine in it, a pale face, ember
    eyes. pose: "stand" (the hem touches the ground), "float" (the hem fades into mist), "fly" (leaning forward, sari and
    hair streaming back). baby=True: the white bundle cradled in both arms. reach 0..1: her right arm lifts toward us
    (empty-handed). mode: "still", "smile" (thin, too wide), "whisper". Returns (RGBA, feet_x, feet_y, [eyes], mouth)."""
    key = (pose, round(tilt / 4) * 4, mode, round(hair_over, 1), baby, round(reach, 1))
    if key in _MH:
        return _MH[key]
    w, h = 1000, 1560
    cx = 500
    hy = 250
    hem = 1450
    fly = pose == "fly"

    def hair_back(d, s):
        d.ellipse([(cx - 94) * s, (hy - 114) * s, (cx + 94) * s, (hy + 70) * s], fill=255)
        pts = [(cx - 94, hy - 10)]
        for k in range(9):                                              # wavy outer edge down to the hips
            y = hy + 40 + k * 95
            pts.append((cx - 130 - 30 * math.sin(k * 1.3) - (80 if fly else 0) * k / 8, y))
        pts += [(cx - 40, hy + 900), (cx + 40, hy + 900)]
        for k in range(8, -1, -1):
            y = hy + 40 + k * 95
            pts.append((cx + 130 + 30 * math.sin(k * 1.3 + 1) + (160 if fly else 0) * k / 8, y))
        pts.append((cx + 94, hy - 10))
        d.polygon(P_(*pts, s=s), fill=255)

    def sari(d, s):
        d.polygon(P_((cx - 104, 360), (cx + 104, 360), (cx + 92, 640), (cx + 116, 880), (cx + 170, hem), (cx - 170, hem), (cx - 116, 880), (cx - 92, 640), s=s), fill=255)

    def pallu(d, s):                                                    # the sari end over her left shoulder (viewer's right)
        ex = 120 if not fly else 260
        d.polygon(P_((cx + 20, 360), (cx + 110, 350), (cx + 150, 420), (cx + 170 + ex * 0.4, 900), (cx + 150 + ex, 1180 - (200 if fly else 0)), (cx + 60 + ex * 0.6, 1160 - (180 if fly else 0)),
                     (cx + 60, 760), (cx - 30, 560), s=s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 96, 380
        if baby:
            arms[sg] = ((sx, sy), (cx + sg * 130, 560), (cx - sg * 30, 640))
        elif sg == 1 and reach > 0.05:
            arms[sg] = ((sx, sy), (sx + 40 + 80 * reach, sy + 200 - 160 * reach), (sx + 60 + 200 * reach, sy + 380 - 320 * reach))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 30, sy + 230), (sx + sg * 22, sy + 470))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(46 * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 22) * s, (y - 20) * s, (x + 22) * s, (y + 22) * s], fill=255)
            if not baby and (sg == -1 or reach <= 0.05):              # long thin fingers hanging down
                for f in range(4):
                    d.line([(x + (f - 1.5) * 9) * s, (y + 10) * s, (x + (f - 1.5) * 12) * s, (y + 78) * s], fill=255, width=int(8 * s))
            elif sg == 1 and reach > 0.05:
                for f in range(4):
                    a = -1.0 + f * 0.22
                    d.line([(x * s, y * s), ((x + math.cos(a) * 80) * s, (y + math.sin(a) * 80) * s)], fill=255, width=int(8 * s))

    def face(d, s):
        d.rectangle([(cx - 24) * s, (hy + 60) * s, (cx + 24) * s, 380 * s], fill=255)
        d.ellipse([(cx - 62) * s, (hy - 82) * s, (cx + 62) * s, (hy + 88) * s], fill=255)

    def hair_front(d, s):
        for sg in (-1, 1):
            pts = [(cx + sg * 16, hy - 100), (cx + sg * 92, hy - 64), (cx + sg * 104, hy + 110)]
            for k in range(6):
                pts.append((cx + sg * (96 + 18 * math.sin(k * 1.6)), hy + 160 + k * 95))
            pts += [(cx + sg * 56, hy + 700)]
            for k in range(5, -1, -1):
                pts.append((cx + sg * (60 + 12 * math.sin(k * 1.6 + 1)), hy + 160 + k * 95))
            pts += [(cx + sg * 60, hy + 60), (cx + sg * 38, hy - 50)]
            d.polygon(P_(*pts, s=s), fill=255)
        if hair_over > 0:
            d.polygon(P_((cx - 34, hy - 96), (cx + 14, hy - 90), (cx - 4 + 46 * hair_over, hy + 160 * hair_over + 20), (cx - 60, hy + 210 * hair_over + 30), (cx - 66, hy - 30), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hair_back, (w, h), HAIR, 44, rim=MRIM, rim_strength=0.8))
    sa = shade(sari, (w, h), MSARI, 74, rim=MRIM, rim_strength=1.0)
    img.alpha_composite(sa)
    d = ImageDraw.Draw(img)
    fold = (196, 190, 178, 255)
    for fx in (-60, -24, 10, 44):                                      # pleats
        d.line([(cx + fx * 0.8, 900), (cx + fx * 1.4, hem - 8)], fill=fold, width=5)
    d.line([(cx - 160, hem - 40), (cx + 160, hem - 40)], fill=(200, 170, 110, 255), width=6)                  # thin gold border
    img.alpha_composite(shade(pallu, (w, h), MSARI2, 46, rim=MRIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    d.line([(cx + 110, 350), (cx + 150 + (120 if not fly else 260), 1180 - (200 if fly else 0))], fill=(200, 170, 110, 255), width=5)
    d.polygon([(cx - 40, 368), (cx + 30, 368), (cx, 450)], fill=MSKIN + (255,))
    img.alpha_composite(shade(armf, (w, h), MSKIN, 20, rim=MRIM))
    if baby:
        bimg, _, _ = baby_bundle()
        bb = sc_spr(bimg, 0.7)
        img.alpha_composite(bb, (int(cx - bb.width / 2 + 30), 440))
        img.alpha_composite(shade(lambda d_, s: [d_.line([(x * s, y * s) for x, y in arms[sg][1:]], fill=255, width=int(44 * s), joint="curve") for sg in (-1, 1)],
                                  (w, h), MSKIN, 18, rim=MRIM))
    img.alpha_composite(shade(hands, (w, h), MSKIN, 8, rim=MRIM))
    if pose in ("float", "fly"):
        a = np.asarray(img).astype(np.float32)
        yy = np.arange(h)[:, None]
        a[..., 3] *= np.clip((hem - yy) / 300, 0, 1)
        img = Image.fromarray(a.astype(np.uint8), "RGBA")
    img.alpha_composite(shade(face, (w, h), MSKIN, 34, rim=MRIM))
    d = ImageDraw.Draw(img)
    eyes = [(cx - 25, hy + 8), (cx + 25, hy + 8)]
    for ex, ey in eyes:
        d.ellipse([ex - 15, ey - 8, ex + 15, ey + 8], fill=(40, 20, 16, 255))
        d.line([(ex - 16, ey - 20), (ex + 14, ey - 22)], fill=(26, 18, 18, 255), width=3)
    lips = (120, 60, 64)
    my = hy + 52
    if mode == "whisper":
        d.ellipse([cx - 11, my - 6, cx + 11, my + 12], fill=(30, 12, 12, 255)); d.arc([cx - 14, my - 9, cx + 14, my + 15], 0, 360, fill=lips + (255,), width=4)
    elif mode == "smile":
        d.chord([cx - 40, my - 24, cx + 40, my + 12], 15, 165, fill=(24, 10, 10, 255))
        d.arc([cx - 42, my - 26, cx + 42, my + 12], 15, 165, fill=lips + (255,), width=5)
    else:
        d.line([(cx - 13, my), (cx + 13, my)], fill=lips + (255,), width=5)
    hf = shade(hair_front, (w, h), HAIR, 16, rim=MRIM, rim_strength=0.8)
    img.alpha_composite(hf)
    d = ImageDraw.Draw(img)
    for (jx, jy) in ((cx + 70, hy - 50), (cx + 86, hy - 18), (cx + 58, hy - 74), (cx + 92, hy + 14)):        # jasmine in her hair
        jasmine(d, jx, jy, 9)
    if hair_over > 0.3:
        eyes = [eyes[1]]
    mouth = (cx, my)
    pivot = (cx, hem)
    if fly:
        tilt = tilt - 14
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, center=pivot)
        a = math.radians(-tilt)

        def R(p):
            x, y = p
            return (cx + (x - cx) * math.cos(a) - (y - hem) * math.sin(a), hem + (x - cx) * math.sin(a) + (y - hem) * math.cos(a))
        eyes = [R(p) for p in eyes]; mouth = R(mouth)
    out = (img, cx, hem + 10, eyes, mouth)
    _MH[key] = out
    return out


def put_mohini(img, x, y, scale, t, pose="stand", tilt=0.0, mode="still", hair_over=0.4, baby=True, reach=0.0, eyes=1.0,
               aura=0.0, alpha=1.0, dark=0.0, blur=0, flip=False, sway=True):
    if sway and pose != "stand":
        y = y - 14 * scale * (1 + math.sin(t * 1.7))
    body, ax, ay, ee, (mx, my) = mohini(pose, tilt, mode, hair_over, baby, reach)
    g = sc_spr(body, scale)
    if flip:
        g = g.transpose(Image.FLIP_LEFT_RIGHT); ee = [(body.width - ex, ey) for ex, ey in ee]; ax = body.width - ax
    if dark > 0:
        g = tint(g, (1 - 0.8 * dark, 1 - 0.82 * dark, 1 - 0.85 * dark))
    if blur:
        g = g.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - ax * scale), int(y - ay * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(max(3, 34 * scale)))
        lay = Image.new("RGBA", g.size, (255, 120, 70, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.8)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    if eyes > 0:
        k = eyes * alpha * (0.7 + 0.3 * math.sin(t * 4) ** 2)
        for ex, ey in ee:
            ember_eye(img, gx + ex * scale, gy + ey * scale, k, max(0.18, scale * 1.1))
    return img


_MF = {}


def mohini_face(mode="still", inv=False):
    """Close-up for the jump scares / the whisper: a pale oval face framed by long wavy black hair with jasmine,
    ember eyes in dark lids; mode "still", "smile" (too wide), "scream" (a dark open mouth, no gore), "whisper".
    Face centre (450, 520)."""
    k = (mode, inv)
    if k in _MF:
        return _MF[k]
    w, h = 900, 1100
    cx, cy = 450, 520

    def hairb(d, s):
        d.ellipse([(cx - 300) * s, (cy - 400) * s, (cx + 300) * s, (cy + 200) * s], fill=255)
        pts = [(cx - 300, cy - 100)]
        for k_ in range(6):
            pts.append((cx - 330 - 50 * math.sin(k_ * 1.4), cy + k_ * 110))
        pts += [(cx - 360, h), (cx + 360, h)]
        for k_ in range(5, -1, -1):
            pts.append((cx + 330 + 50 * math.sin(k_ * 1.4 + 1), cy + k_ * 110))
        pts.append((cx + 300, cy - 100))
        d.polygon(P_(*pts, s=s), fill=255)

    def facef(d, s):
        d.ellipse([(cx - 215) * s, (cy - 300) * s, (cx + 215) * s, (cy + 290) * s], fill=255)
        d.polygon(P_((cx - 90, cy + 220), (cx + 90, cy + 220), (cx + 120, h), (cx - 120, h), s=s), fill=255)

    def hairf(d, s):
        for sg in (-1, 1):
            pts = [(cx + sg * 10, cy - 330), (cx + sg * 250, cy - 230), (cx + sg * 268, cy + 100)]
            for k_ in range(4):
                pts.append((cx + sg * (250 + 30 * math.sin(k_ * 1.7)), cy + 200 + k_ * 100))
            pts += [(cx + sg * 170, h)]
            for k_ in range(3, -1, -1):
                pts.append((cx + sg * (180 + 20 * math.sin(k_ * 1.7 + 1)), cy + 200 + k_ * 100))
            pts += [(cx + sg * 140, cy - 160), (cx + sg * 30, cy - 250)]
            d.polygon(P_(*pts, s=s), fill=255)
        d.polygon(P_((cx - 60, cy - 320), (cx - 10, cy - 300), (cx - 90, cy + 60), (cx - 150, cy + 300), (cx - 175, cy + 200), (cx - 130, cy - 120), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hairb, (w, h), HAIR, 60, rim=MRIM, rim_strength=0.7))
    img.alpha_composite(shade(facef, (w, h), MSKIN, 150, rim=MRIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 260, h), (cx - 100, cy + 300), (cx, h)], fill=MSARI + (255,))
    d.polygon([(cx + 260, h), (cx + 100, cy + 300), (cx + 10, h)], fill=MSARI2 + (255,))
    d.line([(cx - 260, h), (cx - 100, cy + 300)], fill=(200, 170, 110, 255), width=8)
    eyes = [(cx - 100, cy - 30), (cx + 100, cy - 30)]
    for ex, ey in eyes:
        d.polygon([(ex - 70, ey + 4), (ex - 20, ey - 30), (ex + 40, ey - 24), (ex + 72, ey + 2), (ex + 20, ey + 26), (ex - 40, ey + 22)], fill=(40, 14, 12, 255))
        d.line([(ex - 74, ey + 2), (ex - 20, ey - 32), (ex + 40, ey - 26), (ex + 76, ey)], fill=(18, 10, 10, 255), width=8)
        d.line([(ex - 64, ey - 78), (ex + 60, ey - 86)], fill=(30, 20, 20, 255), width=9)
        d.arc([ex - 60, ey + 10, ex + 60, ey + 60], 20, 160, fill=(170, 150, 140, 255), width=5)                # tired shadows
    d.line([(cx + 6, cy + 30), (cx - 8, cy + 90), (cx + 12, cy + 96)], fill=(170, 156, 146, 255), width=5)
    lips = (120, 50, 54)
    my = cy + 170
    if mode == "scream":
        d.ellipse([cx - 80, my - 50, cx + 80, my + 130], fill=(16, 6, 6, 255), outline=lips + (255,), width=10)
    elif mode == "smile":
        d.chord([cx - 170, my - 70, cx + 170, my + 30], 15, 165, fill=(18, 8, 8, 255))
        d.arc([cx - 172, my - 72, cx + 172, my + 32], 12, 168, fill=lips + (255,), width=10)
        for k_ in range(12):
            x = cx - 130 + k_ * 24
            d.rectangle([x - 9, my - 6, x + 9, my + 8], fill=(236, 230, 214, 255))
    elif mode == "whisper":
        d.ellipse([cx - 34, my - 14, cx + 34, my + 26], fill=(26, 10, 10, 255), outline=lips + (255,), width=9)
    else:
        d.polygon([(cx - 56, my), (cx, my - 12), (cx + 56, my), (cx, my + 22)], fill=lips + (255,))
    img.alpha_composite(shade(hairf, (w, h), HAIR, 30, rim=MRIM, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    for (jx, jy) in ((cx + 230, cy - 230), (cx + 262, cy - 170), (cx + 200, cy - 280), (cx + 270, cy - 100), (cx + 236, cy - 130)):
        jasmine(d, jx, jy, 22)
    if inv:
        img = img.rotate(180, resample=Image.BICUBIC, center=(cx, cy))
        eyes = [(2 * cx - x, 2 * cy - y) for x, y in eyes]
        my = 2 * cy - my
    _MF[k] = (img, eyes, (cx, my))
    return _MF[k]


def put_mface(img, x, y, scale, t, mode="still", tilt=0.0, aura=0.7, alpha=1.0, inv=False, eyes=1.0):
    fimg, ee, _m = mohini_face(mode, inv)
    cxf, cyf = 450, 520
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (255, 90, 50, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    a = math.radians(-tilt)

    def R(px, py):
        dx, dy = px - cxf, py - cyf
        return gx + (cxf + dx * math.cos(a) - dy * math.sin(a)) * scale, gy + (cyf + dx * math.sin(a) + dy * math.cos(a)) * scale
    if eyes > 0:
        k = eyes * alpha * (0.75 + 0.25 * math.sin(t * 6) ** 2)
        for ex, ey in ee:
            X, Y = R(ex, ey)
            ember_eye(img, X, Y, k, scale * 3.2)
    return img


def mface_full(t, t0, mode="scream", inv=False, scale=1.25, y=880, bg=(6, 4, 4), tilt=0.0, x=540):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_mface(img, x, y + 120 * ss(t, t0, t0 + 0.15) * (1 if not inv else -1), scale, t, mode=mode, aura=0.9, inv=inv, tilt=tilt)


# ============================================================ the tuk-tuk (front view)
_TT = {}


def tuktuk(light=1.0):
    """A maroon three-wheeler from the front: a narrow curved cowl over the single front wheel with one round
    headlight, chrome trim, a wide curved windscreen, a black canvas roof with a red-and-gold fringe, the two rear
    wheels at the sides. The windscreen area is transparent (self-drawn people go behind it). Returns (RGBA, fx, fy,
    windscreen_box, headlight_xy). Size 640x760, ground at y=740."""
    key = round(light, 1)
    if key in _TT:
        return _TT[key]
    w, h = 640, 760
    cx = 320

    def roof(d, s):
        d.rounded_rectangle([40 * s, 20 * s, 600 * s, 150 * s], int(60 * s), fill=255)
        for x in (60, 580):
            d.rectangle([(x - 14) * s, 120 * s, (x + 14) * s, 560 * s], fill=255)

    def body(d, s):
        d.polygon(P_((70, 420), (570, 420), (600, 600), (520, 640), (120, 640), (40, 600), s=s), fill=255)

    def cowl(d, s):
        d.polygon(P_((cx - 120, 380), (cx + 120, 380), (cx + 90, 600), (cx + 56, 690), (cx - 56, 690), (cx - 90, 600), s=s), fill=255)

    def wheels(d, s):
        for x in (60, 580):
            d.rounded_rectangle([(x - 34) * s, 560 * s, (x + 34) * s, 740 * s], int(26 * s), fill=255)
        d.rounded_rectangle([(cx - 30) * s, 640 * s, (cx + 30) * s, 745 * s], int(22 * s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(wheels, (w, h), (16, 16, 18), 16))
    img.alpha_composite(shade(body, (w, h), (96, 14, 22), 40, rim=(255, 120, 60)))
    img.alpha_composite(shade(roof, (w, h), CANVAS, 30, rim=(255, 120, 60), rim_strength=0.8))
    d = ImageDraw.Draw(img)
    for k in range(22):                                                 # fringe
        x = 54 + k * 25
        d.line([(x, 148), (x, 176)], fill=(200, 30, 40, 255), width=6)
        d.ellipse([x - 5, 172, x + 5, 182], fill=(230, 180, 70, 255))
    img.alpha_composite(shade(cowl, (w, h), TUK, 50, rim=(255, 140, 80)))
    d = ImageDraw.Draw(img)
    d.line([(cx - 120, 384), (cx + 120, 384)], fill=(200, 200, 205, 255), width=8)                      # chrome trim
    d.line([(cx, 390), (cx, 690)], fill=(170, 30, 36, 255), width=6)
    hx, hy = cx, 470
    d.ellipse([hx - 46, hy - 46, hx + 46, hy + 46], fill=(190, 190, 196, 255))
    lc = (int(120 + 135 * light), int(110 + 125 * light), int(70 + 110 * light))
    d.ellipse([hx - 34, hy - 34, hx + 34, hy + 34], fill=lc + (255,))
    for sg in (-1, 1):
        d.ellipse([cx + sg * 90 - 14, 420, cx + sg * 90 + 14, 448], fill=(255, 150, 40, 255))           # indicators
    d.rectangle([cx - 60, 560, cx + 60, 600], fill=(240, 236, 220, 255))                                # number plate
    d.text((cx, 580), "WP  KA-2214", font=font(INTER_SB, 22), fill=(20, 20, 20, 255), anchor="mm")
    d.line([(60, 400), (cx - 120, 400)], fill=(30, 30, 30, 255), width=10)                              # handlebar ends
    d.line([(cx + 120, 400), (580, 400)], fill=(30, 30, 30, 255), width=10)
    # windscreen: transparent glass with a thin frame
    ws = (78, 180, 562, 392)
    d.rectangle(ws, outline=(40, 40, 44, 255), width=8)
    _TT[key] = (img, cx, 740, ws, (hx, hy))
    return _TT[key]


def put_tuktuk(img, x, y, sc, t, light=1.0, inside=None, alpha=1.0, beam=0.0):
    """inside: callables f(lay, t) drawing onto a (640x760) layer behind the windscreen (driver, passenger)."""
    spr, fx, fy, ws, (hx, hy) = tuktuk(light)
    lay = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = ws
    ImageDraw.Draw(lay).rectangle([x0, y0, x1, y1], fill=(8, 10, 12, 255))
    for fn in (inside or []):
        lay = fn(lay, t) or lay
    m = Image.new("L", spr.size, 0); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)
    a = np.asarray(lay).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(m) / 255).astype(np.uint8)
    lay = Image.fromarray(a, "RGBA")
    gl = ImageDraw.Draw(lay)
    gl.polygon([(x0 + 20, y0 + 10), (x0 + 120, y0 + 10), (x0 + 40, y1 - 10), (x0 + 10, y1 - 10)], fill=(200, 210, 220, 40))   # glass glint
    lay.alpha_composite(spr)
    g = sc_spr(lay, sc)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - fx * sc), int(y - fy * sc)
    if beam > 0:
        img = glow_on(img, gsp(max(30, int(260 * sc)), (255, 220, 150)), gx + hx * sc, gy + hy * sc, beam * alpha)
    img.alpha_composite(g, (gx, gy))
    if light > 0.3:
        img = glow_on(img, gsp(max(16, int(70 * sc)), (255, 236, 180)), gx + hx * sc, gy + hy * sc, light * alpha)
    return img


# ============================================================ world pieces
def rubber_tree(d, s, x, by, h, wd, seed, canopy=True):
    """A slim rubber tree: a straight pale trunk, a dark canopy at the top."""
    r = np.random.default_rng(seed)
    lean = r.uniform(-0.04, 0.04) * h
    d.polygon(P_((x - wd / 2, by), (x + wd / 2, by), (x + wd * 0.35 + lean, by - h), (x - wd * 0.35 + lean, by - h), s=s), fill=255)
    if canopy:
        for k in range(7):
            cx_ = x + lean + r.uniform(-1.6, 1.6) * wd * 3
            cy_ = by - h - r.uniform(-0.05, 0.25) * h
            rr = r.uniform(1.6, 2.8) * wd * 2
            d.ellipse([(cx_ - rr) * s, (cy_ - rr * 0.7) * s, (cx_ + rr) * s, (cy_ + rr * 0.7) * s], fill=255)


def coconut(d, s, x, by, h, seed, lean=0.1):
    r = np.random.default_rng(seed)
    tx, ty = x + lean * h, by - h
    for k in range(10):
        u0, u1 = k / 10, (k + 1) / 10
        d.line([((x + lean * h * u0 ** 1.4) * s, (by - h * u0) * s), ((x + lean * h * u1 ** 1.4) * s, (by - h * u1) * s)], fill=255, width=int(max(2, h * 0.03) * s))
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.38 + r.uniform(-0.1, 0.1)
        L = h * r.uniform(0.32, 0.45)
        pts = []
        for j in range(8):
            u = j / 7
            px = tx + math.cos(a) * L * u
            py = ty + math.sin(a) * L * u + (u ** 2) * L * 0.6
            pts.append((px * s, py * s))
        d.line(pts, fill=255, width=int(max(2, h * 0.035) * s), joint="curve")
        for j in range(1, 8):
            px, py = pts[j][0] / s, pts[j][1] / s
            d.line([(px * s, py * s), ((px + math.cos(a + 1.2) * L * 0.12) * s, (py + L * 0.14) * s)], fill=255, width=int(max(1, h * 0.012) * s))
            d.line([(px * s, py * s), ((px + math.cos(a - 1.2) * L * 0.12) * s, (py + L * 0.14) * s)], fill=255, width=int(max(1, h * 0.012) * s))


class Road:
    """The old estate road near Kurunegala at night: deep green-black sky, a low amber moon in torn clouds, the
    whale-backed Ethagala rock on the horizon with coconut palms, paddy strips, then the wet road running straight
    away between rows of slim rubber trees (tapping cuts, coconut-shell cups), a white kilometre post. at(u, side) ->
    road position. bridge=u_b draws the old bridge's white-and-black parapets starting at depth u_b."""
    VX, VY = 540, 990

    def __init__(self):
        r = np.random.default_rng(401)
        a = vgrad((2, 6, 8), (8, 20, 20), (44, 40, 26), ym=0.5)
        yy, xx = np.mgrid[0:H, 0:W]
        mx, my, mr = 770, 640, 64
        dd = np.sqrt((xx - mx) ** 2 + (yy - my) ** 2)
        a += np.exp(-dd / 260)[..., None] * np.array([150, 90, 30], np.float32) * 0.8
        disc = np.clip((mr - dd) / 2.5, 0, 1)[..., None]
        a = a * (1 - disc) + np.array([250, 196, 110], np.float32) * disc
        self.sky = to_img(a)
        cl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
        for k in range(14):
            cx_, cy_ = r.uniform(-100, W + 100), r.uniform(380, 900)
            cd.ellipse([cx_ - r.uniform(160, 320), cy_ - 26, cx_ + r.uniform(160, 320), cy_ + 26], fill=(10, 16, 16, int(r.uniform(150, 230))))
        self.clouds = cl.filter(ImageFilter.GaussianBlur(6))
        far = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(far)
        fd.ellipse([-60, 790, 760, 1180], fill=255)                     # Ethagala: a long whale-back rock
        fd.ellipse([520, 880, 900, 1100], fill=255)
        fd.rectangle([-100, 990, W + 100, 1010], fill=255)
        self.rock = colorize(far, (12, 20, 18))
        rd = ImageDraw.Draw(self.rock)
        rd.arc([-60, 790, 760, 1180], 200, 300, fill=(70, 60, 40, 255), width=4)
        palms = D5.smooth_mask(lambda d, s: [coconut(d, s, x, 1000, hh, i, ln) for i, (x, hh, ln) in
                                             enumerate([(80, 210, .12), (300, 170, -.1), (820, 240, .08), (960, 190, -.15), (1040, 220, .05)])], (W, H))
        self.palms = colorize(palms, (8, 14, 12))
        self.paddy = to_img(vgrad((16, 26, 18), (16, 26, 18), (22, 34, 22), ym=0.01, h=H))
        pa = np.asarray(self.paddy).copy(); pa[:1000, :, 3] = 0; pa[1060:, :, 3] = 0
        self.paddy = Image.fromarray(pa, "RGBA")
        # road
        rdl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(rdl)
        d.polygon([(-400, H), (W + 400, H), (self.VX + 30, self.VY + 6), (self.VX - 30, self.VY + 6)], fill=(20, 30, 20, 255))   # verge
        d.polygon([(-40, H), (W + 40, H), (self.VX + 14, self.VY + 6), (self.VX - 14, self.VY + 6)], fill=(28, 28, 30, 255))   # tarmac
        for i in range(14):
            z0 = 1 + i * 1.0; z1 = z0 + 0.45
            y0, y1 = self.VY + 900 / z0, self.VY + 900 / z1
            ww0, ww1 = 10 / z0, 10 / z1
            d.polygon([(self.VX - ww0, y0), (self.VX + ww0, y0), (self.VX + ww1, y1), (self.VX - ww1, y1)], fill=(170, 166, 150, 160))
        # moon road reflection on the wet tarmac
        refl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rfd = ImageDraw.Draw(refl)
        for k in range(30):
            y = self.VY + 20 + k * k * 1.0
            rfd.line([(770 - 160 * (y - self.VY) / 900 - 40, y), (770 - 160 * (y - self.VY) / 900 + 40 + k, y)], fill=(250, 180, 90, int(70 * (1 - k / 30))), width=3)
        rdl.alpha_composite(refl.filter(ImageFilter.GaussianBlur(3)))
        self.road = rdl
        # rubber trees, far and near
        far_t, near_t = [], []
        for i, z in enumerate(np.arange(1.25, 14.0, 0.85)):
            for sg in (-1, 1):
                side = sg * (1.35 + 0.1 * np.sin(i * 2.1 + sg))
                x = self.VX + side * 560 / z
                by = self.VY + 900 / z
                tr = (x, by, 2000 / z, 46 / z, i * 2 + (sg > 0))
                (near_t if z < 3.2 else far_t).append((z, tr))
        far_t.sort(key=lambda v: -v[0]); near_t.sort(key=lambda v: -v[0])
        self.far_trees = self._trees(far_t, 1.5)
        self.near_trees = self._trees(near_t, 0)
        # white kilometre post (right, near)
        kp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        x, y, s_ = self.at(0.86, 1.08)
        kp.alpha_composite(shade(lambda d_, s: d_.rounded_rectangle([(x - 40 * s_ * 1.2) * s, (y - 150 * s_ * 1.2) * s, (x + 40 * s_ * 1.2) * s, y * s], int(20 * s_ * s), fill=255),
                                 (W, H), (214, 210, 196), 14, rim=(255, 140, 80)))
        kd = ImageDraw.Draw(kp)
        kd.text((x, y - 120 * s_), "12", font=font(INTER_SB, max(10, int(44 * s_))), fill=(20, 20, 20, 255), anchor="mm")
        self.kpost = kp
        gr = D5.smooth_mask(lambda d, s: [d.polygon(P_((x0, H), (x0 + r.uniform(-60, 60), H - r.uniform(180, 420)), (x0 + 24, H), s=s), fill=255)
                                          for x0 in list(np.arange(-40, 260, 22)) + list(np.arange(820, 1120, 22))], (W, H))
        self.grass = dof(colorize(gr, (8, 14, 10)), 7)

    def _trees(self, lst, blur):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for z, (x, by, h, wd, seed) in lst:
            m = D5.smooth_mask(lambda d, s: rubber_tree(d, s, x, by, h, wd, seed, canopy=False), (W, H))
            k = max(0.22, 1.0 - (z - 1) / 13)
            tr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            col = tuple(int(c * k) for c in (84, 86, 76))
            tr.alpha_composite(inflate21(m, col, radius=max(3, wd * 0.5), rim=(255, 150, 80), rim_strength=0.6))
            td = ImageDraw.Draw(tr)
            for j in range(3):                                           # bark patches
                yj = by - h * (0.15 + 0.22 * j)
                td.ellipse([x - wd * 0.3, yj, x + wd * 0.1, yj + wd * 0.8], fill=tuple(int(c * k) for c in (60, 62, 54)) + (255,))
            yc = by - 0.32 * h
            td.line([(x - wd * 0.42, yc), (x + wd * 0.42, yc - wd * 0.6)], fill=(20, 18, 14, 255), width=max(1, int(wd * 0.09)))   # tapping cut
            td.ellipse([x - wd * 0.2, yc + wd * 0.05, x + wd * 0.2, yc + wd * 0.3], fill=tuple(int(c * k) for c in (120, 86, 50)) + (255,))   # cup
            can = D5.smooth_mask(lambda d, s: rubber_tree(d, s, x, by, h, wd, seed), (W, H))
            cm = np.clip(np.asarray(can, np.float32) - np.asarray(m, np.float32), 0, 255)
            yy = np.arange(H)[:, None]
            cm = cm * (yy < by - h * 0.6)
            tr.alpha_composite(colorize(Image.fromarray(cm.astype(np.uint8)), tuple(int(c * k) for c in (10, 20, 14))))
            lay.alpha_composite(tr)
        return dof(lay, blur) if blur else lay

    def at(self, u, side=0.0):
        z = 1 + (1 - u) * 12
        return self.VX + side * 560 / z, self.VY + 900 / z, 1.6 / z

    def parapets(self, img, ub):
        """The old bridge: low white parapets with black stripes on both road edges, from depth ub for 5 units."""
        d = ImageDraw.Draw(img)
        z0 = 1 + (1 - ub) * 12
        for sg in (-1, 1):
            zs = np.linspace(z0 + 5, max(1.05, z0), 16)
            for za, zb in zip(zs[:-1], zs[1:]):
                xa, xb = self.VX + sg * 600 / za, self.VX + sg * 600 / zb
                ya, yb = self.VY + 900 / za, self.VY + 900 / zb
                ha, hb = 320 / za, 320 / zb
                k = int((za * 2)) % 2
                col = (220, 216, 204, 255) if k else (20, 20, 22, 255)
                d.polygon([(xa, ya), (xb, yb), (xb, yb - hb), (xa, ya - ha)], fill=col)
                d.line([(xa, ya - ha), (xb, yb - hb)], fill=(240, 236, 226, 255), width=max(1, int(30 / zb)))
        return img

    def frame(self, t, mid=None, front=None, rain=0.4, bridge=None, head=0.0, amb=1.0, dawn=0.0, post=True):
        img = self.sky.copy()
        img.alpha_composite(self.clouds, (int((t * 6) % 60) - 30, 0))
        img.alpha_composite(self.rock)
        img.alpha_composite(self.palms)
        img.alpha_composite(self.paddy)
        fog(img, t, 0.35, 930, 1060, speed=14, col=(60, 70, 60))
        img.alpha_composite(self.road)
        if bridge is not None:
            img = self.parapets(img, bridge)
        img.alpha_composite(self.far_trees)
        fog(img, t, 0.25, 980, 1250, speed=20, col=(50, 60, 54), off=200)
        for fn in (mid or []):
            img = fn(img, t) or img
        img.alpha_composite(self.near_trees)
        if post:
            img.alpha_composite(self.kpost)
        img.alpha_composite(self.grass)
        for fn in (front or []):
            img = fn(img, t) or img
        if head > 0 or amb != 1.0 or dawn > 0:
            a = to_arr(img)
            if head > 0:                                                 # the tuk-tuk's headlight cone from the camera
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                wcone = 120 + 0.55 * np.clip(yy - 800, 0, None)
                cone = np.exp(-((xx - 540) / wcone) ** 2) * np.clip((yy - 640) / 260, 0, 1) * np.exp(-np.clip(900 - yy, 0, None) / 300)
                a = a * (amb + head * 1.6 * cone[..., None] * np.array([1.0, 0.92, 0.7], np.float32))
            else:
                a = a * amb
            if dawn > 0:
                a = a * (1 - dawn) + (a * 1.5 + np.array([40, 20, 30], np.float32)) * dawn
            img = to_img(a)
        rainfall(img, t, 320, seed=3, k=rain, speed=1.0)
        return img


_RD = None


def road():
    global _RD
    if _RD is None:
        _RD = Road()
    return _RD


class Cab:
    """The driver's POV from inside the tuk-tuk: the black canvas roof edge with its red-and-gold fringe at the top,
    curved black pillars, a hanging jasmine garland that swings, the round mirror top-left (an inset of the back seat),
    the maroon dash, the handlebar with grips and the meter box (red digits) at the bottom, rain drops on the glass.
    Through the windscreen: the Road scene lit by the headlight."""
    def __init__(self):
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        d.rectangle([0, 0, W, 170], fill=(10, 10, 10, 255))
        d.polygon([(0, 0), (130, 0), (100, 600), (70, 1560), (0, 1560)], fill=(8, 8, 8, 255))
        d.polygon([(W, 0), (W - 130, 0), (W - 100, 600), (W - 70, 1560), (W, 1560)], fill=(8, 8, 8, 255))
        for k in range(40):
            x = 10 + k * 27
            d.line([(x, 170), (x, 206)], fill=(190, 30, 40, 255), width=7)
            d.ellipse([x - 6, 202, x + 6, 214], fill=(230, 180, 70, 255))
        dash = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def dsh(d_, s):
            d_.polygon(P_((0, 1520), (W, 1520), (W, H), (0, H), s=s), fill=255)
            d_.rounded_rectangle([430 * s, 1500 * s, 650 * s, 1640 * s], int(18 * s), fill=255)
        dash.alpha_composite(shade(dsh, (W, H), (70, 10, 16), 60, rim=(255, 120, 60)))

        def bar(d_, s):
            d_.line([(-20 * s, 1700 * s), (300 * s, 1640 * s), (540 * s, 1625 * s), (780 * s, 1640 * s), (1100 * s, 1700 * s)], fill=255, width=int(36 * s), joint="curve")
        dash.alpha_composite(shade(bar, (W, H), (150, 150, 158), 16, rim=(255, 200, 150)))
        dd = ImageDraw.Draw(dash)
        for x0, x1 in ((-20, 170), (910, 1100)):
            dd.rounded_rectangle([x0, 1660, x1, 1740], 30, fill=(20, 20, 22, 255))
        dd.rounded_rectangle([450, 1520, 630, 1600], 10, fill=(10, 10, 10, 255))
        self.meter_box = (450, 1520, 630, 1600)
        fr.alpha_composite(dash)
        self.frame_img = fr
        self.mirror = (195, 360, 120)
        self.drops = [(np.random.default_rng(5).uniform(140, 940), np.random.default_rng(i).uniform(240, 1480), np.random.default_rng(i + 50).uniform(4, 11)) for i in range(70)]

    def frame(self, t, ahead, mirror=None, meter="12.4", light=1.0, garland=1.0, rain=0.6, mirror_on=True):
        img = ahead.copy()
        # drops on the glass
        d = ImageDraw.Draw(img)
        r = np.random.default_rng(9)
        for i in range(int(70 * rain)):
            x = r.uniform(140, 940); y = (r.uniform(240, 1480) + t * r.uniform(5, 40)) % 1240 + 240
            rr = r.uniform(4, 11)
            rr *= 0.7
            d.ellipse([x - rr, y - rr * 1.3, x + rr, y + rr * 1.3], fill=(170, 180, 180, 28))
            d.ellipse([x - rr * 0.35, y - rr * 0.8, x, y - rr * 0.3], fill=(255, 255, 255, 45))
        img.alpha_composite(self.frame_img)
        d = ImageDraw.Draw(img)
        mx0, my0, mx1, my1 = self.meter_box
        if light > 0.2:
            d.text(((mx0 + mx1) / 2, (my0 + my1) / 2), meter, font=font(INTER_SB, 50), fill=(255, 50, 40, 255), anchor="mm")
        # the swinging jasmine garland
        sw = 0.25 * math.sin(t * 2.3) * garland
        ax, ay = 905, 330
        pts = []
        for k in range(9):
            u = k / 8
            ang = sw * u
            pts.append((ax + math.sin(ang) * 200 * u, ay + 200 * u))
        for k, (x, y) in enumerate(pts):
            jasmine(d, x - 26 + 52 * (k % 2), y, 12)
        d.line([(ax, 200), (ax, ay)], fill=(60, 120, 60, 255), width=3)
        jasmine(d, pts[-1][0], pts[-1][1] + 20, 16, col=(230, 60, 60, 255))
        if not mirror_on:
            return img
        # mirror with the back-seat inset
        cx, cy, rr = self.mirror
        d.line([(cx + 60, 170), (cx + 20, cy - rr)], fill=(30, 30, 30, 255), width=10)
        ins = Image.new("RGBA", (2 * rr, 2 * rr), (14, 10, 10, 255))
        if mirror is not None:
            ins = mirror.resize((2 * rr, 2 * rr)) if mirror.size != (2 * rr, 2 * rr) else mirror
        m = Image.new("L", (2 * rr, 2 * rr), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * rr - 1, 2 * rr - 1], fill=255)
        ins = ins.copy(); ins.putalpha(m)
        d.ellipse([cx - rr - 12, cy - rr - 12, cx + rr + 12, cy + rr + 12], fill=(24, 24, 26, 255))
        img.alpha_composite(ins, (cx - rr, cy - rr))
        d = ImageDraw.Draw(img)
        d.arc([cx - rr + 10, cy - rr + 10, cx + rr - 10, cy + rr - 10], 200, 250, fill=(255, 255, 255, 90), width=6)
        return img


_CB = None


def cab():
    global _CB
    if _CB is None:
        _CB = Cab()
    return _CB


class Back:
    """Looking back at the tuk-tuk's back seat: a bench of red tufted vinyl with white piping, a chrome grab bar,
    the small rear window (the dark road behind, rain), the black canvas roof inside with a dim red LED strip, the
    open sides left and right (night, rain, rubber trees) with the rolled-up canvas curtains on top. curtain 0..1
    unrolls the side curtains. self.seat_xy = where the bundle lies."""
    def __init__(self):
        img = to_img(vgrad((6, 6, 8), (16, 14, 16), (12, 10, 12), ym=0.5))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 300], fill=(8, 8, 8, 255))
        self.base = img
        st = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def back(d_, s):
            d_.rounded_rectangle([150 * s, 600 * s, 930 * s, 1180 * s], int(60 * s), fill=255)

        def cush(d_, s):
            d_.rounded_rectangle([110 * s, 1120 * s, 970 * s, 1400 * s], int(50 * s), fill=255)
        sb = shade(back, (W, H), (140, 24, 30), 70, rim=(255, 160, 100))
        sbd = ImageDraw.Draw(sb)
        for k in range(1, 8):                                             # tufted channels + piping
            x = 150 + k * 97
            sbd.line([(x, 630), (x, 1150)], fill=(90, 12, 18, 255), width=8)
            sbd.line([(x + 6, 630), (x + 6, 1150)], fill=(220, 210, 200, 200), width=2)
        st.alpha_composite(sb)
        sc = shade(cush, (W, H), (150, 28, 34), 60, rim=(255, 160, 100))
        scd = ImageDraw.Draw(sc)
        scd.line([(130, 1140), (950, 1140)], fill=(225, 215, 205, 255), width=6)
        for k in range(1, 9):
            scd.line([(110 + k * 96, 1150), (110 + k * 96 + (k - 4.5) * 6, 1390)], fill=(100, 16, 22, 255), width=6)
        st.alpha_composite(sc)
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([200, 560, 880, 590], 14, fill=(170, 170, 176, 255))                            # grab bar
        sd.rectangle([0, 1400, W, H], fill=(10, 8, 8, 255))
        self.seat = st
        self.win = (380, 340, 700, 520)
        self.seat_xy = (540, 1210)
        roll = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for x0 in (0, 960):
            roll.alpha_composite(shade(lambda d_, s, x0=x0: d_.rounded_rectangle([(x0 - 10) * s, 290 * s, (x0 + 130) * s, 360 * s], int(34 * s), fill=255), (W, H), CANVAS, 20, rim=(255, 120, 60)))
        self.roll = roll

    def frame(self, t, items=None, outside=None, curtain=0.0, led=1.0, front=None, rain=1.0, flash=0.0):
        img = self.base.copy()
        # outside openings (left, right) + rear window
        for (x0, x1) in ((0, 130), (950, W)):
            o = to_img(vgrad((4, 10, 10), (10, 22, 18), (8, 16, 12), ym=0.5, w=x1 - x0, h=1100))
            od = ImageDraw.Draw(o)
            for k in range(3):
                xx = 20 + k * 40
                od.line([(xx, 0), (xx + 6, 1100)], fill=(40, 44, 38, 255), width=10)
            rainfall(o, t, 40, seed=7 + x0, k=rain, area=(0, 0, x1 - x0, 1100))
            img.alpha_composite(o, (x0, 340))
        x0, y0, x1, y1 = self.win
        o = to_img(vgrad((6, 10, 10), (14, 20, 18), (28, 28, 26), ym=0.6, w=x1 - x0, h=y1 - y0))
        od = ImageDraw.Draw(o)
        od.polygon([(0, y1 - y0), (x1 - x0, y1 - y0), ((x1 - x0) / 2 + 6, 80), ((x1 - x0) / 2 - 6, 80)], fill=(30, 30, 32, 255))
        rainfall(o, t, 40, seed=8, k=rain, area=(0, 0, x1 - x0, y1 - y0))
        for fn in (outside or []):
            img = fn(img, t) or img
        img.alpha_composite(o, (x0, y0))
        d = ImageDraw.Draw(img)
        d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], outline=(20, 20, 20, 255), width=14)
        img.alpha_composite(self.seat)
        if curtain > 0:
            for (cx0, cx1) in ((0, 150), (930, W)):
                hh = int(1150 * curtain)
                cv = to_img(vgrad((26, 28, 26), (20, 22, 20), (14, 16, 14), ym=0.5, w=cx1 - cx0, h=max(2, hh)))
                img.alpha_composite(cv, (cx0, 330))
        img.alpha_composite(self.roll)
        for fn in (items or []):
            img = fn(img, t) or img
        a = to_arr(img)
        add_glow(a, gsp(500, (255, 40, 60)), 540, 260, 0.35 * led)
        add_glow(a, gsp(220, (255, 60, 80)), 540, 250, 0.4 * led)
        if flash > 0:
            a = a + flash * np.array([90, 100, 120], np.float32)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        d.line([(160, 252), (920, 252)], fill=(255, 80, 110, int(255 * min(1, 0.4 + led))), width=6)             # LED strip
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_BK = None


def backseat():
    global _BK
    if _BK is None:
        _BK = Back()
    return _BK


def reaching_arms(img, t, u, y_hand=1150, x=540, sc=1.0):
    """Kasun's two arms from the bottom of the frame, reaching up (u 0..1) toward (x, y_hand)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    yh = H + 100 - (H + 100 - y_hand) * u

    def arms(d, s):
        for sg in (-1, 1):
            d.line([((x + sg * 300) * s, (H + 80) * s), ((x + sg * 170) * s, (yh + 260) * s), ((x + sg * 90) * s, yh * s)], fill=255, width=int(110 * sc * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            d.ellipse([(x + sg * 90 - 52) * s, (yh - 56) * s, (x + sg * 90 + 52) * s, (yh + 50) * s], fill=255)
    sl = shade(arms, (W, H), SHIRT, 50, rim=(255, 160, 100))
    checks(sl, (0, yh - 100, W, H), (160, 190, 220), 50)
    lay.alpha_composite(sl)
    lay.alpha_composite(shade(hands, (W, H), KSKIN, 26, rim=(255, 160, 100)))
    img.alpha_composite(lay)
    return img


class Curtain:
    """Hiding in the back seat with the side curtain down: a big panel of black-olive canvas fills the left of the
    frame (stitched hems, a fogged clear-plastic window with rain running down it, the bottom edge flapping), the red
    seat back and the roof pillar on the right, the red LED glow above. Light from outside (lightning, her own pale
    glow) shines THROUGH the canvas, so her shadow shows on it. lift 0..1 raises the bottom edge (a black gap)."""
    X0, X1, Y0, Y1 = 0, 830, 230, 1560

    def __init__(self):
        img = to_img(vgrad((6, 6, 8), (14, 10, 12), (10, 8, 8), ym=0.5))
        st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        st.alpha_composite(shade(lambda d_, s: d_.rounded_rectangle([760 * s, 420 * s, 1200 * s, 1500 * s], int(60 * s), fill=255), (W, H), (130, 22, 28), 70, rim=(255, 160, 100)))
        sd = ImageDraw.Draw(st)
        for k in range(4):
            sd.line([(860 + k * 90, 450), (860 + k * 90, 1480)], fill=(84, 12, 18, 255), width=8)
        sd.rectangle([800, 0, 860, 1600], fill=(12, 12, 12, 255))                                         # pillar
        img.alpha_composite(st)
        self.base = img
        r = np.random.default_rng(55)
        cw, ch = self.X1 - self.X0, self.Y1 - self.Y0
        n = r.normal(0, 1, (ch // 6 + 1, cw // 6 + 1)).repeat(6, 0).repeat(6, 1)[:ch, :cw]
        yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
        weave_ = 1 + 0.05 * np.sin(xx / 3.0) * np.sin(yy / 3.0) + 0.03 * n
        folds = 1 + 0.12 * np.sin(xx / 70.0 + 0.6 * np.sin(yy / 200.0))
        self.tex = (weave_ * folds).astype(np.float32)
        self.pwin = (140, 330, 560, 640)                                  # plastic window (canvas coords)

    def frame(self, t, back_light=0.25, shadow=None, fingers=None, lift=0.0, behind_gap=None, front=None, flash=0.0, led=1.0, rain=1.0):
        """shadow: callable(lay, t) drawing her shape (any colour) onto a transparent canvas-sized layer: used as a mask
        that blocks the back light. fingers: list of (x, y) points (canvas coords) where fingertips press the cloth."""
        img = self.base.copy()
        cw, ch = self.X1 - self.X0, self.Y1 - self.Y0
        bl = np.full((ch, cw), back_light + flash * 1.4, np.float32)
        yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
        bl *= 0.6 + 0.4 * np.exp(-((xx - cw * 0.5) ** 2 + (yy - ch * 0.4) ** 2) / (2 * 520 ** 2))
        if shadow is not None:
            lay = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            lay = shadow(lay, t) or lay
            m = np.asarray(lay.split()[3].filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
            glow = np.asarray(lay.split()[3].filter(ImageFilter.GaussianBlur(60)), np.float32) / 255
            bl = bl * (1 - 0.9 * m) + 0.35 * glow * (1 - m) * (0.6 + flash)       # her pale glow leaks around the shadow
        base = np.array((34, 38, 32), np.float32)
        col = base[None, None] * (0.5 + 2.6 * bl[..., None]) * self.tex[..., None]
        col += np.array((40, 30, 20), np.float32) * bl[..., None]
        cv = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(cv)
        px0, py0, px1, py1 = self.pwin                                   # the plastic window: fogged, rain running
        pw = to_img(np.full((py1 - py0, px1 - px0, 3), 20, np.float32) + 60 * (back_light + flash))
        if shadow is not None:
            lay = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); lay = shadow(lay, t) or lay
            sub = lay.crop((px0, py0, px1, py1)).filter(ImageFilter.GaussianBlur(14))
            pw.alpha_composite(tint(sub, (0.25, 0.22, 0.2)))
        rainfall(pw, t, 50, seed=12, k=rain, area=(0, 0, px1 - px0, py1 - py0), slant=0.02, speed=0.25, length=30, alpha=110)
        cv.alpha_composite(with_alpha(pw, 0.85), (px0, py0))
        d = ImageDraw.Draw(cv)
        d.rectangle([px0, py0, px1, py1], outline=(12, 12, 12, 255), width=10)
        for y in (14, ch - 22):
            d.line([(0, y), (cw, y)], fill=(10, 10, 10, 255), width=16)
            for x in range(0, cw, 26):
                d.line([(x, y - 14), (x + 12, y - 14)], fill=(70, 70, 64, 255), width=3)
        for fx, fy in (fingers or []):                                    # fingertips pressing the cloth
            for k in range(4):
                x = fx + (k - 1.5) * 52; y = fy + abs(k - 1.5) * 16
                d.ellipse([x - 24, y - 44, x + 24, y + 40], fill=(74, 78, 70, 255))
                d.arc([x - 27, y - 47, x + 27, y + 43], 200, 340, fill=(140, 140, 128, 255), width=5)
                d.arc([x - 27, y - 47, x + 27, y + 43], 20, 160, fill=(8, 8, 8, 255), width=7)
                d.line([(x, y + 40), (x + 4, y + 130)], fill=(20, 22, 18, 255), width=10)
        if lift > 0:                                                      # the bottom edge lifts: a black gap
            gh = int(ch * 0.45 * lift)
            gap = Image.new("RGBA", (cw, gh + 40), (0, 0, 0, 0))
            gp = to_img(vgrad((4, 6, 6), (6, 10, 8), (10, 14, 10), ym=0.5, w=cw, h=gh + 40))
            for fn in (behind_gap or []):
                gp = fn(gp, t) or gp
            gap.alpha_composite(gp)
            cv.alpha_composite(gap, (0, ch - gh - 20))
            d = ImageDraw.Draw(cv)
            pts = [(0, ch - gh - 20)] + [(x, ch - gh - 20 - 26 * math.sin(x / 90 + t * 3)) for x in range(0, cw + 30, 30)] + [(cw, ch - gh - 70), (cw, ch - gh - 120), (0, ch - gh - 120)]
            d.polygon(pts, fill=tuple(int(c) for c in (26, 28, 24)) + (255,))
        img.alpha_composite(cv, (self.X0, self.Y0))
        a = to_arr(img)
        add_glow(a, gsp(400, (255, 40, 60)), 820, 230, 0.3 * led)
        if flash > 0:
            a = a + flash * 30
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_CU = None


def curtain():
    global _CU
    if _CU is None:
        _CU = Curtain()
    return _CU


def holding(img, t, cry=0.0, sc=1.0, y=1880):
    """Foreground: Kasun's arms holding the white bundle tight against him (bottom of frame, slightly blurred)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay = put_bundle(lay, 600, y + 40, 1.5 * sc, t, cry=cry)

    def arms(d, s):
        d.line([(-60 * s, (y - 360) * s), (300 * s, (y - 220) * s), (720 * s, (y - 260) * s)], fill=255, width=int(120 * s), joint="curve")
        d.line([(1140 * s, (y - 100) * s), (780 * s, (y - 120) * s), (420 * s, (y - 60) * s)], fill=255, width=int(120 * s), joint="curve")
    sl = shade(arms, (W, H), SHIRT, 50, rim=(255, 160, 100))
    checks(sl, (0, y - 450, W, H), (160, 190, 220), 50)
    lay.alpha_composite(sl)
    lay.alpha_composite(shade(lambda d, s: [d.ellipse([(x - 55) * s, (yy - 50) * s, (x + 55) * s, (yy + 50) * s], fill=255) for x, yy in ((720, y - 260), (420, y - 60))], (W, H), KSKIN, 24))
    img.alpha_composite(dof(lay, 3))
    return img


class House:
    """Aachchi's village house: lime-washed walls with a sea-green lower band, a polished red cement floor with a
    woven mat, a window with turned wooden bars on the left (the road outside), a red two-leaf half door on the right
    (top leaf open: the yard outside; open=1 both leaves open), a framed photo of grandfather with a paper garland,
    a calendar, a clay oil lamp on a tall brass stand. morning 0..1 changes the light and the view outside."""
    def __init__(self):
        img = to_img(vgrad((60, 56, 44), (150, 140, 112), (132, 122, 98), ym=0.45))
        d = ImageDraw.Draw(img)
        r = np.random.default_rng(66)
        for _ in range(40):                                               # lime-wash stains
            x, y = r.uniform(0, W), r.uniform(150, 1100)
            d.ellipse([x - 60, y - 30, x + 60, y + 30], fill=(120, 112, 90, 40))
        d.rectangle([0, 1000, W, 1240], fill=(56, 104, 96, 255))           # sea-green lower band
        d.line([(0, 1000), (W, 1000)], fill=(30, 60, 56, 255), width=8)
        d.rectangle([0, 0, W, 140], fill=(40, 30, 22, 255))                # roof beam
        for x in range(0, W, 120):
            d.rectangle([x, 0, x + 40, 140], fill=(56, 40, 28, 255))
        self.win = (70, 420, 380, 880)
        self.door = (700, 360, 1010, 1240)
        x0, y0, x1, y1 = self.win
        d.rectangle([x0 - 24, y0 - 24, x1 + 24, y1 + 24], fill=(70, 46, 30, 255))
        x0, y0, x1, y1 = self.door
        d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1], fill=(70, 46, 30, 255))
        # photo of grandfather with a paper garland
        d.rectangle([450, 300, 610, 500], fill=(60, 44, 30, 255)); d.rectangle([466, 316, 594, 484], fill=(150, 140, 120, 255))
        d.ellipse([500, 340, 560, 410], fill=(70, 56, 46, 255)); d.rectangle([486, 410, 574, 484], fill=(220, 220, 214, 255))
        for k in range(9):
            a_ = math.pi * k / 8
            jasmine(d, 530 - math.cos(a_) * 86, 300 + math.sin(a_) * 60 + 200 * 0 + 210 * math.sin(a_) * 0.0 + 40 * math.sin(a_), 10, col=(230, 140, 60, 255))
        d.rectangle([450, 560, 600, 760], fill=(230, 226, 214, 255)); d.rectangle([450, 560, 600, 600], fill=(180, 30, 30, 255))
        for j in range(5):
            for i in range(5):
                d.rectangle([462 + i * 27, 614 + j * 27, 478 + i * 27, 628 + j * 27], fill=(120, 110, 100, 255))
        d.rectangle([0, 1240, W, H], fill=(112, 26, 22, 255))             # red cement floor
        for k in range(5):
            d.line([(0, 1300 + k * 120), (W, 1300 + k * 120)], fill=(150, 44, 36, 255), width=2)
        d.polygon([(120, 1500), (960, 1500), (1080, 1900), (0, 1900)], fill=(160, 126, 70, 255))   # woven mat
        for k in range(14):
            d.line([(120 + k * 60, 1500), (k * 77, 1900)], fill=(120, 90, 46, 255), width=4)
        for k in range(6):
            yk = 1500 + k * 70
            d.line([(120 - k * 20, yk), (960 + k * 20, yk)], fill=(190, 60, 50, 255) if k % 2 else (120, 90, 46, 255), width=8)
        self.base = img
        st = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def stand(d_, s):
            d_.rectangle([256 * s, 860 * s, 272 * s, 1420 * s], fill=255)
            d_.ellipse([200 * s, 1400 * s, 330 * s, 1450 * s], fill=255)
            d_.ellipse([226 * s, 840 * s, 302 * s, 876 * s], fill=255)
            for y in (980, 1120, 1260):
                d_.ellipse([248 * s, y * s, 280 * s, (y + 24) * s], fill=255)
        st.alpha_composite(shade(stand, (W, H), (170, 130, 50), 14, rim=(255, 200, 120)))
        ImageDraw.Draw(st).ellipse([236, 830, 292, 852], fill=(120, 60, 30, 255))                          # clay lamp
        self.stand = st
        self.flame = (264, 818)

    def frame(self, t, behind=None, front=None, outside_win=None, outside_door=None, warm=1.0, morning=0.0, open_=0.0, lamp=1.0):
        img = self.base.copy()
        x0, y0, x1, y1 = self.win
        ow = to_img(vgrad((4, 8, 10), (10, 20, 18), (16, 26, 20), ym=0.6, w=x1 - x0, h=y1 - y0) * (1 - morning) +
                    vgrad((150, 180, 170), (200, 210, 180), (120, 150, 100), ym=0.6, w=x1 - x0, h=y1 - y0) * morning)
        for fn in (outside_win or []):
            ow = fn(ow, t) or ow
        if morning < 0.5:
            rainfall(ow, t, 40, seed=31, k=0.8, area=(0, 0, x1 - x0, y1 - y0))
        img.alpha_composite(ow, (x0, y0))
        d = ImageDraw.Draw(img)
        for k in range(7):                                               # turned wooden bars
            bx = x0 + 22 + k * 45
            d.rectangle([bx - 8, y0, bx + 8, y1], fill=(84, 56, 36, 255))
            for yb in range(y0 + 30, y1, 70):
                d.ellipse([bx - 13, yb - 8, bx + 13, yb + 8], fill=(96, 64, 40, 255))
        dx0, dy0, dx1, dy1 = self.door
        od = to_img(vgrad((4, 8, 10), (10, 20, 18), (20, 26, 20), ym=0.6, w=dx1 - dx0, h=dy1 - dy0) * (1 - morning) +
                    vgrad((170, 196, 200), (220, 214, 190), (140, 120, 80), ym=0.62, w=dx1 - dx0, h=dy1 - dy0) * morning)
        for fn in (outside_door or []):
            od = fn(od, t) or od
        img.alpha_composite(od, (dx0, dy0))
        d = ImageDraw.Draw(img)
        mid = (dy0 + dy1) // 2
        lw = int((dx1 - dx0) / 2 * (1 - 0.85 * open_))
        for (lx, sg) in ((dx0, 1), (dx1, -1)):                           # the bottom leaves (red), closed unless open_
            xa, xb = (lx, lx + sg * lw) if sg > 0 else (lx - lw, lx)
            d.rectangle([min(xa, xb), mid, max(xa, xb), dy1], fill=(150, 30, 30, 255), outline=(80, 14, 14, 255), width=6)
            if abs(xb - xa) > 60:
                d.rectangle([min(xa, xb) + 20, mid + 30, max(xa, xb) - 20, dy1 - 30], outline=(110, 20, 20, 255), width=5)
        for fn in (behind or []):
            img = fn(img, t) or img
        img.alpha_composite(self.stand)
        for fn in (front or []):
            img = fn(img, t) or img
        a = to_arr(img)
        a *= (0.4 + 0.45 * warm + 0.45 * morning)
        fx, fy = self.flame
        fl = lamp * (0.85 + 0.15 * math.sin(t * 11) * math.sin(t * 4.3))
        add_glow(a, gsp(700, (255, 150, 60)), fx, fy, 0.45 * fl * warm)
        add_glow(a, gsp(160, (255, 200, 120)), fx, fy, 0.8 * fl)
        if morning > 0:
            add_glow(a, gsp(600, (255, 230, 190)), (dx0 + dx1) / 2, (dy0 + dy1) / 2, 0.5 * morning)
        img = to_img(a)
        if lamp > 0.05:
            d = ImageDraw.Draw(img)
            d.polygon([(fx - 8, fy + 12), (fx, fy - 26 * (0.9 + 0.1 * math.sin(t * 13))), (fx + 8, fy + 12)], fill=(255, 220, 140, int(255 * lamp)))
        return img


_HS = None


def house():
    global _HS
    if _HS is None:
        _HS = House()
    return _HS


def dagoba(d, s, x, by, h, col=255):
    """A small white dagoba (stupa): square terraces, a bell dome, the square harmika and the spire."""
    w_ = h * 0.62
    d.rectangle([(x - w_ * 0.62) * s, (by - h * 0.08) * s, (x + w_ * 0.62) * s, by * s], fill=col)
    d.rectangle([(x - w_ * 0.55) * s, (by - h * 0.14) * s, (x + w_ * 0.55) * s, (by - h * 0.07) * s], fill=col)
    d.chord([(x - w_ * 0.5) * s, (by - h * 0.62) * s, (x + w_ * 0.5) * s, (by + h * 0.18) * s], 180, 360, fill=col)
    d.rectangle([(x - w_ * 0.12) * s, (by - h * 0.72) * s, (x + w_ * 0.12) * s, (by - h * 0.6) * s], fill=col)
    d.polygon(P_((x - w_ * 0.08, by - h * 0.72), (x + w_ * 0.08, by - h * 0.72), (x + w_ * 0.015, by - h), (x - w_ * 0.015, by - h), s=s), fill=col)


FLAGC = [(0, 100, 200), (255, 210, 0), (210, 30, 40), (245, 245, 240), (255, 130, 0)]


class Temple:
    """A village temple at dawn, seen from INSIDE the yard looking out through the gate: a white wall with an arched
    gate under a small two-tier tiled roof, a half-moon moonstone step at the threshold, the road beyond running into
    the misty rubber trees and a pink-violet dawn sky; inside: raked white sand, a brass oil-lamp stand with small
    flames (left), a wooden pole with a loudspeaker horn (left, for the dawn pirith), a small white dagoba (right),
    and bo-tree branches across the top hung with strings of Buddhist flags."""
    def __init__(self):
        a = vgrad((40, 40, 80), (170, 110, 130), (250, 190, 150), ym=0.62)
        sky = to_img(a)
        d = ImageDraw.Draw(sky)
        for k in range(10):                                               # beyond the gate: misty rubber trees
            x = 300 + k * 50
            d.rectangle([x, 820, x + 8, 1080], fill=(120, 100, 120, 255))
        d.polygon([(540 - 10, 1000), (540 + 10, 1000), (700, H), (380, H)], fill=(110, 90, 100, 255))
        self.sky = sky
        wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def wall(d_, s):
            d_.rectangle([-20 * s, 760 * s, 400 * s, 1140 * s], fill=255)
            d_.rectangle([680 * s, 760 * s, 1100 * s, 1140 * s], fill=255)
            d_.rectangle([380 * s, 600 * s, 700 * s, 760 * s], fill=255)
            d_.rectangle([380 * s, 600 * s, 420 * s, 1140 * s], fill=255)
            d_.rectangle([660 * s, 600 * s, 700 * s, 1140 * s], fill=255)
        wl.alpha_composite(shade(wall, (W, H), (226, 222, 212), 30, rim=(255, 170, 120)))
        wd = ImageDraw.Draw(wl)
        wd.pieslice([420, 640, 660, 880], 180, 360, fill=(0, 0, 0, 0))
        wd.rectangle([420, 760, 660, 1140], fill=(0, 0, 0, 0))
        wd.pieslice([420, 640, 660, 880], 180, 360, fill=None, outline=(180, 170, 160, 255), width=6)
        for (x0, x1) in ((330, 750), (350, 730)):                          # two-tier tiled roof
            pass
        wd.polygon([(330, 610), (750, 610), (700, 540), (380, 540)], fill=(150, 70, 40, 255))
        wd.polygon([(380, 546), (700, 546), (640, 480), (440, 480)], fill=(170, 84, 48, 255))
        for k in range(14):
            wd.line([(340 + k * 30, 610), (386 + k * 23, 540)], fill=(110, 50, 30, 255), width=3)
        for y in (800, 940, 1080):
            wd.line([(0, y), (380, y)], fill=(200, 196, 186, 255), width=3); wd.line([(700, y), (W, y)], fill=(200, 196, 186, 255), width=3)
        wd.chord([430, 1100, 650, 1200], 180, 360, fill=(170, 160, 150, 255))                               # moonstone
        for rr in (90, 70, 50):
            wd.arc([540 - rr, 1150 - rr * 0.45, 540 + rr, 1150 + rr * 0.45], 180, 360, fill=(120, 110, 100, 255), width=4)
        self.wall = wl
        gnd = to_img(vgrad((220, 214, 200), (220, 214, 200), (236, 230, 216), ym=0.01))
        ga = np.asarray(gnd).copy(); ga[:1140, :, 3] = 0
        gnd = Image.fromarray(ga, "RGBA"); gd = ImageDraw.Draw(gnd)
        for k in range(16):                                                # rake lines
            y = 1180 + k * k * 3
            gd.arc([-300, y - 40, W + 300, y + 60], 190, 350, fill=(196, 190, 176, 255), width=3)
        self.ground = gnd
        fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fg.alpha_composite(shade(lambda d_, s: dagoba(d_, s, 980, 1260, 560), (W, H), (236, 232, 222), 50, rim=(255, 170, 120)))

        def pole(d_, s):
            d_.rectangle([96 * s, 300 * s, 116 * s, 1300 * s], fill=255)

        def horn(d_, s):
            d_.polygon(P_((116, 420), (150, 400), (270, 470), (250, 560), (140, 470), s=s), fill=255)
        fg.alpha_composite(shade(pole, (W, H), (90, 64, 40), 10, rim=(255, 170, 120)))
        fg.alpha_composite(shade(horn, (W, H), (170, 170, 176), 18, rim=(255, 200, 160)))
        fd = ImageDraw.Draw(fg)
        fd.ellipse([236, 462, 280, 568], fill=(40, 40, 44, 255))

        def lamps(d_, s):
            d_.rectangle([180 * s, 1100 * s, 196 * s, 1420 * s], fill=255)
            d_.rectangle([110 * s, 1100 * s, 266 * s, 1114 * s], fill=255)
            d_.ellipse([140 * s, 1400 * s, 236 * s, 1440 * s], fill=255)
        fg.alpha_composite(shade(lamps, (W, H), (170, 130, 50), 10, rim=(255, 200, 120)))
        self.flames = [(120 + k * 24, 1092) for k in range(7)]
        # bo-tree branches + Buddhist flags across the top
        br = D5.smooth_mask(lambda d_, s: [d_.line([(x0 * s, y0 * s), (x1 * s, y1 * s)], fill=255, width=int(w_ * s)) for x0, y0, x1, y1, w_ in
                                           ((1100, 60, 700, 180, 46), (760, 160, 420, 120, 26), (900, 120, 980, 300, 20), (600, 150, 520, 260, 14))], (W, H))
        fg.alpha_composite(colorize(br, (40, 30, 24)))
        lv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lv)
        r = np.random.default_rng(71)
        for _ in range(140):                                                # heart-shaped bo leaves
            x, y = r.uniform(380, 1100), r.uniform(20, 340)
            sz = r.uniform(14, 26)
            ld.polygon([(x, y - sz), (x + sz * 0.9, y - sz * 0.2), (x, y + sz * 1.5), (x - sz * 0.9, y - sz * 0.2)], fill=(30, 60 + int(r.uniform(0, 30)), 30, 255))
        fg.alpha_composite(lv)
        self.fg = fg
        self.strings = [((0, 230), (1080, 300), 90), ((60, 120), (1000, 420), 120), ((300, 60), (1080, 520), 140)]

    def flags(self, img, t):
        d = ImageDraw.Draw(img)
        for (xa, ya), (xb, yb), sag in self.strings:
            n = 22
            pts = []
            for k in range(n + 1):
                u = k / n
                pts.append((xa + (xb - xa) * u, ya + (yb - ya) * u + sag * 4 * u * (1 - u)))
            d.line(pts, fill=(60, 50, 40, 255), width=2)
            for k in range(n):
                x, y = pts[k]
                c = FLAGC[k % 5]
                fl = 6 * math.sin(t * 6 + k)
                d.polygon([(x, y), (x + 28, y), (x + 26 + fl * 0.3, y + 40), (x + 2 + fl * 0.3, y + 40)], fill=c + (255,))
        return img

    def frame(self, t, mid=None, front=None, light=1.0, mist_k=0.5, chant=0.0):
        img = self.sky.copy()
        fog(img, t, mist_k, 760, 1180, speed=12, col=(240, 200, 200))
        for fn in (mid or []):                                             # people beyond / in the gateway
            img = fn(img, t) or img
        img.alpha_composite(self.wall)
        img.alpha_composite(self.ground)
        img.alpha_composite(self.fg)
        img = self.flags(img, t)
        for fn in (front or []):
            img = fn(img, t) or img
        a = to_arr(img) * (0.5 + 0.5 * light)
        for fx, fy in self.flames:
            add_glow(a, gsp(60, (255, 170, 80)), fx, fy, 0.8)
        if chant > 0:                                                      # sound rings from the horn
            pass
        img = to_img(a)
        d = ImageDraw.Draw(img)
        for fx, fy in self.flames:
            d.polygon([(fx - 5, fy + 6), (fx, fy - 18), (fx + 5, fy + 6)], fill=(255, 220, 140, 255))
        if chant > 0:
            for k in range(3):
                u = ((t * 0.8 + k / 3) % 1)
                rr = 40 + 220 * u
                d.arc([250 - rr, 520 - rr, 250 + rr, 520 + rr], -40, 50, fill=(255, 240, 220, int(160 * (1 - u) * chant)), width=5)
        return img


_TP = None


def temple():
    global _TP
    if _TP is None:
        _TP = Temple()
    return _TP
