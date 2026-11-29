"""Ep21 Japan / Yuki-onna - art: the world, the people and the snow woman (2.1D flat21 style).
New world: a blizzard night in the Northern Alps of Nagano - ink-navy sky with a low dusky-red glow, jagged snow peaks,
snow-laden fir and cedar ridges, a lone wooden mountain hut with a steep snow roof and a red lantern; a forest clearing
with a half-buried stone jizo in a red bib and a snow-capped stone lantern; inside the hut: dark plank walls, a frosted
window on the blizzard, a plank door, a cast-iron wood stove with a glowing grate and a pipe, a firewood pile that
shrinks, a hanging oil lamp, snowshoes and rope on the wall, the wooden bunk platform with Daichi in his sleeping bag;
the POV from under the bunk (floor planks, drifting snow, frost creeping in, the open door full of blue-white storm);
Grandma's tatami room with shoji, a kotatsu with a red quilt and mikan, snow outside the glass. Hero: Sora (red down
jacket, charcoal beanie, headlamp). Daichi (olive jacket). Grandma (plum cardigan, grey bun, round glasses).
Spirit: Yuki-onna - very tall, bone-white kimono with faint ice-blue snowflakes and a pale obi, hair black to the knees,
blue-white skin, pale glowing ice eyes, blue lips, bare white feet / a hem that fades into mist, icy breath (no gore)."""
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
SSKIN = (196, 150, 118)        # Sora
JACKET = (172, 34, 32)         # red down jacket
DJACKET = (78, 92, 52)         # Daichi: olive jacket
PANTS = (26, 30, 44)
BEANIE = (40, 40, 48)
HAIR = (12, 10, 14)
GSKIN = (190, 150, 124)        # Grandma
CARDI = (92, 40, 62)
YSKIN = (216, 226, 238)        # Yuki-onna: blue-white
YKIMONO = (226, 232, 240)
YOBI = (150, 168, 190)
YLIPS = (96, 128, 176)
ICE = (160, 225, 255)
ICE_RIM = (150, 210, 255)
WOOD = (64, 42, 28)
SNOW = (200, 210, 226)

# ============================================================ flag + UI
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


