"""Ep24 Japan / Noppera-bo - art: the world, the people and the faceless ghost (2.1D flat21 style).
New world: Kii-no-kuni-zaka in Akasaka, Tokyo, at midnight - the slope Lafcadio Hearn wrote about: the old moat on one
side (black water, weeping willows, a low granite railing with iron bars), a tall ishigaki stone wall with black pines on
the other, old-fashioned street lamps that flicker, とまれ ("STOP") painted on the road, a red moon over Tokyo's towers
and the orange lattice of Tokyo Tower, a red soba lantern far up the slope; a close shot on the moat railing; the inside
of an old phone booth (green public phone, grimy glass, a dying fluorescent light); a night soba yatai (wooden cart,
indigo noren with white そば, a red chochin lantern, steam); Grandma's texts on Haruto's phone; the last Ginza line train
seen across the aisle (maroon bench, five passengers over their phones, black windows, swaying straps).
Hero: Haruto, a bike-delivery rider (black windbreaker with a silver band, a red delivery cube "HAYAI", jeans, white
sneakers). The ghost: a girl in a bone-white kimono with red spider lilies, a red obi, very long black hair - and a
smooth face: no eyes, no nose, no mouth (no gore). The soba man: indigo happi, white hachimaki - and the same face."""
import os, sys, math
os.environ["STYLE"] = "flat21"
_EP = os.path.dirname(os.path.abspath(__file__)); _TK = os.path.join(_EP, "..", "..", "toolkit")
sys.path.insert(0, _TK)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from art_v import W, H, font, text_img, with_alpha, ease, glow_sprite, add_glow, fog_texture, vignette, wrap, INTER_SB, INTER_M, LORA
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






# ============================================================ fonts, flag + UI
JP_FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
JP_SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"


def jfont(size, serif=False):
    return ImageFont.truetype(JP_SERIF if serif else JP_FONT, size, index=0)


_FLAG = None


def flag_base():
    """Japan (Nisshoki): white field with a red disc in the centre (diameter 3/5 of the height), 2:3."""
    global _FLAG
    if _FLAG is None:
        w, h, s = 300, 200, 3
        im = Image.new("RGBA", (w * s, h * s), (246, 244, 238, 255)); d = ImageDraw.Draw(im)
        cx, cy, r = w * s / 2, h * s / 2, h * s * 0.3
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(188, 0, 45, 255))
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
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))


