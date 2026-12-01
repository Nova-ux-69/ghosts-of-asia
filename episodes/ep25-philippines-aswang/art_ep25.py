"""Ep25 Philippines / Aswang - art: the world, the people and the shape-shifter (2.1D flat21 style).
New world: Capiz on Panay at midnight in sugarcane country - a dirt road running between walls of tall cane with white
tassels under a low blood-red moon, leaning wooden power poles with sagging wires; Lolo Ben's lamay (wake) in a
concrete-and-wood house: a striped tarp tent on bamboo poles, a string of bare bulbs, white plastic chairs, a card table,
the white coffin with a glass window between two candle stands and round flower wreaths with ribbons; the gate where
Lola gives Migo salt and garlic; a closed sari-sari store (barred window, sachet strips, candy jars, hand-painted sign,
one bulb with moths, a wooden bench); hiding inside the cane; a close-up of an eye with your reflection upside down; a
coral-stone church with a bell tower at dawn.
Hero: Migo (red basketball jersey "7", black shorts, tsinelas, a bundle of white candles). Lola (white hair bun,
glasses, maroon blouse, patadyong). Manang Celia: a kind neighbour in a floral house dress - by night the Aswang: a big
black dog with no tail, then a tall gaunt grey figure on dog-like legs with long loose hair and red eyes (no gore)."""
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







# ============================================================ flag
# ============================================================ flag + UI
_FLAG = None


def flag_base():
    """Philippines: blue over red, white equilateral triangle at the hoist with a golden 8-ray sun and three stars."""
    global _FLAG
    if _FLAG is None:
        w, h, s = 300, 150, 4
        W2, H2 = w * s, h * s
        im = Image.new("RGBA", (W2, H2), (0, 56, 168, 255)); d = ImageDraw.Draw(im)
        d.rectangle([0, H2 / 2, W2, H2], fill=(206, 17, 38, 255))
        tw = H2 * math.sqrt(3) / 2
        d.polygon([(0, 0), (tw, H2 / 2), (0, H2)], fill=(250, 250, 246, 255))
        gold = (252, 209, 22, 255)
        cx, cy = tw * 0.36, H2 / 2
        r = H2 * 0.095
        for k in range(8):
            a = k * math.pi / 4
            for da in (-0.13, 0, 0.13):
                b = a + da
                d.polygon([(cx + r * 1.1 * math.cos(b - 0.05), cy + r * 1.1 * math.sin(b - 0.05)),
                           (cx + r * 2.15 * math.cos(b), cy + r * 2.15 * math.sin(b)),
                           (cx + r * 1.1 * math.cos(b + 0.05), cy + r * 1.1 * math.sin(b + 0.05))], fill=gold)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=gold)

        def star(x, y, R):
            pts = []
            for k in range(10):
                rr = R if k % 2 == 0 else R * 0.4
                a = -math.pi / 2 + k * math.pi / 5
                pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            d.polygon(pts, fill=gold)
        sr = H2 * 0.05
        star(H2 * 0.085, H2 * 0.1, sr); star(H2 * 0.085, H2 * 0.9, sr); star(tw * 0.86, H2 / 2, sr)
        _FLAG = im.resize((w, h), Image.LANCZOS)
    return _FLAG


def flag_wave(t, width=240):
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
    sc = width / im2.width
    return im2.resize((width, int(im2.height * sc)), Image.LANCZOS)


def put_header(out, hdr, t, flag=True):
    for im, (x, y), al in header_layers(hdr, t):
        if al > 0.01:
            out.alpha_composite(with_alpha(im, al), (int(x), int(y)))
    if flag:
        fw = flag_wave(t, 200)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))


# ============================================================ the ticking clock: LAST CANDLE + the TIK-TIK meter
TIK = {"loud": ("LOUD = FAR", 5, False), "mid": ("GETTING SOFTER", 3, True), "soft": ("SOFT = NEAR", 1, True),
       "silent": ("SILENT", 0, True), "far": ("LOUD = FAR", 5, False), "none": ("...", 0, False)}