def hut_ui(now, right, t, k=1.0, danger=False):
    """The ticking clock: time NOW vs DAWN 06:41 + either the FIRE (5 bars, right=float 0..1) or the distance to the
    HUT (right=str)."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24); f3 = font(INTER_SB, 38)
    w, h = 800, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2) if danger else True
    oc = (255, 60, 40) if danger else (150, 200, 240)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(190 * k)), outline=oc + (int(220 * k),), width=3)
    cx, cy = 58, 56
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=(240, 236, 226, A), width=4)
    ang = t * 1.5
    d.line([(cx, cy), (cx + 20 * math.sin(ang), cy - 20 * math.cos(ang))], fill=(255, 80, 60, A), width=4)
    d.line([(cx, cy), (cx + 12, cy + 4)], fill=(240, 236, 226, A), width=4)
    d.text((110, 32), "NOW", font=f2, fill=(170, 210, 240, A), anchor="lm")
    d.text((110, 76), now, font=f1, fill=(248, 240, 228, A), anchor="lm")
    d.text((250, 32), "DAWN", font=f2, fill=(170, 210, 240, A), anchor="lm")
    d.text((250, 76), "06:41", font=f3, fill=(200, 200, 190, A), anchor="lm")
    d.line([(395, 22), (395, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    if isinstance(right, str):
        d.text((470, 32), "HUT", font=f2, fill=(170, 210, 240, A), anchor="lm")
        d.text((470, 76), right, font=f3, fill=((255, 70, 55) if danger else (255, 240, 228)) + (A,), anchor="lm")
        d.polygon([(700, 80), (740, 44), (780, 80)], fill=(200, 210, 226, A)); d.rectangle([710, 80, 770, 96], fill=(120, 80, 50, A))
    else:
        fx, fy = 440, 62                                                   # a little flame
        fl = 1 + 0.12 * math.sin(t * 17)
        d.polygon([(fx - 16, fy + 22), (fx, fy - 26 * fl), (fx + 16, fy + 22)], fill=(255, 120, 40, A))
        d.polygon([(fx - 8, fy + 22), (fx, fy - 6 * fl), (fx + 8, fy + 22)], fill=(255, 220, 120, A))
        d.text((480, 32), "FIRE", font=f2, fill=(170, 210, 240, A), anchor="lm")
        n = int(round(max(0.0, min(1.0, right)) * 5))
        for i in range(5):
            on = i < n and (blink or n > 1)
            col = ((255, 60, 40) if n <= 1 else (255, 150, 50)) if on else (60, 60, 66)
            d.rounded_rectangle([480 + i * 58, 58, 480 + i * 58 + 46, 96], 6, fill=col + (A,))
        if n == 0 and blink:
            d.text((625, 77), "OUT", font=f3, fill=(255, 70, 55, A), anchor="mm")
    return im


def put_ui(out, now, right, t, k=1.0, y=200, danger=False):
    if k <= 0.01:
        return
    ui = hut_ui(now, right, t, k, danger)
    out.alpha_composite(ui, (int(W / 2 - ui.width / 2), int(y)))


def big_text(img, s, x, y, k, red=False, sc=1.0):
    if k <= 0:
        return img
    f = font(INTER_SB, int(104 * sc))
    col = (255, 60, 50) if red else (225, 240, 255)
    ti = text_img(s, f, fill=col + (255,), glow=(200, 20, 20, 220) if red else (0, 0, 0, 220), pad=20)
    s2 = 0.6 + 0.4 * ease(min(1, k * 1.5))
    ti = ti.resize((max(1, int(ti.width * s2)), max(1, int(ti.height * s2))), Image.LANCZOS)
    img.alpha_composite(with_alpha(ti, min(1, k)), (int(x - ti.width / 2), int(y - ti.height / 2)))
    return img


def ice_eye(img, x, y, k, sc=1.0):
    """A pale, glowing ice-blue eye (no pupil)."""
    r = max(4, 11 * sc); R = int(64 * max(sc, 0.35))
    spr = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(spr).ellipse([R - r, R - r * 0.7, R + r, R + r * 0.7], fill=ICE + (int(255 * min(1, k)),))
    g = spr.filter(ImageFilter.GaussianBlur(R / 5))
    img.alpha_composite(g, (int(x - R), int(y - R))); img.alpha_composite(g, (int(x - R), int(y - R)))
    img.alpha_composite(spr, (int(x - R), int(y - R)))
    if k > 0.5:
        ImageDraw.Draw(img).ellipse([x - r * 0.45, y - r * 0.35, x + r * 0.45, y + r * 0.35], fill=(240, 252, 255, int(255 * min(1, k))))


# ============================================================ snow
_SN = {}


def snowfall(img, t, n=260, seed=0, wind=1.0, speed=1.0, area=None, k=1.0, near=True, col=(235, 242, 255)):
    """Falling, wind-driven snow. Far flakes are small dots, near flakes are blurred streaks along the wind."""
    if k <= 0:
        return img
    key = (n, seed)
    if key not in _SN:
        r = np.random.default_rng(seed)
        _SN[key] = (r.uniform(0, 1, n), r.uniform(0, 1, n), r.uniform(0, 1, n), r.uniform(0, 6.28, n))
    xs, ys, dp, ph = _SN[key]
    x0, y0, x1, y1 = area or (0, 0, W, H)
    ww, hh = x1 - x0, y1 - y0
    far = Image.new("RGBA", img.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(far)
    nr = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(nr)
    vy = 260 * speed; vx = 420 * wind * speed
    for i in range(n):
        d = dp[i]
        sp = 0.35 + 0.9 * d
        x = x0 + (xs[i] * ww + vx * sp * t + 30 * math.sin(t * 1.7 + ph[i])) % ww
        y = y0 + (ys[i] * hh + vy * sp * t) % hh
        a = int(255 * k * (0.35 + 0.55 * d))
        if near and d > 0.8:
            L = 18 + 40 * (d - 0.8) * 5 * speed
            ln = math.hypot(vx, vy) + 1e-6
            nd.line([(x, y), (x - vx / ln * L, y - vy / ln * L)], fill=col + (int(a * 0.8),), width=int(4 + 6 * (d - 0.8) * 5))
        else:
            r_ = 1.2 + 3.2 * d
            fd.ellipse([x - r_, y - r_, x + r_, y + r_], fill=col + (a,))
    img.alpha_composite(far)
    if near:
        img.alpha_composite(nr.filter(ImageFilter.GaussianBlur(2.5)))
    return img


def gust(img, t, k, y0=0, y1=H, speed=160, col=(200, 214, 236), off=0):
    """A white blizzard gust: a fast fog band."""
    if k > 0:
        fog(img, t, k, y0, y1, speed=speed, col=col, off=off)


def mist(img, x, y, t, k, dirx=1.0, diry=-0.2, length=260, seed=0, col=(225, 238, 255)):
    """Icy breath: a cone of soft white puffs from (x, y) along (dirx, diry)."""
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


def frost_edges(img, k, seed=0, box=None, col=(215, 232, 250)):
    """Frost creeping in from the edges of a box: feathery ice crystals."""
    if k <= 0:
        return img
    x0, y0, x1, y1 = box or (0, 0, img.width, img.height)
    r = np.random.default_rng(seed)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(int(90 * min(1, k))):
        side = i % 4
        if side == 0:
            sx, sy, ang = r.uniform(x0, x1), y0, math.pi / 2
        elif side == 1:
            sx, sy, ang = r.uniform(x0, x1), y1, -math.pi / 2
        elif side == 2:
            sx, sy, ang = x0, r.uniform(y0, y1), 0.0
        else:
            sx, sy, ang = x1, r.uniform(y0, y1), math.pi
        ang += r.uniform(-0.6, 0.6)
        L = r.uniform(20, 90) * k
        ex, ey = sx + math.cos(ang) * L, sy + math.sin(ang) * L
        d.line([(sx, sy), (ex, ey)], fill=col + (200,), width=3)
        for j in range(1, 4):
            u = j / 4
            px, py = sx + (ex - sx) * u, sy + (ey - sy) * u
            for sg in (-1, 1):
                a2 = ang + sg * 0.8
                d.line([(px, py), (px + math.cos(a2) * L * 0.3 * (1 - u), py + math.sin(a2) * L * 0.3 * (1 - u))], fill=col + (170,), width=2)
    img.alpha_composite(lay)
    a = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:img.height, 0:img.width]
    dd = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)).astype(np.float32)
    m = np.clip(1 - dd / (60 + 120 * k), 0, 1) * 0.55 * k
    a[..., :3] = a[..., :3] * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def snowflake_mark(d, x, y, r, col):
    for k in range(3):
        a = k * math.pi / 3
        d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=col, width=max(1, int(r / 4)))


# ============================================================ Sora (front view)
_SF = {}


def sora(pose="stand", look=0.0, gasp=0.0, scale=1.0, phase=0.0, dark=0.0, jacket=JACKET, beanie=True, frost=0.0):
    """Sora (or Daichi with jacket=DJACKET) from the front in a puffy down jacket. pose: "stand", "walk" (trudging,
    phase), "sit" (seated, hands out to the stove), "crouch" (hand over mouth), "point". Returns (RGBA, feet_x, feet_y,
    headlamp_xy)."""
    q = (pose, round(look, 1), round(gasp, 1), round(scale, 2), round(phase * 12) % 12, jacket, beanie, round(frost, 1))
    if q in _SF:
        return _SF[q]
    w, h = 560, 980
    cx = w / 2
    ph = 2 * math.pi * q[4] / 12
    walk = pose == "walk"
    sw = math.sin(ph) if walk else 0.0
    sit = pose in ("sit", "crouch")
    hy = 150 if not sit else 330
    by = 220 if not sit else 400

    def legs(d, s):
        if sit:
            for sg in (-1, 1):
                d.line([((cx + sg * 60) * s, 700 * s), ((cx + sg * 70) * s, 880 * s)], fill=255, width=int(64 * s))
                d.ellipse([(cx + sg * 60 - 50) * s, 640 * s, (cx + sg * 60 + 50) * s, 740 * s], fill=255)
        else:
            for sg in (-1, 1):
                up = max(0, sg * sw) * 70
                d.line([((cx + sg * 36) * s, 520 * s), ((cx + sg * 40) * s, (710 - up * .6) * s), ((cx + sg * 36) * s, (880 - up) * s)], fill=255, width=int(62 * s), joint="curve")

    def boots(d, s):
        for sg in (-1, 1):
            x, y = (cx + sg * 72, 890) if sit else (cx + sg * 36, 890 - max(0, sg * sw) * 70)
            d.rounded_rectangle([(x - 40) * s, (y - 34) * s, (x + 42) * s, (y + 16) * s], int(14 * s), fill=255)

    def body(d, s):
        bot = 560 if not sit else 720
        d.polygon(P_((cx - 118, by), (cx + 118, by), (cx + 124, by + 180), (cx + 116, bot), (cx - 116, bot), (cx - 124, by + 180), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 96 - 40) * s, (by - 16) * s, (cx + sg * 96 + 40) * s, (by + 66) * s], fill=255)
        d.ellipse([(cx - 70) * s, (by - 40) * s, (cx + 70) * s, (by + 30) * s], fill=255)       # high collar

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 112, by + 30
        if pose == "sit":
            arms[sg] = ((sx, sy), (cx + sg * 140, sy + 120), (cx + sg * 60, sy + 150))
        elif pose == "crouch":
            arms[sg] = ((sx, sy), (cx + sg * 140, sy + 160), (cx + sg * 40, sy + 250)) if (gasp >= 0 or sg == -1) else ((sx, sy), (cx + 120, sy + 60), (cx + 16, hy + 44))
        elif pose == "point" and sg == 1:
            arms[sg] = ((sx, sy), (sx + 110, sy - 40), (sx + 200, sy - 110))
        elif walk:
            a = -sg * sw * 0.7
            arms[sg] = ((sx, sy), (sx + sg * 26 + math.sin(a) * 50, sy + 130), (sx + sg * 16 + math.sin(a) * 90, sy + 230))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 24, sy + 140), (sx + sg * 20, sy + 270))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(66 * s), joint="curve")

    def gloves(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 30) * s, (y - 28) * s, (x + 30) * s, (y + 30) * s], fill=255)

    def head(d, s):
        d.ellipse([(cx - 60) * s, (hy - 76) * s, (cx + 60) * s, (hy + 74) * s], fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 60 - 12) * s, (hy - 4) * s, (cx + sg * 60 + 12) * s, (hy + 28) * s], fill=255)

    def hat(d, s):
        if beanie:
            d.pieslice([(cx - 66) * s, (hy - 104) * s, (cx + 66) * s, (hy + 26) * s], 180, 360, fill=255)
            d.rectangle([(cx - 68) * s, (hy - 42) * s, (cx + 68) * s, (hy - 10) * s], fill=255)
        else:
            d.pieslice([(cx - 64) * s, (hy - 90) * s, (cx + 64) * s, (hy + 20) * s], 180, 360, fill=255)
            d.polygon(P_((cx - 64, hy - 34), (cx - 62, hy - 2), (cx - 36, hy - 38), (cx - 8, hy - 28), (cx + 22, hy - 42), (cx + 62, hy - 6), (cx + 64, hy - 34), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if not sit:
        img.alpha_composite(shade(legs, (w, h), PANTS, 24, rim_strength=1.1))
        img.alpha_composite(shade(boots, (w, h), (70, 46, 30), 10))
    front_arms = pose in ("sit", "crouch")
    if not front_arms:
        img.alpha_composite(shade(armf, (w, h), jacket, 26, rim_strength=1.0))
    img.alpha_composite(shade(body, (w, h), jacket, 50, rim_strength=1.1))
    bd = ImageDraw.Draw(img)
    dk = tuple(int(c * .62) for c in jacket) + (255,)
    for k in range(4):                                                  # down-jacket quilting
        yq = by + 70 + k * (95 if not sit else 80)
        bd.arc([cx - 122, yq - 26, cx + 122, yq + 26], 10, 170, fill=dk, width=4)
    bd.line([(cx, by - 10), (cx, (560 if not sit else 720) - 6)], fill=(30, 26, 26, 255), width=4)   # zip
    if sit:
        img.alpha_composite(shade(legs, (w, h), PANTS, 24, rim_strength=1.1))
        img.alpha_composite(shade(boots, (w, h), (70, 46, 30), 10))
    img.alpha_composite(shade(head, (w, h), SSKIN, 28))
    img.alpha_composite(shade(hat, (w, h), BEANIE if beanie else HAIR, 14, rim_strength=1.1))
    d = ImageDraw.Draw(img)
    if beanie:
        d.rectangle([cx - 66, hy - 38, cx + 66, hy - 14], fill=(62, 62, 72, 255))
        d.rounded_rectangle([cx - 16, hy - 40, cx + 16, hy - 14], 6, fill=(230, 236, 240, 255))       # headlamp
    lk = look
    for sg in (-1, 1):
        ex_, ey_ = cx + sg * 24, hy + 8 - (8 if lk > 0 else 0)
        r_ = 11 + 4 * max(0, gasp)
        d.ellipse([ex_ - r_, ey_ - r_ * .8, ex_ + r_, ey_ + r_ * .8], fill=(240, 236, 230, 255))
        px = ex_ + (-5 if lk < 0 else (5 if lk > 0.6 else 0))
        py = ey_ - 5 * max(0, lk)
        d.ellipse([px - 5, py - 6, px + 5, py + 4], fill=(15, 10, 10, 255))
        d.line([(ex_ - 15, ey_ - 21 - 6 * max(0, gasp)), (ex_ + 15, ey_ - 19 - 3 * sg - 6 * max(0, gasp))], fill=(20, 12, 10, 255), width=6)
    if gasp > 0.3:
        d.ellipse([cx - 12, hy + 40, cx + 12, hy + 40 + 28 * gasp], fill=(60, 18, 18, 255))
    elif gasp >= 0:
        d.line([(cx - 13, hy + 46), (cx + 13, hy + 46)], fill=(90, 40, 34, 255), width=4)
    if front_arms:
        img.alpha_composite(shade(armf, (w, h), jacket, 26, rim_strength=1.0))
    img.alpha_composite(shade(gloves, (w, h), (34, 34, 40), 10))
    if frost > 0:
        a = np.asarray(img).astype(np.float32)
        a[..., :3] = a[..., :3] * (1 - 0.6 * frost) + np.array((210, 228, 245), np.float32) * 0.6 * frost
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    if dark > 0:
        img = tint(img, (1 - dark, 1 - dark * 0.95, 1 - dark * 0.85))
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    out = (img, cx * scale, 900 * scale, (cx * scale, (hy - 27) * scale))
    _SF[q] = out
    return out


def put_sora(img, x, y, sc, pose="stand", alpha=1.0, lamp=0.0, **kw):
    spr, fx, fy, (lx, ly) = sora(pose, **kw)
    img = put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)
    if lamp > 0:
        img = glow_on(img, gsp(max(20, int(90 * sc)), (230, 240, 255)), x - fx * sc + lx * sc, y - fy * sc + ly * sc, lamp * alpha)
    return img


# ============================================================ Grandma (seated, upper body)
_GM = None


def grandma():
    """Grandma behind the kotatsu (upper body only): grey hair in a bun, plum cardigan over a cream blouse, round
    glasses, a kind face. Returns (RGBA, x, y_of_table_line)."""
    global _GM
    if _GM is None:
        w, h = 520, 700
        cx, hy = 260, 200

        def body(d, s):
            d.polygon(P_((cx - 120, 360), (cx + 120, 360), (cx + 170, 700), (cx - 170, 700), s=s), fill=255)
            for sg in (-1, 1):
                d.ellipse([(cx + sg * 100 - 50) * s, 330 * s, (cx + sg * 100 + 50) * s, 420 * s], fill=255)

        def head(d, s):
            d.rectangle([(cx - 26) * s, (hy + 60) * s, (cx + 26) * s, 380 * s], fill=255)
            d.ellipse([(cx - 70) * s, (hy - 86) * s, (cx + 70) * s, (hy + 90) * s], fill=255)

        def hairm(d, s):
            d.pieslice([(cx - 76) * s, (hy - 96) * s, (cx + 76) * s, (hy + 40) * s], 180, 360, fill=255)
            d.ellipse([(cx - 48) * s, (hy - 150) * s, (cx + 48) * s, (hy - 66) * s], fill=255)      # bun
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        img.alpha_composite(shade(body, (w, h), CARDI, 50, rim=(255, 120, 70)))
        d = ImageDraw.Draw(img)
        d.polygon([(cx - 50, 370), (cx + 50, 370), (cx, 470)], fill=(226, 214, 190, 255))
        for k in range(4):
            d.ellipse([cx - 6, 480 + k * 50, cx + 6, 492 + k * 50], fill=(200, 180, 140, 255))
        img.alpha_composite(shade(head, (w, h), GSKIN, 34, rim=(255, 120, 70)))
        img.alpha_composite(shade(hairm, (w, h), (170, 168, 172), 18, rim=(255, 150, 110)))
        d = ImageDraw.Draw(img)
        for sg in (-1, 1):
            d.ellipse([cx + sg * 28 - 18, hy + 2, cx + sg * 28 + 18, hy + 34], outline=(60, 50, 40, 255), width=3)
            d.arc([cx + sg * 28 - 9, hy + 12, cx + sg * 28 + 9, hy + 24], 200, 340, fill=(30, 20, 16, 255), width=3)
        d.line([(cx - 10, hy + 18), (cx + 10, hy + 18)], fill=(60, 50, 40, 255), width=3)
        d.arc([cx - 22, hy + 44, cx + 22, hy + 64], 20, 160, fill=(110, 56, 50, 255), width=4)
        _GM = (img, cx, 640)
    return _GM


# ============================================================ Yuki-onna
_YK = {}


def yuki(pose="stand", tilt=0.0, mode="still", hair_over=0.4, warm=False, reach=0.0):
    """Yuki-onna from the front, very tall. pose: "stand" (bare white feet), "float" (the hem fades into mist, no feet),
    "kneel" (folded down, kimono pooled - for the peek), "seated" (upper body for behind the kotatsu).
    mode: "still" (lips closed), "breath" (lips parted - the scene draws the icy breath), "smile" (a thin too-wide
    smile), "closed" (eyes down). warm=True: the human wife Yuki (warm skin, dark eyes, rose lips, grey-lilac kimono).
    reach 0..1: the right arm lifted forward. Returns (RGBA, feet_x, feet_y, [eye points], mouth_xy)."""
    key = (pose, round(tilt / 4) * 4, mode, round(hair_over, 1), warm, round(reach, 1))
    if key in _YK:
        return _YK[key]
    w, h = 720, 1520
    cx = 360
    hy = 250
    skin = (214, 176, 150) if warm else YSKIN
    kim = (150, 140, 160) if warm else YKIMONO
    obi = (110, 70, 80) if warm else YOBI
    rim = (255, 140, 90) if warm else ICE_RIM
    kneel = pose == "kneel"
    hem = 1430 if not kneel else 1000

    def hair_back(d, s):
        d.ellipse([(cx - 92) * s, (hy - 112) * s, (cx + 92) * s, (hy + 70) * s], fill=255)
        d.polygon(P_((cx - 92, hy - 20), (cx + 92, hy - 20), (cx + 150, (1120 if not kneel else 900)), (cx + 60, (1180 if not kneel else 940)),
                     (cx - 60, (1180 if not kneel else 940)), (cx - 150, (1120 if not kneel else 900)), s=s), fill=255)

    def kimono(d, s):
        d.polygon(P_((cx - 108, 360), (cx + 108, 360), (cx + 96, 660), (cx + 112, 900), (cx + 160, hem), (cx - 160, hem), (cx - 112, 900), (cx - 96, 660), s=s), fill=255)
        if kneel:
            d.ellipse([(cx - 300) * s, (hem - 120) * s, (cx + 300) * s, (hem + 70) * s], fill=255)

    def sleeves(d, s):
        for sg in (-1, 1):
            if sg == 1 and reach > 0.05:
                ex, ey = cx + 130 + 160 * reach, 420 + 300 * (1 - reach)
                d.polygon(P_((cx + 96, 372), (cx + 180, 398), (ex + 70, ey + 40), (ex - 20, ey + 90), (cx + 116, 620), s=s), fill=255)
            else:
                bot = 960 if not kneel else 840
                d.polygon(P_((cx + sg * 96, 368), (cx + sg * 186, 396), (cx + sg * 222, bot - 40), (cx + sg * 200, bot), (cx + sg * 140, bot + 6),
                             (cx + sg * 124, bot - 30), (cx + sg * 122, 690), s=s), fill=255)

    def face(d, s):
        d.rectangle([(cx - 26) * s, (hy + 60) * s, (cx + 26) * s, 380 * s], fill=255)
        d.ellipse([(cx - 64) * s, (hy - 84) * s, (cx + 64) * s, (hy + 88) * s], fill=255)

    def hands(d, s):
        if reach > 0.05:
            ex, ey = cx + 130 + 160 * reach + 30, 420 + 300 * (1 - reach) + 70
            d.ellipse([(ex - 22) * s, (ey - 18) * s, (ex + 22) * s, (ey + 18) * s], fill=255)
            for f in range(4):
                a = -0.3 + f * 0.22
                d.line([(ex * s, ey * s), ((ex + math.cos(a) * 70) * s, (ey + math.sin(a) * 70) * s)], fill=255, width=int(9 * s))

    def feet(d, s):
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 40 - 34) * s, (hem - 6) * s, (cx + sg * 40 + 30) * s, (hem + 30) * s], fill=255)

    def hair_front(d, s):
        for sg in (-1, 1):
            d.polygon(P_((cx + sg * 20, hy - 100), (cx + sg * 94, hy - 60), (cx + sg * 104, hy + 120), (cx + sg * 96, (760 if not kneel else 640)),
                         (cx + sg * 58, (760 if not kneel else 640)), (cx + sg * 62, hy + 60), (cx + sg * 40, hy - 50), s=s), fill=255)
        if hair_over > 0:
            d.polygon(P_((cx - 30, hy - 96), (cx + 10, hy - 90), (cx - 6 + 50 * hair_over, hy + 160 * hair_over + 20), (cx - 60, hy + 200 * hair_over + 30), (cx - 66, hy - 30), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hair_back, (w, h), HAIR, 40, rim=rim, rim_strength=0.8))
    if pose == "stand":
        img.alpha_composite(shade(feet, (w, h), skin, 10, rim=rim))
    img.alpha_composite(shade(kimono, (w, h), kim, 70, rim=rim, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    fold = tuple(int(c * .84) for c in kim) + (255,)
    for fx in (-70, -20, 40, 90):                                       # long folds in the skirt
        d.line([(cx + fx * 0.7, 740), (cx + fx * 1.25, hem - 10)], fill=fold, width=4)
    d.polygon([(cx - 40, 368), (cx + 40, 368), (cx + 6, 470), (cx - 6, 470)], fill=skin + (255,))
    d.line([(cx - 40, 368), (cx + 22, 620)], fill=tuple(int(c * .78) for c in kim) + (255,), width=5)       # collar (left over right)
    d.line([(cx + 40, 368), (cx - 6, 470)], fill=tuple(int(c * .78) for c in kim) + (255,), width=5)
    d.rectangle([cx - 136, 620, cx + 136, 700], fill=obi + (255,))
    d.line([(cx - 136, 660), (cx + 136, 660)], fill=tuple(int(c * .8) for c in obi) + (255,), width=4)
    if not warm:                                                        # faint ice-blue snowflakes on the kimono
        rr = np.random.default_rng(5)
        for _ in range(22):
            px, py = rr.uniform(cx - 140, cx + 140), rr.uniform(740, hem - 40)
            snowflake_mark(d, px, py, rr.uniform(8, 16), (150, 190, 225, 200))
    sl = shade(sleeves, (w, h), tuple(int(c * .93) for c in kim), 44, rim=rim, rim_strength=1.0)
    img.alpha_composite(sl)
    if pose == "float":
        a = np.asarray(img).astype(np.float32)
        yy = np.arange(h)[:, None]
        a[..., 3] *= np.clip((hem - yy) / 260, 0, 1)
        img = Image.fromarray(a.astype(np.uint8), "RGBA")
    img.alpha_composite(shade(face, (w, h), skin, 34, rim=rim))
    img.alpha_composite(shade(hands, (w, h), skin, 8, rim=rim))
    d = ImageDraw.Draw(img)
    eyes = [(cx - 26, hy + 8), (cx + 26, hy + 8)]
    for ex, ey in eyes:
        if mode == "closed":
            d.arc([ex - 16, ey - 8, ex + 16, ey + 10], 20, 160, fill=(40, 40, 60, 255), width=4)
        else:
            d.ellipse([ex - 16, ey - 8, ex + 16, ey + 8], fill=(40, 26, 20, 255) if warm else (70, 90, 120, 255))
        d.line([(ex - 16, ey - 20), (ex + 14, ey - 22)], fill=(30, 26, 30, 255), width=3)
    lips = (176, 90, 96) if warm else YLIPS
    my = hy + 52
    if mode == "breath":
        d.ellipse([cx - 10, my - 6, cx + 10, my + 12], fill=(30, 34, 50, 255)); d.arc([cx - 13, my - 9, cx + 13, my + 15], 0, 360, fill=lips + (255,), width=4)
    elif mode == "smile":
        d.arc([cx - 40, my - 26, cx + 40, my + 10], 20, 160, fill=lips + (255,), width=5)
    else:
        d.line([(cx - 13, my), (cx + 13, my)], fill=lips + (255,), width=5)
    hf = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hf.alpha_composite(shade(hair_front, (w, h), HAIR, 16, rim=rim, rim_strength=0.8))
    img.alpha_composite(hf)
    if hair_over > 0.3:
        eyes = [eyes[1]]
    mouth = (cx, my)
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, center=(cx, hem))
        a = math.radians(-tilt)

        def R(p):
            x, y = p
            return (cx + (x - cx) * math.cos(a) - (y - hem) * math.sin(a), hem + (x - cx) * math.sin(a) + (y - hem) * math.cos(a))
        eyes = [R(p) for p in eyes]; mouth = R(mouth)
    out = (img, cx, hem + (20 if pose == "stand" else 0), eyes, mouth)
    _YK[key] = out
    return out


def put_yuki(img, x, y, scale, t, pose="stand", tilt=0.0, mode="still", hair_over=0.4, warm=False, reach=0.0, eyes=1.0,
             aura=0.0, alpha=1.0, dark=0.0, blur=0, breath=0.0, flip=False):
    body, ax, ay, ee, (mx, my) = yuki(pose, tilt, mode, hair_over, warm, reach)
    g = sc_spr(body, scale)
    if flip:
        g = g.transpose(Image.FLIP_LEFT_RIGHT); ee = [(body.width - ex, ey) for ex, ey in ee]; ax = body.width - ax; mx = body.width - mx
    if dark > 0:
        g = tint(g, (1 - 0.85 * dark, 1 - 0.8 * dark, 1 - 0.7 * dark))
    if blur:
        g = g.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - ax * scale), int(y - ay * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(max(3, 34 * scale)))
        lay = Image.new("RGBA", g.size, (150, 210, 255, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    if eyes > 0 and not warm:
        k = eyes * alpha * (0.7 + 0.3 * math.sin(t * 4) ** 2)
        for ex, ey in ee:
            ice_eye(img, gx + ex * scale, gy + ey * scale, k, max(0.18, scale * 1.2))
    if breath > 0:
        img = mist(img, gx + mx * scale, gy + my * scale, t, breath * alpha, dirx=(-1 if flip else 1), diry=0.35, length=520 * scale + 80, seed=3)
    return img


_YF = {}


def yuki_face(mode="still", warm=False, inv=False):
    """Close-up for the jump scares / the whisper: a pale oval face framed by long black hair, ice eyes (no pupils),
    blue lips; mode "still", "smile" (too wide, thin), "scream" (a dark open mouth with frost, no gore), "whisper".
    warm=True: the human Yuki (warm skin, dark eyes, rose lips). Face centre (450, 520)."""
    k = (mode, warm, inv)
    if k in _YF:
        return _YF[k]
    w, h = 900, 1100
    cx, cy = 450, 520
    skin = (214, 176, 150) if warm else YSKIN
    rim = (255, 140, 90) if warm else ICE_RIM

    def hairb(d, s):
        d.ellipse([(cx - 300) * s, (cy - 400) * s, (cx + 300) * s, (cy + 200) * s], fill=255)
        d.polygon(P_((cx - 300, cy - 100), (cx + 300, cy - 100), (cx + 380, h), (cx - 380, h), s=s), fill=255)

    def facef(d, s):
        d.ellipse([(cx - 220) * s, (cy - 300) * s, (cx + 220) * s, (cy + 290) * s], fill=255)
        d.polygon(P_((cx - 90, cy + 220), (cx + 90, cy + 220), (cx + 120, h), (cx - 120, h), s=s), fill=255)

    def hairf(d, s):
        for sg in (-1, 1):
            d.polygon(P_((cx + sg * 10, cy - 330), (cx + sg * 250, cy - 230), (cx + sg * 270, cy + 100), (cx + sg * 250, h), (cx + sg * 170, h),
                         (cx + sg * 180, cy + 60), (cx + sg * 140, cy - 160), (cx + sg * 30, cy - 250), s=s), fill=255)
        d.polygon(P_((cx - 60, cy - 320), (cx - 10, cy - 300), (cx - 90, cy + 60), (cx - 150, cy + 300), (cx - 175, cy + 200), (cx - 130, cy - 120), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hairb, (w, h), HAIR, 60, rim=rim, rim_strength=0.7))
    img.alpha_composite(shade(facef, (w, h), skin, 150, rim=rim, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    kim = (150, 140, 160) if warm else YKIMONO
    d.polygon([(cx - 260, h), (cx - 100, cy + 300), (cx, h)], fill=kim + (255,))
    d.polygon([(cx + 260, h), (cx + 100, cy + 300), (cx + 10, h)], fill=tuple(int(c * .9) for c in kim) + (255,))
    eyes = [(cx - 100, cy - 30), (cx + 100, cy - 30)]
    for ex, ey in eyes:
        d.polygon([(ex - 70, ey + 4), (ex - 20, ey - 30), (ex + 40, ey - 24), (ex + 72, ey + 2), (ex + 20, ey + 26), (ex - 40, ey + 22)],
                  fill=(240, 236, 232, 255) if warm else (60, 80, 110, 255))
        if warm:
            d.ellipse([ex - 22, ey - 24, ex + 22, ey + 22], fill=(60, 36, 26, 255)); d.ellipse([ex - 10, ey - 12, ex + 10, ey + 8], fill=(10, 6, 6, 255))
            d.ellipse([ex + 4, ey - 16, ex + 12, ey - 8], fill=(255, 255, 255, 255))
        d.line([(ex - 74, ey + 2), (ex - 20, ey - 32), (ex + 40, ey - 26), (ex + 76, ey)], fill=(24, 20, 26, 255), width=7)
        d.line([(ex - 64, ey - 78), (ex + 60, ey - 86)], fill=(40, 34, 40, 255), width=8)
    d.line([(cx + 6, cy + 30), (cx - 8, cy + 90), (cx + 12, cy + 96)], fill=tuple(int(c * .75) for c in skin) + (255,), width=5)
    lips = (176, 90, 96) if warm else YLIPS
    my = cy + 170
    if mode == "scream":
        d.ellipse([cx - 80, my - 50, cx + 80, my + 120], fill=(14, 18, 30, 255), outline=lips + (255,), width=10)
    elif mode == "smile":
        d.chord([cx - 170, my - 70, cx + 170, my + 30], 15, 165, fill=(20, 24, 36, 255))
        d.arc([cx - 172, my - 72, cx + 172, my + 32], 12, 168, fill=lips + (255,), width=10)
        for k in range(12):
            x = cx - 130 + k * 24
            d.rectangle([x - 9, my - 6, x + 9, my + 8], fill=(222, 230, 240, 255))
    elif mode == "soft":
        d.arc([cx - 70, my - 40, cx + 70, my + 16], 25, 155, fill=lips + (255,), width=12)
    elif mode == "whisper":
        d.ellipse([cx - 34, my - 14, cx + 34, my + 26], fill=(26, 30, 44, 255), outline=lips + (255,), width=9)
    else:
        d.polygon([(cx - 56, my), (cx, my - 12), (cx + 56, my), (cx, my + 22)], fill=lips + (255,))
    img.alpha_composite(shade(hairf, (w, h), HAIR, 30, rim=rim, rim_strength=0.8))
    if inv:
        img = img.rotate(180, resample=Image.BICUBIC, center=(cx, cy))
        eyes = [(2 * cx - x, 2 * cy - y) for x, y in eyes]
        my = 2 * cy - my
    _YF[k] = (img, eyes, (cx, my))
    return _YF[k]


def put_yface(img, x, y, scale, t, mode="still", tilt=0.0, aura=0.7, alpha=1.0, warm=False, inv=False, eyes=1.0, breath=0.0):
    fimg, ee, (mx, my) = yuki_face(mode, warm, inv)
    cxf, cyf = 450, 520
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (150, 210, 255, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    a = math.radians(-tilt)

    def R(px, py):
        dx, dy = px - cxf, py - cyf
        return gx + (cxf + dx * math.cos(a) - dy * math.sin(a)) * scale, gy + (cyf + dx * math.sin(a) + dy * math.cos(a)) * scale
    if eyes > 0 and not warm:
        k = eyes * alpha * (0.75 + 0.25 * math.sin(t * 6) ** 2)
        for ex, ey in ee:
            X, Y = R(ex, ey)
            ice_eye(img, X, Y, k, scale * 3.4)
    if breath > 0:
        X, Y = R(mx, my)
        img = mist(img, X, Y, t, breath * alpha, dirx=0.0, diry=1.0 if not inv else -1.0, length=420 * scale, seed=9)
    return img


def yface_full(t, t0, mode="scream", inv=False, scale=1.25, y=880, bg=(4, 6, 12), tilt=0.0, x=540, breath=0.0):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_yface(img, x, y + 120 * ss(t, t0, t0 + 0.15) * (1 if not inv else -1), scale, t, mode=mode, aura=0.9, inv=inv, tilt=tilt, breath=breath)


def bare_feet(img, x, y, sc, t, alpha=1.0, frost=1.0):
    """Close-up from under the bunk: the bottom of a long white kimono (ragged hem, folds) coming down from above the
    bunk edge, two bare blue-white feet with toes on the floor, frost glowing around them. (x, y) = between the toes."""
    cw, ch = 760, 1100
    lay = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    def hemf(d, s):
        pts = [(110, 0), (650, 0), (690, 760)]
        for k in range(10):
            pts.append((690 - k * 64, 760 + (24 if k % 2 else -10)))
        pts += [(60, 770)]
        d.polygon(P_(*pts, s=s), fill=255)

    def ft(d, s):
        for cxx in (270, 490):
            d.ellipse([(cxx - 70) * s, 820 * s, (cxx + 70) * s, 1010 * s], fill=255)
            d.rectangle([(cxx - 46) * s, 700 * s, (cxx + 46) * s, 900 * s], fill=255)
            for k in range(5):
                d.ellipse([(cxx - 66 + k * 27) * s, (972 - abs(k - 2) * 6) * s, (cxx - 40 + k * 27) * s, (1016 - abs(k - 2) * 6) * s], fill=255)
    lay.alpha_composite(shade(ft, (cw, ch), YSKIN, 30, rim=ICE_RIM))
    lay.alpha_composite(shade(hemf, (cw, ch), YKIMONO, 70, rim=ICE_RIM))
    ld = ImageDraw.Draw(lay)
    for fx in (200, 300, 420, 540):
        ld.line([(fx, 0), (fx + (fx - 380) * 0.3, 750)], fill=(180, 190, 206, 255), width=6)
    for k in range(6):
        snowflake_mark(ld, 150 + k * 90, 300 + (k % 2) * 170, 16, (140, 180, 220, 220))
    g = sc_spr(lay, sc)
    if alpha < 1:
        g = with_alpha(g, alpha)
    if frost > 0:
        img = glow_on(img, gsp(int(300 * sc), (170, 215, 255)), x, y, 0.45 * frost * alpha)
    img.alpha_composite(g, (int(x - 380 * sc), int(y - 1000 * sc)))
    return img


def daichi_bag(frost=0.0, breath=False):
    """Daichi asleep in a mustard sleeping bag, lying left-right, his head (dark hair) at the right end."""
    key = ("bag", round(frost, 1))
    if key in _SF:
        return _SF[key]
    w, h = 620, 200

    def bag(d, s):
        d.rounded_rectangle([10 * s, 60 * s, 520 * s, 190 * s], int(60 * s), fill=255)
        d.ellipse([440 * s, 40 * s, 600 * s, 190 * s], fill=255)

    def head(d, s):
        d.ellipse([470 * s, 60 * s, 570 * s, 160 * s], fill=255)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(bag, (w, h), (150, 108, 40), 40, rim=(255, 120, 60)))
    d = ImageDraw.Draw(img)
    for x in range(80, 460, 70):
        d.arc([x - 40, 60, x + 40, 190], 250, 290, fill=(100, 70, 24, 255), width=4)
    img.alpha_composite(shade(head, (w, h), SSKIN, 18))
    d = ImageDraw.Draw(img)
    d.pieslice([466, 50, 576, 150], 200, 340, fill=HAIR + (255,))
    d.arc([494, 104, 514, 116], 20, 160, fill=(40, 20, 16, 255), width=3); d.arc([526, 104, 546, 116], 20, 160, fill=(40, 20, 16, 255), width=3)
    if frost > 0:
        a = np.asarray(img).astype(np.float32)
        a[..., :3] = a[..., :3] * (1 - 0.7 * frost) + np.array((220, 234, 250), np.float32) * 0.7 * frost
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        img = frost_edges(img, frost * 0.6, seed=4, box=(10, 40, 600, 190))
    _SF[key] = (img, 520, 120)
    return _SF[key]


# ============================================================ set pieces
def cedar(d, s, x, by, h, wd, seed, snow=False):
    """A snow-laden Japanese cedar / fir: a narrow spire of drooping tiers (snow=True draws only the snow caps)."""
    r = np.random.default_rng(seed)
    if not snow:
        d.line([(x * s, by * s), (x * s, (by - h) * s)], fill=255, width=int(max(4, wd * 0.12) * s))
    n = 9
    for k in range(n):
        u = k / (n - 1)
        yk = by - h * (0.16 + 0.84 * u)
        ww = wd * (1 - u * 0.85) * r.uniform(0.85, 1.1)
        if snow:
            d.polygon(P_((x - ww * 0.92, yk + h * 0.085), (x, yk - h * 0.065), (x + ww * 0.92, yk + h * 0.085), (x + ww * 0.5, yk + h * 0.05), (x, yk - h * 0.02),
                         (x - ww * 0.5, yk + h * 0.05), s=s), fill=255)
        else:
            d.polygon(P_((x - ww, yk + h * 0.1), (x, yk - h * 0.07), (x + ww, yk + h * 0.1), (x + ww * 0.6, yk + h * 0.06), (x, yk + h * 0.04),
                         (x - ww * 0.6, yk + h * 0.06), s=s), fill=255)


def forest_layer(trees, size, dark, snowc, blur=0):
    m = D5.smooth_mask(lambda d, s: [cedar(d, s, *tr) for tr in trees], size)
    sn = D5.smooth_mask(lambda d, s: [cedar(d, s, *tr, snow=True) for tr in trees], size)
    lay = colorize(m, dark)
    lay.alpha_composite(colorize(Image.fromarray((np.asarray(sn, np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)), snowc))
    return dof(lay, blur) if blur else lay


def snow_ground(y0, top=(150, 160, 182), bot=(206, 214, 230), seed=0):
    a = vgrad(top, top, bot, ym=0.01, h=H)
    r = np.random.default_rng(seed)
    img = to_img(a)
    ga = np.asarray(img).copy(); ga[:y0, :, 3] = 0; img = Image.fromarray(ga, "RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(26):                                                # soft drifts
        x, y = r.uniform(-100, W + 100), r.uniform(y0 + 20, H)
        k = (y - y0) / (H - y0)
        rw, rh = 140 + 300 * k, 18 + 40 * k
        d.ellipse([x - rw, y - rh, x + rw, y + rh], fill=(120, 130, 156, 120))
        d.ellipse([x - rw, y - rh - 8 - 10 * k, x + rw, y + rh - 8 - 10 * k], fill=tuple(int(c) for c in bot) + (200,))
    return img.filter(ImageFilter.GaussianBlur(3))


class Mountains:
    """The Northern Alps in a blizzard at dusk: ink-navy sky with a low dusky-red glow behind the clouds, jagged snow
    peaks, a ridge of snow-laden cedars, the wooden hut on the slope (red lantern, snow roof, self.hut), the snowfield
    in front. dawn 0..1 turns everything pink-gold and calm."""
    def __init__(self):
        r = np.random.default_rng(301)
        a = vgrad((3, 5, 12), (16, 22, 40), (70, 34, 44), ym=0.55)
        yy, xx = np.mgrid[0:H, 0:W]
        a += np.exp(-((xx - 300) ** 2 / 600 ** 2 + (yy - 900) ** 2 / 260 ** 2))[..., None] * np.array([110, 24, 22], np.float32)
        self.sky = a
        self.sky_dawn = vgrad((70, 80, 120), (210, 140, 140), (255, 200, 150), ym=0.6)
        pk = Image.new("L", (W, H), 0); pd = ImageDraw.Draw(pk)
        pts = [(-50, 1100)]
        x = -50
        while x < W + 60:
            x += r.uniform(60, 160); pts.append((x, r.uniform(620, 900) if len(pts) % 2 else r.uniform(860, 1000)))
        pts += [(W + 60, 1100)]
        pd.polygon(pts, fill=255)
        peaks = colorize(pk, (150, 160, 184))
        pkd = ImageDraw.Draw(peaks)
        for (x0, y0), (x1, y1) in zip(pts[1:-2], pts[2:-1]):            # dark rock streaks
            if y0 < y1:
                for k in range(3):
                    pkd.line([(x0 + k * 14, y0 + 30 + k * 10), (x0 + (x1 - x0) * .7 + k * 10, y1 - 20)], fill=(60, 66, 86, 255), width=6)
        self.peaks = dof(peaks, 3)
        ridge = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(ridge)
        rd.polygon([(-50, 1150), (300, 1040), (640, 1100), (900, 1010), (W + 50, 1080), (W + 50, H), (-50, H)], fill=255)
        self.ridge = colorize(ridge, (170, 180, 200))
        trees = [(r.uniform(-40, W + 40), r.uniform(1080, 1160), r.uniform(220, 360), r.uniform(55, 80), i) for i in range(16)]
        self.trees_mid = forest_layer(trees, (W, H), (12, 20, 24), (190, 200, 220), 2)
        self.hut = (760, 1215)
        hut = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hut)
        hx, hy_ = self.hut
        hd.rectangle([hx - 70, hy_ - 70, hx + 70, hy_ + 20], fill=(70, 46, 30, 255))
        hd.polygon([(hx - 100, hy_ - 60), (hx, hy_ - 150), (hx + 100, hy_ - 60)], fill=(220, 228, 240, 255))
        hd.rectangle([hx - 20, hy_ - 40, hx + 14, hy_ + 20], fill=(30, 20, 14, 255))
        hd.rectangle([hx + 30, hy_ - 50, hx + 56, hy_ - 26], fill=(255, 170, 90, 255))
        self.hut_img = hut
        self.ground = snow_ground(1260, seed=3)
        trees2 = [(-30, 1700, 900, 170, 51), (1110, 1750, 1000, 190, 52)]
        self.near = forest_layer(trees2, (W, H), (8, 12, 14), (200, 210, 228), 4)

    def frame(self, t, mid=None, front=None, dawn=0.0, storm=1.0, hut_light=1.0, smoke=0.0):
        a = self.sky * (1 - dawn) + self.sky_dawn * dawn
        img = to_img(a)
        img.alpha_composite(self.peaks)
        gust(img, t, 0.45 * storm, 800, 1150, speed=140, col=(150, 160, 190) if dawn < .5 else (255, 230, 220))
        img.alpha_composite(self.ridge)
        img.alpha_composite(self.trees_mid)
        img.alpha_composite(self.hut_img)
        hx, hy_ = self.hut
        if hut_light > 0:
            img = glow_on(img, gsp(110, (255, 60, 40)), hx + 43, hy_ - 38, 0.7 * hut_light * (0.85 + 0.15 * math.sin(t * 5)))
        if smoke > 0:
            sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
            for i in range(9):
                u = ((i / 9) + t * 0.08) % 1
                sd.ellipse([hx + 30 + 60 * u - 20 - 30 * u, hy_ - 150 - 300 * u - 20 - 30 * u, hx + 30 + 60 * u + 20 + 30 * u, hy_ - 150 - 300 * u + 20 + 30 * u],
                           fill=(230, 220, 220, int(120 * (1 - u) * smoke)))
            img.alpha_composite(sm.filter(ImageFilter.GaussianBlur(8)))
        img.alpha_composite(self.ground)
        for fn in (mid or []):
            img = fn(img, t) or img
        img.alpha_composite(self.near)
        snowfall(img, t, 300, seed=11, wind=0.9 * storm + 0.1, speed=0.4 + 0.8 * storm, k=0.25 + 0.75 * storm * (1 - 0.8 * dawn))
        gust(img, t, 0.35 * storm * (1 - dawn), 1200, H, speed=220, col=(200, 214, 236), off=200)
        for fn in (front or []):
            img = fn(img, t) or img
        if dawn > 0:
            img = to_img(to_arr(img) * (1 + 0.2 * dawn))
        return img


_MT = None


def mountains():
    global _MT
    if _MT is None:
        _MT = Mountains()
    return _MT


class Clearing:
    """A forest clearing at night in the blizzard: walls of snow-laden cedars, a half-buried stone jizo in a red bib
    with a snow cap (left front), a snow-capped stone lantern (right), a line of footprints crossing from the left front
    into the distance (self.trail) - and a stretch of perfectly clean snow in the middle where she stands."""
    def __init__(self):
        r = np.random.default_rng(302)
        a = vgrad((2, 4, 10), (12, 16, 30), (40, 26, 40), ym=0.5)
        yy, xx = np.mgrid[0:H, 0:W]
        a += np.exp(-((xx - 640) ** 2 / 300 ** 2 + (yy - 520) ** 2 / 300 ** 2))[..., None] * np.array([70, 20, 24], np.float32)
        self.sky = a
        far = [(r.uniform(-40, W + 40), r.uniform(940, 990), r.uniform(300, 520), r.uniform(60, 100), 100 + i) for i in range(22)]
        self.far = forest_layer(far, (W, H), (14, 20, 30), (120, 130, 156), 3)
        mid = [(x, r.uniform(1040, 1080), r.uniform(600, 820), r.uniform(110, 150), 200 + i) for i, x in enumerate((-40, 120, 930, 1100))]
        self.mid = forest_layer(mid, (W, H), (10, 14, 18), (170, 182, 204), 1)
        self.ground = snow_ground(980, top=(110, 120, 146), bot=(196, 206, 224), seed=5)
        self.vx, self.vy = 540, 980
        trail = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(trail)
        self.trail = []
        for i in range(22):
            u = i / 21
            z = 1 + u * 12
            x = 540 + (-520 + 260 * u + 120 * math.sin(u * 3)) / z * 1.6 - 120 * u
            y = 980 + 900 / z
            s = 1.6 / z
            sg = 1 if i % 2 else -1
            xx_ = x + sg * 26 * s
            td.ellipse([xx_ - 30 * s, y - 13 * s, xx_ + 30 * s, y + 13 * s], fill=(70, 80, 110, 230))
            td.ellipse([xx_ - 26 * s, y - 15 * s, xx_ + 26 * s, y + 6 * s], fill=(40, 48, 74, 230))
            self.trail.append((x, y, s))
        self.trail_img = trail.filter(ImageFilter.GaussianBlur(1.2))
        # the jizo (left front) and the stone lantern (right)
        fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def jz(d, s):
            d.ellipse([60 * s, 1330 * s, 260 * s, 1530 * s], fill=255)
            d.rounded_rectangle([40 * s, 1470 * s, 280 * s, 1800 * s], int(90 * s), fill=255)

        def lantern(d, s):
            d.rectangle([900 * s, 1250 * s, 960 * s, 1520 * s], fill=255)
            d.rectangle([860 * s, 1180 * s, 1000 * s, 1260 * s], fill=255)
            d.polygon(P_((830, 1185), (930, 1110), (1030, 1185), s=s), fill=255)
            d.rectangle([870 * s, 1510 * s, 990 * s, 1560 * s], fill=255)
        fg.alpha_composite(shade(lantern, (W, H), (70, 74, 86), 24, rim=(255, 60, 40)))
        fg.alpha_composite(shade(jz, (W, H), (92, 96, 104), 50, rim=(255, 60, 40)))
        d = ImageDraw.Draw(fg)
        d.polygon([(50, 1520), (270, 1520), (250, 1660), (160, 1700), (70, 1660)], fill=(196, 24, 30, 255))       # red bib
        d.line([(60, 1525), (260, 1525)], fill=(120, 10, 14, 255), width=6)
        d.arc([118, 1400, 150, 1416], 20, 160, fill=(40, 40, 46, 255), width=4); d.arc([172, 1400, 204, 1416], 20, 160, fill=(40, 40, 46, 255), width=4)
        d.arc([140, 1440, 182, 1460], 20, 160, fill=(40, 40, 46, 255), width=4)
        d.ellipse([40, 1300, 280, 1380], fill=(214, 222, 236, 255))                                              # snow cap
        d.ellipse([820, 1150, 1040, 1200], fill=(214, 222, 236, 255))
        d.rectangle([872, 1196, 988, 1214], fill=(214, 222, 236, 255))
        d.rectangle([886, 1200, 974, 1250], fill=(255, 120, 60, 255))                                            # lantern window (lit)
        self.lamp = (930, 1225)
        d.ellipse([-80, 1720, 520, 1960], fill=(206, 214, 230, 255)); d.ellipse([700, 1500, 1200, 1700], fill=(206, 214, 230, 255))
        self.fg = fg

    def at(self, u, side=0.0):
        z = 1 + (1 - u) * 12
        return 540 + side * 300 / z, 980 + 900 / z, 1.6 / z

    def frame(self, t, mid=None, front=None, storm=1.0, lamp=1.0):
        img = to_img(self.sky)
        img.alpha_composite(self.far)
        gust(img, t, 0.4 * storm, 760, 1060, speed=130, col=(120, 130, 160))
        img.alpha_composite(self.ground)
        img.alpha_composite(self.trail_img)
        img.alpha_composite(self.mid)
        for fn in (mid or []):
            img = fn(img, t) or img
        img.alpha_composite(self.fg)
        img = glow_on(img, gsp(160, (255, 70, 40)), self.lamp[0], self.lamp[1], 0.75 * lamp * (0.85 + 0.15 * math.sin(t * 6)))
        snowfall(img, t, 320, seed=12, wind=0.8 * storm + 0.1, speed=0.3 + 0.8 * storm, k=0.3 + 0.7 * storm)
        gust(img, t, 0.3 * storm, 1300, H, speed=200, col=(200, 214, 236), off=300)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_CL = None


def clearing():
    global _CL
    if _CL is None:
        _CL = Clearing()
    return _CL


class Hut:
    """Inside the mountain hut: dark plank walls, a frosted window on the left (blizzard outside, self.win), the plank
    door in the back wall (self.door, swings open onto the storm), the cast-iron stove front right with a glowing
    grate and a pipe, the firewood pile at its side (shrinks with wood), a hanging oil lamp, snowshoes and a rope on
    the wall, the wooden bunk platform front left with Daichi's sleeping bag (self.bunk)."""
    def __init__(self):
        r = np.random.default_rng(303)
        a = vgrad((14, 10, 8), (46, 30, 22), (34, 22, 16), ym=0.55)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        for x in range(0, W, 80):                                        # wall planks
            d.line([(x + r.uniform(-4, 4), 160), (x, 1300)], fill=(20, 12, 8, 255), width=5)
            for _ in range(3):
                yk = r.uniform(200, 1250)
                d.ellipse([x + 26, yk, x + 40, yk + 22], outline=(30, 20, 14, 255), width=3)
        d.rectangle([0, 0, W, 160], fill=(12, 8, 6, 255))
        for y in (40, 120):
            d.rectangle([0, y, W, y + 36], fill=(40, 26, 18, 255)); d.line([(0, y + 36), (W, y + 36)], fill=(10, 6, 4, 255), width=4)
        d.rectangle([0, 1300, W, H], fill=(52, 34, 24, 255))            # floor
        for k in range(12):
            yk = 1300 + k * k * 6
            d.line([(0, yk), (W, yk)], fill=(28, 18, 12, 255), width=3)
        self.win = (90, 470, 400, 800)
        x0, y0, x1, y1 = self.win
        d.rectangle([x0 - 20, y0 - 20, x1 + 20, y1 + 20], fill=(70, 46, 30, 255))
        d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 255))
        self.door = (470, 560, 720, 1300)
        dx0, dy0, dx1, dy1 = self.door
        d.rectangle([dx0 - 18, dy0 - 18, dx1 + 18, dy1], fill=(36, 22, 14, 255))
        # snowshoes + rope + calendar
        for k, x in enumerate((790, 880)):
            d.ellipse([x - 34, 300, x + 34, 470], outline=(110, 80, 50, 255), width=8)
            for j in range(4):
                d.line([(x - 28, 330 + j * 34), (x + 28, 330 + j * 34)], fill=(140, 110, 70, 255), width=3)
        for k in range(5):
            d.ellipse([960 - 40 + k * 3, 300 + k * 8, 1040 + k * 3, 400 + k * 8], outline=(150, 120, 70, 255), width=5)
        d.rectangle([540, 300, 650, 440], fill=(212, 204, 186, 255)); d.rectangle([540, 300, 650, 330], fill=(176, 30, 30, 255))
        for j in range(4):
            for i in range(4):
                d.rectangle([550 + i * 24, 342 + j * 22, 564 + i * 24, 356 + j * 22], fill=(120, 110, 100, 255))
        self.base = img
        # door leaf (separate, drawn per frame)
        lf = Image.new("RGBA", (dx1 - dx0, dy1 - dy0), (0, 0, 0, 0)); ld = ImageDraw.Draw(lf)
        ld.rectangle([0, 0, dx1 - dx0, dy1 - dy0], fill=(74, 48, 30, 255))
        for x in range(0, dx1 - dx0, 50):
            ld.line([(x, 0), (x, dy1 - dy0)], fill=(40, 26, 16, 255), width=4)
        for y in (80, (dy1 - dy0) // 2, dy1 - dy0 - 80):
            ld.rectangle([0, y - 18, dx1 - dx0, y + 18], fill=(58, 36, 22, 255))
        ld.line([(10, 100), (dx1 - dx0 - 10, (dy1 - dy0) // 2 - 30)], fill=(58, 36, 22, 255), width=26)
        ld.ellipse([dx1 - dx0 - 50, (dy1 - dy0) // 2 - 12, dx1 - dx0 - 26, (dy1 - dy0) // 2 + 12], fill=(30, 26, 24, 255))
        self.leaf = lf
        # stove (front right)
        st = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def stove(d_, s):
            d_.rounded_rectangle([770 * s, 1060 * s, 1010 * s, 1400 * s], int(26 * s), fill=255)
            d_.rectangle([862 * s, 150 * s, 918 * s, 1070 * s], fill=255)
            for x in (790, 990):
                d_.rectangle([(x - 12) * s, 1390 * s, (x + 12) * s, 1470 * s], fill=255)
        st.alpha_composite(shade(stove, (W, H), (40, 40, 44), 40, rim=(255, 90, 50), rim_strength=1.0))
        sd = ImageDraw.Draw(st)
        sd.rectangle([800, 1190, 980, 1330], fill=(20, 16, 16, 255))
        self.grate = (800, 1190, 980, 1330)
        for y in range(1100, 1150, 14):
            sd.line([(790, y), (990, y)], fill=(70, 70, 76, 255), width=3)
        self.stove = st
        self.bunk = (0, 1260, 600, 1360)
        bk = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def bunkf(d_, s):
            d_.rectangle([-10 * s, 1260 * s, 600 * s, 1350 * s], fill=255)
            for x in (40, 560):
                d_.rectangle([(x - 20) * s, 1340 * s, (x + 20) * s, 1560 * s], fill=255)
        bk.alpha_composite(shade(bunkf, (W, H), WOOD, 30, rim=(255, 90, 50), rim_strength=0.7))
        bd = ImageDraw.Draw(bk)
        bd.rectangle([-10, 1350, 600, 1560], fill=(10, 6, 4, 230))                 # the dark gap under the bunk
        bd.rectangle([-10, 1260, 600, 1275], fill=(110, 76, 48, 255))
        self.bunk_img = bk
        self.lamp = (300, 300)

    def logs(self, n):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        k = 0
        for row in range(4):
            for c in range(3 - (row > 1)):
                if k >= n:
                    break
                x, y = 1030 + c * 46 + row * 20, 1440 - row * 40
                d.ellipse([x - 26, y - 22, x + 26, y + 22], fill=(120, 84, 50, 255), outline=(60, 40, 24, 255), width=4)
                d.ellipse([x - 12, y - 10, x + 12, y + 10], outline=(160, 120, 80, 255), width=2)
                k += 1
        return im

    def frame(self, t, people=None, front=None, fire=1.0, door=0.0, window=None, frost=0.0, lamp=1.0, wood=10, storm=1.0, dawn=0.0, cold=None, post=None, leak=0.0):
        img = self.base.copy()
        x0, y0, x1, y1 = self.win
        out = to_img(vgrad((6, 10, 22), (26, 34, 58), (60, 70, 96), ym=0.6, w=x1 - x0, h=y1 - y0) * (1 - dawn) +
                     vgrad((150, 140, 170), (230, 190, 180), (240, 220, 210), ym=0.6, w=x1 - x0, h=y1 - y0) * dawn)
        od = ImageDraw.Draw(out)
        od.polygon([(0, 260), (120, 220), (310, 250), (310, 330), (0, 330)], fill=(170, 180, 204, 255))
        cedar(od, 1, 60, 250, 200, 40, 1); cedar(od, 1, 250, 240, 160, 32, 2)
        for fn in (window or []):
            out = fn(out, t) or out
        snowfall(out, t, 90, seed=21, wind=1.2 * storm, speed=0.6 + 0.8 * storm, k=storm * (1 - dawn), near=False)
        out = frost_edges(out, 0.5 + 0.5 * frost, seed=2)
        img.alpha_composite(out, (x0, y0))
        d = ImageDraw.Draw(img)
        d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=(70, 46, 30, 255), width=12)
        d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=(70, 46, 30, 255), width=12)
        dx0, dy0, dx1, dy1 = self.door
        if door > 0:                                                     # the open doorway: the storm outside
            ow = to_img(vgrad((90, 110, 150), (150, 170, 205), (200, 210, 230), ym=0.5, w=dx1 - dx0, h=dy1 - dy0))
            img.alpha_composite(ow, (dx0, dy0))
        for fn in (people or []):
            img = fn(img, t) or img
        if door < 1:
            open_w = int((dx1 - dx0) * (1 - door))
            if open_w > 4:
                lf = self.leaf.resize((open_w, dy1 - dy0))
                img.alpha_composite(lf, (dx0, dy0))
        if door > 0:
            snowfall(img, t, 160, seed=22, wind=-0.2, speed=1.4, area=(dx0 - 200, dy0, dx1 + 500, H), k=min(1, door * 1.5))
        img.alpha_composite(self.bunk_img)
        img.alpha_composite(self.stove)
        img.alpha_composite(self.logs(wood))
        d = ImageDraw.Draw(img)
        gx0, gy0, gx1, gy1 = self.grate
        fl = fire * (0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 5.3))
        if fire > 0.02:
            d.rectangle([gx0 + 10, gy0 + 20, gx1 - 10, gy1 - 10], fill=(int(255 * min(1, fl + .2)), int(110 * fl + 20), int(30 * fl), 255))
            for k in range(6):
                fx = gx0 + 25 + k * 28
                hh = 50 + 40 * fl * abs(math.sin(t * 7 + k))
                d.polygon([(fx - 14, gy1 - 12), (fx, gy1 - 12 - hh), (fx + 14, gy1 - 12)], fill=(255, 220, 120, 255))
        else:
            for k in range(8):
                d.ellipse([gx0 + 20 + k * 20, gy1 - 30, gx0 + 34 + k * 20, gy1 - 18], fill=(120, 30, 20, 255))
        for k in range(5):
            d.line([(gx0 + 18 + k * 36, gy0), (gx0 + 18 + k * 36, gy1)], fill=(30, 30, 34, 255), width=6)
        for fn in (front or []):
            img = fn(img, t) or img
        a = to_arr(img)
        cold = (1 - fire) if cold is None else cold
        amb = 0.32 + 0.38 * fire + 0.3 * dawn
        a *= amb
        a *= np.array([1 - 0.35 * cold, 1 - 0.2 * cold, 1 + 0.15 * cold], np.float32)
        add_glow(a, gsp(620, (255, 110, 40)), 890, 1260, 0.75 * fl)
        add_glow(a, gsp(260, (255, 60, 30)), 890, 1260, 0.6 * fl)
        add_glow(a, gsp(360, (255, 190, 110)), self.lamp[0], self.lamp[1] + 40, 0.35 * lamp)
        if door > 0:
            add_glow(a, gsp(560, (170, 200, 255)), (dx0 + dx1) / 2, (dy0 + dy1) / 2, 0.55 * door)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        lx, ly = self.lamp                                              # the hanging oil lamp
        d.line([(lx, 160), (lx, ly - 30)], fill=(20, 16, 12, 255), width=4)
        d.ellipse([lx - 26, ly - 30, lx + 26, ly + 50], fill=(int(160 + 90 * lamp), int(110 + 90 * lamp), int(50 + 60 * lamp), 255), outline=(40, 30, 20, 255), width=5)
        if leak > 0:                                                     # cold light leaking round the closed door
            a = to_arr(img)
            add_glow(a, gsp(200, (170, 210, 255)), (dx0 + dx1) / 2, dy1 - 10, 0.6 * leak)
            img = to_img(a)
            d = ImageDraw.Draw(img)
            d.line([(dx0, dy1 - 4), (dx1, dy1 - 4)], fill=(200, 225, 255, int(230 * min(1, leak))), width=6)
            d.line([(dx1, dy0 + 30), (dx1, dy1 - 10)], fill=(150, 185, 230, int(90 * min(1, leak))), width=3)
            d.line([(dx0, dy0 + 30), (dx0, dy1 - 10)], fill=(150, 185, 230, int(70 * min(1, leak))), width=3)
        for fn in (post or []):
            img = fn(img, t) or img
        if frost > 0:
            img = frost_edges(img, frost, seed=7)
        if door > 0:
            gust(img, t, 0.22 * door, 1100, H, speed=-260, col=(220, 232, 250), off=100)
        return img


_HT = None


def hut():
    global _HT
    if _HT is None:
        _HT = Hut()
    return _HT


class Under:
    """POV from under the bunk: the dark underside of the platform above, the legs at the sides, the floor planks
    running away to the open door (blue-white storm light) at the far end, the stove's dying embers on the right,
    drifting snow on the floor. frost 0..1 creeps across the floor toward us. self.at(u, side) -> floor (x, y, s)."""
    def __init__(self):
        img = to_img(vgrad((10, 10, 16), (30, 28, 36), (30, 22, 18), ym=0.6))
        d = ImageDraw.Draw(img)
        d.rectangle([380, 560, 700, 900], fill=(170, 190, 225, 255))      # far: the open doorway
        d.rectangle([360, 540, 380, 900], fill=(30, 20, 14, 255)); d.rectangle([700, 540, 720, 900], fill=(30, 20, 14, 255))
        d.rectangle([820, 700, 1000, 900], fill=(30, 28, 30, 255))        # the stove's legs/belly far right
        d.rectangle([840, 760, 980, 840], fill=(110, 30, 20, 255))
        fl = Image.new("RGBA", (W, H - 900), (0, 0, 0, 0)); fdd = ImageDraw.Draw(fl)
        for i in range(-12, 13):                                          # floor planks running away
            fdd.line([(540 + i * 30, 0), (540 + i * 260, H - 900)], fill=(24, 16, 10, 255), width=4)
        self_floor = to_img(vgrad((40, 30, 24), (60, 42, 30), (70, 48, 34), ym=0.5, w=W, h=H - 900))
        self_floor.alpha_composite(fl)
        img.alpha_composite(self_floor, (0, 900))
        rr = np.random.default_rng(9)
        self.drifts = []
        for k in range(50):
            u, side = rr.uniform(0.0, 1.0), rr.uniform(-1.6, 1.6)
            self.drifts.append((u, side, rr.uniform(0.6, 1.4)))
        a = to_arr(img)
        yy = np.arange(H)[:, None, None]
        a *= np.clip(0.4 + 0.6 * (yy - 800) / 1100, 0.3, 1.0)
        self.base = to_img(a)
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); frd = ImageDraw.Draw(fr)
        top = 700
        frd.rectangle([0, 0, W, top], fill=(14, 9, 6, 255))
        for k in range(7):
            y = top - 50 - k * 95
            frd.line([(0, y), (W, y)], fill=(40, 26, 18, 255), width=6)
        frd.polygon([(0, top), (90, top), (50, H), (0, H)], fill=(10, 7, 5, 255))
        frd.polygon([(W, top), (W - 90, top), (W - 50, H), (W, H)], fill=(10, 7, 5, 255))
        frd.rectangle([0, top - 22, W, top], fill=(64, 42, 28, 255))
        self.frame_img = fr.filter(ImageFilter.GaussianBlur(1.5))

    def at(self, u, side=0.0):
        z = 1 + (1 - u) * 9
        return 540 + side * 300 / z, 1910 - 1010 * (1 - 1 / z), 1.6 / z

    def frame(self, t, floor=None, edge=None, frost=0.0, door=1.0, embers=0.4):
        a = to_arr(self.base)
        add_glow(a, gsp(420, (170, 200, 255)), 540, 730, 0.55 * door)
        add_glow(a, gsp(260, (255, 60, 30)), 910, 800, embers * (0.8 + 0.2 * math.sin(t * 4)))
        img = to_img(a)
        d = ImageDraw.Draw(img)
        for u, side, sz in self.drifts:
            x, y, s = self.at(u * 0.9, side)
            d.ellipse([x - 40 * s * sz, y - 10 * s * sz, x + 40 * s * sz, y + 10 * s * sz], fill=(200, 212, 232, 200))
        if frost > 0:                                                    # frost creeping toward us
            fy = 900 + (H - 900) * min(1, frost)
            fa = np.asarray(img).astype(np.float32)
            yy = np.arange(H)[:, None]
            xx = np.arange(W)[None, :]
            edge_y = fy + 40 * np.sin(xx / 37.0) + 25 * np.sin(xx / 13.0 + 1)
            m = np.clip((edge_y - yy) / 60, 0, 1) * (yy > 880) * 0.6
            fa[..., :3] = fa[..., :3] * (1 - m[..., None]) + np.array((200, 222, 248), np.float32) * m[..., None]
            img = Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8), "RGBA")
            d = ImageDraw.Draw(img)
            r = np.random.default_rng(int(frost * 10))
            for k in range(30):
                x = r.uniform(80, W - 80); y = fy + r.uniform(-60, 10)
                for j in range(3):
                    a2 = r.uniform(-math.pi, 0)
                    d.line([(x, y), (x + math.cos(a2) * 40, y + math.sin(a2) * 40)], fill=(230, 242, 255, 220), width=3)
        snowfall(img, t, 70, seed=31, wind=-0.6, speed=0.5, area=(200, 560, 900, 1300), k=0.7 * door, near=False)
        for fn in (floor or []):
            img = fn(img, t) or img
        img.alpha_composite(self.frame_img)
        for fn in (edge or []):
            img = fn(img, t) or img
        return img


