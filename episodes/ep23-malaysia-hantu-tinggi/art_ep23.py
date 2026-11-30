"""Ep23 Malaysia / Hantu Tinggi - art: the world, the people and the tall ghost (2.1D flat21 style).
New world: the Cameron Highlands tea estate at night - ink-teal sky with a low blood-red moon, rolling hills combed
with dark tea rows (contour stripes lit red on top), silver-oak shade trees, a white tea factory with lit windows on a
far ridge, a cloud bank that swallows the hilltops; the mossy montane forest (twisted trunks wrapped in moss, beard
moss hanging, pitcher plants, thick fog), shot as one TALL canvas so the camera can tilt from the path up the giant's
legs into the clouds; an old tea-weighing shed seen from underneath (corrugated tin roof with nail holes leaking red
light, a hanging dacing scale, gunny sacks, rattan baskets); a POV looking down at your own feet on the tea path; Atuk's
wooden kampung house (plank walls, wooden louvre window, kerosene lamp, mengkuang mat). Hero: Danial (maroon hoodie,
dark track pants, white shoes). Atuk (black songkok, white beard, grey batik shirt, checked kain pelikat). Aina (pink
baju kurung, ponytail). Spirit: the Hantu Tinggi - impossibly tall and thin, legs like pale bark-grey trunks with
shaggy dark hair, a charcoal shaggy body, arms hanging below its knees with long fingers, a small gaunt grey face with
pale glowing eyes under matted hair; its upper body usually lost in the clouds (no gore)."""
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





# ============================================================ flag + UI
_FLAG = None


def flag_base():
    """Malaysia (Jalur Gemilang): 14 red and white stripes (red on top), a dark blue canton over the top 8 stripes and
    the hoist half, with a yellow crescent and a yellow 14-point star - 1:2."""
    global _FLAG
    if _FLAG is None:
        s = 4
        w, h = 400 * s, 200 * s
        im = Image.new("RGBA", (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
        sh = h / 14
        for k in range(14):
            if k % 2 == 0:
                d.rectangle([0, k * sh, w, (k + 1) * sh], fill=(204, 0, 1, 255))
        cw, ch = w / 2, 8 * sh
        d.rectangle([0, 0, cw, ch], fill=(1, 0, 102, 255))
        cx, cy, R = cw * 0.36, ch / 2, ch * 0.40
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 204, 0, 255))
        d.ellipse([cx - R * 0.80 + R * 0.26, cy - R * 0.80, cx + R * 0.80 + R * 0.26, cy + R * 0.80], fill=(1, 0, 102, 255))
        sx, sy, ro, ri = cw * 0.69, ch / 2, ch * 0.33, ch * 0.14
        pts = []
        for k in range(28):
            a = -math.pi / 2 + k * math.pi / 14
            rr = ro if k % 2 == 0 else ri
            pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
        d.polygon(pts, fill=(255, 204, 0, 255))
        _FLAG = im.resize((300, 150), Image.LANCZOS)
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
        fw = flag_wave(t, 210)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 48))




def fog_ui(now, see, home, t, k=1.0, danger=False, label="HOME"):
    """The ticking clock: time NOW, how far you can still SEE in the fog, and the distance HOME."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24); f3 = font(INTER_SB, 38)
    w, h = 840, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2) if danger else True
    oc = (255, 60, 40) if danger else (200, 210, 200)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(190 * k)), outline=oc + (int(220 * k),), width=3)
    cx, cy = 58, 56
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=(240, 236, 226, A), width=4)
    ang = t * 1.5
    d.line([(cx, cy), (cx + 20 * math.sin(ang), cy - 20 * math.cos(ang))], fill=(255, 80, 60, A), width=4)
    d.line([(cx, cy), (cx + 12, cy + 4)], fill=(240, 236, 226, A), width=4)
    d.text((110, 32), "NOW", font=f2, fill=(200, 220, 200, A), anchor="lm")
    d.text((110, 76), now, font=f1, fill=(248, 240, 228, A), anchor="lm")
    for j in range(3):                                                   # a little fog icon
        yy = 26 + j * 14
        d.line([(262 + 6 * (j % 2), yy), (300 + 6 * (j % 2), yy)], fill=(210, 214, 210, A), width=5)
    d.text((316, 32), "FOG: YOU SEE", font=f2, fill=(200, 220, 200, A), anchor="lm")
    seecol = ((255, 70, 55) if (danger and blink) else (255, 240, 228)) + (A,)
    d.text((262, 78), see, font=f3, fill=seecol, anchor="lm")
    d.line([(520, 22), (520, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((556, 32), label, font=f2, fill=(200, 220, 200, A), anchor="lm")
    d.text((556, 76), home, font=f3, fill=(255, 240, 228, A), anchor="lm")
    x, y = 770, 56                                                       # a little kampung-house icon
    d.polygon([(x - 36, y - 2), (x, y - 34), (x + 36, y - 2)], fill=(170, 60, 50, A))
    d.rectangle([x - 26, y - 2, x + 26, y + 26], fill=(150, 110, 70, A))
    d.rectangle([x - 10, y + 4, x + 10, y + 18], fill=(255, 210, 120, A))
    for px in (-22, 22):
        d.line([(x + px, y + 26), (x + px, y + 38)], fill=(150, 110, 70, A), width=4)
    return im


def put_ui(out, now, see, home, t, k=1.0, y=200, danger=False, label="HOME"):
    if k <= 0.01:
        return
    ui = fog_ui(now, see, home, t, k, danger, label)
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


def pale_eye(img, x, y, k, sc=1.0):
    """The Hantu Tinggi's eye: a pale, pupil-less glowing eye with a red halo."""
    if k <= 0:
        return
    r = max(3, 10 * sc); R = int(70 * max(sc, 0.3))
    spr = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(spr).ellipse([R - r * 1.6, R - r * 1.1, R + r * 1.6, R + r * 1.1], fill=(255, 50, 30, int(200 * min(1, k))))
    g = spr.filter(ImageFilter.GaussianBlur(R / 4))
    img.alpha_composite(g, (int(x - R), int(y - R))); img.alpha_composite(g, (int(x - R), int(y - R)))
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r * 0.34, x + r, y + r * 0.34], fill=(250, 246, 220, int(255 * min(1, k))))


# ============================================================ palette
DSKIN = (150, 104, 76)          # Danial
HOOD = (118, 26, 34)            # maroon hoodie
PANTS = (26, 26, 32)
HAIR = (12, 10, 12)
SHOE = (222, 222, 214)
ATSKIN = (128, 90, 66)          # Atuk
BATIK = (84, 92, 96)
RIM = (255, 70, 50)             # red moon edge light
HT_LEG = (132, 128, 118)        # Hantu Tinggi: pale bark-grey legs
HT_BODY = (40, 38, 38)          # charcoal shaggy body
HT_HAIR = (20, 18, 18)
HT_SKIN = (150, 146, 136)
HT_RIM = (255, 80, 60)


# ============================================================ Danial (front / back view)
_DS = {}