def tick_ui(cmin, tik, t, k=1.0, danger=False, burn=0.3):
    """Left: a white candle burning down + LAST CANDLE / n MIN. Right: TIK-TIK + a 5-bar sound meter + state."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24); f3 = font(INTER_SB, 30)
    w, h = 860, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lab, bars, red = TIK[tik]
    blink = (math.sin(t * 10) > -0.2)
    oc = (255, 60, 40) if (danger or red) else (226, 214, 200)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(195 * k)), outline=oc + (int(220 * k),), width=3)
    x, y = 58, 58                                                       # the candle (shorter as it burns)
    ch = int(54 * (1 - burn) + 10)
    d.rectangle([x - 10, y + 36 - ch, x + 10, y + 36], fill=(246, 240, 226, A))
    d.ellipse([x - 16, y + 30, x + 16, y + 42], fill=(200, 190, 170, A))
    fy = y + 36 - ch
    fl = 1 + 0.15 * math.sin(t * 23) + 0.1 * math.sin(t * 37)
    d.ellipse([x - 7 * fl, fy - 30 * fl, x + 7 * fl, fy - 2], fill=(255, 190, 70, A))
    d.ellipse([x - 3, fy - 16, x + 3, fy - 3], fill=(255, 250, 220, A))
    d.text((104, 32), "LAST CANDLE", font=f2, fill=(226, 214, 200, A), anchor="lm")
    vc = ((255, 70, 55) if (danger and blink) else (250, 242, 230)) + (A,)
    d.text((104, 76), cmin, font=f1, fill=vc, anchor="lm")
    d.line([(400, 22), (400, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((428, 32), "TIK-TIK", font=f2, fill=(226, 214, 200, A), anchor="lm")
    for i in range(5):                                                  # the sound meter
        bh = 10 + i * 7
        on = i < bars
        c = ((255, 70, 55) if red else (250, 236, 210)) if on else (90, 80, 76)
        d.rectangle([528 + i * 16, 92 - bh, 538 + i * 16, 92], fill=c + (A,))
    lc = ((255, 70, 55) if blink else (255, 150, 130)) if red else (250, 242, 230)
    d.text((612, 70), lab, font=f3, fill=lc + (A,), anchor="lm")
    return im


def put_ui(out, cmin, tik, t, k=1.0, y=200, danger=False, burn=0.3):
    if k <= 0.01:
        return
    ui = tick_ui(cmin, tik, t, k, danger, burn)
    out.alpha_composite(ui, (int(W / 2 - ui.width / 2), int(y)))


def big_text(img, s, x, y, k, red=False, sc=1.0, italic=False):
    if k <= 0:
        return img
    f = font(INTER_SB, int(104 * sc))
    col = (255, 60, 50) if red else (250, 240, 225)
    ti = text_img(s, f, fill=col + (255,), glow=(200, 20, 20, 220) if red else (0, 0, 0, 220), pad=20)
    s2 = 0.6 + 0.4 * ease(min(1, k * 1.5))
    ti = ti.resize((max(1, int(ti.width * s2)), max(1, int(ti.height * s2))), Image.LANCZOS)
    img.alpha_composite(with_alpha(ti, min(1, k)), (int(x - ti.width / 2), int(y - ti.height / 2)))
    return img


def tiks(img, t, t0, n=3, per=0.33, x=540, y=760, size=1.0, red=False, spread=150, jitter=0.0, alpha=1.0):
    """The tik-tik sound written on screen: 'tik' words popping one after another; size = how LOUD it is."""
    for i in range(n):
        tt = t0 + i * per
        if t < tt:
            continue
        k = min(1.0, (t - tt) / 0.08) * max(0.0, 1 - (t - tt - 0.35) / 0.5)
        if k <= 0:
            continue
        xx = x + (i - (n - 1) / 2) * spread * size + jitter * math.sin(i * 7.1)
        yy = y + jitter * 0.5 * math.cos(i * 3.3)
        big_text(img, "tik", xx, yy, k * alpha, red=red, sc=size)
    return img


# ============================================================ palette
MSKIN = (150, 100, 72)          # Migo
JERSEY = (176, 28, 34)          # red basketball jersey "7"
SHORTS = (22, 22, 26)
HAIR = (12, 10, 12)
SLIP = (40, 90, 150)            # blue tsinelas
RIM = (255, 70, 50)             # red moon edge light
WARM = (255, 190, 110)          # bulb light rim (the wake)
LSKIN = (156, 112, 86)          # Lola
BLOUSE = (104, 28, 44)
CSKIN = (176, 128, 98)          # Manang Celia
DUSTER = (196, 112, 126)        # her floral house dress
AGREY = (122, 118, 116)         # the aswang's skin
AFUR = (20, 18, 20)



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


# ============================================================ Migo
_MS = {}


def candles_spr(n=5, sc=1.0):
    im = Image.new("RGBA", (int(140 * sc), int(60 * sc)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(n):
        y = (8 + i * 9) * sc
        d.rounded_rectangle([4 * sc, y, 136 * sc, y + 9 * sc], int(4 * sc), fill=(244, 238, 222, 255), outline=(190, 180, 160, 255))
    d.rectangle([60 * sc, 4 * sc, 74 * sc, 56 * sc], fill=(200, 40, 40, 255))
    return im


def migo(pose="stand", gasp=0.0, phase=0.0, back=True, scale=1.0, candles=True):
    """Migo: red basketball jersey with a white 7, black shorts, blue tsinelas, short black hair, a bundle of candles
    (or the empty bag) in his right hand. pose: stand / walk / run / crouch. back = seen from behind.
    Returns (RGBA, feet_x, feet_y)."""
    q = (pose, round(gasp, 1), round(phase * 12) % 12, back, round(scale, 2), candles)
    if q in _MS:
        return _MS[q]
    w, h = 700, 1000
    cx = 300
    ph = 2 * math.pi * q[2] / 12
    mv = pose in ("run", "walk")
    amp = 110 if pose == "run" else 46
    sw = math.sin(ph) if mv else 0.0
    crouch = pose == "crouch"
    hy, by = (420, 500) if crouch else (150, 236)
    bob = -(12 if pose == "run" else 5) * abs(math.sin(ph)) if mv else 0

    def legs(d, s):
        if crouch:
            for sg in (-1, 1):
                d.line([((cx + sg * 50) * s, 700 * s), ((cx + sg * 70) * s, 560 * s), ((cx + sg * 60) * s, 880 * s)], fill=255, width=int(58 * s), joint="curve")
            return
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.line([((cx + sg * 36) * s, (540 + bob) * s), ((cx + sg * 42) * s, (720 - up * .7 + bob) * s), ((cx + sg * 36) * s, (880 - up + bob) * s)],
                   fill=255, width=int(52 * s), joint="curve")

    def shorts(d, s):
        if crouch:
            d.ellipse([(cx - 120) * s, 620 * s, (cx + 120) * s, 760 * s], fill=255)
            return
        d.polygon(P_((cx - 104, 520 + bob), (cx + 104, 520 + bob), (cx + 96, 700 + bob), (cx + 8, 700 + bob), (cx, 640 + bob), (cx - 8, 700 + bob), (cx - 96, 700 + bob), s=s), fill=255)

    def feet(d, s):
        for sg in (-1, 1):
            if crouch:
                y = 890; x = cx + sg * 66
            else:
                y = 890 - max(0, sg * sw) * (amp if mv else 0) + bob; x = cx + sg * 38
            d.rounded_rectangle([(x - 42) * s, (y - 14) * s, (x + 44) * s, (y + 14) * s], int(12 * s), fill=255)

    def body(d, s):
        if crouch:
            d.polygon(P_((cx - 100, by), (cx + 100, by), (cx + 110, 700), (cx - 110, 700), s=s), fill=255)
            return
        d.polygon(P_((cx - 100, by + bob), (cx + 100, by + bob), (cx + 108, 560 + bob), (cx - 108, 560 + bob), s=s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 96, by + 30 + bob
        if crouch:
            arms[sg] = ((sx, sy), (cx + sg * 120, sy + 150), (cx + sg * 30, sy + 120))
        elif pose == "run":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 46, sy + 110 + a * 30), (sx + sg * 26, sy + 150 - a * 90))
        elif pose == "walk":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 26, sy + 140), (sx + sg * 20 + a * 30, sy + 268))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 22, sy + 140), (sx + sg * 18, sy + 270))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(46 * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 22) * s, (y - 20) * s, (x + 22) * s, (y + 22) * s], fill=255)

    def head(d, s):
        d.rectangle([(cx - 22) * s, (hy + 50 + bob) * s, (cx + 22) * s, (by + 10 + bob) * s], fill=255)
        d.ellipse([(cx - 56) * s, (hy - 72 + bob) * s, (cx + 56) * s, (hy + 72 + bob) * s], fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 56 - 11) * s, (hy - 4 + bob) * s, (cx + sg * 56 + 11) * s, (hy + 26 + bob) * s], fill=255)

    def hairm(d, s):
        if back:
            d.ellipse([(cx - 60) * s, (hy - 82 + bob) * s, (cx + 60) * s, (hy + 40 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 60) * s, (hy - 84 + bob) * s, (cx + 60) * s, (hy + 20 + bob) * s], 180, 360, fill=255)
            d.polygon(P_((cx - 60, hy - 32 + bob), (cx - 20, hy - 46 + bob), (cx + 30, hy - 40 + bob), (cx + 60, hy - 30 + bob), (cx + 60, hy - 50 + bob), (cx - 60, hy - 50 + bob), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legs, (w, h), MSKIN, 20, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(feet, (w, h), SLIP, 8, rim=RIM))
    img.alpha_composite(shade(shorts, (w, h), SHORTS, 30, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(body, (w, h), JERSEY, 44, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if crouch:
        d.text((cx, 600), "7", font=font(INTER_SB, 90), fill=(250, 246, 240, 255), anchor="mm")
    else:
        d.arc([cx - 50, by - 40 + bob, cx + 50, by + 40 + bob], 20, 160, fill=(240, 236, 228, 255), width=6)
        d.line([(cx - 104, 540 + bob), (cx + 104, 540 + bob)], fill=(240, 236, 228, 255), width=6)
        d.text((cx, by + 150 + bob), "7", font=font(INTER_SB, 120), fill=(250, 246, 240, 255), anchor="mm")
        if back:
            d.text((cx, by + 50 + bob), "MIGO", font=font(INTER_SB, 34), fill=(250, 246, 240, 255), anchor="mm")
    img.alpha_composite(shade(armf, (w, h), MSKIN, 20, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(head, (w, h), MSKIN, 26, rim=RIM))
    img.alpha_composite(shade(hairm, (w, h), HAIR, 14, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        for sg in (-1, 1):
            ex_, ey_ = cx + sg * 22, hy + 10 + bob
            r_ = 11 + 5 * max(0, gasp)
            d.ellipse([ex_ - r_, ey_ - r_ * .8, ex_ + r_, ey_ + r_ * .8], fill=(240, 234, 226, 255))
            d.ellipse([ex_ - 5, ey_ - 6, ex_ + 5, ey_ + 4], fill=(15, 10, 10, 255))
            d.line([(ex_ - 15, ey_ - 21 - 6 * gasp), (ex_ + 15, ey_ - 19 - 3 * sg - 6 * gasp)], fill=(14, 10, 10, 255), width=6)
        if gasp > 0.3:
            d.ellipse([cx - 12, hy + 40 + bob, cx + 12, hy + 40 + 26 * gasp + bob], fill=(50, 16, 16, 255))
        else:
            d.line([(cx - 11, hy + 46 + bob), (cx + 11, hy + 46 + bob)], fill=(80, 40, 34, 255), width=4)
    img.alpha_composite(shade(hands, (w, h), MSKIN, 10, rim=RIM))
    if candles:
        x, y = arms[1][2] if not crouch else (cx, by + 150)
        cs = candles_spr(5, 0.9)
        if back or crouch:
            img.alpha_composite(cs, (int(x - cs.width / 2), int(y - 10)))
        else:
            img.alpha_composite(cs.rotate(70, expand=True), (int(x - 30), int(y - 40)))
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    out = (img, cx * scale, 900 * scale)
    _MS[q] = out
    return out


def put_migo(img, x, y, sc, pose="stand", alpha=1.0, **kw):
    spr, fx, fy = migo(pose, **kw)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ women: Lola + Manang Celia
_WS = {}


def flowers_on(im, mask_box, rnd, col=(250, 226, 210), n=60, r=9):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = mask_box
    a = np.asarray(im)[..., 3]
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if a[int(min(y, a.shape[0] - 1)), int(min(x, a.shape[1] - 1))] < 200:
            continue
        for k in range(5):
            ang = k * 2 * math.pi / 5
            d.ellipse([x + math.cos(ang) * r * .6 - r * .45, y + math.sin(ang) * r * .6 - r * .45, x + math.cos(ang) * r * .6 + r * .45, y + math.sin(ang) * r * .6 + r * .45], fill=col + (255,))
        d.ellipse([x - r * .3, y - r * .3, x + r * .3, y + r * .3], fill=(250, 200, 80, 255))


def woman(who="lola", pose="stand", smile=1.0, eyes="kind", rim=RIM):
    """Front view, full body. who: lola (white hair bun, glasses, maroon blouse, checked patadyong, holding a garlic
    bulb) / celia (black bun with grey streaks, floral pink house dress, a woven fan or a coffee cup).
    pose: stand / sit / give (Lola's hand out) / cup (Celia holding a coffee cup). eyes: kind (closed smiling arcs) /
    open / red. Returns (RGBA, feet_x, feet_y)."""
    q = (who, pose, round(smile, 1), eyes, rim)
    if q in _WS:
        return _WS[q]
    w, h = 760, 1300
    cx = 380
    F = 1250
    sit = pose == "sit"
    rnd = np.random.default_rng(31 if who == "lola" else 32)
    hy = 230 + (230 if sit else 0)
    sy = hy + 140
    skin = LSKIN if who == "lola" else CSKIN
    top = BLOUSE if who == "lola" else DUSTER

    def bodyf(d, s):
        if sit:
            d.polygon(P_((cx - 120, sy), (cx + 120, sy), (cx + 140, 900), (cx + 250, 930), (cx + 250, 1060), (cx - 250, 1060), (cx - 250, 930), (cx - 140, 900), s=s), fill=255)
        elif who == "lola":
            d.polygon(P_((cx - 120, sy), (cx + 120, sy), (cx + 130, 700), (cx - 130, 700), s=s), fill=255)
        else:
            d.polygon(P_((cx - 120, sy), (cx + 120, sy), (cx + 140, 700), (cx + 175, F - 160), (cx - 175, F - 160), (cx - 140, 700), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 100 - 46) * s, (sy - 18) * s, (cx + sg * 100 + 46) * s, (sy + 70) * s], fill=255)

    def skirt(d, s):
        if who == "lola" and not sit:
            d.polygon(P_((cx - 130, 690), (cx + 130, 690), (cx + 160, F - 60), (cx - 160, F - 60), s=s), fill=255)

    def legsf(d, s):
        if sit:
            for sg in (-1, 1):
                d.rectangle([(cx + sg * 110 - 34) * s, 1040 * s, (cx + sg * 110 + 34) * s, (F - 10) * s], fill=255)
        else:
            for sg in (-1, 1):
                d.rectangle([(cx + sg * 60 - 30) * s, (F - 180) * s, (cx + sg * 60 + 30) * s, (F - 10) * s], fill=255)

    def feetf(d, s):
        for sg in (-1, 1):
            x = cx + sg * (110 if sit else 60)
            d.rounded_rectangle([(x - 44) * s, (F - 20) * s, (x + 44) * s, (F + 8) * s], int(10 * s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy_ = cx + sg * 112, sy + 30
        if pose == "give" and sg == 1:
            arms[sg] = ((sx, sy_), (sx + 90, sy_ + 130), (sx + 40, sy_ + 230))
        elif pose == "cup":
            arms[sg] = ((sx, sy_), (sx + sg * 40, sy_ + 170), (cx + sg * 40, sy_ + 230))
        elif sit:
            arms[sg] = ((sx, sy_), (sx + sg * 30, sy_ + 170), (cx + sg * 60, sy_ + 300))
        else:
            arms[sg] = ((sx, sy_), (sx + sg * 26, sy_ + 160), (sx + sg * 20, sy_ + 300))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(48 * s), joint="curve")

    def sleeves(d, s):
        for sg in (-1, 1):
            (x0, y0), (x1, y1), _ = arms[sg]
            d.line([(x0 * s, y0 * s), ((x0 + (x1 - x0) * .55) * s, (y0 + (y1 - y0) * .55) * s)], fill=255, width=int(62 * s))

    def handsf(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 24) * s, (y - 22) * s, (x + 24) * s, (y + 24) * s], fill=255)

    def headf(d, s):
        d.rectangle([(cx - 26) * s, (hy + 50) * s, (cx + 26) * s, (sy + 10) * s], fill=255)
        d.ellipse([(cx - 70) * s, (hy - 84) * s, (cx + 70) * s, (hy + 86) * s], fill=255)

    def hairf(d, s):
        d.pieslice([(cx - 76) * s, (hy - 96) * s, (cx + 76) * s, (hy + 30) * s], 180, 360, fill=255)
        for sg in (-1, 1):
            d.polygon(P_((cx + sg * 72, hy - 40), (cx + sg * 80, hy + 10), (cx + sg * 62, hy + 30), (cx + sg * 50, hy - 30), s=s), fill=255)
        d.ellipse([(cx - 46) * s, (hy - 150) * s, (cx + 46) * s, (hy - 66) * s], fill=255)          # the bun

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legsf, (w, h), skin, 16, rim=rim))
    img.alpha_composite(shade(feetf, (w, h), (60, 40, 36), 8, rim=rim))
    if who == "lola" and not sit:
        sk = shade(skirt, (w, h), (60, 36, 52), 40, rim=rim)
        skm = sk.split()[3]
        sd = ImageDraw.Draw(sk)
        for yy in range(700, F - 60, 34):                               # checked patadyong
            sd.line([(cx - 170, yy), (cx + 170, yy)], fill=(130, 70, 60, 200), width=5)
        for xx in range(cx - 160, cx + 170, 34):
            sd.line([(xx, 690), (xx, F - 60)], fill=(40, 70, 90, 160), width=5)
        sk.putalpha(skm)
        img.alpha_composite(sk)
    bd = shade(bodyf, (w, h), top, 56, rim=rim, rim_strength=0.9)
    if who == "celia":
        flowers_on(bd, (cx - 260, sy, cx + 260, F), rnd, col=(252, 236, 226), n=120, r=10)
        flowers_on(bd, (cx - 260, sy, cx + 260, F), rnd, col=(200, 230, 210), n=50, r=7)
    img.alpha_composite(bd)
    img.alpha_composite(shade(armf, (w, h), skin, 20, rim=rim))
    sl = shade(sleeves, (w, h), top, 22, rim=rim)
    if who == "celia":
        flowers_on(sl, (0, 0, w, h), rnd, col=(252, 236, 226), n=30, r=8)
    img.alpha_composite(sl)
    img.alpha_composite(shade(headf, (w, h), skin, 34, rim=rim))
    hc = (222, 218, 212) if who == "lola" else (24, 20, 22)
    img.alpha_composite(shade(hairf, (w, h), hc, 18, rim=rim, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    if who == "celia":
        for k in range(5):
            d.line([(cx - 60 + k * 26, hy - 80), (cx - 40 + k * 22, hy - 20)], fill=(120, 116, 112, 255), width=3)
    ey = hy + 6
    for sg in (-1, 1):
        ex = cx + sg * 30
        if eyes == "kind":
            d.arc([ex - 16, ey - 10, ex + 16, ey + 12], 200, 340, fill=(30, 18, 16, 255), width=5)
        else:
            d.ellipse([ex - 14, ey - 9, ex + 14, ey + 9], fill=(236, 228, 214, 255))
            c = (255, 40, 30, 255) if eyes == "red" else (30, 18, 14, 255)
            d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=c)
        d.line([(ex - 18, ey - 24), (ex + 16, ey - 26 + 2 * sg)], fill=(60, 40, 34, 255), width=4)
    if who == "lola":                                                    # glasses + wrinkles
        for sg in (-1, 1):
            ex = cx + sg * 30
            d.ellipse([ex - 26, ey - 22, ex + 26, ey + 22], outline=(30, 26, 26, 255), width=5)
            d.arc([ex - 30, ey + 16, ex + 6, ey + 40], 200, 330, fill=(110, 76, 60, 255), width=3)
        d.line([(cx - 4, ey), (cx + 4, ey)], fill=(30, 26, 26, 255), width=5)
    d.line([(cx, ey + 14), (cx - 6, ey + 40), (cx + 4, ey + 42)], fill=(120, 80, 62, 255), width=4)
    if smile > 0:
        d.arc([cx - 30, ey + 34, cx + 30, ey + 34 + 30 * smile], 15, 165, fill=(90, 30, 30, 255), width=5)
    else:
        d.line([(cx - 20, ey + 56), (cx + 20, ey + 56)], fill=(90, 30, 30, 255), width=5)
    img.alpha_composite(shade(handsf, (w, h), skin, 10, rim=rim))
    d = ImageDraw.Draw(img)
    if who == "lola" and pose == "give":                                # a garlic bulb + a little pouch of salt
        x, y = arms[1][2]
        def garlic(d_, s):
            d_.ellipse([(x - 36) * s, (y - 70) * s, (x + 36) * s, (y - 10) * s], fill=255)
            d_.polygon(P_((x - 8, y - 66), (x + 8, y - 66), (x, y - 96), s=s), fill=255)
        img.alpha_composite(shade(garlic, (w, h), (236, 226, 210), 16, rim=rim))
        d = ImageDraw.Draw(img)
        for k in (-1, 0, 1):
            d.arc([x - 36 + 22 * (k + 1) - 10, y - 70, x - 36 + 22 * (k + 1) + 22, y - 10], 270, 90, fill=(190, 170, 150, 255), width=2)
        xl, yl = arms[-1][2]
        d.rounded_rectangle([xl - 30, yl - 50, xl + 30, yl + 10], 12, fill=(240, 240, 236, 255), outline=(170, 170, 170, 255), width=3)
        d.line([(xl - 20, yl - 40), (xl + 20, yl - 40)], fill=(200, 30, 30, 255), width=4)
    if who == "celia" and pose in ("sit", "stand"):                     # a woven buri fan
        x, y = arms[1][2]
        d.ellipse([x - 70, y - 120, x + 50, y - 10], fill=(190, 160, 100, 255), outline=(120, 90, 50, 255), width=4)
        for k in range(6):
            d.line([(x - 60 + k * 20, y - 110), (x - 60 + k * 20, y - 20)], fill=(150, 120, 70, 255), width=3)
        d.line([(x - 10, y - 10), (x, y + 30)], fill=(120, 90, 50, 255), width=8)
    if pose == "cup":
        x, y = cx, sy + 220
        d.rounded_rectangle([x - 46, y - 30, x + 46, y + 50], 14, fill=(244, 242, 236, 255), outline=(180, 176, 170, 255), width=3)
        d.ellipse([x - 46, y - 40, x + 46, y - 18], fill=(70, 40, 24, 255))
        d.arc([x + 34, y - 14, x + 74, y + 30], 270, 90, fill=(244, 242, 236, 255), width=9)
    out = (img, cx, F)
    _WS[q] = out
    return out


def put_woman(img, x, y, sc, who="lola", alpha=1.0, aura=0.0, **kw):
    spr, fx, fy = woman(who, **kw)
    s_ = sc_spr(spr, sc)
    if aura > 0:
        al = s_.split()[3].filter(ImageFilter.GaussianBlur(max(4, 30 * sc)))
        lay = Image.new("RGBA", s_.size, (255, 40, 30, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (int(x - fx * sc), int(y - fy * sc)))
    return put_sprite(img, s_, x, y, fx * sc, fy * sc, alpha)


# ============================================================ the Aswang: the dog with no tail
_DG = {}


def dog(phase=0.0, pose="walk", eyes=1.0):
    """A big gaunt black dog seen from the side, facing right: long thin legs, a deep chest with a hint of ribs, a
    hunched spine, a long snout, pointed ears, NO tail (a short stump), glowing red eyes. pose: walk / stand / sniff
    (head low). Returns (RGBA, feet_x, feet_y) with feet_x = the middle of the body."""
    q = (round(phase * 8) % 8, pose, round(eyes, 1))
    if q in _DG:
        return _DG[q]
    w, h = 900, 700
    ph = 2 * math.pi * q[0] / 8
    G = 640
    low = pose == "sniff"
    hx, hy = (700, 420) if low else (690, 250)

    def bodyf(d, s):
        d.ellipse([200 * s, 220 * s, 640 * s, 420 * s], fill=255)          # chest + belly
        d.polygon(P_((220, 300), (330, 230), (480, 214), (600, 240), (640, 320), (580, 400), (300, 380), s=s), fill=255)
        d.ellipse([140 * s, 280 * s, 196 * s, 330 * s], fill=255)          # the stump (no tail)
        d.ellipse([190 * s, 250 * s, 320 * s, 440 * s], fill=255)          # hind thigh
        d.ellipse([490 * s, 250 * s, 620 * s, 450 * s], fill=255)          # shoulder
        # neck to head
        d.polygon(P_((560, 240), (620, 230), (hx - 10, hy - 30), (hx + 20, hy + 40), (610, 380), s=s), fill=255)

    def headf(d, s):
        d.ellipse([(hx - 60) * s, (hy - 60) * s, (hx + 60) * s, (hy + 50) * s], fill=255)
        d.polygon(P_((hx + 20, hy - 40), (hx + 170, hy + 10), (hx + 170, hy + 34), (hx + 20, hy + 46), s=s), fill=255)
        d.polygon(P_((hx - 40, hy - 40), (hx - 20, hy - 130), (hx + 10, hy - 50), s=s), fill=255)   # ears
        d.polygon(P_((hx - 4, hy - 46), (hx + 30, hy - 122), (hx + 40, hy - 40), s=s), fill=255)

    def legsf(d, s):
        for k, (x0, side) in enumerate(((560, 1), (520, -1), (250, 1), (210, -1))):
            a = math.sin(ph + (0 if k % 2 == 0 else math.pi) + (k // 2) * math.pi / 2) * (0.0 if pose == "stand" else 1.0)
            fx = x0 + 60 * a
            lift = max(0, -a) * 40
            if k < 2:                                                   # front legs: straight
                pts = [(x0, 340), (x0 + 10 + 30 * a, 500), (fx + 10, G - lift)]
            else:                                                       # hind legs: backward knee (hock)
                pts = [(x0, 320), (x0 + 60 + 20 * a, 450), (x0 - 10 + 30 * a, 540), (fx, G - lift)]
            d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(34 * s), joint="curve")
            fxx, fyy = pts[-1]
            d.ellipse([(fxx - 22) * s, (fyy - 12) * s, (fxx + 26) * s, (fyy + 10) * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legsf, (w, h), (16, 14, 16), 14, rim=RIM, rim_strength=1.0))
    b = shade(bodyf, (w, h), AFUR, 60, rim=RIM, rim_strength=1.0)
    bd = ImageDraw.Draw(b)
    for k in range(5):                                                  # a hint of ribs
        bd.arc([360 + k * 34, 250, 470 + k * 34, 400], 200, 250, fill=(46, 38, 40, 255), width=4)
    rnd = np.random.default_rng(3)
    for k in range(60):                                                 # bristling hair on the back
        x = rnd.uniform(220, 640); y = 216 + 0.0004 * (x - 430) ** 2 - 6
        bd.line([(x, y + 6), (x + rnd.uniform(-10, 4), y - rnd.uniform(8, 22))], fill=(14, 12, 14, 255), width=3)
    img.alpha_composite(b)
    img.alpha_composite(shade(headf, (w, h), AFUR, 30, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    d.ellipse([hx + 150, hy + 6, hx + 176, hy + 30], fill=(6, 4, 4, 255))          # nose
    d.line([(hx + 40, hy + 40), (hx + 160, hy + 32)], fill=(70, 20, 20, 255), width=4)   # mouth line
    for k in range(4):
        d.polygon([(hx + 60 + k * 24, hy + 34), (hx + 68 + k * 24, hy + 52), (hx + 76 + k * 24, hy + 33)], fill=(226, 216, 196, 255))
    if eyes > 0:
        eye(img, hx + 30, hy - 6, eyes, 0.9)
    out = (img, 420, G)
    _DG[q] = out
    return out


def put_dog(img, x, y, sc, phase=0.0, pose="walk", flip=False, alpha=1.0, eyes=1.0, aura=0.0):
    spr, fx, fy = dog(phase, pose, eyes)
    if flip:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT); fx = spr.width - fx
    s_ = sc_spr(spr, sc)
    if aura > 0:
        al = s_.split()[3].filter(ImageFilter.GaussianBlur(max(4, 24 * sc)))
        lay = Image.new("RGBA", s_.size, (255, 40, 30, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.8)))
        img.alpha_composite(lay, (int(x - fx * sc), int(y - fy * sc)))
    return put_sprite(img, s_, x, y, fx * sc, fy * sc, alpha)


# ============================================================ the Aswang standing up: tall, gaunt, on dog-like legs
_AS = {}


def aswang(pose="stand", tilt=0.0):
    """Front view: impossibly tall and thin, hunched forward, grey skin over a narrow ribcage, long loose black hair
    falling over the face with two red eyes glowing through it, arms hanging below the knees with long dark-nailed
    fingers, legs that bend backwards like a dog's with black fur from the knees down, a rag of the pink floral house
    dress still hanging from one shoulder (no gore). pose: stand / reach (one arm forward). Returns (RGBA, fx, fy)."""
    q = (pose, round(tilt))
    if q in _AS:
        return _AS[q]
    w, h = 900, 1900
    cx = 450
    F = 1840
    rnd = np.random.default_rng(13)
    hy, sy = 300, 420

    def legsf(d, s):
        for sg in (-1, 1):
            d.line([((cx + sg * 70) * s, 1000 * s), ((cx + sg * 150) * s, 1300 * s), ((cx + sg * 90) * s, 1560 * s), ((cx + sg * 110) * s, F * s)],
                   fill=255, width=int(84 * s), joint="curve")
            d.ellipse([(cx + sg * 110 - 90) * s, 960 * s, (cx + sg * 110 + 90) * s, 1340 * s], fill=255)
            d.ellipse([(cx + sg * 100 - 60) * s, (F - 30) * s, (cx + sg * 100 + 70) * s, (F + 10) * s], fill=255)

    def torso(d, s):
        d.polygon(P_((cx - 150, sy), (cx + 150, sy), (cx + 110, 760), (cx + 120, 1020), (cx - 120, 1020), (cx - 110, 760), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 130 - 50) * s, (sy - 30) * s, (cx + sg * 130 + 50) * s, (sy + 60) * s], fill=255)

    arms = {}
    for sg in (-1, 1):
        if pose == "reach" and sg == 1:
            arms[sg] = [(cx + 160, sy + 10), (cx + 280, sy + 330), (cx + 200, sy + 620), (cx + 60, sy + 780)]
        else:
            arms[sg] = [(cx + sg * 160, sy + 10), (cx + sg * 230, sy + 420), (cx + sg * 220, sy + 820), (cx + sg * 240, sy + 1060)]

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(40 * s), joint="curve")

    def fingers(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][-1]
            for k in range(4):
                ang = math.pi / 2 + (k - 1.5) * 0.22 * sg
                d.line([(x * s, y * s), ((x + math.cos(ang) * 190) * s, (y + math.sin(ang) * 190) * s)], fill=255, width=int(14 * s))

    def hairf(d, s):
        d.ellipse([(cx - 110) * s, (hy - 150) * s, (cx + 110) * s, (hy + 100) * s], fill=255)
        pts = zig((cx - 112, hy - 40), (cx - 150, 520), 10, 18, rnd, side=1) + zig((cx - 150, 520), (cx - 40, 760), 8, 16, rnd, side=1)
        pts += zig((cx + 40, 760), (cx + 150, 520), 8, 16, rnd, side=1) + zig((cx + 150, 520), (cx + 112, hy - 40), 10, 18, rnd, side=1)
        d.polygon(P_(*pts, s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lg = shade(legsf, (w, h), AFUR, 40, rim=RIM, rim_strength=1.0)
    ld = ImageDraw.Draw(lg)
    for k in range(80):
        x = cx + rnd.choice((-1, 1)) * rnd.uniform(40, 150); y = rnd.uniform(1050, F - 40)
        ld.line([(x, y), (x + rnd.uniform(-14, 14), y + rnd.uniform(14, 34))], fill=(34, 30, 32, 255), width=3)
    img.alpha_composite(Image.composite(lg, Image.new("RGBA", (w, h)), lg.split()[3]))
    tr = shade(torso, (w, h), AGREY, 70, rim=RIM, rim_strength=1.0)
    td = ImageDraw.Draw(tr)
    for k in range(6):                                                  # ribs
        y = sy + 140 + k * 46
        td.arc([cx - 120, y - 30, cx - 10, y + 40], 200, 330, fill=(80, 76, 76, 255), width=5)
        td.arc([cx + 10, y - 30, cx + 120, y + 40], 210, 340, fill=(80, 76, 76, 255), width=5)
    img.alpha_composite(tr)
    rag = Image.new("RGBA", (w, h), (0, 0, 0, 0)); rd = ImageDraw.Draw(rag)   # a rag of her floral dress
    rd.polygon([(cx + 40, sy - 10), (cx + 180, sy), (cx + 150, 900), (cx + 110, 840), (cx + 90, 960), (cx + 60, 820), (cx + 20, 700)], fill=DUSTER + (255,))
    flowers_on(rag, (cx, sy, cx + 200, 960), rnd, col=(252, 236, 226), n=40, r=9)
    img.alpha_composite(tint(rag, (0.75, 0.7, 0.72)))
    img.alpha_composite(shade(armf, (w, h), AGREY, 18, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(fingers, (w, h), (60, 56, 56), 6, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(hairf, (w, h), (10, 8, 10), 40, rim=RIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    for k in range(40):
        x = rnd.uniform(cx - 120, cx + 120); y = rnd.uniform(hy, 640)
        d.line([(x, y), (x + rnd.uniform(-6, 6), y + rnd.uniform(40, 100))], fill=(40, 34, 38, 255), width=3)
    eye(img, cx - 44, hy + 30, 1.0, 1.3); eye(img, cx + 44, hy + 34, 1.0, 1.3)
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, center=(cx, hy))
    out = (img, cx, F)
    _AS[q] = out
    return out


def put_aswang(img, x, y, sc, alpha=1.0, aura=0.5, **kw):
    spr, fx, fy = aswang(**kw)
    s_ = sc_spr(spr, sc)
    if aura > 0:
        al = s_.split()[3].filter(ImageFilter.GaussianBlur(max(4, 30 * sc)))
        lay = Image.new("RGBA", s_.size, (255, 40, 30, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (int(x - fx * sc), int(y - fy * sc)))
    return put_sprite(img, s_, x, y, fx * sc, fy * sc, alpha)


# ============================================================ the big face (jump scares)
_BF = {}


def bface(kind="aswang"):
    """kind: aswang (a gaunt grey face, sunken cheeks, black hair falling around it, red eyes, a too-wide grin of
    small pointed teeth - no blood) / dog (the dog's head head-on, snarling, red eyes). Face centre (450, 560)."""
    if kind in _BF:
        return _BF[kind]
    w, h = 900, 1300
    cx, cy = 450, 560
    rnd = np.random.default_rng(17)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if kind == "aswang":
        def hairb(d, s):
            d.ellipse([(cx - 280) * s, (cy - 470) * s, (cx + 280) * s, (cy + 80) * s], fill=255)
            pts = zig((cx - 280, cy - 180), (cx - 360, h), 16, 30, rnd, side=1) + zig((cx + 360, h), (cx + 280, cy - 180), 16, 30, rnd, side=1)
            d.polygon(P_(*pts, s=s), fill=255)

        def facef(d, s):
            d.polygon(P_((cx - 200, cy - 300), (cx + 200, cy - 300), (cx + 220, cy - 40), (cx + 150, cy + 300), (cx, cy + 400), (cx - 150, cy + 300), (cx - 220, cy - 40), s=s), fill=255)
            d.ellipse([(cx - 215) * s, (cy - 380) * s, (cx + 215) * s, (cy + 40) * s], fill=255)
        img.alpha_composite(shade(hairb, (w, h), (10, 8, 10), 50, rim=RIM, rim_strength=0.7))
        img.alpha_composite(shade(facef, (w, h), (150, 144, 140), 120, rim=RIM, rim_strength=0.5))
        d = ImageDraw.Draw(img)
        for sg in (-1, 1):                                              # sunken sockets + cheeks
            d.ellipse([cx + sg * 95 - 80, cy - 150, cx + sg * 95 + 80, cy - 30], fill=(40, 30, 32, 255))
            d.line([(cx + sg * 150, cy + 20), (cx + sg * 110, cy + 200)], fill=(96, 90, 90, 255), width=8)
        d.polygon([(cx - 12, cy - 40), (cx + 12, cy - 40), (cx + 24, cy + 70), (cx - 24, cy + 70)], fill=(120, 114, 112, 255))
        d.ellipse([cx - 22, cy + 60, cx - 6, cy + 74], fill=(30, 20, 20, 255)); d.ellipse([cx + 6, cy + 60, cx + 22, cy + 74], fill=(30, 20, 20, 255))
        # the grin: a dark mouth, too wide, with small pointed teeth
        d.chord([cx - 170, cy + 80, cx + 170, cy + 250], 0, 180, fill=(30, 8, 12, 255))
        for k in range(14):
            x = cx - 150 + k * 23
            d.polygon([(x, cy + 160), (x + 11, cy + 196 - abs(k - 6.5) * 2), (x + 22, cy + 160)], fill=(232, 222, 200, 255))
            d.polygon([(x, cy + 236 - abs(k - 6.5) * 3), (x + 11, cy + 208), (x + 22, cy + 236 - abs(k - 6.5) * 3)], fill=(222, 210, 190, 255))
        d.arc([cx - 172, cy + 60, cx + 172, cy + 250], 0, 180, fill=(70, 50, 50, 255), width=6)
        def hairf(d_, s):
            for sg in (-1, 1):
                pts = [(cx + sg * 10, cy - 470), (cx + sg * 240, cy - 380)]
                pts += zig((cx + sg * 250, cy - 300), (cx + sg * 270, h), 18, 26, rnd, side=sg)
                pts += [(cx + sg * 200, h)] + zig((cx + sg * 200, h - 40), (cx + sg * 160, cy - 230), 12, 16, rnd, side=sg) + [(cx + sg * 60, cy - 340)]
                d_.polygon(P_(*pts, s=s), fill=255)
        img.alpha_composite(shade(hairf, (w, h), (10, 8, 10), 30, rim=RIM, rim_strength=0.8))
        eye(img, cx - 95, cy - 92, 1.0, 2.2); eye(img, cx + 95, cy - 92, 1.0, 2.2)
    else:
        def headf(d, s):
            d.ellipse([(cx - 230) * s, (cy - 260) * s, (cx + 230) * s, (cy + 200) * s], fill=255)
            d.polygon(P_((cx - 150, cy), (cx + 150, cy), (cx + 120, cy + 380), (cx - 120, cy + 380), s=s), fill=255)
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 120, cy - 200), (cx + sg * 260, cy - 520), (cx + sg * 230, cy - 120), s=s), fill=255)
            d.rectangle([(cx - 260) * s, (cy + 200) * s, (cx + 260) * s, h * s], fill=255)
        img.alpha_composite(shade(headf, (w, h), AFUR, 120, rim=RIM, rim_strength=1.0))
        d = ImageDraw.Draw(img)
        d.ellipse([cx - 70, cy + 250, cx + 70, cy + 330], fill=(6, 4, 4, 255))
        d.chord([cx - 130, cy + 330, cx + 130, cy + 470], 0, 180, fill=(30, 8, 12, 255))
        for k in range(10):
            x = cx - 120 + k * 24
            d.polygon([(x, cy + 380), (x + 12, cy + 420), (x + 24, cy + 380)], fill=(232, 222, 200, 255))
        eye(img, cx - 100, cy - 40, 1.0, 2.0); eye(img, cx + 100, cy - 40, 1.0, 2.0)
    _BF[kind] = img
    return img