def order_ui(l1, v1, l2, v2, t, k=1.0, danger=False, icon="bag"):
    """The ticking clock: the delivery app (ORDER timer + distance) or, in Part 2, the LAST TRAIN + STATION distance."""
    f1 = font(INTER_SB, 42); f2 = font(INTER_M, 24)
    w, h = 860, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2) if danger else True
    oc = (255, 60, 40) if danger else (226, 214, 200)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(195 * k)), outline=oc + (int(220 * k),), width=3)
    x, y = 60, 56
    if icon == "bag":                                                   # a red delivery cube
        d.rounded_rectangle([x - 30, y - 30, x + 30, y + 28], 6, fill=(200, 36, 40, A))
        d.line([(x - 18, y - 4), (x + 4, y - 4), (x - 4, y - 14)], fill=(255, 255, 255, A), width=5)
        d.line([(x - 6, y + 8), (x + 18, y + 8), (x + 10, y + 18)], fill=(255, 255, 255, A), width=5)
    else:                                                               # a little train front
        d.rounded_rectangle([x - 28, y - 32, x + 28, y + 24], 10, fill=(220, 220, 214, A))
        d.rectangle([x - 20, y - 22, x + 20, y - 2], fill=(30, 40, 60, A))
        for sx in (-14, 14):
            d.ellipse([x + sx - 5, y + 8, x + sx + 5, y + 18], fill=(255, 200, 90, A))
        d.line([(x - 20, y + 32), (x - 28, y + 40)], fill=(220, 220, 214, A), width=4); d.line([(x + 20, y + 32), (x + 28, y + 40)], fill=(220, 220, 214, A), width=4)
    d.text((112, 32), l1, font=f2, fill=(226, 214, 200, A), anchor="lm")
    vc = ((255, 70, 55) if (danger and blink) else (250, 242, 230)) + (A,)
    d.text((112, 76), v1, font=f1, fill=vc, anchor="lm")
    d.line([(530, 22), (530, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((562, 32), l2, font=f2, fill=(226, 214, 200, A), anchor="lm")
    d.text((562, 76), v2, font=f1, fill=(250, 242, 230, A), anchor="lm")
    px, py = 800, 58                                                    # a map pin
    d.ellipse([px - 20, py - 34, px + 20, py + 6], fill=(255, 70, 55, A)); d.polygon([(px - 17, py - 6), (px + 17, py - 6), (px, py + 26)], fill=(255, 70, 55, A))
    d.ellipse([px - 7, py - 21, px + 7, py - 7], fill=(20, 10, 10, A))
    return im


def put_ui(out, l1, v1, l2, v2, t, k=1.0, y=200, danger=False, icon="bag"):
    if k <= 0.01:
        return
    ui = order_ui(l1, v1, l2, v2, t, k, danger, icon)
    out.alpha_composite(ui, (int(W / 2 - ui.width / 2), int(y)))


def big_text(img, s, x, y, k, red=False, sc=1.0, jp=False):
    if k <= 0:
        return img
    f = jfont(int(110 * sc)) if jp else font(INTER_SB, int(104 * sc))
    col = (255, 60, 50) if red else (250, 240, 225)
    ti = text_img(s, f, fill=col + (255,), glow=(200, 20, 20, 220) if red else (0, 0, 0, 220), pad=20)
    s2 = 0.6 + 0.4 * ease(min(1, k * 1.5))
    ti = ti.resize((max(1, int(ti.width * s2)), max(1, int(ti.height * s2))), Image.LANCZOS)
    img.alpha_composite(with_alpha(ti, min(1, k)), (int(x - ti.width / 2), int(y - ti.height / 2)))
    return img


def egg_shade(draw_fn, size, base, radius, rim=(255, 76, 60), rim_strength=0.6):
    """Soft, continuous shading (no hard shadow edge) for the smooth faces: they should read like an egg."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    m = np.asarray(D5.smooth_mask(draw_fn, size), np.float32) / 255.0
    inside = m > 0.5
    d = gaussian_filter(distance_transform_edt(inside).astype(np.float32), radius * 0.08)
    u = np.clip(d / radius, 0, 1)
    hgt = np.sqrt(1 - (1 - u) ** 2) * radius
    gy, gx = np.gradient(gaussian_filter(hgt, radius * 0.05))
    n = np.dstack([-gx, -gy, np.ones_like(hgt)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array((-0.45, -0.6, 0.66), np.float32); L /= np.linalg.norm(L)
    diff = np.clip((n * L).sum(2), 0, 1)
    tone = 0.62 + 0.42 * diff
    rimv = gaussian_filter(((1 - n[..., 2]) ** 2 * np.clip(n[..., 0] * 0.97 - n[..., 1] * 0.24, 0, 1) > 0.12).astype(np.float32), 1.0)
    col = np.array(base, np.float32)[None, None] * tone[..., None] + np.array(rim, np.float32)[None, None] * (rimv * rim_strength)[..., None]
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), "RGBA")


# ============================================================ palette
HSKIN = (176, 128, 98)          # Haruto
JACKET = (34, 34, 42)           # black windbreaker with a reflective band
JEANS = (34, 40, 58)
HAIR = (12, 10, 12)
SHOE = (226, 224, 218)
CUBE = (196, 34, 38)            # the red delivery cube
RIM = (255, 70, 50)             # red moon edge light
KIMONO = (226, 222, 212)        # bone-white kimono
OBI = (150, 18, 30)
GSKIN = (222, 214, 200)         # her smooth face: pale, like an egg
GHAIR = (10, 8, 10)
GRIM = (255, 76, 60)


def zig(p0, p1, n, amp, rnd, side=1):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) + 1e-6
    nx, ny = -(y1 - y0) / L * side, (x1 - x0) / L * side
    pts = []
    for i in range(n + 1):
        u = i / n
        a = amp * (1.0 if i % 2 else 0.25) * rnd.uniform(0.6, 1.3)
        pts.append((x0 + (x1 - x0) * u + nx * a, y0 + (y1 - y0) * u + ny * a))
    return pts


def higanbana(d, x, y, r, col=(170, 18, 30, 255), rot_=0.0):
    """A red spider lily: thin curling petals and long stamens radiating from a point."""
    for k in range(7):
        a = rot_ + k * 2 * math.pi / 7
        x1, y1 = x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55
        x2, y2 = x + math.cos(a + 0.35) * r * 0.75, y + math.sin(a + 0.35) * r * 0.75
        d.line([(x, y), (x1, y1), (x2, y2)], fill=col, width=max(2, int(r * 0.12)), joint="curve")
        d.line([(x, y), (x + math.cos(a + 0.1) * r, y + math.sin(a + 0.1) * r)], fill=col, width=max(1, int(r * 0.04)))
        d.ellipse([x + math.cos(a + 0.1) * r - 2, y + math.sin(a + 0.1) * r - 2, x + math.cos(a + 0.1) * r + 2, y + math.sin(a + 0.1) * r + 2], fill=col)


# ============================================================ Haruto (back view walking / running, front view)
_HS = {}


def haruto(pose="stand", gasp=0.0, phase=0.0, back=True, bike=False, scale=1.0):
    """Haruto: black windbreaker with a silver reflective band, a big red delivery cube on his back (white arrows),
    dark jeans, white sneakers, short black hair. pose: stand / walk / run. back = seen from behind.
    bike = pushing a bike (seen from behind: rear tyre + handlebar on his right). Returns (RGBA, feet_x, feet_y)."""
    q = (pose, round(gasp, 1), round(phase * 12) % 12, back, bike, round(scale, 2))
    if q in _HS:
        return _HS[q]
    w, h = 700, 1000
    cx = 300
    ph = 2 * math.pi * q[2] / 12
    mv = pose in ("run", "walk")
    amp = 110 if pose == "run" else 46
    sw = math.sin(ph) if mv else 0.0
    hy, by = 150, 236
    bob = -(12 if pose == "run" else 5) * abs(math.sin(ph)) if mv else 0

    def legs(d, s):
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.line([((cx + sg * 36) * s, (540 + bob) * s), ((cx + sg * 42) * s, (720 - up * .7 + bob) * s), ((cx + sg * 36) * s, (880 - up + bob) * s)],
                   fill=255, width=int(60 * s), joint="curve")

    def feet(d, s):
        for sg in (-1, 1):
            y = 890 - max(0, sg * sw) * (amp if mv else 0) + bob
            d.rounded_rectangle([(cx + sg * 38 - 40) * s, (y - 24) * s, (cx + sg * 38 + 42) * s, (y + 16) * s], int(14 * s), fill=255)

    def body(d, s):
        d.polygon(P_((cx - 110, by + bob), (cx + 110, by + bob), (cx + 120, by + 180 + bob), (cx + 112, 580 + bob), (cx - 112, 580 + bob), (cx - 120, by + 180 + bob), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 88 - 40) * s, (by - 16 + bob) * s, (cx + sg * 88 + 40) * s, (by + 64 + bob) * s], fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 106, by + 30 + bob
        if pose == "run":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 46, sy + 110 + a * 30), (sx + sg * 26, sy + 150 - a * 90))
        elif bike and sg == 1:
            arms[sg] = ((sx, sy), (sx + 60, sy + 120), (sx + 110, sy + 200))
        elif pose == "walk":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 26, sy + 140), (sx + sg * 20 + a * 30, sy + 268))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 22, sy + 140), (sx + sg * 18, sy + 270))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(56 * s), joint="curve")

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
            d.ellipse([(cx - 63) * s, (hy - 86 + bob) * s, (cx + 63) * s, (hy + 46 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 62) * s, (hy - 88 + bob) * s, (cx + 62) * s, (hy + 28 + bob) * s], 180, 360, fill=255)
            pts = [(cx - 62, hy - 26 + bob)]
            for k in range(7):
                pts.append((cx - 58 + k * 19, hy - (12 if k % 2 else 34) + bob))
            pts += [(cx + 62, hy - 26 + bob)]
            d.polygon(P_(*pts, s=s), fill=255)

    def cube(d, s):
        d.rounded_rectangle([(cx - 150) * s, (by - 40 + bob) * s, (cx + 150) * s, (by + 250 + bob) * s], int(18 * s), fill=255)

    def bikef(d, s):                                                    # rear tyre + saddle + handlebar, seen from behind
        bx = cx + 230
        d.rounded_rectangle([(bx - 22) * s, 600 * s, (bx + 22) * s, 900 * s], int(22 * s), fill=255)
        d.rounded_rectangle([(bx - 44) * s, 520 * s, (bx + 44) * s, 556 * s], int(16 * s), fill=255)
        d.line([((bx) * s, 556 * s), (bx * s, 640 * s)], fill=255, width=int(16 * s))
        d.line([((bx - 70) * s, 440 * s), ((bx + 80) * s, 430 * s)], fill=255, width=int(14 * s))

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if bike:
        img.alpha_composite(shade(bikef, (w, h), (40, 40, 46), 14, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(legs, (w, h), JEANS, 22, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(feet, (w, h), SHOE, 10, rim=RIM))
    img.alpha_composite(shade(armf, (w, h), JACKET, 22, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(body, (w, h), JACKET, 46, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):                                                  # the reflective band on the sleeves
        (x0, y0), (x1, y1), _ = arms[sg]
        d.line([(x0 + (x1 - x0) * .7 - 26, y0 + (y1 - y0) * .7), (x0 + (x1 - x0) * .7 + 26, y0 + (y1 - y0) * .7)], fill=(190, 196, 200, 255), width=10)
    if back:
        img.alpha_composite(shade(cube, (w, h), CUBE, 40, rim=(255, 120, 90), rim_strength=0.9))
        d = ImageDraw.Draw(img)
        yy = by + 105 + bob
        d.line([(cx - 70, yy), (cx + 30, yy), (cx + 5, yy - 25)], fill=(250, 246, 240, 255), width=14)
        d.line([(cx - 30, yy + 50), (cx + 70, yy + 50), (cx + 45, yy + 75)], fill=(250, 246, 240, 255), width=14)
        d.text((cx, by + 210 + bob), "HAYAI", font=font(INTER_SB, 40), fill=(250, 246, 240, 255), anchor="mm")
        for sg in (-1, 1):                                              # straps
            d.line([(cx + sg * 80, by - 30 + bob), (cx + sg * 96, by - 14 + bob)], fill=(30, 30, 34, 255), width=12)
    else:
        d.line([(cx - 110, 400 + bob), (cx + 110, 400 + bob)], fill=(190, 196, 200, 255), width=12)
        d.line([(cx, by + 10 + bob), (cx, 580 + bob)], fill=(18, 18, 22, 255), width=4)          # zip
        for sg in (-1, 1):
            d.line([(cx + sg * 92, by - 6 + bob), (cx + sg * 112, by + 150 + bob)], fill=(150, 20, 24, 255), width=16)   # cube straps
    img.alpha_composite(shade(head, (w, h), HSKIN, 26, rim=RIM))
    img.alpha_composite(shade(hairm, (w, h), HAIR, 14, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        for sg in (-1, 1):
            ex_, ey_ = cx + sg * 23, hy + 10 + bob
            r_ = 11 + 4 * max(0, gasp)
            d.ellipse([ex_ - r_, ey_ - r_ * .8, ex_ + r_, ey_ + r_ * .8], fill=(240, 234, 226, 255))
            d.ellipse([ex_ - 5, ey_ - 6, ex_ + 5, ey_ + 4], fill=(15, 10, 10, 255))
            d.line([(ex_ - 15, ey_ - 21 - 6 * gasp), (ex_ + 15, ey_ - 19 - 3 * sg - 6 * gasp)], fill=(14, 10, 10, 255), width=6)
        if gasp > 0.3:
            d.ellipse([cx - 12, hy + 42 + bob, cx + 12, hy + 42 + 26 * gasp + bob], fill=(50, 16, 16, 255))
        else:
            d.line([(cx - 11, hy + 48 + bob), (cx + 11, hy + 48 + bob)], fill=(80, 40, 34, 255), width=4)
    img.alpha_composite(shade(hands, (w, h), HSKIN, 10, rim=RIM))
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    out = (img, cx * scale, 900 * scale)
    _HS[q] = out
    return out


def put_haruto(img, x, y, sc, pose="stand", alpha=1.0, **kw):
    spr, fx, fy = haruto(pose, **kw)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ the girl (the noppera-bo)
_GS = {}


def girl(pose="stand", face="blank", sleeve=1.0, tilt=0.0):
    """The faceless girl: a bone-white kimono with red spider lilies at the hem and sleeves, a red obi with a gold
    line, very long loose black hair, white tabi; a smooth pale face - no eyes, no nose, no mouth.
    pose: "crouch" (crouched by the railing, sleeve over her face, shoulders shaking) / "stand".
    sleeve 1 = her long sleeve hangs over her face, 0 = lowered. face: "blank" or "hidden".
    Returns (RGBA, feet_x, feet_y)."""
    q = (pose, face, round(sleeve, 1), round(tilt))
    if q in _GS:
        return _GS[q]
    w, h = 760, 1500
    cx = 380
    F = 1440
    rnd = np.random.default_rng(5)
    crouch = pose == "crouch"
    hy = 900 if crouch else 250                                         # face centre
    sy = hy + 150                                                       # shoulders

    if crouch:
        def moundf(d, s):
            d.ellipse([(cx - 250) * s, (hy - 40) * s, (cx + 250) * s, (F + 60) * s], fill=255)
            d.rectangle([(cx - 280) * s, (F - 120) * s, (cx + 280) * s, F * s], fill=255)

        def sleevesc(d, s):
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 120, hy + 40), (cx + sg * 300, hy + 160), (cx + sg * 330, F), (cx + sg * 160, F), (cx + sg * 90, hy + 220), s=s), fill=255)

        def hairc(d, s):                                                # the bowed head: crown + hair pouring down
            d.ellipse([(cx - 130) * s, (hy - 140) * s, (cx + 130) * s, (hy + 100) * s], fill=255)
            pts = [(cx - 126, hy - 40)] + zig((cx - 150, hy + 20), (cx - 170, F - 10), 14, 18, rnd, side=1)
            pts += zig((cx + 170, F - 10), (cx + 150, hy + 20), 14, 18, rnd, side=1) + [(cx + 126, hy - 40)]
            d.polygon(P_(*pts, s=s), fill=255)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        img.alpha_composite(shade(moundf, (w, h), KIMONO, 80, rim=GRIM, rim_strength=0.9))
        d = ImageDraw.Draw(img)
        for k in range(9):
            higanbana(d, cx - 230 + k * 58 + rnd.uniform(-10, 10), F - 60 + rnd.uniform(-30, 20), 34, rot_=k)
        sl = shade(sleevesc, (w, h), KIMONO, 50, rim=GRIM, rim_strength=0.9)
        sd = ImageDraw.Draw(sl)
        for sg in (-1, 1):
            for k in range(3):
                higanbana(sd, cx + sg * 240 + rnd.uniform(-20, 20), F - 160 - k * 70, 30, rot_=k)
        img.alpha_composite(sl)
        img.alpha_composite(shade(hairc, (w, h), GHAIR, 36, rim=GRIM, rim_strength=0.9))
        d = ImageDraw.Draw(img)
        for k in range(30):
            x = rnd.uniform(cx - 150, cx + 150); y = rnd.uniform(hy, F - 60)
            d.line([(x, y), (x + rnd.uniform(-6, 6), y + rnd.uniform(40, 120))], fill=(40, 34, 38, 255), width=3)
        out = (img, cx, F)
        _GS[q] = out
        return out

    def hairb(d, s):                                                    # a long black mass behind her, to the hips
        d.ellipse([(cx - 120) * s, (hy - 150) * s, (cx + 120) * s, (hy + 90) * s], fill=255)
        pts = zig((cx - 118, hy - 30), (cx - 165, 820), 14, 18, rnd, side=1) + zig((cx + 165, 820), (cx + 118, hy - 30), 14, 18, rnd, side=1)
        d.polygon(P_(*pts, s=s), fill=255)

    def bodyf(d, s):
        d.polygon(P_((cx - 118, sy), (cx + 118, sy), (cx + 140, 700), (cx + 150, F - 40), (cx + 175, F), (cx - 175, F), (cx - 150, F - 40), (cx - 140, 700), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 100 - 50) * s, (sy - 20) * s, (cx + sg * 100 + 50) * s, (sy + 80) * s], fill=255)

    def sleevesf(d, s):                                                 # long furisode sleeves hanging to the knees
        for sg in (-1, 1):
            if sg == 1 and sleeve > 0:
                continue
            d.rounded_rectangle([(cx + sg * 175 - 62) * s, (sy + 10) * s, (cx + sg * 175 + 62) * s, (sy + 640) * s], int(36 * s), fill=255)

    def coverf(d, s):                                                   # her raised arm: the sleeve hangs over her face
        ax0, ax1 = cx - 100, cx + 96
        top = hy - 50 + (1 - sleeve) * 520
        d.polygon(P_((cx + 120, sy + 10), (cx + 190, sy + 120), (ax1 + 20, top + 40), (ax1 - 40, top), s=s), fill=255)
        d.rounded_rectangle([ax0 * s, top * s, ax1 * s, (top + 470) * s], int(40 * s), fill=255)

    def facef(d, s):
        d.rectangle([(cx - 30) * s, (hy + 60) * s, (cx + 30) * s, (sy + 20) * s], fill=255)
        d.ellipse([(cx - 84) * s, (hy - 100) * s, (cx + 84) * s, (hy + 112) * s], fill=255)

    def hairf(d, s):                                                    # straight hime-cut bangs + side locks
        d.pieslice([(cx - 104) * s, (hy - 168) * s, (cx + 104) * s, (hy - 30) * s], 180, 360, fill=255)
        d.rectangle([(cx - 104) * s, (hy - 100) * s, (cx + 104) * s, (hy - 56) * s], fill=255)
        for sg in (-1, 1):
            d.polygon(P_((cx + sg * 78, hy - 70), (cx + sg * 112, hy - 70), (cx + sg * 116, hy + 300), (cx + sg * 80, hy + 300), (cx + sg * 72, hy + 40), s=s), fill=255)

    def tabi(d, s):
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 50 - 40) * s, (F - 24) * s, (cx + sg * 50 + 40) * s, (F + 20) * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hairb, (w, h), GHAIR, 40, rim=GRIM, rim_strength=0.8))
    img.alpha_composite(shade(bodyf, (w, h), KIMONO, 70, rim=GRIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    d.rectangle([cx - 132, 560, cx + 132, 640], fill=OBI + (255,))
    d.line([(cx - 132, 600), (cx + 132, 600)], fill=(220, 170, 70, 255), width=5)
    d.line([(cx - 40, sy + 10), (cx + 30, 560)], fill=(180, 174, 164, 255), width=6)
    d.line([(cx + 40, sy + 10), (cx - 10, 470)], fill=(180, 174, 164, 255), width=6)
    for k in range(9):
        higanbana(d, cx - 140 + k * 36 + rnd.uniform(-8, 8), F - 80 - (k % 3) * 70 + rnd.uniform(-10, 10), 36, rot_=k * 0.7)
    d.line([(cx, 640), (cx - 6, F)], fill=(196, 190, 180, 255), width=4)
    img.alpha_composite(shade(tabi, (w, h), (236, 234, 228), 10, rim=GRIM))
    img.alpha_composite(egg_shade(facef, (w, h), GSKIN, 70))
    img.alpha_composite(shade(hairf, (w, h), GHAIR, 18, rim=GRIM, rim_strength=0.9))
    sl = shade(sleevesf, (w, h), KIMONO, 46, rim=GRIM, rim_strength=0.9)
    sd = ImageDraw.Draw(sl)
    for sg in (-1, 1):
        if sg == 1 and sleeve > 0:
            continue
        for k in range(3):
            higanbana(sd, cx + sg * 175 + rnd.uniform(-20, 20), sy + 480 + k * 50, 28, rot_=k)
    img.alpha_composite(sl)
    if sleeve > 0:
        cv = shade(coverf, (w, h), KIMONO, 50, rim=GRIM, rim_strength=0.9)
        cd = ImageDraw.Draw(cv)
        top = hy - 50 + (1 - sleeve) * 520
        for k in range(4):
            higanbana(cd, cx - 80 + k * 52, top + 380 + (k % 2) * 40, 28, rot_=k)
        img.alpha_composite(cv)
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, center=(cx, hy))
    out = (img, cx, F)
    _GS[q] = out
    return out


def put_girl(img, x, y, sc, pose="stand", alpha=1.0, aura=0.0, **kw):
    spr, fx, fy = girl(pose, **kw)
    s_ = sc_spr(spr, sc)
    if aura > 0:
        al = s_.split()[3].filter(ImageFilter.GaussianBlur(max(4, 30 * sc)))
        lay = Image.new("RGBA", s_.size, (255, 50, 40, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (int(x - fx * sc), int(y - fy * sc)))
    return put_sprite(img, s_, x, y, fx * sc, fy * sc, alpha)


# ============================================================ big smooth faces (jump scares, glass, soba man)
_BF = {}


def bface(kind="girl"):
    """A big face for the scares: a smooth, egg-like face - no eyes, no nose, no mouth - with only a faint shadow where
    a brow and a nose should be. kind: girl (black hair parted, falling around it) / old (the soba man: short grey hair,
    a white hachimaki headband, an indigo collar) / man (a salaryman: short black hair, white collar, dark tie).
    Face centre (450, 560)."""
    if kind in _BF:
        return _BF[kind]
    w, h = 900, 1300
    cx, cy = 450, 560
    rnd = np.random.default_rng(11)

    def hairb(d, s):
        if kind == "girl":
            d.ellipse([(cx - 270) * s, (cy - 470) * s, (cx + 270) * s, (cy + 80) * s], fill=255)
            pts = zig((cx - 270, cy - 180), (cx - 330, h), 16, 26, rnd, side=1) + zig((cx + 330, h), (cx + 270, cy - 180), 16, 26, rnd, side=1)
            d.polygon(P_(*pts, s=s), fill=255)
        else:
            d.ellipse([(cx - 230) * s, (cy - 440) * s, (cx + 230) * s, (cy + 40) * s], fill=255)

    def neckf(d, s):
        d.rectangle([(cx - 120) * s, (cy + 250) * s, (cx + 120) * s, h * s], fill=255)
        if kind == "girl":                                              # shoulders in the white kimono
            d.ellipse([(cx - 420) * s, (cy + 520) * s, (cx + 420) * s, (h + 500) * s], fill=255)

    def collar(d, s):
        d.polygon(P_((cx - 330, h), (cx - 140, cy + 400), (cx, cy + 560), (cx + 140, cy + 400), (cx + 330, h), s=s), fill=255)

    def facef(d, s):
        d.ellipse([(cx - 225) * s, (cy - 360) * s, (cx + 225) * s, (cy + 370) * s], fill=255)
        if kind != "girl":
            for sg in (-1, 1):
                d.ellipse([(cx + sg * 205 - 30) * s, (cy - 60) * s, (cx + sg * 205 + 30) * s, (cy + 70) * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hc = {"girl": GHAIR, "old": (120, 116, 110), "man": (16, 14, 14)}[kind]
    img.alpha_composite(shade(hairb, (w, h), hc, 50, rim=GRIM, rim_strength=0.7))
    sk = {"girl": GSKIN, "old": (206, 186, 160), "man": (214, 200, 182)}[kind]
    img.alpha_composite(shade(neckf, (w, h), tuple(int(c * 0.7) for c in sk), 60, rim=GRIM))
    if kind == "girl":
        ImageDraw.Draw(img).polygon([(cx - 200, cy + 640), (cx, cy + 800), (cx + 200, cy + 640), (cx + 260, cy + 680), (cx, cy + 880), (cx - 260, cy + 680)], fill=(180, 172, 160, 255))
    if kind == "old":
        img.alpha_composite(shade(collar, (w, h), (36, 44, 78), 50, rim=GRIM))
        ImageDraw.Draw(img).line([(cx - 140, cy + 400), (cx - 10, cy + 560)], fill=(220, 214, 200, 255), width=22)
    elif kind == "man":
        img.alpha_composite(shade(collar, (w, h), (30, 30, 36), 50, rim=GRIM))
        ImageDraw.Draw(img).polygon([(cx - 100, cy + 420), (cx, cy + 560), (cx + 100, cy + 420)], fill=(230, 228, 222, 255))
        ImageDraw.Draw(img).polygon([(cx - 22, cy + 470), (cx + 22, cy + 470), (cx + 30, h), (cx - 30, h)], fill=(120, 20, 26, 255))
    img.alpha_composite(egg_shade(facef, (w, h), sk, 190, rim_strength=0.12))
    # the eerie part: soft, smooth shading only - a faint brow ridge and nose bump, an egg sheen
    a = np.asarray(img, np.float32).copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ridge = np.exp(-(((yy - (cy - 110)) / 40) ** 2)) * np.exp(-((np.abs(xx - cx) - 80) / 110) ** 2) * 0.10
    nose = np.exp(-(((xx - cx) / 26) ** 2)) * np.clip(1 - np.abs(yy - (cy + 20)) / 120, 0, 1) * 0.07
    sheen = np.exp(-(((xx - (cx - 70)) / 80) ** 2 + ((yy - (cy - 170)) / 100) ** 2)) * 0.14
    inside = (a[..., 3] > 200) & ((xx - cx) ** 2 / 225 ** 2 + (yy - cy) ** 2 / 370 ** 2 < 1)
    a[..., :3] = np.where(inside[..., None], a[..., :3] * (1 - ridge - nose)[..., None] + 255 * sheen[..., None], a[..., :3])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    if kind == "girl":
        def hairf(d_, s):
            d_.pieslice([(cx - 240) * s, (cy - 470) * s, (cx + 240) * s, (cy - 200) * s], 180, 360, fill=255)
            for sg in (-1, 1):
                pts = [(cx + sg * 6, cy - 470), (cx + sg * 230, cy - 380)]
                pts += zig((cx + sg * 245, cy - 300), (cx + sg * 260, h), 18, 24, rnd, side=sg)
                pts += [(cx + sg * 190, h)] + zig((cx + sg * 190, h - 40), (cx + sg * 175, cy - 200), 12, 12, rnd, side=sg) + [(cx + sg * 80, cy - 360)]
                d_.polygon(P_(*pts, s=s), fill=255)
        img.alpha_composite(shade(hairf, (w, h), GHAIR, 30, rim=GRIM, rim_strength=0.8))
    elif kind == "old":                                                 # the white hachimaki
        d.rounded_rectangle([cx - 225, cy - 330, cx + 225, cy - 270], 24, fill=(236, 232, 222, 255))
        d.line([(cx + 200, cy - 300), (cx + 280, cy - 250)], fill=(236, 232, 222, 255), width=20)
    else:
        d.pieslice([cx - 215, cy - 440, cx + 215, cy - 160], 180, 360, fill=(16, 14, 14, 255))
    _BF[kind] = img
    return img


def put_bface(img, x, y, scale, t, kind="girl", tilt=0.0, aura=0.7, alpha=1.0, squash=1.0):
    fimg = bface(kind)
    cxf, cyf = 450, 560
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale * squash)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale * squash)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (255, 50, 40, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    return img


def bface_full(t, t0, kind="girl", scale=1.3, y=880, bg=(5, 4, 4), tilt=0.0, x=540):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_bface(img, x, y + 120 * ss(t, t0, t0 + 0.15), scale, t, kind=kind, aura=0.9, tilt=tilt)


# ============================================================ shared bits of the world
def city_line(img, base, seed=3, x0=0, x1=W, hmin=60, hmax=320, tower=None, col=(18, 10, 18)):
    """Tokyo at night on the horizon: dark towers with a few lit windows, red aviation lights (returned so they can
    blink), and optionally the lattice of Tokyo Tower glowing orange-red."""
    r = np.random.default_rng(seed)
    d = ImageDraw.Draw(img)
    lights = []
    x = x0 - 20
    while x < x1:
        wd = r.uniform(40, 130); hh = r.uniform(hmin, hmax) * (1.4 if r.random() < 0.15 else 1.0)
        d.rectangle([x, base - hh, x + wd, base], fill=col + (255,))
        for _ in range(int(wd * hh / 900)):
            wx, wy = r.uniform(x + 4, x + wd - 8), r.uniform(base - hh + 8, base - 6)
            c = (255, 196, 130, int(r.uniform(60, 170))) if r.random() < 0.8 else (255, 80, 60, 160)
            d.rectangle([wx, wy, wx + 4, wy + 3], fill=c)
        if hh > 150:
            lights.append((x + wd / 2, base - hh - 4))
        x += wd + r.uniform(-10, 18)
    if tower:
        tx, th = tower
        pts = [(tx - th * 0.17, base), (tx - th * 0.05, base - th * 0.55), (tx - th * 0.02, base - th * 0.85), (tx, base - th),
               (tx + th * 0.02, base - th * 0.85), (tx + th * 0.05, base - th * 0.55), (tx + th * 0.17, base)]
        d.polygon(pts, fill=(200, 70, 34, 255))
        d.polygon([(tx - th * 0.1, base), (tx, base - th * 0.38), (tx + th * 0.1, base)], fill=col + (255,))
        for yy in (0.33, 0.6):
            d.rectangle([tx - th * 0.07, base - th * yy - 6, tx + th * 0.07, base - th * yy + 4], fill=(240, 150, 80, 255))
        for k in range(1, 14):
            u = k / 14
            y = base - th * 0.85 * u
            hw = th * 0.17 * (1 - u) ** 1.25 + 2
            d.line([(tx - hw, y), (tx + hw, y)], fill=(120, 30, 20, 255), width=2)
        lights.append((tx, base - th - 4))
    return lights


def blink_lights(img, lights, t, k=1.0):
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(lights):
        on = (math.sin(t * 2.4 + i * 1.7) > 0.2)
        if on:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 60, 40, int(255 * k)))
    return img


_WIL = {}


def willow(h=900, seed=0, phase=0):
    """A weeping willow: a dark leaning trunk splitting into branches that arch up and out, then a curtain of thin
    strands with tiny leaves falling from them, a few tips caught by the red light. phase 0..3 = sway."""
    key = (h, seed, phase)
    if key in _WIL:
        return _WIL[key]
    r = np.random.default_rng(seed)
    w = int(h * 1.0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w * 0.5
    tw = max(3, int(h * 0.035))
    top = (cx - h * 0.04, h * 0.42)
    d.line([(cx, h), (cx + h * 0.01, h * 0.7), top], fill=(18, 13, 13, 255), width=tw, joint="curve")
    sw = math.sin(phase * math.pi / 2) * h * 0.018
    tips = []
    for k in range(9):                                                  # arching branches
        ang = -math.pi / 2 + r.uniform(-1.25, 1.25)
        L = h * r.uniform(0.22, 0.36)
        mx, my = top[0] + math.cos(ang) * L * 0.5, top[1] + math.sin(ang) * L * 0.6 - h * 0.04
        ex, ey = top[0] + math.cos(ang) * L, top[1] + math.sin(ang) * L * 0.55
        d.line([top, (mx, my), (ex, ey)], fill=(18, 13, 13, 255), width=max(2, int(tw * 0.45)), joint="curve")
        tips += [(mx + (ex - mx) * u, my + (ey - my) * u) for u in np.linspace(0, 1, 6)]
    for k in range(170):                                                # the hanging curtain
        x0, y0 = tips[r.integers(len(tips))]
        x0 += r.uniform(-h * 0.04, h * 0.04); y0 += r.uniform(-h * 0.02, h * 0.03)
        L = h * r.uniform(0.25, 0.62)
        if y0 + L > h * 0.98:
            L = h * 0.98 - y0
        g = r.uniform(0.6, 1.25)
        col = (int(14 * g), int(30 * g), int(22 * g), 255)
        pts = [(x0 + sw * (u ** 2) * r.uniform(0.6, 1.4) + h * 0.01 * math.sin(u * 3 + k), y0 + L * u) for u in np.linspace(0, 1, 10)]
        d.line(pts, fill=col, width=max(1, int(h * 0.0035)))
        for (px, py) in pts[2::2]:                                      # little leaves
            lw = h * 0.006
            d.ellipse([px - lw, py - lw * 2.2, px + lw, py + lw * 2.2], fill=col)
        if r.random() < 0.14:
            px, py = pts[-1]
            d.ellipse([px - h * .005, py - h * .012, px + h * .005, py + h * .012], fill=(160, 46, 40, 255))
    im = im.filter(ImageFilter.GaussianBlur(0.5))
    _WIL[key] = im
    return im


def lamp_head(d, x, y, sc, on=True):
    """An old-fashioned street lamp head: a cap, a glass box glowing pale, a finial."""
    d.polygon([(x - 26 * sc, y - 34 * sc), (x + 26 * sc, y - 34 * sc), (x, y - 58 * sc)], fill=(20, 18, 20, 255))
    d.rectangle([x - 18 * sc, y - 34 * sc, x + 18 * sc, y + 8 * sc], fill=(236, 230, 214, 255) if on else (60, 56, 52, 255))
    d.rectangle([x - 22 * sc, y + 8 * sc, x + 22 * sc, y + 14 * sc], fill=(20, 18, 20, 255))


# ============================================================ the slope (wide, looking up Kii-no-kuni-zaka)
class Slope:
    """One-point perspective up the old slope: the black moat with willows on the left behind a low railing, the road
    with a worn centre line and とまれ ("STOP") painted on it, a tall ishigaki stone wall with black pines on the
    right, old street lamps, a red moon over Tokyo's towers and Tokyo Tower, and far up the slope the red lantern of
    a soba stall. z = distance, side = metres right of the centre line."""
    VX, VY, F, EYE = 615, 720, 360, 1300

    def x(self, z, side):
        return self.VX + side * self.F / z

    def y(self, z, hgt=0.0):
        return self.VY + (self.EYE - hgt * self.F) / z

    def at(self, z, side):
        return self.x(z, side), self.y(z), 0.7 / z

    def __init__(self):
        out = to_img(moon_sky(moon=(300, 360), r=105, top=(6, 2, 8), mid=(34, 8, 20), bot=(96, 22, 30), ym=0.55))
        self.lights = city_line(out, 742, seed=4, hmin=40, hmax=230, tower=(150, 300))
        d = ImageDraw.Draw(out)
        # the far bank of the moat (left) and its pines
        d.polygon([(0, 735), (610, 738), (610, 760), (0, 790)], fill=(12, 12, 14, 255))
        r = np.random.default_rng(9)
        for k in range(14):
            px = r.uniform(0, 560); ph = r.uniform(30, 80)
            d.ellipse([px - ph * .8, 742 - ph, px + ph * .8, 742 - ph * .2], fill=(10, 12, 12, 255))
        # water
        wat = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(wat)
        wd.polygon([(0, 790), (610, 760), (self.x(60, -4.3), self.y(60)), (0, 1236)], fill=(10, 8, 16, 255))
        a = np.asarray(wat, np.float32).copy()
        yy = np.arange(H)[:, None].astype(np.float32)
        a[..., :3] += (np.clip((yy - 760) / 500, 0, 1) * 10)[..., None] * (a[..., 3:] > 0)
        out.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"))
        # road + pavement
        zs = [1.02, 80]
        L = [(self.x(z, -4.0), self.y(z)) for z in zs]; R = [(self.x(z, 4.0), self.y(z)) for z in zs]
        d = ImageDraw.Draw(out)
        d.polygon([L[0], L[1], R[1], R[0]], fill=(24, 20, 24, 255))
        PL = [(self.x(z, -4.3), self.y(z)) for z in zs]                  # left kerb / pavement strip
        d.polygon([PL[0], PL[1], L[1], L[0]], fill=(44, 40, 42, 255))
        for side in (-3.6, 3.6):
            d.line([(self.x(1.02, side), self.y(1.02)), (self.x(80, side), self.y(80))], fill=(150, 146, 140, 255), width=3)
        z = 1.3
        while z < 70:                                                   # worn centre dashes
            d.polygon([(self.x(z, -.08), self.y(z)), (self.x(z + 2, -.08), self.y(z + 2)), (self.x(z + 2, .08), self.y(z + 2)), (self.x(z, .08), self.y(z))], fill=(120, 112, 100, 255))
            z += 4.5 * (1 + z / 20)
        # とまれ painted on the road (STOP)
        ti = text_img("とまれ", jfont(160), fill=(208, 200, 190, 255), pad=10)
        z0, z1 = 3.6, 5.0
        tw = int((self.x(z0, 1.3) - self.x(z0, -1.3))); th_ = int(self.y(z0) - self.y(z1))
        ti = ti.resize((max(1, tw), max(1, th_)), Image.LANCZOS)
        texts = [(with_alpha(ti, 0.7), (int(self.x(z0, -1.3)), int(self.y(z1))))]
        # right ishigaki wall
        zs2 = [1.6, 80]
        base = [(self.x(z, 4.6), self.y(z)) for z in zs2]; top = [(self.x(z, 4.6), self.y(z, 5.5)) for z in zs2]
        d.polygon([base[0], base[1], top[1], top[0]], fill=(52, 44, 46, 255))
        for hh in np.arange(0.5, 5.5, 0.55):
            d.line([(self.x(1.6, 4.6), self.y(1.6, hh)), (self.x(80, 4.6), self.y(80, hh))], fill=(30, 24, 26, 255), width=3)
        for i, hh in enumerate(np.arange(0.0, 5.5, 0.55)):
            z = 1.7 + (i % 2) * 0.6
            while z < 60:
                xx = self.x(z, 4.6)
                d.line([(xx, self.y(z, hh)), (xx, self.y(z, hh + 0.55))], fill=(30, 24, 26, 255), width=max(1, int(6 / z * 2)))
                z *= 1.32
        # pines on the wall
        for k in range(16):
            z = 3.0 * 1.25 ** k
            if z > 70:
                break
            xx, yy_ = self.x(z, 5.6), self.y(z, 5.5)
            s_ = self.F / z
            for j in range(3):
                d.ellipse([xx - 2.6 * s_ + j * .6 * s_, yy_ - (1.6 + j * 1.1) * s_, xx + 1.6 * s_ - j * .4 * s_, yy_ - (0.4 + j * 1.1) * s_], fill=(10, 14, 12, 255))
            d.line([(xx, yy_), (xx - .3 * s_, yy_ - 3.0 * s_)], fill=(14, 10, 10, 255), width=max(2, int(.25 * s_)))
        # railing on the left: stone posts + two black pipes
        posts = []
        z = 2.6
        while z < 70:
            posts.append(z); z *= 1.18
        for z0_, z1_ in zip(posts[:-1], posts[1:]):
            for hh in (0.55, 1.0):
                d.line([(self.x(z0_, -4.3), self.y(z0_, hh)), (self.x(z1_, -4.3), self.y(z1_, hh))], fill=(10, 8, 10, 255), width=max(2, int(0.07 * self.F / z0_)))
        for z in posts:
            xx = self.x(z, -4.3); s_ = self.F / z
            d.rectangle([xx - .12 * s_, self.y(z, 1.15), xx + .12 * s_, self.y(z)], fill=(96, 90, 86, 255))
            d.polygon([(xx - .14 * s_, self.y(z, 1.15)), (xx + .14 * s_, self.y(z, 1.15)), (xx, self.y(z, 1.3))], fill=(110, 104, 100, 255))
        # lamps + light pools
        self.lamps = []
        for z in (4.2, 9.0, 18.0, 36.0):
            xx = self.x(z, -4.0); s_ = self.F / z
            d.line([(xx, self.y(z)), (xx, self.y(z, 4.6))], fill=(22, 20, 22, 255), width=max(2, int(.14 * s_)))
            d.line([(xx, self.y(z, 4.5)), (xx + .6 * s_, self.y(z, 4.5))], fill=(22, 20, 22, 255), width=max(2, int(.08 * s_)))
            self.lamps.append((xx + .6 * s_, self.y(z, 4.35), s_ / 90))
        a = to_arr(out)
        yy, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
        for (lx, ly, sc) in self.lamps:
            gy = ly + 4.35 * 90 * sc
            pool = np.exp(-(((xx_ - lx) / (260 * sc)) ** 2 + ((yy - gy) / (60 * sc)) ** 2))
            a += pool[..., None] * np.array([90, 70, 64], np.float32) * (yy > self.VY)[..., None]
            streak = np.exp(-((xx_ - lx - 40 * sc) / (34 * sc + 4)) ** 2) * np.clip((yy - gy) / (500 * sc + 40), 0, 1) * np.exp(-np.clip(yy - gy, 0, None) / (900 * sc + 80))
            a += streak[..., None] * np.array([120, 70, 60], np.float32) * 0.8
        out = to_img(a)
        for (lx, ly, sc) in self.lamps:
            lamp_head(ImageDraw.Draw(out), lx, ly, sc * 1.6)
        # the soba stall far up the slope: a tiny cart under its red lantern
        sx_, sy_ = self.x(42, 3.0), self.y(42)
        d = ImageDraw.Draw(out)
        d.rectangle([sx_ - 12, sy_ - 16, sx_ + 12, sy_], fill=(40, 26, 20, 255)); d.polygon([(sx_ - 16, sy_ - 16), (sx_ + 16, sy_ - 16), (sx_, sy_ - 24)], fill=(30, 20, 16, 255))
        self.stall = (sx_ + 8, sy_ - 12)
        # the 紀伊国坂 sign on the wall
        sg = Image.new("RGBA", (70, 250), (0, 0, 0, 0)); sd = ImageDraw.Draw(sg)
        sd.rectangle([0, 0, 69, 249], fill=(214, 206, 190, 255), outline=(40, 30, 26, 255), width=4)
        for i, ch in enumerate("紀伊国坂"):
            sd.text((35, 34 + i * 58), ch, font=jfont(48, serif=True), fill=(20, 14, 12, 255), anchor="mm")
        z = 6.0; s_ = self.F / z
        sg = sg.resize((int(.55 * s_), int(1.9 * s_)), Image.LANCZOS)
        texts.append((sg, (int(self.x(z, 4.4) - sg.width), int(self.y(z, 2.6)))))
        self.plate_nt = out.copy()                                      # no writing: for the mirrored downhill view
        for im_, xy in texts:
            out.alpha_composite(im_, xy)
        self.plate = out
        # near foreground: a blurred willow curtain at the top-left
        self.wil = [(-5.2, 3.4, 900, 1), (-6.0, 8.0, 900, 2), (-6.5, 16.0, 900, 3), (-7.0, 32.0, 900, 4)]

    def frame(self, t, mid=None, front=None, fog_k=0.5, lamp_k=1.0, flicker=0.0, stall=1.0, moon_ref=0.0, flip=False, station=0.0):
        img = (self.plate_nt if flip else self.plate).copy()
        blink_lights(img, self.lights, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for j in range(16 if moon_ref > 0 else 0):                                             # the moon's broken road on the moat
            y = 800 + j * 22 + 2 * math.sin(t * 2 + j)
            if y > 1150:
                break
            hw = (30 + j * 4) * (0.6 + 0.4 * math.sin(t * 3 + j * 1.7))
            xc = 300 + 8 * math.sin(t * 1.3 + j * 0.9) - j * 6
            d.line([(xc - hw, y), (xc + hw, y)], fill=(220, 70, 52, int(150 * moon_ref * (1 - j / 18))), width=3)
        img.alpha_composite(ov)
        for (side, z, hh, seed) in self.wil[::-1]:
            ph = int((t * 1.2 + seed) % 4)
            sp = willow(hh, seed, ph)
            s_ = (self.F / z) * 7.0 / hh
            sp = sc_spr(sp, s_)
            img.alpha_composite(sp, (int(self.x(z, side) - sp.width / 2), int(self.y(z) - sp.height + 10)))
        a = to_arr(img)
        for i, (lx, ly, sc) in enumerate(self.lamps):
            k = lamp_k * (1.0 if flicker <= 0 else (0.25 if (int(t * 17 + i * 3) % 5 == 0 and flicker > 0.5) else 1 - 0.5 * flicker * (math.sin(t * 40 + i) > 0.6)))
            add_glow(a, gsp(int(220 * sc + 20), (255, 236, 214), 1.6), lx, ly, 0.55 * k)
            add_glow(a, gsp(int(520 * sc + 40), (255, 90, 70), 2.0), lx, ly, 0.25 * k)
        sx_, sy_ = self.stall
        add_glow(a, gsp(40, (255, 50, 40), 1.4), sx_, sy_, 0.9 * stall * (0.85 + 0.15 * math.sin(t * 5)))
        img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, fog_k * 0.6, 690, 900, speed=16, col=(120, 60, 60))
        fog(img, t, fog_k * 0.5, 900, 1500, speed=24, col=(90, 70, 74), off=250)
        for fn in (front or []):
            img = fn(img, t) or img
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        if station > 0:                                                 # the station far down the slope: bright lights
            a = to_arr(img)
            sx2 = W - self.VX if flip else self.VX
            add_glow(a, gsp(330, (230, 255, 240), 1.3), sx2, self.VY + 4, 0.55 * station)
            img = to_img(a)
            sgn = text_img("赤坂見附 Akasaka-mitsuke", jfont(30), fill=(20, 40, 30, 255), pad=8)
            box = Image.new("RGBA", (sgn.width + 24, sgn.height + 10), (226, 246, 236, 255))
            box.alpha_composite(sgn, (12, 5))
            ImageDraw.Draw(box).rectangle([0, 0, 18, box.height], fill=(40, 160, 90, 255))
            img.alpha_composite(with_alpha(box, station), (int(sx2 - box.width / 2), int(self.VY - 60)))
        return img


_SL = None


def slope():
    global _SL
    if _SL is None:
        _SL = Slope()
    return _SL


# ============================================================ the moat railing (close)
class Moat:
    """Close on the railing by the old moat: granite posts with pyramid tops and two black iron bars, the black water
    with the red moon's road and a lamp's reflection, the far bank's stone wall and pines, Tokyo's towers, a weeping
    willow hanging into frame from the top-left, a lamp post on the right, wet stone paving in front."""
    RY = 1430                                                           # pavement line where people stand

    def __init__(self):
        out = to_img(moon_sky(moon=(760, 300), r=120, top=(6, 2, 8), mid=(36, 8, 20), bot=(100, 24, 30), ym=0.5))
        self.lights = city_line(out, 790, seed=7, hmin=50, hmax=260, tower=(260, 330))
        d = ImageDraw.Draw(out)
        d.polygon([(0, 790), (W, 790), (W, 880), (0, 900)], fill=(34, 28, 30, 255))          # far stone bank
        for k in range(30):
            y = 800 + (k % 4) * 22
            x = (k * 97) % W
            d.line([(x, y), (x + 60, y)], fill=(20, 16, 18, 255), width=3)
        r = np.random.default_rng(12)
        for k in range(18):
            px = r.uniform(0, W); ph = r.uniform(40, 110)
            d.ellipse([px - ph, 800 - ph, px + ph, 800 - ph * .1], fill=(10, 12, 12, 255))
        d.rectangle([0, 900, W, 1380], fill=(8, 7, 14, 255))                                # water
        d.line([(0, 900), (W, 880)], fill=(60, 30, 34, 255), width=3)
        # paving
        for y in range(1380, H, 3):
            k = (y - 1380) / (H - 1380)
            d.line([(0, y), (W, y)], fill=(int(30 + 26 * k), int(26 + 20 * k), int(30 + 18 * k), 255), width=3)
        for j in range(8):
            y = 1400 + 70 * j * (1 + j * 0.25)
            d.line([(0, y), (W, y)], fill=(18, 14, 16, 255), width=3)
            for i in range(-4, 8):
                x = 540 + (i * 240 + (j % 2) * 120 - 540) * (1 + j * 0.25)
                d.line([(x, y), (x + (x - 540) * 0.1, y + 70 * (1 + j * 0.25))], fill=(18, 14, 16, 255), width=3)
        # railing: posts + bars, receding slightly to the right
        self.posts = []
        for i in range(6):
            x = -60 + i * 250 - i * i * 6
            s = 1.0 - i * 0.05
            self.posts.append((x, s))
        rail = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rail)
        for (x0, s0), (x1, s1) in zip(self.posts[:-1], self.posts[1:]):
            for hb in (0.45, 0.8):
                rd.line([(x0, self.RY - 300 * s0 * hb), (x1, self.RY - 300 * s1 * hb)], fill=(14, 12, 14, 255), width=int(16 * s0))
        pm = D5.smooth_mask(lambda dd, s: [dd.rectangle([(x - 34 * sc) * s, (self.RY - 300 * sc) * s, (x + 34 * sc) * s, (self.RY + 6) * s], fill=255) or
                                           dd.polygon([((x - 40 * sc) * s, (self.RY - 300 * sc) * s), ((x + 40 * sc) * s, (self.RY - 300 * sc) * s), (x * s, (self.RY - 350 * sc) * s)], fill=255)
                                           for x, sc in self.posts], (W, H))
        rail.alpha_composite(inflate21(pm, (110, 104, 100), radius=22, rim=(255, 90, 66), rim_strength=0.8))
        self.rail = rail
        self.base = out
        lp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lp)
        ld.rectangle([936, 520, 956, self.RY + 40], fill=(20, 18, 20, 255))
        ld.line([(946, 540), (1010, 540)], fill=(20, 18, 20, 255), width=10)
        lamp_head(ld, 1010, 560, 2.2)
        self.lamp = lp
        self.lamp_xy = (1010, 548)

    def frame(self, t, mid=None, front=None, fog_k=0.5, lamp_k=1.0, flicker=0.0, before_rail=None):
        img = self.base.copy()
        blink_lights(img, self.lights, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for j in range(22):                                             # moon + lamp reflections on the black water
            y = 905 + j * 21 + 2 * math.sin(t * 2 + j)
            hw = (26 + j * 5) * (0.6 + 0.4 * math.sin(t * 3 + j * 1.7))
            xc = 760 + 10 * math.sin(t * 1.3 + j * 0.9)
            d.line([(xc - hw, y), (xc + hw, y)], fill=(220, 70, 52, int(160 * (1 - j / 24))), width=4)
            xl = 1010 + 6 * math.sin(t * 1.7 + j)
            d.line([(xl - hw * .4, y + 8), (xl + hw * .4, y + 8)], fill=(240, 226, 206, int(110 * lamp_k * (1 - j / 24))), width=3)
        img.alpha_composite(ov)
        for fn in (before_rail or []):
            img = fn(img, t) or img
        fog(img, t, fog_k * 0.5, 760, 1000, speed=14, col=(110, 60, 60))
        img.alpha_composite(self.rail)
        img.alpha_composite(self.lamp)
        ph = int((t * 1.3) % 4)
        wl = willow(1250, 21, ph)
        img.alpha_composite(wl, (-560, -330))
        for fn in (mid or []):
            img = fn(img, t) or img
        a = to_arr(img)
        k = lamp_k
        if flicker > 0 and (int(t * 15) % 4 == 0 or math.sin(t * 33) > 0.7):
            k *= 1 - 0.75 * flicker
        lx, ly = self.lamp_xy
        add_glow(a, gsp(130, (255, 240, 220), 1.5), lx, ly, 0.75 * k)
        add_glow(a, gsp(520, (255, 90, 70), 2.0), lx, ly, 0.35 * k)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        img = to_img(a)
        fog(img, t, fog_k * 0.4, 1200, 1700, speed=22, col=(90, 70, 74), off=120)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_MO = None


def moat():
    global _MO
    if _MO is None:
        _MO = Moat()
    return _MO


# ============================================================ inside the phone booth (POV)
class Booth:
    """Hiding inside an old phone booth, looking out through the glass door: grey-green metal frames, grimy glass with
    streaks, a fluorescent light on the ceiling (it dies), the green public phone with its coiled cord and a phone
    book on the shelf, and outside the moat railing and the street lamp, blurred."""

    def __init__(self):
        mo = moat()
        bg = mo.frame(0.0, fog_k=0.6)
        self.outside = dof(bg, 7)
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        col = (46, 64, 56, 255)
        d.rectangle([0, 0, W, 150], fill=(30, 34, 32, 255))                                  # ceiling
        d.rectangle([300, 40, 780, 100], fill=(200, 210, 200, 255))                          # the light tube cover
        for x0, x1 in ((0, 70), (1010, W), (232, 260)):
            d.rectangle([x0, 150, x1, H], fill=col)
        d.rectangle([0, 150, W, 186], fill=col); d.rectangle([0, 1230, W, 1262], fill=col)
        d.rounded_rectangle([260, 1100, 292, 1380], 12, fill=(150, 156, 150, 255))         # door handle
        self.frame_l = fr
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        r = np.random.default_rng(3)
        for _ in range(40):                                                                 # streaks + grime
            x = r.uniform(70, 1010); y = r.uniform(190, 1700)
            gd.line([(x, y), (x + r.uniform(-20, 20), y + r.uniform(60, 260))], fill=(200, 210, 200, int(r.uniform(10, 30))), width=int(r.uniform(2, 8)))
        for _ in range(3):
            x = r.uniform(100, 900)
            gd.polygon([(x, 190), (x + 140, 190), (x - 160, 1230), (x - 300, 1230)], fill=(220, 230, 225, 14))
        self.glass = gl.filter(ImageFilter.GaussianBlur(2))
        # the green phone on its shelf (bottom-left), the phone book
        ph = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(ph)
        pd.polygon([(0, 1540), (560, 1500), (620, 1560), (0, 1640)], fill=(70, 66, 60, 255))
        pm = D5.smooth_mask(lambda dd, s: dd.rounded_rectangle([90 * s, 1100 * s, 400 * s, 1520 * s], int(30 * s), fill=255), (W, H))
        ph.alpha_composite(inflate21(pm, (44, 120, 76), radius=40, rim=(255, 110, 80), rim_strength=0.8))
        hm = D5.smooth_mask(lambda dd, s: dd.rounded_rectangle([60 * s, 1130 * s, 130 * s, 1440 * s], int(30 * s), fill=255), (W, H))
        ph.alpha_composite(inflate21(hm, (150, 156, 150), radius=24, rim=(255, 110, 80)))
        pd = ImageDraw.Draw(ph)
        pd.rectangle([170, 1160, 360, 1210], fill=(150, 190, 150, 255))                      # tiny LCD
        pd.text((265, 1185), "¥10", font=font(INTER_SB, 30), fill=(20, 40, 20, 255), anchor="mm")
        for i in range(4):
            for j in range(3):
                pd.rounded_rectangle([180 + j * 62, 1250 + i * 58, 226 + j * 62, 1290 + i * 58], 8, fill=(220, 220, 210, 255))
        pts = [(110 + 14 * math.sin(k * 1.3), 1440 + k * 9) for k in range(12)]
        pd.line(pts, fill=(20, 20, 20, 255), width=8)
        bk = D5.smooth_mask(lambda dd, s: dd.rectangle([420 * s, 1420 * s, 600 * s, 1520 * s], fill=255), (W, H))
        ph.alpha_composite(inflate21(bk, (180, 160, 60), radius=14, rim=(255, 110, 80)))
        ImageDraw.Draw(ph).text((510, 1470), "電話帳", font=jfont(36), fill=(30, 26, 16, 255), anchor="mm")
        self.phone = ph

    def frame(self, t, outside=None, on_glass=None, light=1.0, flicker=0.0, shake=0.0):
        img = self.outside.copy()
        blink_lights(img, moat().lights, t)
        for fn in (outside or []):
            img = fn(img, t) or img
        a = to_arr(img) * (0.75 + 0.25 * (1 - light))
        lk = light
        if flicker > 0 and (int(t * 13) % 3 == 0):
            lk *= 0.2
        img = to_img(a)
        for fn in (on_glass or []):
            img = fn(img, t) or img
        img.alpha_composite(with_alpha(self.glass, 0.5 + 0.5 * lk))
        img.alpha_composite(self.frame_l)
        img.alpha_composite(self.phone)
        a = to_arr(img)
        if lk > 0:
            add_glow(a, gsp(500, (220, 255, 230), 1.4), 540, 70, 0.55 * lk)
            a = a * (0.55 + 0.45 * lk) + np.array([6, 14, 10], np.float32) * lk
        return to_img(a)


_BO = None


def booth():
    global _BO
    if _BO is None:
        _BO = Booth()
    return _BO


_HAND = {}


def hand_spr(skin=GSKIN, flip=False, sc=1.0):
    """A pale hand, palm towards us, fingers spread (pressed on the glass / wiping a face). Cached sprite, centre = palm."""
    key = (skin, flip, round(sc, 2))
    if key in _HAND:
        return _HAND[key]
    S = 420

    def hm(d, s):
        x, y = S / 2, S * 0.62
        d.ellipse([(x - 62) * s, (y - 72) * s, (x + 62) * s, (y + 72) * s], fill=255)
        for dx, ln in [(-50, 110), (-18, 140), (16, 150), (48, 130)]:
            dx = -dx if flip else dx
            d.line([((x + dx) * s, (y - 40) * s), ((x + dx * 1.3) * s, (y - 40 - ln) * s)], fill=255, width=int(30 * s))
            d.ellipse([((x + dx * 1.3) - 15) * s, ((y - 40 - ln) - 15) * s, ((x + dx * 1.3) + 15) * s, ((y - 40 - ln) + 15) * s], fill=255)
        tx = 70 if not flip else -70
        d.line([((x + tx * .5) * s, (y + 10) * s), ((x + tx * 1.4) * s, (y - 50) * s)], fill=255, width=int(32 * s))
        d.rectangle([(x - 46) * s, (y + 40) * s, (x + 46) * s, S * s], fill=255)
    m = D5.smooth_mask(hm, (S, S))
    h_ = inflate21(m, skin, radius=22, rim=GRIM, rim_strength=0.45)
    if sc != 1.0:
        h_ = sc_spr(h_, sc)
    _HAND[key] = (h_, h_.width / 2, h_.height * 0.62)
    return _HAND[key]


def palm(img, x, y, sc, flip=False, alpha=1.0, skin=GSKIN):
    spr, fx, fy = hand_spr(skin, flip, sc)
    return put_sprite(img, spr, x, y, fx, fy, alpha)


def cat(img, x, y, sc, t):
    """A black cat darting across: low body, tail up, two green-white eye glints."""
    d = ImageDraw.Draw(img)
    ph = math.sin(t * 30)
    d.ellipse([x - 90 * sc, y - 40 * sc, x + 70 * sc, y + 20 * sc], fill=(8, 6, 8, 255))
    d.ellipse([x + 40 * sc, y - 70 * sc, x + 110 * sc, y - 10 * sc], fill=(8, 6, 8, 255))
    d.polygon([(x + 50 * sc, y - 56 * sc), (x + 58 * sc, y - 92 * sc), (x + 74 * sc, y - 62 * sc)], fill=(8, 6, 8, 255))
    d.polygon([(x + 84 * sc, y - 62 * sc), (x + 100 * sc, y - 94 * sc), (x + 106 * sc, y - 56 * sc)], fill=(8, 6, 8, 255))
    d.line([(x - 86 * sc, y - 20 * sc), (x - 140 * sc, y - 80 * sc), (x - 130 * sc, y - 130 * sc)], fill=(8, 6, 8, 255), width=int(14 * sc), joint="curve")
    for k, sg in enumerate((-1, 1)):
        lx = x + (sg * 50 + 10 * ph * sg) * sc
        d.line([(lx, y), (lx + 20 * sc * ph * sg, y + 50 * sc)], fill=(8, 6, 8, 255), width=int(14 * sc))
    for ex in (68, 92):
        d.ellipse([x + ex * sc - 6 * sc, y - 46 * sc, x + ex * sc + 6 * sc, y - 38 * sc], fill=(200, 255, 200, 255))
    return img


# ============================================================ the soba stall
class Yatai:
    """A night soba stall under the stone wall: a small wooden cart with a gabled roof, indigo noren curtains with
    white そば, a red paper chochin lantern with そば in black, a steaming pot, bowls and a chopstick box on the counter,
    a wooden wheel, a bench; behind, the dark stone wall and pines. The old man stands behind the counter."""

    def __init__(self):
        out = to_img(vgrad((14, 4, 8), (30, 10, 16), (16, 10, 12), ym=0.5))
        d = ImageDraw.Draw(out)
        for i in range(14):                                                                 # stone wall behind
            y = 420 + i * 70
            for j in range(9):
                x = (j * 140 + (i % 2) * 70) - 70
                d.rounded_rectangle([x + 4, y + 4, x + 136, y + 66], 14, fill=(40 + (i * 7 + j * 13) % 14, 32, 34, 255))
        r = np.random.default_rng(4)
        for k in range(10):
            px = r.uniform(0, W); ph = r.uniform(80, 160)
            d.ellipse([px - ph * 1.4, 300 - ph, px + ph * 1.4, 300 + ph * .3], fill=(10, 12, 12, 255))
        self.bg = dof(out, 4)
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wood = (104, 66, 40)
        # roof + posts
        pm = D5.smooth_mask(lambda dd, s: [dd.rectangle([x0 * s, 560 * s, x1 * s, 1640 * s], fill=255) for x0, x1 in ((150, 190), (890, 930))], (W, H))
        c.alpha_composite(inflate21(pm, wood, radius=16, rim=(255, 110, 70)))
        rm = D5.smooth_mask(lambda dd, s: dd.polygon([(60 * s, 600 * s), (540 * s, 420 * s), (1020 * s, 600 * s), (1020 * s, 640 * s), (60 * s, 640 * s)], fill=255), (W, H))
        roof = inflate21(rm, (60, 40, 30), radius=40, rim=(255, 90, 60), rim_strength=0.9)
        rd = ImageDraw.Draw(roof)
        for k in range(14):
            x = 100 + k * 64
            rd.line([(x, 600 - (440 - abs(x - 540)) * 0.0), (540 + (x - 540) * 0.2, 450)], fill=(40, 26, 20, 255), width=3)
        c.alpha_composite(roof)
        # counter + body
        bm = D5.smooth_mask(lambda dd, s: dd.rectangle([120 * s, 1180 * s, 960 * s, 1640 * s], fill=255), (W, H))
        body = inflate21(bm, (96, 58, 34), radius=30, rim=(255, 120, 80), rim_strength=0.8)
        bd = ImageDraw.Draw(body)
        for x in range(150, 960, 70):
            bd.line([(x, 1260), (x, 1640)], fill=(64, 38, 22, 255), width=4)
        bd.rectangle([100, 1160, 980, 1210], fill=(130, 86, 52, 255))
        c.alpha_composite(body)
        wm = D5.smooth_mask(lambda dd, s: dd.ellipse([720 * s, 1450 * s, 1000 * s, 1730 * s], fill=255), (W, H))
        wh = inflate21(wm, (80, 50, 30), radius=30, rim=(255, 120, 80))
        wd = ImageDraw.Draw(wh)
        for k in range(8):
            a = k * math.pi / 4
            wd.line([(860, 1590), (860 + 130 * math.cos(a), 1590 + 130 * math.sin(a))], fill=(50, 30, 18, 255), width=10)
        wd.ellipse([840, 1570, 880, 1610], fill=(40, 26, 16, 255))
        c.alpha_composite(wh)
        self.cart = c
        # on the counter: the pot, bowls, chopstick box
        cn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        km = D5.smooth_mask(lambda dd, s: dd.rounded_rectangle([200 * s, 1040 * s, 400 * s, 1170 * s], int(20 * s), fill=255), (W, H))
        cn.alpha_composite(inflate21(km, (120, 120, 118), radius=30, rim=(255, 120, 80)))
        bwm = D5.smooth_mask(lambda dd, s: [dd.pieslice([x * s, 1110 * s, (x + 120) * s, 1190 * s], 0, 180, fill=255) for x in (600, 640, 760)], (W, H))
        cn.alpha_composite(inflate21(bwm, (160, 30, 30), radius=14, rim=(255, 140, 100)))
        ImageDraw.Draw(cn).rectangle([850, 1090, 900, 1160], fill=(70, 44, 26, 255))
        for k in range(6):
            ImageDraw.Draw(cn).line([(858 + k * 7, 1060), (858 + k * 7, 1100)], fill=(210, 190, 150, 255), width=3)
        self.counter = cn
        # noren
        nr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nd = ImageDraw.Draw(nr)
        self.noren_x = [190, 350, 510, 670]
        for i, x in enumerate(self.noren_x):
            nd.rectangle([x, 640, x + 150, 800], fill=(30, 40, 74, 255))
            nd.line([(x, 640), (x + 150, 640)], fill=(20, 26, 50, 255), width=6)
        for x, ch in zip(self.noren_x, "手打そば"):
            nd.text((x + 75, 724), ch, font=jfont(78), fill=(236, 232, 222, 255), anchor="mm")
        self.noren = nr
        # lantern
        lm = D5.smooth_mask(lambda dd, s: dd.ellipse([800 * s, 660 * s, 960 * s, 900 * s], fill=255), (W, H))
        lan = inflate21(lm, (210, 40, 32), radius=50, rim=(255, 180, 120), rim_strength=0.6)
        ld = ImageDraw.Draw(lan)
        for y in range(680, 900, 22):
            ld.line([(806, y), (954, y)], fill=(150, 24, 20, 255), width=2)
        ld.rectangle([830, 650, 930, 672], fill=(30, 20, 16, 255)); ld.rectangle([830, 890, 930, 910], fill=(30, 20, 16, 255))
        ld.text((880, 780), "そば", font=jfont(56), fill=(20, 8, 8, 255), anchor="mm")
        ld.line([(880, 610), (880, 650)], fill=(30, 20, 16, 255), width=4)
        self.lantern = lan
        lo = lan.copy()
        a = np.asarray(lo, np.float32).copy(); a[..., :3] *= np.array([0.25, 0.2, 0.2]); self.lantern_off = Image.fromarray(a.astype(np.uint8), "RGBA")

    def frame(self, t, man=None, front=None, lantern=1.0, steam=1.0, sway=0.0):
        img = self.bg.copy()
        img.alpha_composite(self.cart)
        for fn in (man or []):
            img = fn(img, t) or img
        img.alpha_composite(self.counter)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for k in range(6):                                              # steam
            u = ((t * 0.35 + k / 6) % 1)
            x = 300 + 30 * math.sin(t * 1.5 + k) + 60 * u * math.sin(k)
            y = 1040 - 400 * u
            r_ = 30 + 70 * u
            d.ellipse([x - r_, y - r_ * .7, x + r_, y + r_ * .7], fill=(230, 220, 210, int(40 * steam * (1 - u))))
        img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(14)))
        img.alpha_composite(self.noren)
        ang = 3 * math.sin(t * 1.4) + sway * 10 * math.sin(t * 9)
        ln = (self.lantern if lantern > 0.5 else self.lantern_off).rotate(ang, resample=Image.BICUBIC, center=(880, 610))
        img.alpha_composite(ln)
        a = to_arr(img)
        if lantern > 0:
            a *= 0.55 + 0.45 * lantern
            add_glow(a, gsp(420, (255, 80, 50), 1.6), 880, 780, 0.65 * lantern * (0.92 + 0.08 * math.sin(t * 7)))
        else:
            a *= 0.3
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_YA = None


def yatai():
    global _YA
    if _YA is None:
        _YA = Yatai()
    return _YA


_OM = {}


def oldman(turn=0.0):
    """The soba man from the waist up behind the counter. turn 0 = his back (indigo happi with a white crest circle,
    grey hair, the white hachimaki knot); 1 = facing us (the face drawn separately with bface('old'))."""
    key = round(turn)
    if key in _OM:
        return _OM[key]
    w, h = 600, 700
    cx = 300

    def body(d, s):
        d.polygon(P_((cx - 170, 330), (cx + 170, 330), (cx + 200, h), (cx - 200, h), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 140 - 70) * s, 300 * s, (cx + sg * 140 + 70) * s, 440 * s], fill=255)

    def head(d, s):
        d.rectangle([(cx - 40) * s, 240 * s, (cx + 40) * s, 340 * s], fill=255)
        d.ellipse([(cx - 95) * s, 80 * s, (cx + 95) * s, 300 * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(body, (w, h), (36, 44, 80), 50, rim=RIM))
    d = ImageDraw.Draw(img)
    if key == 0:
        d.ellipse([cx - 70, 420, cx + 70, 560], outline=(220, 214, 200, 255), width=10)
        d.text((cx, 490), "蕎", font=jfont(70), fill=(220, 214, 200, 255), anchor="mm")
        img.alpha_composite(shade(head, (w, h), (120, 116, 110), 40, rim=RIM))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([cx - 98, 132, cx + 98, 166], 16, fill=(236, 232, 222, 255))
        d.ellipse([cx + 40, 124, cx + 84, 172], fill=(236, 232, 222, 255))
        d.line([(cx + 70, 160), (cx + 120, 210)], fill=(236, 232, 222, 255), width=14); d.line([(cx + 70, 160), (cx + 130, 172)], fill=(236, 232, 222, 255), width=14)
        for k in range(9):                                              # cropped grey hair
            d.line([(cx - 80 + k * 20, 180), (cx - 76 + k * 20, 280)], fill=(96, 92, 88, 255), width=4)
    else:
        d.polygon([(cx - 90, 330), (cx, 480), (cx + 90, 330)], fill=(206, 186, 160, 255))
        d.line([(cx - 90, 330), (cx + 10, 520)], fill=(220, 214, 200, 255), width=18)
    _OM[key] = img
    return img


# ============================================================ Grandma's texts (the phone)
class PhoneChat:
    """Haruto's hand holding his phone on the slope: a dark chat screen from おばあちゃん (Grandma)."""

    def __init__(self):
        self.bg = dof(slope().frame(0.0, fog_k=0.5), 8)
        ph = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hm = D5.smooth_mask(lambda dd, s: [dd.ellipse([150 * s, 1080 * s, 470 * s, 1500 * s], fill=255),
                                           dd.rounded_rectangle([780 * s, 900 * s, 900 * s, 1140 * s], int(50 * s), fill=255),
                                           dd.rectangle([200 * s, 1300 * s, 520 * s, H * s], fill=255)], (W, H))
        ph.alpha_composite(inflate21(hm, HSKIN, radius=40, rim=RIM))
        cm = D5.smooth_mask(lambda dd, s: dd.rectangle([170 * s, 1540 * s, 560 * s, H * s], fill=255), (W, H))
        ph.alpha_composite(inflate21(cm, JACKET, radius=40, rim=RIM))
        pm = D5.smooth_mask(lambda dd, s: dd.rounded_rectangle([220 * s, 240 * s, 860 * s, 1300 * s], int(70 * s), fill=255), (W, H))
        ph.alpha_composite(inflate21(pm, (20, 20, 24), radius=20, rim=(255, 120, 90)))
        d = ImageDraw.Draw(ph)
        d.rounded_rectangle([244, 264, 836, 1276], 56, fill=(14, 14, 18, 255))
        d.rectangle([244, 300, 836, 400], fill=(28, 28, 34, 255))
        d.text((300, 350), "<", font=font(INTER_SB, 44), fill=(120, 200, 140, 255), anchor="mm")
        d.ellipse([340, 318, 404, 382], fill=(200, 170, 150, 255))
        d.text((420, 334), "おばあちゃん", font=jfont(32), fill=(240, 236, 228, 255), anchor="lm")
        d.text((420, 372), "Grandma", font=font(INTER_M, 24), fill=(170, 170, 176, 255), anchor="lm")
        d.text((540, 286), "07:12", font=font(INTER_SB, 22), fill=(200, 200, 200, 255), anchor="mm")
        for k in range(3):                                                                  # the hand's fingers over the edge
            pass
        fm = D5.smooth_mask(lambda dd, s: [dd.rounded_rectangle([(150) * s, (1000 + k * 80) * s, (250) * s, (1062 + k * 80) * s], int(30 * s), fill=255) for k in range(3)], (W, H))
        self.fingers = inflate21(fm, HSKIN, radius=20, rim=RIM)
        self.phone = ph

    def bubble(self, text, me=False):
        f = font(INTER_SB, 34)
        lines = wrap(text, f, 420)
        lh = 46
        bw = int(max(f.getlength(l) for l in lines) + 56); bh = len(lines) * lh + 34
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 26, fill=(60, 150, 90, 255) if me else (52, 52, 60, 255))
        for i, l in enumerate(lines):
            d.text((28, 18 + i * lh), l, font=f, fill=(250, 248, 244, 255))
        return im

    def frame(self, t, bubbles, ts):
        img = self.bg.copy()
        img.alpha_composite(self.phone)
        y = 430
        for (b, me), tt in zip(bubbles, ts):
            k = ss(t, tt - 0.15, tt + 0.25)
            if k > 0:
                x = 816 - b.width if me else 266
                img.alpha_composite(with_alpha(b, k), (int(x), int(y + 20 * (1 - k))))
                y += b.height + 22
        img.alpha_composite(self.fingers)
        return img


_PC = None


def phonechat():
    global _PC
    if _PC is None:
        _PC = PhoneChat()
    return _PC


# ============================================================ the last train
_PS = {}


def passenger(i, up=0.0):
    """Passenger i of five on the bench, front view, seated. up 0 = head bowed over a lit phone; 1 = looking straight
    at us with a smooth, empty face. Returns RGBA 300x900 with the seat line at y=600."""
    key = (i, round(up))
    if key in _PS:
        return _PS[key]
    coats = [(40, 46, 70), (150, 120, 90), (34, 34, 38), (90, 40, 70), (70, 74, 78)]
    hairs = [(16, 14, 14), (40, 26, 20), (16, 14, 14), (150, 146, 140), (16, 14, 14)]
    skin = [(214, 196, 176), (220, 200, 180), (200, 176, 150), (210, 190, 170), (216, 196, 172)]
    w, h = 300, 900
    cx = 150
    hy = 250 if up >= 0.5 else 300

    def body(d, s):
        d.polygon(P_((cx - 90, 360), (cx + 90, 360), (cx + 100, 610), (cx - 100, 610), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 70 - 40) * s, 340 * s, (cx + sg * 70 + 40) * s, 420 * s], fill=255)
        d.polygon(P_((cx - 100, 580), (cx + 100, 580), (cx + 110, 680), (cx - 110, 680), s=s), fill=255)       # lap
        for sg in (-1, 1):
            d.rectangle([(cx + sg * 50 - 34) * s, 660 * s, (cx + sg * 50 + 34) * s, 880 * s], fill=255)

    def arms(d, s):
        for sg in (-1, 1):
            d.line([((cx + sg * 90) * s, 380 * s), ((cx + sg * 100) * s, 520 * s), ((cx + sg * 30) * s, 560 * s)], fill=255, width=int(44 * s), joint="curve")

    def head(d, s):
        d.rectangle([(cx - 22) * s, (hy + 40) * s, (cx + 22) * s, 370 * s], fill=255)
        d.ellipse([(cx - 58) * s, (hy - 75) * s, (cx + 58) * s, (hy + 75) * s], fill=255)

    def hair(d, s):
        if up >= 0.5:
            d.pieslice([(cx - 64) * s, (hy - 86) * s, (cx + 64) * s, (hy + 10) * s], 180, 360, fill=255)
            if i in (1, 3):
                for sg in (-1, 1):
                    d.rectangle([(cx + sg * 62 - 14) * s, (hy - 40) * s, (cx + sg * 62 + 14) * s, (hy + 90) * s], fill=255)
        else:
            d.ellipse([(cx - 64) * s, (hy - 86) * s, (cx + 64) * s, (hy + 40) * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(body, (w, h), coats[i], 34, rim=RIM))
    d = ImageDraw.Draw(img)
    if i in (0, 2):                                                      # shirt + tie
        d.polygon([(cx - 34, 360), (cx, 430), (cx + 34, 360)], fill=(226, 224, 218, 255)); d.line([(cx, 380), (cx, 470)], fill=(120, 20, 26, 255), width=10)
    img.alpha_composite(shade(head, (w, h), skin[i], 40, rim=RIM, rim_strength=0.6))
    if up >= 0.5:                                                        # the smooth face: only an egg sheen
        a = np.asarray(img, np.float32).copy()
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        sheen = np.exp(-(((xx - (cx - 18)) / 20) ** 2 + ((yy - (hy - 30)) / 26) ** 2)) * 0.22
        a[..., :3] += 255 * sheen[..., None] * (a[..., 3:] > 0)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    img.alpha_composite(shade(hair, (w, h), hairs[i], 20, rim=RIM, rim_strength=0.8))
    img.alpha_composite(shade(arms, (w, h), coats[i], 20, rim=RIM))
    d = ImageDraw.Draw(img)
    if up < 0.5:
        d.rounded_rectangle([cx - 30, 500, cx + 30, 580], 8, fill=(20, 20, 24, 255))
        d.rounded_rectangle([cx - 24, 506, cx + 24, 574], 6, fill=(190, 220, 240, 255))
    else:
        d.rounded_rectangle([cx - 30, 560, cx + 30, 620], 8, fill=(20, 20, 24, 255))
    for sg in (-1, 1):
        d.ellipse([cx + sg * 30 - 22, 530 if up < 0.5 else 570, cx + sg * 30 + 22, 574 if up < 0.5 else 614], fill=skin[i] + (255,))
    d.rounded_rectangle([cx - 90, 870, cx - 10, 900], 10, fill=(20, 16, 16, 255)); d.rounded_rectangle([cx + 10, 870, cx + 90, 900], 10, fill=(20, 16, 16, 255))
    _PS[key] = img
    return img


class Train:
    """The last train on the Ginza line, seen across the aisle: a long maroon bench, five passengers, black windows
    with tunnel lights streaking past and the carriage reflected, silver grab poles, hanging straps that sway, hanging
    ads, the luggage rack, a fluorescent strip that flickers."""

    def __init__(self):
        out = to_img(vgrad((170, 174, 168), (150, 152, 146), (120, 118, 112), ym=0.5))
        d = ImageDraw.Draw(out)
        d.rectangle([0, 0, W, 120], fill=(200, 204, 198, 255))                               # ceiling
        d.rectangle([0, 120, W, 150], fill=(120, 124, 120, 255))
        for x in range(0, W, 30):                                                           # luggage rack mesh
            d.line([(x, 230), (x + 20, 270)], fill=(90, 94, 92, 255), width=3)
        d.rectangle([0, 226, W, 234], fill=(150, 154, 152, 255)); d.rectangle([0, 268, W, 276], fill=(150, 154, 152, 255))
        self.win = [(40, 330, 500, 760), (580, 330, 1040, 760)]
        for x0, y0, x1, y1 in self.win:
            d.rounded_rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], 26, fill=(170, 172, 166, 255))
            d.rounded_rectangle([x0, y0, x1, y1], 22, fill=(8, 8, 12, 255))
        d.rectangle([0, 820, W, 1030], fill=(150, 150, 144, 255))                           # wall under the windows
        sm = D5.smooth_mask(lambda dd, s: dd.rounded_rectangle([-20 * s, 860 * s, (W + 20) * s, 1040 * s], int(40 * s), fill=255), (W, H))
        out.alpha_composite(inflate21(sm, (120, 26, 36), radius=50, rim=(255, 120, 90), rim_strength=0.6))
        sm2 = D5.smooth_mask(lambda dd, s: dd.rounded_rectangle([-20 * s, 1020 * s, (W + 20) * s, 1130 * s], int(30 * s), fill=255), (W, H))
        out.alpha_composite(inflate21(sm2, (130, 30, 40), radius=40, rim=(255, 120, 90), rim_strength=0.6))
        d = ImageDraw.Draw(out)
        d.rectangle([0, 1130, W, 1260], fill=(90, 90, 86, 255))                             # heater panel
        for x in range(10, W, 24):
            d.line([(x, 1150), (x, 1240)], fill=(60, 60, 58, 255), width=6)
        for y in range(1260, H, 3):                                                         # floor
            k = (y - 1260) / (H - 1260)
            d.line([(0, y), (W, y)], fill=(int(110 + 40 * k), int(104 + 36 * k), int(92 + 30 * k), 255), width=3)
        for x in (280, 800):                                                                # hanging ads
            d.rectangle([x - 230, 160, x + 230, 224], fill=(236, 230, 214, 255))
        d.text((150, 192), "終電", font=jfont(34), fill=(150, 20, 24, 255), anchor="mm")
        d.text((330, 192), "LAST TRAIN 0:21", font=font(INTER_SB, 32), fill=(150, 20, 24, 255), anchor="mm")
        d.text((680, 192), "銀座線", font=jfont(34), fill=(200, 120, 20, 255), anchor="mm")
        d.text((860, 192), "GINZA LINE", font=font(INTER_SB, 32), fill=(200, 120, 20, 255), anchor="mm")
        for x0, y0, x1, y1 in self.win:                                                     # the light tube reflected in the black glass
            d.line([(x0 + 30, y0 + 40), (x1 - 30, y0 + 40)], fill=(60, 70, 66, 255), width=8)
        self.base = out
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pm = D5.smooth_mask(lambda dd, s: [dd.rectangle([(x - 14) * s, 120 * s, (x + 14) * s, 1270 * s], fill=255) for x in (30, 1050)], (W, H))
        pl.alpha_composite(inflate21(pm, (200, 204, 206), radius=10, rim=(255, 120, 90)))
        self.poles = pl
        self.seat_y = 1020

    def frame(self, t, people=None, light=1.0, flicker=0.0, sway=1.0, streak=1.0, front=None):
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        for (x0, y0, x1, y1) in self.win:                               # tunnel lights streaking past
            for k in range(3):
                xx = x1 - ((t * 1400 + k * 380 + x0) % (x1 - x0 + 400))
                if x0 < xx < x1:
                    d.line([(max(x0, xx - 160), y0 + 120 + k * 90), (min(x1, xx), y0 + 120 + k * 90)], fill=(255, 220, 160, int(120 * streak)), width=6)
        for fn in (people or []):
            img = fn(img, t) or img
        img.alpha_composite(self.poles)
        d = ImageDraw.Draw(img)
        for k in range(8):                                              # hanging straps
            x = 70 + k * 135
            a = math.radians(6 * sway * math.sin(t * 1.6 + k * 0.4))
            ex, ey = x + 120 * math.sin(a), 150 + 120 * math.cos(a)
            d.line([(x, 150), (ex, ey)], fill=(220, 220, 214, 255), width=8)
            d.ellipse([ex - 26, ey - 4, ex + 26, ey + 48], outline=(236, 236, 230, 255), width=9)
        a = to_arr(img)
        lk = light
        if flicker > 0 and (int(t * 14) % 4 == 0 or math.sin(t * 29) > 0.75):
            lk *= 1 - 0.8 * flicker
        a = a * (0.18 + 0.62 * lk) + np.array([4, 10, 8], np.float32) * lk
        add_glow(a, gsp(500, (210, 255, 230), 1.6), 540, 20, 0.35 * lk)
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_TR = None


def train():
    global _TR
    if _TR is None:
        _TR = Train()
    return _TR