def danial(pose="stand", look=0.0, gasp=0.0, scale=1.0, phase=0.0, dark=0.0, back=False):
    """Danial: maroon hoodie (hood down, white drawstrings), dark track pants with a white side stripe, white shoes.
    pose: "stand", "walk" / "run" (phase 0..1). look 1 = eyes up, head tilted back. Returns (RGBA, feet_x, feet_y)."""
    q = (pose, round(look, 1), round(gasp, 1), round(scale, 2), round(phase * 12) % 12, round(dark, 1), back)
    if q in _DS:
        return _DS[q]
    w, h = 560, 980
    cx = w / 2
    ph = 2 * math.pi * q[4] / 12
    mv = pose in ("run", "walk")
    amp = 110 if pose == "run" else 46
    sw = math.sin(ph) if mv else 0.0
    hy, by = 150 - 12 * look, 236
    bob = -(12 if pose == "run" else 5) * abs(math.sin(ph)) if mv else 0

    def legs(d, s):
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.line([((cx + sg * 36) * s, (540 + bob) * s), ((cx + sg * 42) * s, (720 - up * .7 + bob) * s), ((cx + sg * 36) * s, (880 - up + bob) * s)],
                   fill=255, width=int(62 * s), joint="curve")

    def feet(d, s):
        for sg in (-1, 1):
            y = 890 - max(0, sg * sw) * (amp if mv else 0) + bob
            d.rounded_rectangle([(cx + sg * 38 - 40) * s, (y - 24) * s, (cx + sg * 38 + 42) * s, (y + 16) * s], int(14 * s), fill=255)

    def body(d, s):
        d.polygon(P_((cx - 108, by + bob), (cx + 108, by + bob), (cx + 118, by + 180 + bob), (cx + 108, 590 + bob), (cx - 108, 590 + bob), (cx - 118, by + 180 + bob), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 86 - 40) * s, (by - 16 + bob) * s, (cx + sg * 86 + 40) * s, (by + 64 + bob) * s], fill=255)
        d.ellipse([(cx - 80) * s, (by - 40 + bob) * s, (cx + 80) * s, (by + 40 + bob) * s], fill=255)         # the hood behind the neck

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 104, by + 30 + bob
        if pose == "run":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 46, sy + 110 + a * 30), (sx + sg * 26, sy + 150 - a * 90))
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
            d.ellipse([(cx - 62) * s, (hy - 84 + bob) * s, (cx + 62) * s, (hy + 50 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 62) * s, (hy - 88 + bob) * s, (cx + 62) * s, (hy + 28 + bob) * s], 180, 360, fill=255)
            pts = [(cx - 62, hy - 26 + bob)]
            for k in range(7):                                        # a spiky fringe
                pts.append((cx - 58 + k * 19, hy - (12 if k % 2 else 34) + bob))
            pts += [(cx + 62, hy - 26 + bob)]
            d.polygon(P_(*pts, s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lg = shade(legs, (w, h), PANTS, 22, rim=RIM, rim_strength=1.0)
    img.alpha_composite(lg)
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):                                                  # white side stripes on the track pants
        up = max(0, sg * sw) * (amp if mv else 0)
        d.line([(cx + sg * 64, 560 + bob), (cx + sg * 70, 720 - up * .7 + bob), (cx + sg * 64, 860 - up + bob)], fill=(200, 200, 196, 255), width=5)
    img.alpha_composite(shade(feet, (w, h), SHOE, 10, rim=RIM))
    img.alpha_composite(shade(armf, (w, h), HOOD, 22, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(body, (w, h), HOOD, 46, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        d.arc([cx - 70, 430 + bob, cx + 70, 560 + bob], 200, 340, fill=(70, 14, 20, 255), width=6)            # kangaroo pocket
        d.line([(cx - 70, 470 + bob), (cx + 70, 470 + bob)], fill=(70, 14, 20, 255), width=5)
        for sg in (-1, 1):
            d.line([(cx + sg * 22, by + 20 + bob), (cx + sg * 26, by + 120 + bob)], fill=(236, 232, 224, 255), width=5)   # drawstrings
    else:
        d.arc([cx - 90, by - 30 + bob, cx + 90, by + 150 + bob], 20, 160, fill=(80, 16, 24, 255), width=7)            # hood folds
    img.alpha_composite(shade(head, (w, h), DSKIN, 26, rim=RIM))
    img.alpha_composite(shade(hairm, (w, h), HAIR, 14, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        for sg in (-1, 1):
            ex_, ey_ = cx + sg * 23, hy + 10 + bob
            r_ = 11 + 4 * max(0, gasp)
            d.ellipse([ex_ - r_, ey_ - r_ * .8, ex_ + r_, ey_ + r_ * .8], fill=(240, 234, 226, 255))
            py = ey_ - 6 * look
            d.ellipse([ex_ - 5, py - 6, ex_ + 5, py + 4], fill=(15, 10, 10, 255))
            d.line([(ex_ - 15, ey_ - 21 - 6 * max(0, gasp)), (ex_ + 15, ey_ - 19 - 3 * sg - 6 * max(0, gasp))], fill=(14, 10, 10, 255), width=6)
        if gasp > 0.3:
            d.ellipse([cx - 12, hy + 42 + bob, cx + 12, hy + 42 + 26 * gasp + bob], fill=(50, 16, 16, 255))
        else:
            d.line([(cx - 11, hy + 48 + bob), (cx + 11, hy + 48 + bob)], fill=(80, 40, 34, 255), width=4)
    img.alpha_composite(shade(hands, (w, h), DSKIN, 10, rim=RIM))
    if dark > 0:
        img = tint(img, (1 - dark, 1 - dark * 0.95, 1 - dark * 0.85))
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    out = (img, cx * scale, 900 * scale)
    _DS[q] = out
    return out


def put_danial(img, x, y, sc, pose="stand", alpha=1.0, **kw):
    spr, fx, fy = danial(pose, **kw)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ Atuk (sitting cross-legged) + Aina (from behind)
_AT = None


def atuk():
    global _AT
    if _AT is None:
        w, h = 640, 760
        cx = 320

        def sarong(d, s):
            d.ellipse([(cx - 230) * s, 560 * s, (cx + 230) * s, 740 * s], fill=255)
            d.polygon(P_((cx - 150, 470), (cx + 150, 470), (cx + 210, 640), (cx - 210, 640), s=s), fill=255)

        def body(d, s):
            d.polygon(P_((cx - 120, 250), (cx + 120, 250), (cx + 140, 400), (cx + 130, 560), (cx - 130, 560), (cx - 140, 400), s=s), fill=255)
            for sg in (-1, 1):
                d.ellipse([(cx + sg * 100 - 44) * s, 232 * s, (cx + sg * 100 + 44) * s, 316 * s], fill=255)
                d.line([((cx + sg * 120) * s, 280 * s), ((cx + sg * 168) * s, 450 * s), ((cx + sg * 120) * s, 600 * s)], fill=255, width=int(54 * s), joint="curve")

        def head(d, s):
            d.rectangle([(cx - 26) * s, 180 * s, (cx + 26) * s, 262 * s], fill=255)
            d.ellipse([(cx - 62) * s, 60 * s, (cx + 62) * s, 220 * s], fill=255)

        def cap_(d, s):
            d.rounded_rectangle([(cx - 64) * s, 34 * s, (cx + 64) * s, 104 * s], int(16 * s), fill=255)

        def beard(d, s):
            d.polygon(P_((cx - 52, 160), (cx + 52, 160), (cx + 34, 236), (cx, 262), (cx - 34, 236), s=s), fill=255)

        def handsf(d, s):
            for sg in (-1, 1):
                d.ellipse([(cx + sg * 120 - 30) * s, 580 * s, (cx + sg * 120 + 30) * s, 630 * s], fill=255)

        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sr = shade(sarong, (w, h), (40, 64, 52), 50, rim=(255, 170, 100))
        checks_(sr, (cx - 240, 460, cx + 240, 745), (120, 40, 40), 36)
        img.alpha_composite(sr)
        bd = shade(body, (w, h), BATIK, 44, rim=(255, 170, 100))
        bdd = ImageDraw.Draw(bd)
        rr = np.random.default_rng(3)
        for _ in range(60):                                               # batik flowers
            x, y = rr.uniform(cx - 160, cx + 160), rr.uniform(270, 560)
            if bd.getpixel((int(x), int(y)))[3] > 200:
                bdd.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(150, 140, 110, 255), width=3)
        img.alpha_composite(bd)
        img.alpha_composite(shade(head, (w, h), ATSKIN, 30, rim=(255, 170, 100)))
        img.alpha_composite(shade(beard, (w, h), (222, 220, 214), 14, rim=(255, 170, 100)))
        img.alpha_composite(shade(cap_, (w, h), (16, 14, 18), 16, rim=(255, 170, 100), rim_strength=0.7))
        img.alpha_composite(shade(handsf, (w, h), ATSKIN, 12, rim=(255, 170, 100)))
        d = ImageDraw.Draw(img)
        for sg in (-1, 1):
            d.arc([cx + sg * 26 - 14, 126, cx + sg * 26 + 14, 146], 200, 340, fill=(30, 20, 16, 255), width=5)     # wise half-closed eyes
            d.line([(cx + sg * 26 - 18, 112), (cx + sg * 26 + 14, 110)], fill=(230, 228, 222, 255), width=5)        # white brows
        d.line([(cx - 20, 176), (cx + 20, 176)], fill=(200, 196, 190, 255), width=6)
        _AT = (img, cx, 700)
    return _AT


def checks_(img, box, col, step=30):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(int(x0), int(x1), step):
        d.line([(x, y0), (x, y1)], fill=col + (150,), width=8)
    for y in range(int(y0), int(y1), step):
        d.line([(x0, y), (x1, y)], fill=col + (150,), width=8)
    a = np.asarray(lay).copy(); m = np.asarray(img)[..., 3]
    a[..., 3] = (a[..., 3].astype(np.float32) * (m > 200)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a, "RGBA"))


_AI = None


def aina():
    """Aina from behind, head tilted back looking up: pink baju kurung, a black ponytail."""
    global _AI
    if _AI is None:
        w, h = 360, 820
        cx = 180

        def dress(d, s):
            d.polygon(P_((cx - 70, 250), (cx + 70, 250), (cx + 96, 540), (cx + 120, 790), (cx - 120, 790), (cx - 96, 540), s=s), fill=255)
            for sg in (-1, 1):
                d.ellipse([(cx + sg * 58 - 30) * s, 236 * s, (cx + sg * 58 + 30) * s, 296 * s], fill=255)
                d.line([((cx + sg * 76) * s, 270 * s), ((cx + sg * 96) * s, 420 * s), ((cx + sg * 90) * s, 520 * s)], fill=255, width=int(40 * s), joint="curve")

        def head(d, s):
            d.rectangle([(cx - 20) * s, 190 * s, (cx + 20) * s, 262 * s], fill=255)
            d.ellipse([(cx - 56) * s, 70 * s, (cx + 56) * s, 210 * s], fill=255)

        def hair(d, s):
            d.ellipse([(cx - 58) * s, 64 * s, (cx + 58) * s, 200 * s], fill=255)
            d.line([(cx * s, 120 * s), ((cx + 14) * s, 220 * s), ((cx + 4) * s, 330 * s)], fill=255, width=int(34 * s), joint="curve")

        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        img.alpha_composite(shade(dress, (w, h), (214, 120, 148), 40, rim=(255, 230, 210)))
        dd = ImageDraw.Draw(img)
        rr = np.random.default_rng(5)
        for _ in range(26):
            x, y = rr.uniform(cx - 100, cx + 100), rr.uniform(560, 780)
            if img.getpixel((int(x), int(y)))[3] > 200:
                dd.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(250, 220, 230, 255))
        img.alpha_composite(shade(head, (w, h), (156, 108, 80), 20, rim=(255, 230, 210)))
        img.alpha_composite(shade(hair, (w, h), HAIR, 18, rim=(255, 230, 210)))
        dd = ImageDraw.Draw(img)
        dd.ellipse([cx - 14, 104, cx + 14, 126], fill=(220, 60, 90, 255))                        # a pink hair tie
        _AI = (img, cx, 790)
    return _AI


# ============================================================ the Hantu Tinggi (full figure)
_HT = {}


def zig(p0, p1, n, amp, rnd, side=1):
    """Points from p0 to p1 with a shaggy zig-zag edge pushed out to one side."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) + 1e-6
    nx, ny = -(y1 - y0) / L * side, (x1 - x0) / L * side
    pts = []
    for i in range(n + 1):
        u = i / n
        a = amp * (1.0 if i % 2 else 0.25) * rnd.uniform(0.6, 1.3)
        pts.append((x0 + (x1 - x0) * u + nx * a, y0 + (y1 - y0) * u + ny * a))
    return pts


def tinggi(pose="stand", legs=1.0, phase=0.0, wave=0.0, tilt=0.0):
    """The Hantu Tinggi from the front: legs like pale bark-grey trunks with shaggy dark hair, set wide apart; a narrow
    charcoal shaggy body; arms that hang below its knees with long fingers; a small, long, gaunt grey head with matted
    hair hanging over the chest; pale glowing eyes. legs = leg-length multiplier (it grows). wave 0..1 lifts its right
    arm (viewer's left) and the hand sways. phase: walking (one foot lifted). Returns (RGBA, feet_x, feet_y, eyes)."""
    key = (pose, round(legs, 2), round(phase * 8) % 8, round(wave, 1), round(tilt))
    if key in _HT:
        return _HT[key]
    LL = 1500 * legs
    w = 900
    cx = 450
    hip = 1080
    F = hip + LL
    h = int(F + 70)
    rnd = np.random.default_rng(23)
    ph = 2 * math.pi * key[2] / 8
    lift = {-1: max(0, math.sin(ph)) * 120, 1: max(0, -math.sin(ph)) * 120} if pose == "walk" else {-1: 0, 1: 0}
    foot = {sg: (cx + sg * 175, F - lift[sg]) for sg in (-1, 1)}
    knee = {sg: (cx + sg * 118, hip + LL * 0.5 - lift[sg] * 0.5) for sg in (-1, 1)}

    def legsf(d, s):
        for sg in (-1, 1):
            hx = cx + sg * 52
            fx, fy = foot[sg]; kx, ky = knee[sg]
            outer = zig((hx + sg * 34, hip - 20), (kx + sg * 28, ky), 14, 16, rnd, side=-sg) + zig((kx + sg * 28, ky), (fx + sg * 46, fy - 30), 16, 18, rnd, side=-sg)
            inner = zig((fx - sg * 36, fy - 30), (kx - sg * 22, ky), 16, 14, rnd, side=-sg) + zig((kx - sg * 22, ky), (hx - sg * 30, hip), 14, 12, rnd, side=-sg)
            d.polygon(P_(*(outer + [(fx + sg * 70, fy), (fx - sg * 60, fy)] + inner), s=s), fill=255)
            for k in range(5):                                          # root-like toes splayed on the ground
                a = math.pi / 2 + (k - 2) * 0.42
                d.line([(fx * s, (fy - 20) * s), ((fx + math.cos(a + math.pi) * 0 + (k - 2) * 34) * s, (fy + 18) * s)], fill=255, width=int(20 * s))

    def bodyf(d, s):
        pts = zig((cx - 70, 470), (cx - 62, hip + 40), 18, 18, rnd, side=1)
        pts += zig((cx + 62, hip + 40), (cx + 70, 470), 18, 18, rnd, side=1)
        pts += [(cx + 96, 440), (cx + 40, 410), (cx - 40, 410), (cx - 96, 440)]
        d.polygon(P_(*pts, s=s), fill=255)
        d.rectangle([(cx - 18) * s, 300 * s, (cx + 18) * s, 430 * s], fill=255)          # the long neck

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 92, 450
        hy_ = hip + LL * 0.62
        if sg == -1 and wave > 0:
            sw_ = math.sin(phase * 2 * math.pi) * 0.25 * wave
            ex, ey = sx - 150, sy - 110 * wave + 300 * (1 - wave)
            hx_, hy2 = ex - 50 + 160 * sw_, ey - 200 * wave + 320 * (1 - wave)
            arms[sg] = ((sx, sy), (ex, ey), (hx_, hy2))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 70, (sy + hy_) / 2), (sx + sg * 64, hy_))

    def armsf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(38 * s), joint="curve")
            x, y = arms[sg][2]
            up = sg == -1 and wave > 0.3
            d.ellipse([(x - 24) * s, (y - 26) * s, (x + 24) * s, (y + 30) * s], fill=255)
            for f in range(5):                                         # very long thin fingers
                if up:
                    a = -math.pi / 2 + (f - 2) * 0.32
                else:
                    a = math.pi / 2 + (f - 2) * 0.16
                L = 170 if f in (1, 2, 3) else 120
                mx_, my_ = x + math.cos(a) * L * 0.55, y + math.sin(a) * L * 0.55
                d.line([(x * s, y * s), (mx_ * s, my_ * s), ((x + math.cos(a + 0.12) * L) * s, (y + math.sin(a + 0.12) * L) * s)], fill=255, width=int(11 * s), joint="curve")

    def headf(d, s):
        d.ellipse([(cx - 54) * s, 120 * s, (cx + 54) * s, 330 * s], fill=255)

    def hairf(d, s):
        pts = [(cx - 70, 150), (cx - 30, 104), (cx + 30, 104), (cx + 70, 150)]
        pts += zig((cx + 76, 180), (cx + 96, 760), 22, 16, rnd, side=-1)
        pts += [(cx + 40, 780), (cx + 46, 300), (cx + 20, 190), (cx - 20, 190), (cx - 46, 300), (cx - 40, 780)]
        pts += zig((cx - 96, 760), (cx - 76, 180), 22, 16, rnd, side=-1)
        d.polygon(P_(*pts, s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lg = shade(legsf, (w, h), HT_LEG, 40, rim=HT_RIM, rim_strength=1.0)
    ld = ImageDraw.Draw(lg)
    for sg in (-1, 1):                                                  # bark streaks + dark hair strands on the legs
        fx, fy = foot[sg]; kx, ky = knee[sg]; hx = cx + sg * 52
        for k in range(26):
            u = rnd.uniform(0.02, 0.98)
            if u < 0.5:
                px, py = hx + (kx - hx) * u * 2, hip + (ky - hip) * u * 2
            else:
                px, py = kx + (fx - kx) * (u - 0.5) * 2, ky + (fy - ky) * (u - 0.5) * 2
            px += rnd.uniform(-24, 24)
            ll = rnd.uniform(40, 110)
            col = (70, 66, 60, 255) if k % 3 else (34, 30, 30, 255)
            ld.line([(px, py), (px + rnd.uniform(-8, 8), py + ll)], fill=col, width=int(rnd.uniform(3, 7)))
    img.alpha_composite(lg)
    img.alpha_composite(shade(armsf, (w, h), HT_SKIN, 14, rim=HT_RIM, rim_strength=1.0))
    bd = shade(bodyf, (w, h), HT_BODY, 50, rim=HT_RIM, rim_strength=1.0)
    bdd = ImageDraw.Draw(bd)
    for k in range(70):                                                 # shaggy hair strands on the body
        x = rnd.uniform(cx - 70, cx + 70); y = rnd.uniform(440, hip)
        bdd.line([(x, y), (x + rnd.uniform(-10, 10), y + rnd.uniform(30, 80))], fill=(64, 58, 56, 255) if k % 2 else (14, 12, 12, 255), width=3)
    img.alpha_composite(bd)
    img.alpha_composite(shade(headf, (w, h), HT_SKIN, 30, rim=HT_RIM))
    d = ImageDraw.Draw(img)
    eyes = [(cx - 22, 214), (cx + 22, 214)]
    for ex, ey in eyes:
        d.ellipse([ex - 18, ey - 14, ex + 18, ey + 14], fill=(30, 22, 22, 255))                  # sunken sockets
    d.line([(cx - 20, 282), (cx + 20, 284)], fill=(40, 30, 30, 255), width=5)
    for sg in (-1, 1):
        d.line([(cx + sg * 40, 240), (cx + sg * 30, 300)], fill=(110, 104, 96, 255), width=5)     # hollow cheeks
    img.alpha_composite(shade(hairf, (w, h), HT_HAIR, 18, rim=HT_RIM, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    for k in range(40):
        x = rnd.uniform(cx - 90, cx + 90); y = rnd.uniform(200, 700)
        if abs(x - cx) > 40:
            d.line([(x, y), (x + rnd.uniform(-6, 6), y + rnd.uniform(40, 120))], fill=(50, 46, 44, 255), width=3)
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, center=(cx, F))
        a = math.radians(-tilt)
        eyes = [(cx + (x - cx) * math.cos(a) - (y - F) * math.sin(a), F + (x - cx) * math.sin(a) + (y - F) * math.cos(a)) for x, y in eyes]
    out = (img, cx, F + 10, eyes)
    _HT[key] = out
    return out


_TSC = {}


def put_tinggi(img, x, y, scale, t, pose="stand", legs=1.0, phase=0.0, wave=0.0, tilt=0.0, eyes=1.0, aura=0.0, alpha=1.0,
               dark=0.0, blur=0, top_fade=None):
    """Feet at (x, y). top_fade=(ya, yb): screen rows where the body fades into cloud (fully gone above ya)."""
    body, ax, ay, ee = tinggi(pose, legs, phase, wave, tilt)
    ck = (pose, round(legs, 2), round(phase * 8) % 8, round(wave, 1), round(tilt), round(scale, 3))
    if ck not in _TSC:
        if len(_TSC) > 24:
            _TSC.clear()
        _TSC[ck] = sc_spr(body, scale)
    g = _TSC[ck]
    if dark > 0:
        g = tint(g, (1 - 0.8 * dark, 1 - 0.8 * dark, 1 - 0.8 * dark))
    if blur:
        g = g.filter(ImageFilter.GaussianBlur(blur))
    gx, gy = int(x - ax * scale), int(y - ay * scale)
    if top_fade is not None:
        ya, yb = top_fade
        a = np.asarray(g).astype(np.float32)
        yy = (np.arange(g.height) + gy)[:, None]
        a[..., 3] *= np.clip((yy - ya) / max(1, yb - ya), 0, 1)
        g = Image.fromarray(a.astype(np.uint8), "RGBA")
    if alpha < 1:
        g = with_alpha(g, alpha)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(max(3, 30 * scale)))
        lay = Image.new("RGBA", g.size, (255, 60, 40, 0)); lay.putalpha(al.point(lambda v: int(v * aura * 0.7)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    if eyes > 0:
        k = eyes * alpha * (0.7 + 0.3 * math.sin(t * 4) ** 2)
        for ex, ey in ee:
            X, Y = gx + ex * scale, gy + ey * scale
            if top_fade is None or Y > top_fade[0] - 40:
                pale_eye(img, X, Y, k, max(0.25, scale * 1.1))
    return img


# ============================================================ the face (close-ups, jump scares)
_TF = {}


def tface(mode="still", inv=False):
    """A long, gaunt grey face with sunken cheeks, hollow sockets with pale glowing eyes, a heavy brow, matted black
    hair hanging down both sides and across the forehead. mode: still / smile (thin and far too wide) / scream (a
    long dark open mouth, no gore) / whisper. Face centre (450, 560)."""
    k = (mode, inv)
    if k in _TF:
        return _TF[k]
    w, h = 900, 1300
    cx, cy = 450, 560
    rnd = np.random.default_rng(7)

    def hairb(d, s):
        d.ellipse([(cx - 280) * s, (cy - 520) * s, (cx + 280) * s, (cy + 60) * s], fill=255)
        pts = zig((cx - 280, cy - 200), (cx - 300, h), 16, 30, rnd, side=1) + zig((cx + 300, h), (cx + 280, cy - 200), 16, 30, rnd, side=1)
        d.polygon(P_(*pts, s=s), fill=255)

    def facef(d, s):
        d.ellipse([(cx - 175) * s, (cy - 400) * s, (cx + 175) * s, (cy + 430) * s], fill=255)
        d.rectangle([(cx - 70) * s, (cy + 300) * s, (cx + 70) * s, h * s], fill=255)

    def hairf(d, s):
        for sg in (-1, 1):
            pts = [(cx + sg * 10, cy - 440), (cx + sg * 230, cy - 330)]
            pts += zig((cx + sg * 250, cy - 260), (cx + sg * 250, h), 18, 26, rnd, side=sg)
            pts += [(cx + sg * 150, h)]
            pts += zig((cx + sg * 150, h - 40), (cx + sg * 140, cy - 160), 14, 16, rnd, side=sg)
            pts += [(cx + sg * 60, cy - 330)]
            d.polygon(P_(*pts, s=s), fill=255)
        for k_ in range(4):                                            # strands across the forehead
            x0 = cx - 120 + k_ * 70
            d.line([(x0 * s, (cy - 400) * s), ((x0 - 20) * s, (cy - 220 + 40 * (k_ % 2)) * s), ((x0 - 10) * s, (cy - 110 - 30 * (k_ % 2)) * s)], fill=255, width=int(22 * s), joint="curve")

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hairb, (w, h), HT_HAIR, 60, rim=HT_RIM, rim_strength=0.7))
    img.alpha_composite(shade(facef, (w, h), HT_SKIN, 160, rim=HT_RIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):                                                  # sunken cheeks
        d.polygon([(cx + sg * 160, cy + 20), (cx + sg * 90, cy + 80), (cx + sg * 80, cy + 260), (cx + sg * 140, cy + 300)], fill=(104, 98, 92, 255))
    eyes = [(cx - 82, cy - 90), (cx + 82, cy - 90)]
    for i, (ex, ey) in enumerate(eyes):
        sg = -1 if i == 0 else 1                                        # slanted, hollow, angry sockets
        d.polygon([(ex - sg * 74, ey - 36), (ex + sg * 70, ey + 6), (ex + sg * 30, ey + 46), (ex - sg * 50, ey + 40), (ex - sg * 84, ey + 6)], fill=(22, 14, 14, 255))
        d.line([(ex - sg * 92, ey - 58), (ex + sg * 76, ey - 8)], fill=(64, 58, 54, 255), width=16)
        d.arc([ex - 70, ey + 30, ex + 70, ey + 90], 20, 160, fill=(96, 90, 84, 255), width=6)
    d.line([(cx + 4, cy - 40), (cx - 10, cy + 120), (cx + 16, cy + 132)], fill=(110, 104, 96, 255), width=6)
    lips = (70, 40, 42)
    my = cy + 250
    if mode == "scream":
        d.ellipse([cx - 70, my - 80, cx + 70, my + 170], fill=(10, 4, 4, 255), outline=lips + (255,), width=8)
    elif mode == "smile":
        d.chord([cx - 165, my - 70, cx + 165, my + 40], 12, 168, fill=(12, 6, 6, 255))
        d.arc([cx - 167, my - 72, cx + 167, my + 42], 12, 168, fill=lips + (255,), width=8)
        for k_ in range(14):
            x = cx - 140 + k_ * 21
            d.polygon([(x - 8, my - 4), (x + 8, my - 4), (x, my + 16)], fill=(220, 214, 196, 255))
    elif mode == "whisper":
        d.ellipse([cx - 30, my - 14, cx + 30, my + 30], fill=(14, 6, 6, 255), outline=lips + (255,), width=7)
    else:
        d.line([(cx - 90, my + 6), (cx, my), (cx + 90, my + 8)], fill=(30, 18, 18, 255), width=8)
    img.alpha_composite(shade(hairf, (w, h), HT_HAIR, 30, rim=HT_RIM, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    for k_ in range(60):
        x = rnd.uniform(cx - 300, cx + 300); y = rnd.uniform(cy - 300, h - 60)
        if abs(x - cx) > 150:
            d.line([(x, y), (x + rnd.uniform(-8, 8), y + rnd.uniform(60, 160))], fill=(52, 48, 46, 255), width=4)
    if inv:
        img = img.rotate(180, resample=Image.BICUBIC, center=(cx, cy))
        eyes = [(2 * cx - x, 2 * cy - y) for x, y in eyes]
    _TF[k] = (img, eyes)
    return _TF[k]


def put_tface(img, x, y, scale, t, mode="still", tilt=0.0, aura=0.7, alpha=1.0, inv=False, eyes=1.0):
    fimg, ee = tface(mode, inv)
    cxf, cyf = 450, 560
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (255, 60, 40, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.7)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    a = math.radians(-tilt)
    if eyes > 0:
        k = eyes * alpha * (0.8 + 0.2 * math.sin(t * 6) ** 2)
        for ex, ey in ee:
            dx, dy = ex - cxf, ey - cyf
            X = gx + (cxf + dx * math.cos(a) - dy * math.sin(a)) * scale
            Y = gy + (cyf + dx * math.sin(a) + dy * math.cos(a)) * scale
            pale_eye(img, X, Y, k, scale * 1.8)
    return img


def tface_full(t, t0, mode="scream", inv=False, scale=1.25, y=880, bg=(5, 4, 4), tilt=0.0, x=540):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_tface(img, x, y + 120 * ss(t, t0, t0 + 0.15) * (1 if not inv else -1), scale, t, mode=mode, aura=0.9, inv=inv, tilt=tilt)


# ============================================================ tea rows
def tea_rows(top_fn, y_stop, sp0, grow, bush, gap, rimc=(150, 50, 40), rim_a=150, w=W, h=H, x0=-20, x1=None, seed=0):
    """A hillside combed with contour rows of tea: top_fn(x) is the hill top; rows follow it, getting wider downhill."""
    x1 = x1 if x1 is not None else w + 20
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xs = list(range(x0, x1 + 1, 12))
    top = [(x, top_fn(x)) for x in xs]
    d.polygon(top + [(x1, h), (x0, h)], fill=gap + (255,))
    off, sp, k = sp0 * 0.6, sp0, 0
    r = np.random.default_rng(seed)
    while True:
        pts = [(x, top_fn(x) + off + 2.5 * math.sin(x / 37.0 + k)) for x in xs]
        if min(p[1] for p in pts) > y_stop:
            break
        lit = min(1.0, 0.55 + off / 900)
        col = tuple(int(c * lit) for c in bush) + (255,)
        d.line(pts, fill=col, width=max(2, int(sp * 0.72)), joint="curve")
        d.line([(x, y - sp * 0.3) for x, y in pts], fill=rimc + (int(rim_a * lit),), width=max(1, int(sp * 0.12)))
        off += sp; sp *= grow; k += 1
    return lay


def silver_oak(d, x, by, hh, r):
    """A tall thin silver-oak shade tree: a straight trunk with sparse feathery clumps."""
    d.line([(x, by), (x + r.uniform(-6, 6), by - hh)], fill=255, width=max(2, int(hh * 0.025)))
    for k in range(9):
        yy = by - hh * r.uniform(0.35, 1.0)
        xx = x + r.uniform(-1, 1) * hh * 0.12
        rr = hh * r.uniform(0.04, 0.08)
        d.ellipse([xx - rr * 1.6, yy - rr, xx + rr * 1.6, yy + rr], fill=255)


class Hills:
    """The tea hills of the Cameron Highlands at night: low red moon, a white tea factory on the far ridge, a cloud bank
    over the hilltops, two hills of contour tea rows, silver oaks, a kampung house on stilts (home), and the near hill
    with a winding dirt path. at(u) -> path position (u 0 = far, 1 = near)."""

    def __init__(self):
        r = np.random.default_rng(23)
        a = vgrad((2, 5, 8), (12, 20, 24), (70, 30, 28), ym=0.5)
        yy, xx = np.mgrid[0:H, 0:W]
        mx, my, mr = 250, 690, 74
        dd = np.sqrt((xx - mx) ** 2 + (yy - my) ** 2)
        a += np.exp(-dd / 240)[..., None] * np.array([160, 34, 24], np.float32) * 0.9
        disc = np.clip((mr - dd) / 2.5, 0, 1)[..., None]
        a = a * (1 - disc) + np.array([236, 80, 56], np.float32) * disc
        for _ in range(70):
            x, y = int(r.uniform(0, W)), int(r.uniform(0, 520))
            a[y:y + 2, x:x + 2] += r.uniform(30, 80)
        self.sky = to_img(a)
        self.moon = (mx, my)
        far_top = lambda x: 870 - 50 * math.sin(x / 300 + 1) - 26 * math.sin(x / 130)
        self.far = tea_rows(far_top, 1100, 7, 1.05, (24, 34, 30), (10, 16, 16), rimc=(140, 40, 34), rim_a=70)
        fac = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fac)
        bx, byy = 720, far_top(830) + 8
        fd.rectangle([bx, byy - 92, bx + 230, byy], fill=(96, 92, 86, 255))
        fd.polygon([(bx - 10, byy - 92), (bx + 115, byy - 130), (bx + 240, byy - 92)], fill=(52, 34, 30, 255))
        fd.rectangle([bx + 190, byy - 170, bx + 206, byy - 110], fill=(60, 56, 52, 255))
        for j in range(2):
            for i in range(9):
                lit = r.random() > 0.25
                fd.rectangle([bx + 12 + i * 24, byy - 80 + j * 34, bx + 26 + i * 24, byy - 62 + j * 34], fill=(255, 196, 110, 255) if lit else (40, 36, 34, 255))
        self.factory = fac
        self.fac_xy = (bx + 115, byy - 50)
        self.mid_top = lambda x: 1010 - 90 * math.sin((x + 160) / 380) - 20 * math.sin(x / 90)
        self.mid = tea_rows(self.mid_top, 1500, 12, 1.05, (30, 44, 28), (8, 12, 10), rimc=(170, 50, 40), rim_a=110)
        oak = D5.smooth_mask(lambda d, s: [silver_oak(d, x * s, self.mid_top(x) * s + 6 * s, hh * s, np.random.default_rng(i))
                                           for i, (x, hh) in enumerate([(380, 230), (470, 180), (900, 260), (1010, 200)])], (W, H))
        self.oaks = colorize(oak, (10, 14, 13))
        hx = 170; hy = self.mid_top(hx) + 18
        self.house_xy = (hx, hy - 60)
        hs = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hs)
        hd.polygon([(hx - 80, hy - 70), (hx, hy - 128), (hx + 80, hy - 70)], fill=(40, 30, 28, 255))
        hd.rectangle([hx - 64, hy - 72, hx + 64, hy - 22], fill=(48, 36, 28, 255))
        for px in (-56, -10, 36, 56):
            hd.line([(hx + px, hy - 22), (hx + px, hy + 6)], fill=(36, 26, 20, 255), width=5)
        self.house = hs
        self.near_top = lambda x: 1340 - 50 * math.sin(x / 260 + 0.6)
        self.near = tea_rows(self.near_top, H + 60, 26, 1.07, (34, 50, 30), (8, 12, 9), rimc=(190, 56, 44), rim_a=140)
        pth = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pth)
        for y in range(1330, H + 40, 6):
            u = (y - 1330) / (H - 1330)
            x = self.px(u); ww = 18 + 300 * u ** 1.3
            pd.line([(x - ww, y), (x + ww, y)], fill=(58, 42, 32, 255), width=7)
            pd.line([(x - ww * 0.4, y), (x + ww * 0.4, y)], fill=(70, 52, 40, 255), width=7)
        for _ in range(140):
            u = r.uniform(0, 1); y = 1330 + u * (H - 1330); x = self.px(u) + r.uniform(-1, 1) * (18 + 300 * u ** 1.3) * 0.8
            pd.ellipse([x - 2 - 6 * u, y - 1 - 3 * u, x + 2 + 6 * u, y + 1 + 3 * u], fill=(96, 76, 60, 255))
        self.path = pth
        fg = D5.smooth_mask(lambda d, s: [d.ellipse([(x - rr) * s, (H - rr * 0.7) * s, (x + rr) * s, (H + rr * 0.7) * s], fill=255)
                                          for x, rr in [(-40, 260), (150, 200), (980, 240), (1140, 260)]], (W, H))
        self.fg = dof(colorize(fg, (6, 10, 8)), 9)

    def px(self, u):
        return 560 + 110 * math.sin(u * 3.4 + 0.4) - 60 * u

    def at(self, u):
        y = 1340 + u * (H - 1340)
        return self.px(u), y, 0.12 + 0.62 * u

    def frame(self, t, back=None, mid=None, front=None, fog_k=0.5, cloud_k=0.7, home=0.0, amb=1.0, dawn=0.0, lights=1.0):
        img = self.sky.copy()
        img.alpha_composite(self.far)
        if lights > 0:
            img.alpha_composite(with_alpha(self.factory, 1.0) if lights >= 1 else with_alpha(self.factory, lights))
            img = glow_on(img, gsp(150, (255, 160, 80)), *self.fac_xy, 0.35 * lights)
        for fn in (back or []):
            img = fn(img, t) or img
        fog(img, t, cloud_k, 470, 900, speed=9, col=(120, 70, 64))
        img.alpha_composite(self.mid)
        img.alpha_composite(self.oaks)
        img.alpha_composite(self.house)
        if home > 0:
            hx, hy = self.house_xy
            d = ImageDraw.Draw(img)
            for px in (-40, 20):
                d.rectangle([hx + px, hy + 0, hx + px + 22, hy + 22], fill=(255, 200, 110, int(255 * home)))
            img = glow_on(img, gsp(120, (255, 170, 90)), hx, hy + 10, 0.6 * home)
        fog(img, t, 0.35 * fog_k + 0.1, 960, 1240, speed=14, col=(110, 96, 92), off=120)
        img.alpha_composite(self.near)
        img.alpha_composite(self.path)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, fog_k, 1200, 1800, speed=22, col=(120, 110, 106), off=300)
        for fn in (front or []):
            img = fn(img, t) or img
        img.alpha_composite(self.fg)
        if amb != 1.0 or dawn > 0:
            a = to_arr(img) * amb
            if dawn > 0:
                a = a * (1 - dawn) + (a * 1.4 + np.array([50, 40, 50], np.float32)) * dawn
            img = to_img(a)
        return img


_HL = None


def hills():
    global _HL
    if _HL is None:
        _HL = Hills()
    return _HL


# ============================================================ the mossy forest (one tall canvas, the camera tilts)
HT_C = 4400


def mossy_trunk(d, s, x, y0, y1, wd, seed, twist=60):
    """A twisted trunk with moss lumps along both edges, from y1 (bottom) up to y0."""
    r = np.random.default_rng(seed)
    n = 26
    left, right = [], []
    for i in range(n + 1):
        u = i / n
        y = y1 + (y0 - y1) * u
        cxx = x + twist * math.sin(u * 5 + seed) + twist * 0.4 * math.sin(u * 13 + seed * 2)
        ww = wd * (1.25 - 0.45 * u) * (1 + (0.25 if i % 3 == 0 else 0) * r.uniform(0.5, 1.2))
        left.append(((cxx - ww / 2) * s, y * s)); right.append(((cxx + ww / 2) * s, y * s))
    d.polygon(left + right[::-1], fill=255)
    for i in range(10):                                                 # moss cushions
        u = r.uniform(0.0, 0.9); y = y1 + (y0 - y1) * u
        cxx = x + twist * math.sin(u * 5 + seed) + twist * 0.4 * math.sin(u * 13 + seed * 2)
        sg = 1 if i % 2 else -1
        rr = wd * r.uniform(0.25, 0.45)
        d.ellipse([(cxx + sg * wd * 0.5 - rr) * s, (y - rr * 0.8) * s, (cxx + sg * wd * 0.5 + rr) * s, (y + rr * 0.8) * s], fill=255)
    for i in range(3):                                                  # branches near the top
        u = r.uniform(0.55, 0.95); y = y1 + (y0 - y1) * u
        cxx = x + twist * math.sin(u * 5 + seed)
        sg = 1 if i % 2 else -1
        d.line([(cxx * s, y * s), ((cxx + sg * r.uniform(120, 260)) * s, (y - r.uniform(80, 220)) * s)], fill=255, width=int(max(6, wd * 0.22) * s))


class ForestTall:
    """The mossy montane forest as one tall canvas (W x 4400): path and moss floor at the bottom, twisted mossy trunks
    with beard moss rising up, fog, a cloud band, the red moon at the top. frame(t, cam_y) crops a 1080x1920 window."""
    FEET_Y = HT_C - 470

    def __init__(self):
        r = np.random.default_rng(77)
        h = HT_C
        a = np.zeros((h, W, 3), np.float32)
        y = np.linspace(0, 1, h)[:, None]
        top, mid, bot = np.array([64, 16, 16], np.float32), np.array([14, 18, 18], np.float32), np.array([10, 16, 13], np.float32)
        k1 = np.clip(y / 0.35, 0, 1); k2 = np.clip((y - 0.35) / 0.65, 0, 1)
        col = np.where(y < 0.35, top * (1 - k1) + mid * k1, mid * (1 - k2) + bot * k2)
        a[:] = col[:, None, :]
        yy, xx = np.mgrid[0:h, 0:W]
        mx, my, mr = 760, 520, 120
        dd = np.sqrt((xx - mx) ** 2 + (yy - my) ** 2)
        a += np.exp(-dd / 380)[..., None] * np.array([170, 36, 26], np.float32)
        disc = np.clip((mr - dd) / 2.5, 0, 1)[..., None]
        a = a * (1 - disc) + np.array([236, 82, 58], np.float32) * disc
        del yy, xx, dd
        far = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        del a
        ft = D5.smooth_mask(lambda d, s: [mossy_trunk(d, s, x, r.uniform(-300, 200), h - 480, r.uniform(16, 34), i, twist=20)
                                          for i, x in enumerate(np.linspace(20, 1060, 13) + r.uniform(-30, 30, 13))], (W, h))
        far.alpha_composite(dof(colorize(ft, (16, 22, 20)), 2))
        mt = D5.smooth_mask(lambda d, s: [mossy_trunk(d, s, x, r.uniform(-200, 300), h - 440, wd, 40 + i, twist=55)
                                          for i, (x, wd) in enumerate([(130, 70), (300, 54), (760, 60), (930, 80)])], (W, h))
        far.alpha_composite(inflate21(mt, (40, 52, 34), radius=24, rim=(255, 80, 56), rim_strength=0.7))
        bm = Image.new("RGBA", (W, h), (0, 0, 0, 0)); bd = ImageDraw.Draw(bm)
        for _ in range(260):                                            # beard moss hanging from branches
            x = r.uniform(40, 1040); y0 = r.uniform(1100, h - 900); L = r.uniform(60, 220)
            bd.line([(x, y0), (x + r.uniform(-10, 10), y0 + L)], fill=(118, 130, 106, int(r.uniform(60, 150))), width=int(r.uniform(2, 5)))
        far.alpha_composite(bm.filter(ImageFilter.GaussianBlur(1)))
        gd = ImageDraw.Draw(far)
        gd.rectangle([0, h - 520, W, h], fill=(12, 20, 14, 255))
        for y_ in range(h - 520, h, 4):
            u = (y_ - (h - 520)) / 520
            ww = 50 + 420 * u ** 1.2
            gd.line([(540 - ww, y_), (540 + ww, y_)], fill=(44, 34, 28, 255), width=4)
            gd.line([(540 - ww * 0.35, y_), (540 + ww * 0.35, y_)], fill=(56, 44, 36, 255), width=4)
        for _ in range(60):                                             # roots across the path
            y_ = r.uniform(h - 500, h); u = (y_ - (h - 520)) / 520; ww = 50 + 420 * u ** 1.2
            x0 = 540 + r.uniform(-1, 1) * ww
            gd.line([(x0, y_), (x0 + r.uniform(-1, 1) * 120 * u, y_ + r.uniform(-8, 8))], fill=(28, 22, 18, 255), width=max(2, int(10 * u)))
        mm = D5.smooth_mask(lambda d, s: [d.ellipse([(x - rr) * s, (yb - rr * 0.5) * s, (x + rr) * s, (yb + rr * 0.5) * s], fill=255)
                                          for x, yb, rr in [(60, h - 500, 120), (220, h - 480, 90), (880, h - 490, 110), (1040, h - 470, 130)]], (W, h))
        far.alpha_composite(inflate21(mm, (36, 58, 32), radius=30, rim=(255, 90, 60), rim_strength=0.6))
        self.far = far
        nt = D5.smooth_mask(lambda d, s: [mossy_trunk(d, s, x, -200, h + 100, wd, 90 + i, twist=40) for i, (x, wd) in enumerate([(-10, 210), (1100, 240)])], (W, h))
        near = inflate21(nt, (14, 20, 14), radius=40, rim=(255, 70, 50), rim_strength=0.8)
        self.near = near
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pm = D5.smooth_mask(lambda d, s: [self._pitcher(d, s, x, y_, sc) for x, y_, sc in [(90, 1700, 1.3), (210, 1840, 1.0), (980, 1760, 1.4), (860, 1880, 0.9)]], (W, H))
        pl.alpha_composite(inflate21(pm, (90, 40, 34), radius=18, rim=(255, 120, 80), rim_strength=0.8))
        ld = ImageDraw.Draw(pl)
        for x, y_, sc in [(90, 1700, 1.3), (210, 1840, 1.0), (980, 1760, 1.4), (860, 1880, 0.9)]:
            ld.ellipse([x - 34 * sc, y_ - 150 * sc, x + 34 * sc, y_ - 128 * sc], fill=(20, 8, 8, 255))     # the dark mouth of the pitcher
        self.plants = dof(pl, 5)

    @staticmethod
    def _pitcher(d, s, x, y, sc):
        """A Nepenthes pitcher plant: a tall cup with a lid, on a tendril."""
        d.ellipse([(x - 40 * sc) * s, (y - 150 * sc) * s, (x + 40 * sc) * s, (y + 10 * sc) * s], fill=255)
        d.polygon([((x - 36 * sc) * s, (y - 140 * sc) * s), ((x + 50 * sc) * s, (y - 196 * sc) * s), ((x + 36 * sc) * s, (y - 140 * sc) * s)], fill=255)
        d.line([(x * s, (y + 10 * sc) * s), ((x - 60 * sc) * s, (y + 90 * sc) * s)], fill=255, width=int(8 * sc * s))
        d.ellipse([(x - 160 * sc) * s, (y + 60 * sc) * s, (x - 20 * sc) * s, (y + 120 * sc) * s], fill=255)

    def frame(self, t, cam_y, mid=None, front=None, fog_k=0.6, plants=True):
        cam_y = int(max(0, min(HT_C - H, cam_y)))
        img = self.far.crop((0, cam_y, W, cam_y + H))
        fog(img, t, 0.45 * fog_k, 0, H, speed=10, col=(80, 74, 72), off=int(cam_y / 3))
        for fn in (mid or []):
            img = fn(img, t, cam_y) or img
        img.alpha_composite(self.near.crop((0, cam_y, W, cam_y + H)))
        if plants and cam_y > HT_C - H - 40:
            img.alpha_composite(self.plants, (0, HT_C - H - cam_y))
        fog(img, t, fog_k, 900, H + 200, speed=20, col=(120, 112, 108), off=200)
        for fn in (front or []):
            img = fn(img, t, cam_y) or img
        return img


_FT = None


def forest():
    global _FT
    if _FT is None:
        _FT = ForestTall()
    return _FT


# ============================================================ under the tea-weighing shed (POV)
class Shed:
    """Hiding under an old tea-weighing shed, looking out: a corrugated tin roof seen from below (ribs, rafters, nail
    holes leaking red moonlight), the fascia beam along the eave, two posts, a hanging dacing (steelyard) scale that
    swings, gunny sacks and a rattan basket in front, and outside: tea rows drowning in fog. The fingers and the face
    come in over/under the eave (EAVE_Y)."""
    EAVE_Y = 560

    def __init__(self):
        r = np.random.default_rng(31)
        out = to_img(vgrad((40, 14, 14), (26, 22, 22), (14, 18, 14), ym=0.35))
        top = lambda x: 900 - 30 * math.sin(x / 200)
        out.alpha_composite(tea_rows(top, H, 14, 1.07, (30, 44, 28), (8, 12, 10), rimc=(170, 50, 40), rim_a=110))
        oak = D5.smooth_mask(lambda d, s: [silver_oak(d, x * s, top(x) * s, hh * s, np.random.default_rng(i)) for i, (x, hh) in enumerate([(300, 300), (820, 260)])], (W, H))
        out.alpha_composite(dof(colorize(oak, (12, 16, 15)), 2))
        self.outside = out
        rf = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(rf)
        E = self.EAVE_Y
        d.rectangle([0, 0, W, E], fill=(30, 26, 24, 255))
        vx = 540
        for i in range(-12, 13):                                        # corrugation ribs converging toward the back
            xb = vx + i * 52; xt = vx + i * 30
            d.polygon([(xb - 13, E), (xb + 13, E), (xt + 8, 0), (xt - 8, 0)], fill=(44, 38, 34, 255) if i % 2 else (22, 18, 16, 255))
        for yb in (90, 250, 430):                                       # rafters
            d.rectangle([0, yb, W, yb + 34], fill=(56, 38, 26, 255)); d.line([(0, yb + 34), (W, yb + 34)], fill=(20, 12, 8, 255), width=4)
        self.holes = [(r.uniform(60, 1020), r.uniform(20, E - 40)) for _ in range(22)]
        d.rectangle([0, E - 26, W, E + 18], fill=(66, 44, 30, 255)); d.line([(0, E + 18), (W, E + 18)], fill=(20, 12, 8, 255), width=5)
        posts = D5.smooth_mask(lambda dd, s: [dd.rectangle([x0 * s, (E - 30) * s, x1 * s, H * s], fill=255) for x0, x1 in [(60, 140), (940, 1020)]], (W, H))
        rf.alpha_composite(inflate21(posts, (70, 48, 32), radius=18, rim=(255, 80, 56), rim_strength=0.8))
        self.roof = rf
        fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
        for y in range(1420, H, 4):
            k = (y - 1420) / (H - 1420)
            fd.line([(0, y), (W, y)], fill=(int(30 + 22 * k), int(24 + 16 * k), int(18 + 12 * k), 255), width=4)
        for _ in range(40):
            x, y = r.uniform(0, W), r.uniform(1440, H)
            fd.ellipse([x - 5, y - 3, x + 5, y + 3], fill=(70, 56, 42, 255))
        self.floor = fl
        sk = D5.smooth_mask(lambda dd, s: [dd.rounded_rectangle([(x - wd) * s, (y - hh) * s, (x + wd) * s, (y + hh) * s], int(60 * s), fill=255)
                                           for x, y, wd, hh in [(130, 1660, 190, 230), (330, 1780, 170, 200), (60, 1900, 220, 160)]], (W, H))
        sacks = inflate21(sk, (118, 98, 68), radius=40, rim=(255, 120, 80), rim_strength=0.7)
        sd = ImageDraw.Draw(sacks)
        for x, y, wd, hh in [(130, 1660, 190, 230), (330, 1780, 170, 200)]:
            for k in range(-wd + 30, wd - 20, 26):
                sd.line([(x + k, y - hh + 20), (x + k + 10, y - hh + 34)], fill=(70, 56, 40, 255), width=4)
            for j in range(0, 2 * hh, 16):
                sd.line([(x - wd + 20, y - hh + j), (x + wd - 20, y - hh + j)], fill=(100, 82, 58, 120), width=2)
        bk = D5.smooth_mask(lambda dd, s: dd.pieslice([760 * s, 1520 * s, 1160 * s, 2120 * s], 180, 360, fill=255) or dd.rectangle([780 * s, 1810 * s, 1140 * s, 1960 * s], fill=255), (W, H))
        bask = inflate21(bk, (110, 76, 44), radius=30, rim=(255, 120, 80), rim_strength=0.7)
        bd = ImageDraw.Draw(bask)
        for k in range(14):
            bd.line([(780 + k * 28, 1560), (780 + k * 28, 1960)], fill=(70, 46, 26, 200), width=4)
        for j in range(12):
            bd.line([(760, 1580 + j * 32), (1160, 1580 + j * 32)], fill=(140, 100, 60, 160), width=3)
        a_ = np.asarray(bask).copy(); a_[..., 3] = np.minimum(a_[..., 3], np.asarray(bk)); bask = Image.fromarray(a_, "RGBA")
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fr.alpha_composite(sacks); fr.alpha_composite(bask)
        self.front = dof(fr, 4)

    def frame(self, t, outside=None, under=None, front=None, flash=0.0, creak=0.0, holes=1.0):
        img = self.outside.copy()
        for fn in (outside or []):
            img = fn(img, t) or img
        fog(img, t, 0.75, 600, 1500, speed=20, col=(120, 112, 108))
        fog(img, t, 0.45, 900, 1500, speed=12, col=(90, 80, 78), off=300)
        for fn in (under or []):
            img = fn(img, t) or img
        dy = int(6 * creak * math.sin(t * 60))
        img.alpha_composite(self.roof, (0, dy))
        d = ImageDraw.Draw(img)
        for i, (x, y) in enumerate(self.holes):
            k = holes * (0.6 + 0.4 * math.sin(t * 2 + i))
            d.ellipse([x - 3, y - 3 + dy, x + 3, y + 3 + dy], fill=(255, 90, 60, int(255 * k)))
        img = glow_on(img, gsp(60, (255, 70, 50)), 540, 300 + dy, 0.12 * holes)
        img.alpha_composite(self.floor)
        sw = 0.18 * math.sin(t * 1.3) + 0.06 * creak * math.sin(t * 17)  # the dacing scale swings
        px, py = 760, 464 + dy
        bx, by = px + math.sin(sw) * 230, py + math.cos(sw) * 230
        d = ImageDraw.Draw(img)
        d.line([(px, py), (bx, by)], fill=(90, 80, 70, 255), width=4)
        ang = sw * 0.6
        x0, y0 = bx - 150 * math.cos(ang), by + 150 * math.sin(ang); x1, y1 = bx + 110 * math.cos(ang), by - 110 * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=(150, 120, 80, 255), width=10)
        d.line([(x0 + 10, y0), (x0 + 10, y0 + 60)], fill=(90, 80, 70, 255), width=3); d.rectangle([x0 - 10, y0 + 60, x0 + 30, y0 + 84], fill=(60, 56, 54, 255))
        d.line([(x1 - 20, y1), (x1 - 20, y1 + 40)], fill=(90, 80, 70, 255), width=3); d.ellipse([x1 - 36, y1 + 40, x1 - 4, y1 + 76], fill=(70, 66, 62, 255))
        img.alpha_composite(self.front)
        for fn in (front or []):
            img = fn(img, t) or img
        if flash > 0:
            img = to_img(to_arr(img) * (1 - flash) + np.array([255, 240, 230], np.float32) * flash)
        return img


_SH = None


def shed():
    global _SH
    if _SH is None:
        _SH = Shed()
    return _SH


def fingers(img, t, xs, curl, eave=560, sc=1.0, wiggle=0.0):
    """Long grey fingers curling down over the eave: one per x in xs, curl 0..1 (how far down). Tapered, three
    knuckles, dark nails; clipped so they only show below the roof edge."""
    if curl <= 0 or not xs:
        return img
    segs = []
    for i, x in enumerate(xs):
        L = (230 + 50 * ((i * 7) % 3)) * sc * curl
        wv = wiggle * 14 * math.sin(t * 6 + i * 1.7)
        bend = 0.35 + 0.15 * math.sin(i * 2.1)
        p0 = (x, eave - 40)
        p1 = (x + 6, eave + L * 0.4)
        p2 = (x + 20 + wv * 0.5 + bend * 30, eave + L * 0.75)
        p3 = (x + 50 + wv + bend * 70, eave + L)
        segs.append((p0, p1, p2, p3))

    def fm(d, s):
        for p0, p1, p2, p3 in segs:
            for (a_, b_), wd in (((p0, p1), 34), ((p1, p2), 28), ((p2, p3), 20)):
                d.line([(a_[0] * s, a_[1] * s), (b_[0] * s, b_[1] * s)], fill=255, width=int(wd * sc * s))
                d.ellipse([(b_[0] - wd * sc / 2) * s, (b_[1] - wd * sc / 2) * s, (b_[0] + wd * sc / 2) * s, (b_[1] + wd * sc / 2) * s], fill=255)
            d.ellipse([(p0[0] - 17 * sc) * s, (p0[1] - 17 * sc) * s, (p0[0] + 17 * sc) * s, (p0[1] + 17 * sc) * s], fill=255)
    m = D5.smooth_mask(fm, (W, H))
    mm = np.asarray(m).copy(); mm[:eave - 22] = 0
    lay = inflate21(Image.fromarray(mm), HT_SKIN, radius=12, rim=HT_RIM, rim_strength=1.0)
    d = ImageDraw.Draw(lay)
    for p0, p1, p2, p3 in segs:
        ang = math.atan2(p3[1] - p2[1], p3[0] - p2[0])
        tx, ty = p3[0] + math.cos(ang) * 12, p3[1] + math.sin(ang) * 12
        d.polygon([(p3[0] + math.cos(ang + 1.4) * 9, p3[1] + math.sin(ang + 1.4) * 9), (tx + math.cos(ang) * 16, ty + math.sin(ang) * 16),
                   (p3[0] + math.cos(ang - 1.4) * 9, p3[1] + math.sin(ang - 1.4) * 9)], fill=(28, 22, 20, 255))
        for q in (p1, p2):
            d.arc([q[0] - 12, q[1] - 6, q[0] + 12, q[1] + 6], 200, 340, fill=(96, 90, 84, 255), width=3)
    img.alpha_composite(lay)
    return img


def danial_hands(img, t, y=1880, grip=0.0, branch=None):
    """POV: Danial's own hands and hoodie sleeves at the bottom of frame. branch: None / 'whole' / 'snapped'."""
    def arms(d, s):
        for sg in (-1, 1):
            d.line([((540 + sg * 420) * s, (H + 80) * s), ((540 + sg * 190) * s, (y - 60) * s)], fill=255, width=int(150 * s))
    def hnd(d, s):
        for sg in (-1, 1):
            d.ellipse([(540 + sg * 170 - 70) * s, (y - 150) * s, (540 + sg * 170 + 70) * s, (y - 20) * s], fill=255)
    img.alpha_composite(inflate21(D5.smooth_mask(arms, (W, H)), HOOD, radius=40, rim=RIM, rim_strength=0.8))
    if branch:
        d = ImageDraw.Draw(img)
        if branch == "whole":
            d.line([(240, y - 60), (540, y - 110), (860, y - 70)], fill=(110, 84, 56, 255), width=26, joint="curve")
            d.line([(700, y - 90), (760, y - 170)], fill=(110, 84, 56, 255), width=12)
        else:
            d.line([(240, y - 60), (480, y - 150)], fill=(110, 84, 56, 255), width=26)
            d.line([(860, y - 70), (600, y - 160)], fill=(110, 84, 56, 255), width=26)
            for k in range(5):
                d.line([(486, y - 152), (486 + 30 + k * 6, y - 190 + k * 14)], fill=(220, 190, 140, 255), width=5)
                d.line([(594, y - 162), (594 - 30 - k * 6, y - 196 + k * 14)], fill=(220, 190, 140, 255), width=5)
    img.alpha_composite(inflate21(D5.smooth_mask(hnd, (W, H)), DSKIN, radius=24, rim=RIM, rim_strength=0.8))
    return img


# ============================================================ POV: looking down at your feet on the tea path
class Feet:
    """Looking straight down at the path: dirt with pebbles and fallen tea leaves between two hedges of tea, fog
    drifting across. A 2xH tall strip so the ground can scroll as Danial walks."""

    def __init__(self):
        r = np.random.default_rng(55)
        h2 = 2 * H
        a = np.zeros((h2, W, 3), np.float32) + np.array([46, 36, 28], np.float32)
        a += r.normal(0, 6, (h2 // 6 + 1, W // 6 + 1, 1)).repeat(6, 0).repeat(6, 1)[:h2, :W]
        img = to_img(a); d = ImageDraw.Draw(img)
        for _ in range(500):
            x, y = r.uniform(0, W), r.uniform(0, h2); rr = r.uniform(3, 12)
            d.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=(int(r.uniform(70, 110)),) * 2 + (int(r.uniform(56, 80)), 255))
        for _ in range(160):
            x, y = r.uniform(0, W), r.uniform(0, h2); a_ = r.uniform(0, 6.28)
            d.line([(x, y), (x + 22 * math.cos(a_), y + 22 * math.sin(a_))], fill=(40, 52, 30, 255), width=8)
        def bush(dd, s):
            for side in (0, 1):
                for _ in range(700):
                    y = r.uniform(-50, h2 + 50)
                    x = (r.uniform(-120, 230) if side == 0 else r.uniform(850, 1200)) + 40 * math.sin(y / 300 + side)
                    rr = r.uniform(18, 40)
                    dd.ellipse([(x - rr) * s, (y - rr * 0.6) * s, (x + rr) * s, (y + rr * 0.6) * s], fill=255)
        bm = D5.smooth_mask(bush, (W, h2))
        img.alpha_composite(inflate21(bm, (34, 52, 30), radius=30, rim=(255, 80, 56), rim_strength=0.8))
        bd = ImageDraw.Draw(img)
        r2 = np.random.default_rng(56)
        for _ in range(900):                                            # leaf highlights
            x, y = r2.uniform(0, W), r2.uniform(0, h2)
            if np.asarray(bm)[int(y), int(x)] > 200:
                bd.ellipse([x - 9, y - 5, x + 9, y + 5], fill=(54, 74, 40, 255))
        self.strip = img

    def frame(self, t, scroll, under=None, over=None, fog_k=0.7):
        y0 = int(max(0, min(H, H - scroll)))
        img = self.strip.crop((0, y0, W, y0 + H))
        for fn in (under or []):
            img = fn(img, t) or img
        fog(img, t, fog_k, 0, H, speed=30, col=(130, 124, 120))
        for fn in (over or []):
            img = fn(img, t) or img
        return img


_FE = None


def feet_pov():
    global _FE
    if _FE is None:
        _FE = Feet()
    return _FE


def own_feet(img, t, phase, y=1700):
    """Danial's white shoes seen from above (toes pointing up the path), stepping (phase 0..1); his track-pant legs
    come from the bottom edge and cover the heels."""
    def offs(sg):
        return 90 * math.sin(2 * math.pi * phase + (0 if sg < 0 else math.pi))
    def soles(d, s):
        for sg in (-1, 1):
            cx_, cy_ = 540 + sg * 100, y + offs(sg)
            d.rounded_rectangle([(cx_ - 62) * s, (cy_ - 166) * s, (cx_ + 62) * s, (cy_ + 80) * s], int(60 * s), fill=255)
    def shoes(d, s):
        for sg in (-1, 1):
            cx_, cy_ = 540 + sg * 100, y + offs(sg)
            d.rounded_rectangle([(cx_ - 54) * s, (cy_ - 156) * s, (cx_ + 54) * s, (cy_ + 70) * s], int(52 * s), fill=255)
    def legs(d, s):
        for sg in (-1, 1):
            cx_, cy_ = 540 + sg * 100, y + offs(sg)
            d.polygon(P_((cx_ - 66, cy_ - 10), (cx_ + 66, cy_ - 10), (cx_ + sg * 30 + 90, H + 40), (cx_ + sg * 30 - 90, H + 40), s=s), fill=255)
    img.alpha_composite(colorize(D5.smooth_mask(soles, (W, H)), (70, 70, 74)))
    img.alpha_composite(inflate21(D5.smooth_mask(shoes, (W, H)), SHOE, radius=26, rim=RIM, rim_strength=0.6))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):
        cx_, cy_ = 540 + sg * 100, y + offs(sg)
        d.chord([cx_ - 50, cy_ - 156, cx_ + 50, cy_ - 76], 180, 360, fill=(200, 200, 196, 255))
        for k in range(4):
            d.line([(cx_ - 22, cy_ - 70 + k * 20), (cx_ + 22, cy_ - 70 + k * 20)], fill=(60, 60, 64, 255), width=5)
    lg = inflate21(D5.smooth_mask(legs, (W, H)), PANTS, radius=34, rim=RIM, rim_strength=0.6)
    ld = ImageDraw.Draw(lg)
    for sg in (-1, 1):
        cx_, cy_ = 540 + sg * 100, y + offs(sg)
        ld.line([(cx_ + sg * 50, cy_ - 4), (cx_ + sg * 50 + sg * 30, H + 40)], fill=(200, 200, 196, 255), width=6)
    img.alpha_composite(lg)
    return img


_GF = {}


def giant_foot(lift=0.0, flip=False):
    """The Hantu Tinggi's foot from above: a long grey foot (narrow heel, wide ball), five long knobbly toes that curl
    like roots with dark claws, and the shaggy ankle rising toward the camera over the heel. Returns RGBA (700 x 1100),
    anchor = heel centre (350, 900)."""
    key = (round(lift, 1), flip)
    if key in _GF:
        return _GF[key]
    w, h = 700, 1100
    cx = 350
    r = np.random.default_rng(9)
    toes = []
    for k in range(5):
        bx = cx - 130 + k * 65
        L = [150, 210, 230, 210, 170][k]
        sp = (k - 2) * 0.16
        pts = [(bx, 470)]
        for j in range(1, 4):
            a_ = -math.pi / 2 + sp + 0.12 * j * (1 if k > 2 else -1 if k < 2 else 0.3)
            px, py = pts[-1]
            pts.append((px + math.cos(a_) * L / 3, py + math.sin(a_) * L / 3))
        toes.append(pts)

    def sole(d, s):
        d.polygon(P_((cx - 100, 940), (cx + 100, 940), (cx + 170, 620), (cx + 160, 470), (cx - 160, 470), (cx - 170, 620), s=s), fill=255)
        d.ellipse([(cx - 110) * s, 860 * s, (cx + 110) * s, 1000 * s], fill=255)
        d.ellipse([(cx - 175) * s, 420 * s, (cx + 175) * s, 560 * s], fill=255)
        for k, pts in enumerate(toes):
            wd = [52, 46, 44, 42, 40][k]
            d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(wd * s), joint="curve")
            for x, y in pts[1:]:
                d.ellipse([(x - wd * 0.58) * s, (y - wd * 0.5) * s, (x + wd * 0.58) * s, (y + wd * 0.5) * s], fill=255)

    def ankle(d, s):
        pts = []
        for i in range(36):
            a_ = i / 36 * 2 * math.pi
            rr = (150 if i % 2 else 120) * r.uniform(0.9, 1.1)
            pts.append(((cx + math.cos(a_) * rr * 1.05) * s, (840 + math.sin(a_) * rr * 0.95) * s))
        d.polygon(pts, fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(sole, (w, h), HT_LEG, 60, rim=HT_RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    for k, pts in enumerate(toes):
        (x2, y2), (x3, y3) = pts[-2], pts[-1]
        ang = math.atan2(y3 - y2, x3 - x2)
        d.polygon([(x3 + math.cos(ang + 1.5) * 16, y3 + math.sin(ang + 1.5) * 16), (x3 + math.cos(ang) * 52, y3 + math.sin(ang) * 52),
                   (x3 + math.cos(ang - 1.5) * 16, y3 + math.sin(ang - 1.5) * 16)], fill=(24, 18, 18, 255))
        for x, y in pts[1:3]:
            d.arc([x - 20, y - 8, x + 20, y + 8], 200, 340, fill=(84, 80, 74, 255), width=4)
    for _ in range(30):                                                 # bark-like creases on the sole
        x, y = r.uniform(cx - 130, cx + 130), r.uniform(520, 900)
        d.line([(x, y), (x + r.uniform(-6, 6), y + r.uniform(20, 60))], fill=(96, 92, 86, 255), width=3)
    an = shade(ankle, (w, h), HT_BODY, 60, rim=HT_RIM, rim_strength=1.0)
    ad = ImageDraw.Draw(an)
    for _ in range(90):
        a_ = r.uniform(0, 2 * math.pi); rr = r.uniform(20, 140)
        x, y = cx + math.cos(a_) * rr, 840 + math.sin(a_) * rr * 0.9
        ad.line([(x, y), (x + math.cos(a_) * 30, y + math.sin(a_) * 30)], fill=(84, 78, 74, 255) if _ % 2 else (12, 10, 10, 255), width=3)
    an = an.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(an)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    _GF[key] = img
    return img


def put_gfoot(img, x, y, sc, lift=0.0, flip=False, shadow=True):
    """lift 0 = planted; 1 = raised toward the camera (bigger, blurred, with a ground shadow under it)."""
    g = giant_foot(0, flip)
    s2 = sc * (1 + 0.45 * lift)
    gg = g.resize((int(g.width * s2), int(g.height * s2)), Image.LANCZOS)
    if lift > 0.05:
        gg = gg.filter(ImageFilter.GaussianBlur(10 * lift))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([x - 200 * sc, y - 520 * sc, x + 200 * sc, y + 80 * sc], fill=(0, 0, 0, int(170 * (1 - 0.5 * lift))))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    img.alpha_composite(gg, (int(x - 350 * s2), int(y - 900 * s2)))
    return img


# ============================================================ Atuk's kampung house (interior)
class House:
    """A wooden kampung house at night: vertical plank walls, a wooden window with louvred shutters open on the hills,
    a hanging kerosene lamp, a calendar, a woven mengkuang mat on the floor. outside_win fns draw into the window view
    (W x H canvas, the window is self.win)."""

    def __init__(self):
        r = np.random.default_rng(41)
        a = np.zeros((H, W, 3), np.float32) + np.array([78, 52, 34], np.float32)
        for x in range(0, W, 92):                                       # planks
            a[:, x:x + 4] *= 0.4
            a[:, x + 4:x + 92] *= r.uniform(0.85, 1.1)
        a *= (0.92 + 0.08 * np.sin(np.arange(W) / 7.0))[None, :, None]
        self.wall = a
        self.win = (110, 380, 560, 1040)
        x0, y0, x1, y1 = self.win
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        d.rectangle([x0 - 34, y0 - 34, x1 + 34, y1 + 34], fill=(60, 38, 24, 255))
        fr.paste((0, 0, 0, 0), (x0, y0, x1, y1))
        d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=(60, 38, 24, 255), width=14)
        d.line([(x0, y0 + (y1 - y0) * 0.55), (x1, y0 + (y1 - y0) * 0.55)], fill=(60, 38, 24, 255), width=12)
        for k in range(14):                                             # the louvred shutter, swung open to the right
            yy = y0 + 20 + k * 46
            d.polygon([(x1 + 34, yy), (x1 + 200, yy - 10), (x1 + 200, yy + 22), (x1 + 34, yy + 30)], fill=(84, 56, 34, 255) if k % 2 else (66, 44, 28, 255))
        d.rectangle([x1 + 196, y0 - 20, x1 + 214, y1 + 20], fill=(54, 34, 22, 255))
        d.rectangle([x0 - 60, y1 + 34, x1 + 60, y1 + 60], fill=(70, 46, 30, 255))
        cal = (760, 330, 940, 560)
        d.rectangle(cal, fill=(220, 214, 200, 255)); d.rectangle([cal[0], cal[1], cal[2], cal[1] + 60], fill=(170, 40, 40, 255))
        for j in range(5):
            for i in range(6):
                d.rectangle([cal[0] + 14 + i * 27, cal[1] + 78 + j * 30, cal[0] + 30 + i * 27, cal[1] + 92 + j * 30], fill=(90, 86, 80, 255))
        self.frame_ = fr
        m = weave(W, 560, cell=26, seed=4)
        mat = np.zeros((H, W, 4), np.float32)
        mat[H - 560:, :, :3] = (np.array([150, 120, 80], np.float32)[None, None] * m[..., None])
        mat[H - 560:, :, 3] = 255
        self.mat = Image.fromarray(np.clip(mat, 0, 255).astype(np.uint8), "RGBA")
        self.lamp = (720, 640)

    def frame(self, t, behind=None, front=None, outside_win=None, warm=1.0, morning=0.0, lamp=1.0):
        x0, y0, x1, y1 = self.win
        flick = 0.9 + 0.1 * math.sin(t * 13) * math.sin(t * 5.3)
        lm = light_map(W, H, self.lamp[0], self.lamp[1], 700, amb=0.25 + 0.5 * morning)
        a = self.wall * (lm * (lamp * flick * 0.9 + 0.3 * morning) + 0.1)[..., None]
        if morning > 0:
            a = a * (1 - 0.3 * morning) + a * np.array([0.8, 0.9, 1.05], np.float32) * 0.3 * morning
        img = to_img(a)
        ov = Image.new("RGBA", (W, H), (10, 10, 14, 255))
        for fn in (outside_win or []):
            ov = fn(ov, t) or ov
        img.paste(ov.crop((x0, y0, x1, y1)), (x0, y0))
        img.alpha_composite(self.frame_)
        mt = to_arr(self.mat) * (0.35 + 0.55 * (lamp * flick + morning))
        mimg = to_img(mt); mimg.putalpha(self.mat.split()[3])
        img.alpha_composite(mimg)
        for fn in (behind or []):
            img = fn(img, t) or img
        d = ImageDraw.Draw(img)
        lx, ly = self.lamp
        d.line([(lx, 0), (lx, ly - 90)], fill=(40, 30, 24, 255), width=4)
        d.polygon([(lx - 40, ly - 90), (lx + 40, ly - 90), (lx + 30, ly - 70), (lx - 30, ly - 70)], fill=(120, 100, 60, 255))
        d.ellipse([lx - 46, ly - 76, lx + 46, ly + 40], fill=(230, 220, 190, int(120 + 100 * lamp)))
        d.ellipse([lx - 40, ly + 24, lx + 40, ly + 70], fill=(150, 120, 60, 255))
        if lamp > 0:
            d.ellipse([lx - 9, ly - 30, lx + 9, ly + 4], fill=(255, 220, 150, 255))
            img = glow_on(img, gsp(260, (255, 170, 80)), lx, ly - 10, 0.55 * lamp * flick)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_HS = None


def house():
    global _HS
    if _HS is None:
        _HS = House()
    return _HS