def put_bface(img, x, y, scale, t, kind="aswang", tilt=0.0, aura=0.7, alpha=1.0, squash=1.0):
    fimg = bface(kind)
    cxf, cyf = 450, 560
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale * squash)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale * squash)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (255, 40, 30, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    return img


def bface_full(t, t0, kind="aswang", scale=1.3, y=880, bg=(5, 3, 3), tilt=0.0, x=540):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_bface(img, x, y + 120 * ss(t, t0, t0 + 0.15), scale, t, kind=kind, aura=0.9, tilt=tilt)


# ============================================================ the eye close-up: your reflection, upside down
class EyeCU:
    """A huge almond-shaped eye filling the frame: warm brown skin, lashes, a brow; a dark brown iris with a glassy
    highlight - and in it, small and clear, Migo in his red jersey, UPSIDE DOWN, with the store's bulb. red 0..1 turns
    the iris into a glowing red ring around a slit."""
    def __init__(self, skin=CSKIN, light=(255, 220, 160)):
        cx, cy = 540, 900
        self.cx, self.cy = cx, cy
        bg = vgrad(tuple(int(c * 0.55) for c in skin), tuple(int(c * 0.7) for c in skin), tuple(int(c * 0.45) for c in skin), ym=0.45)
        out = to_img(bg)
        def lid(d, s):
            d.chord([(cx - 520) * s, (cy - 330) * s, (cx + 520) * s, (cy + 330) * s], 180, 360, fill=255)
            d.chord([(cx - 520) * s, (cy - 260) * s, (cx + 520) * s, (cy + 260) * s], 0, 180, fill=255)
        m = D5.smooth_mask(lid, (W, H))
        self.mask = m
        white = Image.new("RGBA", (W, H), (226, 214, 200, 255))
        a = to_arr(white)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a *= (0.6 + 0.4 * np.clip(1 - np.abs(xx - cx) / 600, 0, 1))[..., None]
        for k in range(14):                                             # faint veins
            pass
        white = to_img(a); white.putalpha(m)
        out.alpha_composite(white)
        self.base = out
        d = ImageDraw.Draw(out)
        # lid creases + lashes + brow (drawn on top later)
        top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(top)
        td.arc([cx - 540, cy - 360, cx + 540, cy + 330], 190, 350, fill=(20, 12, 10, 255), width=26)
        td.arc([cx - 560, cy - 480, cx + 560, cy + 200], 200, 340, fill=tuple(int(c * 0.5) for c in skin) + (255,), width=10)
        r = np.random.default_rng(4)
        for k in range(46):
            ang = math.radians(195 + k * 3.2)
            x0, y0 = cx + 540 * math.cos(ang), cy + 330 * math.sin(ang)
            td.line([(x0, y0), (x0 + 30 * math.cos(ang) + r.uniform(-6, 6), y0 - 70 - r.uniform(0, 30))], fill=(14, 10, 10, 255), width=6)
        td.arc([cx - 530, cy - 270, cx + 530, cy + 262], 10, 170, fill=(70, 40, 36, 255), width=10)
        td.chord([cx - 460, cy - 760, cx + 480, cy - 420], 200, 340, fill=(24, 16, 14, 255))
        self.top = top.filter(ImageFilter.GaussianBlur(1))
        rev = migo("stand", gasp=0.8, back=False, scale=0.3)[0].rotate(180)
        self.rev = rev

    def frame(self, t, red=0.0, look=0.0, refl=1.0):
        img = self.base.copy()
        cx, cy = self.cx + 30 * math.sin(t * 0.7) * 0.3 + 40 * look, self.cy
        ir = 250
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        base = tuple(int(a * (1 - red) + b * red) for a, b in zip((86, 52, 30), (190, 20, 16)))
        d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=base + (255,))
        for k in range(48):                                             # iris fibres
            ang = k * 2 * math.pi / 48
            d.line([(cx + 90 * math.cos(ang), cy + 90 * math.sin(ang)), (cx + ir * 0.96 * math.cos(ang + 0.05), cy + ir * 0.96 * math.sin(ang + 0.05))],
                   fill=tuple(int(c * 0.7) for c in base) + (255,), width=6)
        d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], outline=(20, 10, 8, 255), width=18)
        pw = 120 * (1 - red) + 40 * red
        d.ellipse([cx - pw, cy - 120, cx + pw, cy + 120], fill=(6, 4, 4, 255))
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay)[..., 3], np.asarray(self.mask)), "L"))
        img.alpha_composite(lay)
        if refl > 0:                                                    # the reflection: the bulb + Migo, upside down
            r_ = with_alpha(self.rev, 0.85 * refl)
            img.alpha_composite(r_, (int(cx - r_.width / 2 + 20), int(cy - r_.height / 2 + 10)))
            g = gsp(30, (255, 236, 200), 1.4)
            a = to_arr(img); add_glow(a, g, cx + 20, cy + 112, 0.9 * refl); img = to_img(a)
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
        hd.ellipse([cx - 190, cy - 200, cx - 60, cy - 110], fill=(255, 255, 255, 120))
        hd.arc([cx - ir + 30, cy - ir + 30, cx + ir - 30, cy + ir - 30], 200, 250, fill=(255, 255, 255, 70), width=14)
        img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(6)))
        if red > 0.3:
            a = to_arr(img); add_glow(a, gsp(300, (255, 40, 30), 1.8), cx, cy, 0.6 * red); img = to_img(a)
        img.alpha_composite(self.top)
        return img