_UN = None


def under():
    global _UN
    if _UN is None:
        _UN = Under()
    return _UN


class Room:
    """Grandma's tatami room on a snowy night: shoji screens glowing warm, a glass window on the right with snow
    falling in the dark garden, a paper lamp hanging, the kotatsu with a deep red patterned quilt and a bowl of mikan
    in front (people behind it are drawn by the scene via `behind`), tatami floor. warm 0..1 (1 = lamp on)."""
    def __init__(self):
        a = vgrad((30, 22, 16), (70, 50, 34), (60, 44, 30), ym=0.5)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 150], fill=(26, 18, 12, 255))
        for x0 in (0, 300, 600):                                         # shoji panels
            d.rectangle([x0 + 20, 220, x0 + 280, 1150], fill=(214, 196, 160, 255))
            for k in range(1, 4):
                d.line([(x0 + 20 + k * 65, 220), (x0 + 20 + k * 65, 1150)], fill=(70, 46, 28, 255), width=6)
            for k in range(1, 8):
                d.line([(x0 + 20, 220 + k * 116), (x0 + 280, 220 + k * 116)], fill=(70, 46, 28, 255), width=6)
            d.rectangle([x0 + 20, 220, x0 + 280, 1150], outline=(50, 32, 20, 255), width=14)
        d.rectangle([900, 300, 1080, 1000], fill=(0, 0, 0, 255))
        self.win = (912, 312, 1068, 988)
        d.rectangle([0, 1150, W, 1190], fill=(60, 40, 26, 255))
        d.rectangle([0, 1190, W, H], fill=(150, 140, 90, 255))           # tatami
        for y in (1190, 1500):
            d.line([(0, y), (W, y)], fill=(40, 34, 30, 255), width=12)
        d.line([(540, 1190), (540, 1500)], fill=(40, 34, 30, 255), width=12)
        self.base = img
        kt = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def quilt(d_, s):
            d_.polygon(P_((140, 1250), (940, 1250), (1040, 1700), (40, 1700), s=s), fill=255)
        kt.alpha_composite(shade(quilt, (W, H), (140, 26, 30), 80, rim=(255, 140, 80)))
        kd = ImageDraw.Draw(kt)
        r = np.random.default_rng(6)
        for _ in range(26):                                              # white asanoha-ish pattern dots
            x, y = r.uniform(120, 960), r.uniform(1300, 1680)
            snowflake_mark(kd, x, y, 14, (230, 200, 190, 200))
        kd.polygon([(120, 1210), (960, 1210), (990, 1270), (90, 1270)], fill=(120, 80, 46, 255))   # table top
        kd.line([(90, 1270), (990, 1270)], fill=(60, 36, 20, 255), width=6)
        kd.ellipse([600, 1160, 760, 1230], fill=(230, 226, 214, 255))                               # bowl of mikan
        for k in range(4):
            kd.ellipse([618 + k * 30, 1140 - (k % 2) * 16, 664 + k * 30, 1186 - (k % 2) * 16], fill=(240, 140, 30, 255), outline=(150, 80, 20, 255), width=2)
        kd.rectangle([300, 1180, 330, 1224], fill=(90, 120, 90, 255))                               # teacup
        self.kotatsu = kt

    def frame(self, t, behind=None, front=None, warm=1.0, sepia=0.0):
        img = self.base.copy()
        x0, y0, x1, y1 = self.win
        out = to_img(vgrad((4, 6, 14), (14, 20, 36), (30, 36, 56), ym=0.6, w=x1 - x0, h=y1 - y0))
        od = ImageDraw.Draw(out)
        od.polygon([(0, 560), (156, 520), (156, 676), (0, 676)], fill=(170, 180, 204, 255))
        snowfall(out, t, 70, seed=41, wind=0.15, speed=0.35, k=1.0, near=False)
        img.alpha_composite(out, (x0, y0))
        d = ImageDraw.Draw(img)
        d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=(60, 40, 26, 255), width=10)
        for fn in (behind or []):
            img = fn(img, t) or img
        img.alpha_composite(self.kotatsu)
        for fn in (front or []):
            img = fn(img, t) or img
        a = to_arr(img) * (0.45 + 0.55 * warm)
        add_glow(a, gsp(700, (255, 170, 90)), 540, 300, 0.35 * warm)
        add_glow(a, gsp(500, (255, 80, 40)), 540, 1400, 0.25 * warm)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        d.line([(540, 0), (540, 170)], fill=(20, 14, 10, 255), width=4)
        d.ellipse([440, 160, 640, 300], fill=(int(200 + 50 * warm), int(170 + 50 * warm), int(120 + 40 * warm), 255), outline=(80, 56, 36, 255), width=4)
        for k in range(3):
            d.arc([440, 170 + k * 40, 640, 210 + k * 40], 0, 180, fill=(150, 120, 80, 255), width=2)
        return img


_RM = None


def room():
    global _RM
    if _RM is None:
        _RM = Room()
    return _RM