_EY = None


def eyecu():
    global _EY
    if _EY is None:
        _EY = EyeCU()
    return _EY


# ============================================================ sugarcane
_CN = {}


def cane_clump(h=900, seed=0, phase=0, lit=1.0, tassel=True):
    """A clump of sugarcane: 5-8 jointed stalks leaning a little, long ribbon leaves arching out and drooping, white
    feathery tassels on top that catch the red moon. phase 0..3 = sway (for the near layers)."""
    key = (h, seed, phase, round(lit, 1), tassel)
    if key in _CN:
        return _CN[key]
    r = np.random.default_rng(seed)
    w = int(h * 0.7)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sw = math.sin(phase * math.pi / 2) * h * 0.02
    n = int(r.integers(5, 9))
    for k in range(n):
        x0 = w * 0.5 + r.uniform(-w * 0.18, w * 0.18)
        top = h * r.uniform(0.04, 0.2)
        lean = r.uniform(-w * 0.12, w * 0.12) + sw
        g = r.uniform(0.7, 1.2)
        col = (int(26 * g), int(30 * g), int(18 * g), 255)
        sw_ = max(2, int(h * 0.012))
        pts = [(x0 + lean * (1 - u) ** 0 * u ** 1.6, h - (h - top) * u) for u in np.linspace(0, 1, 8)]
        d.line(pts, fill=col, width=sw_)
        for u in np.linspace(0.08, 0.8, 8):                             # joints
            px, py = x0 + lean * u ** 1.6, h - (h - top) * u
            d.line([(px - sw_ * 0.9, py), (px + sw_ * 0.9, py)], fill=(int(60 * g), int(46 * g), int(30 * g), 255), width=max(1, sw_ // 3))
        for j in range(int(r.integers(4, 8))):                          # leaves
            u = r.uniform(0.35, 0.95)
            px, py = x0 + lean * u ** 1.6, h - (h - top) * u
            sg = r.choice((-1, 1))
            L = h * r.uniform(0.22, 0.42)
            lp_ = [(px + sg * L * v + sw * v * 1.4, py - L * 0.45 * math.sin(v * math.pi * 0.8) + L * 0.5 * v ** 2) for v in np.linspace(0, 1, 9)]
            lw = max(2, int(h * 0.014))
            lc = (int(20 * g), int(30 * g), int(16 * g), 255)
            d.line(lp_, fill=lc, width=lw, joint="curve")
            if lit > 0 and r.random() < 0.45:                           # red edge on a few leaves
                d.line(lp_[:5], fill=(int(150 * lit), 40, 30, 255), width=max(1, lw // 3))
        if tassel and r.random() < 0.75:
            px, py = x0 + lean, top
            for j in range(16):
                ang = -math.pi / 2 + r.uniform(-0.5, 0.5)
                L = h * r.uniform(0.05, 0.12)
                c = (int(200 * lit + 30), int(150 * lit + 30), int(140 * lit + 30), 255)
                d.line([(px, py), (px + math.cos(ang) * L + sw, py + math.sin(ang) * L)], fill=c, width=max(1, int(h * 0.004)))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    _CN[key] = im
    return im


class CaneRoad:
    """One-point perspective down a dirt road between two walls of tall sugarcane under a low blood-red moon: tyre ruts
    with puddles that hold the moon, leaning wooden power poles with sagging wires on the left verge, white cane
    tassels catching the light; far away at the end of the road either the store's single bulb or the wake's warm
    string of lights. z = distance, side = metres right of the centre."""
    VX, VY, F, EYE = 540, 800, 360, 1180

    def x(self, z, side):
        return self.VX + side * self.F / z

    def y(self, z, hgt=0.0):
        return self.VY + (self.EYE - hgt * self.F) / z

    def at(self, z, side):
        return self.x(z, side), self.y(z), 0.7 / z

    def __init__(self, far="store"):
        self.far = far
        out = to_img(moon_sky(moon=(290, 400), r=118, top=(4, 2, 6), mid=(40, 8, 14), bot=(112, 28, 24), ym=0.5))
        d = ImageDraw.Draw(out)
        r = np.random.default_rng(21)
        # far horizon: tree line + coconut palms
        pts = [(0, self.VY + 6)]
        for x in range(0, W + 40, 40):
            pts.append((x, self.VY - 8 - r.uniform(0, 26)))
        pts += [(W, self.VY + 6)]
        d.polygon(pts, fill=(14, 8, 10, 255))
        for k in range(6):
            px = r.uniform(30, W - 30); ph_ = r.uniform(110, 190); lean = r.uniform(-30, 30)
            d.line([(px, self.VY), (px + lean, self.VY - ph_)], fill=(12, 7, 9, 255), width=5)
            for j in range(7):
                a = -math.pi / 2 + (j - 3) * 0.5
                d.line([(px + lean, self.VY - ph_), (px + lean + math.cos(a) * 60, self.VY - ph_ + math.sin(a) * 30 + 26)], fill=(12, 7, 9, 255), width=6)
        # the road
        zs = [1.02, 90]
        L_ = [(self.x(z, -1.7), self.y(z)) for z in zs]; R_ = [(self.x(z, 1.7), self.y(z)) for z in zs]
        d.polygon([L_[0], L_[1], R_[1], R_[0]], fill=(44, 28, 24, 255))
        for sg in (-1, 1):                                              # grassy verges
            d.polygon([(self.x(1.02, sg * 1.7), self.y(1.02)), (self.x(90, sg * 1.7), self.y(90)), (self.x(90, sg * 2.6), self.y(90)), (self.x(1.02, sg * 2.6), self.y(1.02))], fill=(20, 18, 10, 255))
        for side in (-0.75, 0.75):                                      # tyre ruts
            for dz in (-0.12, 0.12):
                d.line([(self.x(1.02, side + dz), self.y(1.02)), (self.x(90, side + dz), self.y(90))], fill=(30, 18, 16, 255), width=6)
        a = to_arr(out)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        road = (np.abs(xx - self.VX) < (yy - self.VY) * 1.7 * self.F / self.EYE) & (yy > self.VY)
        a += (road * np.clip((yy - self.VY) / 900, 0, 1) * 18)[..., None] * np.array([1.4, 0.8, 0.7], np.float32)
        out = to_img(a)
        d = ImageDraw.Draw(out)
        for (z, side, sz) in ((2.4, -0.6, 1.0), (4.0, 0.8, 0.8), (7.5, -0.3, 0.7), (12, 0.5, 0.6)):   # puddles with the moon
            x, y = self.x(z, side), self.y(z)
            rw, rh = 1.0 * sz * self.F / z, 0.18 * sz * self.F / z
            d.ellipse([x - rw, y - rh, x + rw, y + rh], fill=(70, 16, 18, 255))
            d.ellipse([x - rw * 0.4, y - rh * 0.4, x + rw * 0.1, y + rh * 0.3], fill=(170, 46, 36, 255))
        self.puddles = True
        # walls of cane: a dark mass + clumps from far to near
        for sg in (-1, 1):
            wall = [(self.x(1.02, sg * 1.9), self.y(1.02)), (self.x(90, sg * 1.9), self.y(90)), (self.x(90, sg * 1.9), self.y(90, 3.6)), (self.x(1.02, sg * 1.9), self.y(1.02, 3.6)), (sg * 3000 + W / 2, -400)]
            d.polygon([(self.x(1.02, sg * 1.9), self.y(1.02)), (self.x(90, sg * 1.9), self.y(90)), (self.x(90, sg * 1.9), self.y(90, 3.8)),
                       (self.x(4, sg * 1.9), self.y(4, 3.8)), (W / 2 + sg * 2000, self.y(4, 3.8) - 300), (W / 2 + sg * 2000, H)], fill=(12, 12, 8, 255))
        clumps = []
        z = 70.0
        while z > 1.6:
            for sg in (-1, 1):
                for j in range(2):
                    clumps.append((z * r.uniform(0.95, 1.05), sg * (1.9 + r.uniform(0, 0.5) + j * 0.7), int(r.integers(0, 999))))
            z *= 0.9
        clumps.sort(key=lambda c: -c[0])
        for (z, side, seed) in clumps:
            hh = 4.2 * self.F / z
            if hh < 12:
                continue
            sp = cane_clump(int(min(hh, 1400)), seed % 40, 0, lit=1.0 if z > 3 else 0.7)
            if sp.height != int(hh):
                sp = sc_spr(sp, hh / sp.height)
            out.alpha_composite(sp, (int(self.x(z, side) - sp.width / 2), int(self.y(z) - sp.height)))
        # power poles on the left verge with sagging wires
        d = ImageDraw.Draw(out)
        poles = []
        for z in (3.2, 7.0, 14.0, 28.0, 56.0):
            xx, yb, yt = self.x(z, -2.1), self.y(z), self.y(z, 7.5)
            s_ = self.F / z
            d.line([(xx, yb), (xx - 0.15 * s_, yt)], fill=(16, 10, 10, 255), width=max(2, int(0.18 * s_)))
            d.line([(xx - 0.15 * s_ - 0.6 * s_, yt + 0.4 * s_), (xx - 0.15 * s_ + 0.6 * s_, yt + 0.3 * s_)], fill=(16, 10, 10, 255), width=max(2, int(0.1 * s_)))
            poles.append((xx - 0.15 * s_, yt + 0.35 * s_, s_))
        for (x0, y0, s0), (x1, y1, s1) in zip(poles[:-1], poles[1:]):
            for off in (-0.5, 0.5):
                pts = []
                for u in np.linspace(0, 1, 20):
                    pts.append((x0 + off * s0 + (x1 + off * s1 - x0 - off * s0) * u, y0 + (y1 - y0) * u + math.sin(u * math.pi) * 0.5 * s0))
                d.line(pts, fill=(20, 12, 12, 255), width=2)
        self.plate = out
        # the light at the end of the road
        self.fx, self.fy = self.x(60, 0.2), self.y(60, 0.6)

    def frame(self, t, mid=None, front=None, fog_k=0.5, far_k=1.0, near_sway=1.0, flicker=0.0):
        img = self.plate.copy()
        a = to_arr(img)
        if self.far == "store":
            add_glow(a, gsp(26, (255, 230, 180), 1.4), self.fx, self.fy, 0.9 * far_k * (1 - 0.5 * flicker * (math.sin(t * 31) > 0.5)))
            add_glow(a, gsp(90, (255, 150, 90), 2.0), self.fx, self.fy, 0.4 * far_k)
        else:
            for k in range(7):
                add_glow(a, gsp(14, (255, 214, 140), 1.4), self.fx - 42 + k * 14, self.fy + 2 * math.sin(k), 0.9 * far_k)
            add_glow(a, gsp(150, (255, 170, 90), 2.0), self.fx, self.fy, 0.55 * far_k)
        img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, fog_k * 0.6, self.VY - 120, self.VY + 160, speed=14, col=(130, 50, 44))
        fog(img, t, fog_k * 0.4, self.VY + 200, 1700, speed=22, col=(80, 50, 50), off=260)
        # near cane at both edges, swaying, blurred
        ph = int((t * 1.4) % 4) if near_sway else 0
        for (x, y, hh, seed, fl) in ((-60, H + 120, 1500, 3, False), (1140, H + 160, 1550, 7, True)):
            sp = cane_clump(hh, seed, ph, lit=0.6)
            if fl:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            img.alpha_composite(dof(sp, 5) if False else sp.filter(ImageFilter.GaussianBlur(5)), (int(x - sp.width / 2), int(y - sp.height)))
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_CR = {}


def caneroad(far="store"):
    if far not in _CR:
        _CR[far] = CaneRoad(far)
    return _CR[far]


# ============================================================ hiding inside the cane
class CaneHide:
    """Inside the field: rows of cane stalks from dark to darker, slivers of red moonlight between them, dry leaves on
    the ground; gaps in the middle row where something can be seen; a foreground of big blurred stalks."""
    GY = 1720

    def __init__(self):
        out = to_img(moon_sky(moon=(760, 260), r=90, top=(4, 2, 6), mid=(36, 8, 14), bot=(80, 20, 20), ym=0.4))
        r = np.random.default_rng(40)
        d = ImageDraw.Draw(out)
        d.rectangle([0, 1100, W, H], fill=(16, 10, 8, 255))
        # back rows (dense, far)
        for k in range(26):
            x = r.uniform(-60, W + 60)
            sp = cane_clump(int(r.uniform(1000, 1250)), int(r.integers(0, 40)), 0, lit=0.9)
            out.alpha_composite(tint(sp, (0.8, 0.7, 0.7)), (int(x - sp.width / 2), int(1260 - sp.height)))
        fog(out, 0, 0.7, 900, 1300, col=(110, 40, 36))
        self.back = out.copy()
        # ground litter
        d = ImageDraw.Draw(out)
        for k in range(160):
            x, y = r.uniform(0, W), r.uniform(1260, H)
            L = r.uniform(30, 90); ang = r.uniform(-0.4, 0.4)
            d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L * 0.3)], fill=(int(r.uniform(40, 70)), int(r.uniform(28, 44)), 24, 255), width=4)
        self.plate = out
        self.mid = []
        for x in (-260, 1340):                                          # middle row: leaves a gap in the middle
            self.mid.append((x, int(r.integers(0, 40))))

    def frame(self, t, gap=None, front_k=1.0, sway=1.0, moon_k=1.0):
        img = self.plate.copy()
        a = to_arr(img); add_glow(a, gsp(420, (200, 40, 30), 2.0), 640, 1050, 0.55 * moon_k); img = to_img(a)
        for fn in (gap or []):
            img = fn(img, t) or img
        ph = int((t * 1.2) % 4) if sway else 0
        for (x, seed) in self.mid:
            sp = cane_clump(1500, seed, ph, lit=0.8)
            img.alpha_composite(sp, (int(x - sp.width / 2), int(self.GY + 30 - sp.height)))
        # moon slivers
        a = to_arr(img)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        for x0 in (470, 640, 760):
            band = np.exp(-((xx - x0 - (yy - 400) * 0.18) / 18) ** 2) * np.clip((yy - 300) / 600, 0, 1) * np.clip((1800 - yy) / 400, 0, 1)
            a += band[..., None] * np.array([90, 22, 18], np.float32) * moon_k
        return to_img(a)

    def front(self, img, t, k=1.0):
        ph = int((t * 1.2) % 4)
        for (x, y, seed, fl) in ((-330, H + 200, 5, False), (1410, H + 200, 9, True)):
            sp = cane_clump(1900, seed, ph, lit=0.5)
            if fl:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            img.alpha_composite(with_alpha(sp.filter(ImageFilter.GaussianBlur(9)), k), (int(x - sp.width / 2), int(y - sp.height)))
        return img


_CH = None


def canehide():
    global _CH
    if _CH is None:
        _CH = CaneHide()
    return _CH


# ============================================================ the lamay (wake)
def bulb_string(d, x0, y0, x1, y1, n, sag, col=(255, 210, 140, 255), r=9):
    pts = []
    for i in range(n):
        u = i / (n - 1)
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * math.sin(u * math.pi)
        pts.append((x, y))
    d.line(pts, fill=(20, 14, 12, 255), width=3)
    for (x, y) in pts:
        d.line([(x, y), (x, y + 14)], fill=(20, 14, 12, 255), width=3)
        d.ellipse([x - r, y + 12, x + r, y + 12 + 2.2 * r], fill=col)
    return [(x, y + 12 + 1.1 * r) for (x, y) in pts]


def wreath(d, x, y, r, rnd, cols):
    d.line([(x - r * 0.6, y + r * 2.8), (x, y), (x + r * 0.6, y + r * 2.8)], fill=(40, 30, 26, 255), width=5)
    d.line([(x, y), (x, y + r * 2.8)], fill=(40, 30, 26, 255), width=5)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(30, 50, 30, 255))
    for k in range(70):
        ang = rnd.uniform(0, 2 * math.pi); rr = r * rnd.uniform(0.55, 1.0)
        c = cols[int(rnd.integers(len(cols)))]
        fx, fy = x + math.cos(ang) * rr, y + math.sin(ang) * rr
        d.ellipse([fx - r * .14, fy - r * .14, fx + r * .14, fy + r * .14], fill=c)
    d.ellipse([x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45], fill=(26, 18, 18, 255))
    d.polygon([(x - r * 0.2, y + r * 0.6), (x + r * 0.2, y + r * 0.6), (x + r * 0.3, y + r * 2.0), (x - r * 0.3, y + r * 2.0)], fill=(236, 230, 214, 255))


def chair(d, x, y, sc=1.0, col=(214, 212, 206, 255)):
    d.rounded_rectangle([x - 40 * sc, y - 150 * sc, x + 40 * sc, y - 70 * sc], int(16 * sc), fill=col)
    d.rectangle([x - 46 * sc, y - 76 * sc, x + 46 * sc, y - 60 * sc], fill=col)
    for sg in (-1, 1):
        d.line([(x + sg * 40 * sc, y - 64 * sc), (x + sg * 48 * sc, y)], fill=col, width=max(2, int(9 * sc)))


def mourner(d, x, y, sc, rnd, col=(18, 12, 12, 255)):
    """A seated mourner from behind/side: a dark silhouette (head, shoulders) with a warm rim from the bulbs."""
    d.ellipse([x - 30 * sc, y - 210 * sc, x + 30 * sc, y - 150 * sc], fill=col)
    d.rounded_rectangle([x - 52 * sc, y - 156 * sc, x + 52 * sc, y - 40 * sc], int(30 * sc), fill=col)
    d.arc([x - 30 * sc, y - 210 * sc, x + 30 * sc, y - 150 * sc], 200, 320, fill=(255, 180, 110, 255), width=max(2, int(4 * sc)))
    d.arc([x - 52 * sc, y - 156 * sc, x + 52 * sc, y - 40 * sc], 200, 290, fill=(230, 150, 90, 255), width=max(2, int(4 * sc)))


class Wake:
    """Lolo Ben's lamay, seen from the dark yard: a two-storey house (concrete below, wooden planks and glowing jalousie
    windows above, a corrugated tin roof), the open front door with the white coffin and its glass window between two
    tall candle stands, a framed photo with a black ribbon, round flower wreaths on stands; in front a blue-and-white
    striped tarp tent on bamboo poles with a string of bare bulbs, rows of white plastic chairs, a card table with
    mourners. morning = the same yard at dawn."""
    GY = 1560

    def __init__(self, morning=False):
        self.morning = morning
        if morning:
            out = to_img(vgrad((60, 40, 56), (190, 110, 90), (230, 160, 120), ym=0.55))
        else:
            out = to_img(moon_sky(moon=(880, 250), r=80, top=(4, 2, 6), mid=(34, 8, 14), bot=(90, 22, 22), ym=0.45))
        d = ImageDraw.Draw(out)
        r = np.random.default_rng(55)
        sil = (40, 30, 34, 255) if morning else (10, 6, 8, 255)
        for (px, ph_) in ((40, 760), (1020, 820), (150, 620)):              # coconut palms
            d.line([(px, 1300), (px + 30, 1300 - ph_)], fill=sil, width=12)
            for j in range(9):
                a_ = -math.pi / 2 + (j - 4) * 0.42
                d.line([(px + 30, 1300 - ph_), (px + 30 + math.cos(a_) * 150, 1300 - ph_ + math.sin(a_) * 60 + 70)], fill=sil, width=10)
        k_ = 1.0 if morning else 0.45
        def C(c): return tuple(int(v * k_) for v in c) + (255,)
        # house
        d.polygon([(90, 470), (540, 300), (990, 470)], fill=C((70, 60, 62)))                   # tin roof gable
        for x in range(110, 980, 26):
            d.line([(x, 470), (540 + (x - 540) * 0.0, 470 - (470 - 300) * (1 - abs(x - 540) / 450))], fill=C((56, 48, 50)), width=3)
        d.rectangle([110, 470, 970, 780], fill=C((92, 62, 42)))                               # wooden upper floor
        for y in range(480, 780, 22):
            d.line([(110, y), (970, y)], fill=C((70, 46, 30)), width=3)
        self.wins = []
        for wx in (190, 470, 750):                                                              # jalousie windows
            d.rectangle([wx, 540, wx + 140, 720], fill=(60, 40, 20, 255) if not morning else C((40, 34, 30)))
            for k in range(8):
                d.line([(wx + 6, 552 + k * 21), (wx + 134, 548 + k * 21)], fill=(255, 196, 120, 255) if not morning else C((180, 170, 160)), width=6)
            self.wins.append((wx + 70, 630))
        d.rectangle([90, 780, 990, self.GY - 120], fill=C((92, 118, 104)))                    # concrete ground floor, mint paint
        d.line([(90, 780), (990, 780)], fill=C((50, 40, 34)), width=12)
        # the open door + the coffin
        dx0, dx1, dy0, dy1 = 330, 750, 880, self.GY - 120
        d.rectangle([dx0, dy0, dx1, dy1], fill=(120, 80, 46, 255) if not morning else C((110, 90, 70)))
        d.rectangle([dx0 + 20, dy0 + 20, dx1 - 20, dy1], fill=(170, 120, 70, 255) if not morning else C((140, 120, 100)))
        # the photo on an easel
        d.rectangle([505, 920, 575, 1010], fill=(230, 220, 200, 255)); d.rectangle([513, 928, 567, 1002], fill=(60, 50, 46, 255))
        d.ellipse([524, 940, 556, 972], fill=(120, 96, 80, 255)); d.rectangle([520, 970, 560, 1002], fill=(40, 40, 50, 255))
        d.polygon([(505, 920), (530, 920), (505, 945)], fill=(10, 10, 10, 255)); d.polygon([(575, 920), (550, 920), (575, 945)], fill=(10, 10, 10, 255))
        def coffin(dd, s):
            dd.rounded_rectangle([360 * s, 1070 * s, 720 * s, 1250 * s], int(30 * s), fill=255)
        cf = shade(coffin, (W, H), (236, 232, 224), 40, rim=WARM, rim_strength=0.6)
        out.alpha_composite(cf)
        d = ImageDraw.Draw(out)
        d.rounded_rectangle([400, 1090, 560, 1150], 16, fill=(30, 36, 44, 255), outline=(200, 196, 190, 255), width=4)   # the glass window (dark)
        d.line([(410, 1100), (450, 1140)], fill=(120, 130, 140, 255), width=3)
        for x in (400, 540, 680):
            d.rectangle([x - 16, 1186, x + 16, 1198], fill=(190, 190, 196, 255))
        d.rectangle([380, 1250, 700, 1290], fill=(60, 44, 40, 255))
        for x in (400, 680):
            d.line([(x, 1290), (x, dy1)], fill=(60, 44, 40, 255), width=10)
        # candle stands (left and right of the coffin)
        self.flames = []
        for sx in (300, 780):
            d.line([(sx, dy1), (sx, 1040)], fill=(170, 150, 100, 255), width=10)
            d.line([(sx - 50, 1040), (sx + 50, 1040)], fill=(170, 150, 100, 255), width=8)
            d.polygon([(sx - 40, dy1), (sx + 40, dy1), (sx, dy1 - 40)], fill=(150, 130, 90, 255))
            for j, cx_ in enumerate((sx - 44, sx, sx + 44)):
                self.flames.append((cx_, 1040))
        wreath(d, 170, 1030, 90, r, [(240, 236, 226, 255), (250, 210, 80, 255), (220, 60, 70, 255)])
        wreath(d, 910, 1030, 90, r, [(240, 236, 226, 255), (190, 120, 220, 255), (250, 210, 80, 255)])
        # ground
        d.rectangle([0, self.GY - 120, W, H], fill=C((40, 30, 26)))
        # the tent: striped tarp sloping from the house to the poles
        tarp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tarp)
        td.polygon([(-40, 840), (1120, 840), (1120, 1000), (-40, 1000)], fill=(200, 200, 210, 255))
        for k in range(-2, 16):
            x0 = k * 80
            td.polygon([(x0, 840), (x0 + 40, 840), (x0 + 40 + 6, 1000), (x0 + 6, 1000)], fill=(30, 70, 170, 255))
        tarp = tint(tarp, (k_ * 0.9, k_ * 0.9, k_ * 1.0))
        out.alpha_composite(tarp)
        d = ImageDraw.Draw(out)
        for px in (40, 540, 1040):
            d.line([(px, 1000), (px, self.GY + 60)], fill=(120, 100, 60, 255) if morning else (60, 48, 30, 255), width=14)
            for yy in range(1040, self.GY + 60, 60):
                d.line([(px - 7, yy), (px + 7, yy)], fill=(40, 32, 20, 255), width=3)
        self.bulbs = bulb_string(d, -20, 1000, 1100, 1000, 12, 40, col=(255, 230, 170, 255) if not morning else (200, 196, 190, 255))
        # card table + mourners + rows of chairs
        d.rectangle([600, 1500, 900, 1530], fill=(80, 60, 44, 255) if not morning else (150, 120, 90, 255))
        for k in range(4):
            d.rectangle([640 + k * 60, 1490, 680 + k * 60, 1500], fill=(236, 230, 220, 255))
        if not morning:
            for (mx, ms) in ((600, 1.1), (900, 1.1), (750, 1.0)):
                mourner(d, mx, 1600, ms, r)
        for row, (y, sc) in enumerate(((1700, 1.15), (1860, 1.35))):
            for k in range(6):
                chair(d, 90 + k * 180 + (row * 60), y, sc, col=(214, 212, 206, 255) if not morning else (236, 234, 228, 255))
        self.plate = out

    def frame(self, t, mid=None, front=None, lights=1.0, candles=1, burn=0.0, flicker=0.0, outside_dark=0.0):
        img = self.plate.copy()
        a = to_arr(img)
        if not self.morning:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            fl = 1.0 - 0.25 * flicker * (math.sin(t * 29) > 0.4)
            pool = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 1250) / 520) ** 2))
            a = a * (0.55 + 0.6 * lights * fl * pool[..., None]) + pool[..., None] * np.array([60, 40, 20], np.float32) * lights * fl
            for (bx, by) in self.bulbs:
                add_glow(a, gsp(34, (255, 220, 160), 1.4), bx, by, 0.9 * lights * fl)
            add_glow(a, gsp(380, (255, 170, 90), 2.2), 540, 1060, 0.35 * lights * fl)
            for (wx, wy) in self.wins:
                add_glow(a, gsp(110, (255, 190, 110), 2.0), wx, wy, 0.3 * lights * fl)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        for i, (fx, fy) in enumerate(self.flames):                      # candles: the clock
            if i >= candles:
                continue
            hh = 60 * (1 - burn) + 10
            d.rectangle([fx - 8, fy - hh, fx + 8, fy], fill=(246, 240, 226, 255))
            f = 1 + 0.2 * math.sin(t * 21 + i) + 0.1 * math.sin(t * 33 + i * 2)
            d.ellipse([fx - 7 * f, fy - hh - 32 * f, fx + 7 * f, fy - hh], fill=(255, 196, 80, 255))
        if candles > 0 and not self.morning:
            a = to_arr(img)
            for i, (fx, fy) in enumerate(self.flames[:candles]):
                hh = 60 * (1 - burn) + 10
                add_glow(a, gsp(60, (255, 190, 90), 1.6), fx, fy - hh - 14, 0.8)
            img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        if outside_dark > 0:                                            # the dark beyond the light
            a = to_arr(img)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            edge = np.clip((np.abs(xx - 540) - 380) / 200, 0, 1) * np.clip((yy - 1300) / 300, 0, 1)
            a *= (1 - 0.7 * outside_dark * edge)[..., None]
            img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_WK = {}


def wake(morning=False):
    if morning not in _WK:
        _WK[morning] = Wake(morning)
    return _WK[morning]


# ============================================================ the sari-sari store
class Store:
    """A closed sari-sari store on the edge of the cane at midnight: a small concrete store under a rusty tin awning,
    a hand-painted sign, a big wooden window with a steel grille and a small serving hole, shelves of cans and jars
    and strips of sachets inside, a cardboard SARADO sign, one bare bulb with moths, a wooden bench in front, a
    coconut palm, the cane wall on the left."""
    GY = 1560

    def __init__(self):
        out = to_img(moon_sky(moon=(860, 300), r=90, top=(4, 2, 6), mid=(32, 8, 14), bot=(84, 22, 22), ym=0.45))
        d = ImageDraw.Draw(out)
        r = np.random.default_rng(66)
        for k in range(10):
            sp = cane_clump(int(r.uniform(900, 1200)), int(r.integers(0, 40)), 0, lit=0.9)
            out.alpha_composite(sp, (int(r.uniform(-260, 160)), int(self.GY - 40 - sp.height)))
        d = ImageDraw.Draw(out)
        d.line([(1010, self.GY), (960, 520)], fill=(14, 8, 10, 255), width=22)                  # palm
        for j in range(9):
            a_ = -math.pi / 2 + (j - 4) * 0.42
            d.line([(960, 520), (960 + math.cos(a_) * 220, 520 + math.sin(a_) * 90 + 110)], fill=(14, 8, 10, 255), width=14)
        # building
        d.rectangle([150, 720, 940, self.GY], fill=(70, 98, 96, 255))
        d.polygon([(110, 640), (980, 640), (1000, 730), (90, 730)], fill=(92, 58, 44, 255))      # rusty tin awning
        for x in range(100, 1000, 22):
            d.line([(x + 10, 640), (x, 730)], fill=(70, 40, 30, 255), width=3)
        # sign
        d.rectangle([200, 520, 890, 640], fill=(30, 90, 70, 255), outline=(220, 200, 120, 255), width=6)
        d.text((545, 556), "ALING NENA", font=font(INTER_SB, 46), fill=(250, 210, 70, 255), anchor="mm")
        d.text((545, 608), "SARI-SARI STORE", font=font(LORA, 44, "Bold"), fill=(250, 240, 220, 255), anchor="mm")
        # window with goods behind the grille
        wx0, wy0, wx1, wy1 = 230, 790, 860, 1220
        d.rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], fill=(80, 50, 30, 255))
        d.rectangle([wx0, wy0, wx1, wy1], fill=(40, 30, 24, 255))
        for k, y in enumerate((900, 1010, 1120)):                       # shelves
            d.rectangle([wx0, y, wx1, y + 10], fill=(90, 66, 44, 255))
            x = wx0 + 10
            while x < wx1 - 30:
                ww = r.uniform(24, 46); hh = r.uniform(40, 86)
                c = [(170, 40, 40), (220, 180, 60), (60, 110, 160), (230, 230, 220), (90, 150, 70)][int(r.integers(5))]
                d.rectangle([x, y - hh, x + ww, y], fill=c + (255,))
                x += ww + r.uniform(4, 10)
        for k in range(6):                                              # sachet strips hanging from the top
            x = wx0 + 40 + k * 100
            c = [(230, 60, 50), (250, 200, 60), (60, 150, 220), (250, 140, 40), (120, 200, 90), (230, 230, 230)][k]
            for j in range(7):
                d.rectangle([x, wy0 + 6 + j * 22, x + 52, wy0 + 26 + j * 22], fill=c + (255,), outline=(30, 20, 20, 255))
        for k, x in enumerate((300, 420, 540, 660, 780)):              # candy jars on the sill
            d.rounded_rectangle([x - 34, 1140, x + 34, 1218], 14, fill=(180, 200, 210, 160), outline=(220, 230, 236, 255), width=3)
            d.rectangle([x - 26, 1130, x + 26, 1144], fill=(200, 40, 40, 255))
            for j in range(10):
                d.ellipse([x - 26 + (j % 4) * 14, 1170 + (j // 4) * 14, x - 14 + (j % 4) * 14, 1182 + (j // 4) * 14], fill=[(250, 200, 60, 255), (230, 80, 80, 255), (120, 200, 120, 255)][j % 3])
        win = out.crop((wx0, wy0, wx1, wy1)); out.paste(tint(win, (0.55, 0.5, 0.5)), (wx0, wy0)); d = ImageDraw.Draw(out)
        for x in range(wx0, wx1 + 1, 42):                               # the grille
            d.line([(x, wy0), (x, wy1)], fill=(96, 70, 58, 255), width=8)
        for y in (wy0 + 120, wy0 + 260):
            d.line([(wx0, y), (wx1, y)], fill=(96, 70, 58, 255), width=8)
        d.rectangle([460, 1150, 630, 1222], fill=(20, 16, 14, 255))     # the serving hole
        d.rectangle([600, 930, 760, 1000], fill=(190, 150, 100, 255), outline=(120, 90, 60, 255), width=3)   # SARADO sign
        d.text((680, 966), "SARADO", font=font(INTER_SB, 34), fill=(60, 30, 20, 255), anchor="mm")
        d.line([(640, 930), (680, 880), (720, 930)], fill=(60, 40, 30, 255), width=3)
        # door on the right + bench
        d.rectangle([880, 800, 935, self.GY], fill=(60, 40, 28, 255))
        d.rectangle([0, self.GY, W, H], fill=(38, 26, 22, 255))
        d.rectangle([540, 1420, 960, 1450], fill=(110, 76, 48, 255))
        for x in (570, 930):
            d.rectangle([x - 10, 1450, x + 10, self.GY + 10], fill=(80, 54, 34, 255))
        d.ellipse([200, self.GY + 120, 520, self.GY + 180], fill=(64, 18, 18, 255))           # puddle
        self.bulb = (545, 700)
        d.line([(545, 640), (545, 680)], fill=(20, 16, 14, 255), width=4)
        self.plate = out

    def frame(self, t, mid=None, front=None, bulb=1.0, flicker=0.0):
        img = self.plate.copy()
        a = to_arr(img)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        fl = bulb * (1.0 - 0.6 * flicker * (math.sin(t * 37) > 0.3))
        bx, by = self.bulb
        pool = np.exp(-(((xx - bx) / 520) ** 2 + ((yy - by - 500) / 700) ** 2))
        a = a * (0.45 + 0.75 * fl * pool[..., None]) + pool[..., None] * np.array([50, 36, 16], np.float32) * fl
        add_glow(a, gsp(40, (255, 236, 190), 1.3), bx, by, 1.0 * fl)
        add_glow(a, gsp(260, (255, 180, 100), 2.0), bx, by, 0.4 * fl)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        d.ellipse([bx - 16, by - 20, bx + 16, by + 18], fill=(255, 246, 220, int(255 * max(0.2, fl))))
        for k in range(6):                                              # moths
            ang = t * (2 + k * 0.3) + k
            mx, my = bx + math.cos(ang) * (40 + k * 12), by + math.sin(ang * 1.3) * (30 + k * 8)
            d.ellipse([mx - 4, my - 3, mx + 4, my + 3], fill=(230, 220, 200, int(200 * fl)))
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, 0.35, 1300, 1900, speed=18, col=(80, 50, 50))
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_ST = None


def store():
    global _ST
    if _ST is None:
        _ST = Store()
    return _ST


# ============================================================ the church at dawn
class Church:
    """A Spanish-era coral-stone church at dawn: a wide pale facade with a triangular pediment, an arched door and
    round window, a square bell tower with a big bronze bell swinging in its arch, palms, a pink-and-orange sky."""
    def __init__(self):
        out = to_img(vgrad((40, 26, 50), (200, 100, 90), (250, 170, 110), ym=0.6))
        a = to_arr(out)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a += np.exp(-(((xx - 760) / 300) ** 2 + ((yy - 1260) / 200) ** 2))[..., None] * np.array([80, 50, 10], np.float32)
        out = to_img(a)
        d = ImageDraw.Draw(out)
        stone = (150, 116, 100, 255); dark = (96, 70, 64, 255)
        # tower
        d.rectangle([120, 380, 420, 1500], fill=stone)
        d.polygon([(100, 380), (440, 380), (270, 240)], fill=dark)
        d.rectangle([180, 460, 360, 700], fill=(40, 26, 26, 255)); d.pieslice([180, 380, 360, 560], 180, 360, fill=(40, 26, 26, 255))
        self.bell = (270, 520)
        for y in (720, 1000, 1260):
            d.line([(120, y), (420, y)], fill=dark, width=10)
        # facade
        d.rectangle([420, 800, 1000, 1500], fill=stone)
        d.polygon([(400, 800), (1020, 800), (710, 560)], fill=stone)
        d.polygon([(450, 790), (970, 790), (710, 600)], outline=dark, width=8)
        d.ellipse([660, 660, 760, 760], fill=(60, 40, 40, 255), outline=dark, width=8)
        d.rectangle([600, 1180, 820, 1500], fill=(60, 36, 30, 255)); d.pieslice([600, 1070, 820, 1290], 180, 360, fill=(60, 36, 30, 255))
        for x in (480, 900):
            d.rectangle([x - 40, 950, x + 40, 1100], fill=(60, 40, 40, 255)); d.pieslice([x - 40, 910, x + 40, 990], 180, 360, fill=(60, 40, 40, 255))
        for y in range(820, 1500, 40):                                  # stone courses
            d.line([(420, y), (1000, y)], fill=(136, 104, 90, 255), width=2)
        for (px, ph_) in ((1040, 900), (20, 700)):
            d.line([(px, 1520), (px - 20, 1520 - ph_)], fill=(30, 20, 24, 255), width=14)
            for j in range(9):
                a_ = -math.pi / 2 + (j - 4) * 0.42
                d.line([(px - 20, 1520 - ph_), (px - 20 + math.cos(a_) * 170, 1520 - ph_ + math.sin(a_) * 70 + 80)], fill=(30, 20, 24, 255), width=10)
        d.rectangle([0, 1500, W, H], fill=(110, 80, 70, 255))
        self.plate = out

    def frame(self, t, mid=None, swing=1.0):
        img = self.plate.copy()
        d = ImageDraw.Draw(img)
        bx, by = self.bell
        ang = 0.35 * swing * math.sin(t * 3.2)
        def P(x, y):
            return (bx + (x * math.cos(ang) - y * math.sin(ang)), by + (x * math.sin(ang) + y * math.cos(ang)))
        d.polygon([P(-36, 10), P(36, 10), P(60, 110), P(-60, 110)], fill=(150, 104, 40, 255))
        d.ellipse([P(-14, -14)[0] - 14, P(-14, -14)[1] - 14, P(-14, -14)[0] + 14, P(-14, -14)[1] + 14], fill=(150, 104, 40, 255))
        d.line([P(-60, 110), P(60, 110)], fill=(220, 170, 80, 255), width=6)
        for fn in (mid or []):
            img = fn(img, t) or img
        return img


_CU = None


def church():
    global _CU
    if _CU is None:
        _CU = Church()
    return _CU
