"""Ep27 Indonesia / Genderuwo - art: the world, the people and the genderuwo (2.1D flat21 style).
New world: Central Java at three in the morning - an abandoned Dutch-era sugar factory (pabrik gula, "PG SEKARWANGI 1891",
fictional) of soot-dark red brick with tall arched windows, a rusted corrugated roof full of holes and a giant tapering
brick chimney with iron bands; the huge gayam tree beside it (buttress roots, a dense black-olive crown); old narrow-gauge
lori cane rails curving into the yard past a rusted cane wagon; a sodium lamp at the broken iron gate; sugarcane and
coconut palms under a low smoky-orange moon. Inside the factory: the brick furnace vault seen from inside (an arched
mouth onto the red yard, ash and pebbles on the floor). The village gate (a white-and-red concrete gapura, DESA
KARANGSARI) with the little langgar mosque and its hanging bedug drum; Bima's plank room with a barred window and an
oil lamp. Hero: Bima (red-black flannel over a black tee, grey cargo pants). Mbah Kung (black peci, white koko shirt,
checked sarung, an oil lantern). Little sister Sari asleep under a batik blanket. The Genderuwo: a hunched, three-metre,
shaggy dark-brown giant with arms to the ground, a small head sunk into its shoulders and glowing red eyes (no gore)."""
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



KR_FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def kfont(size):
    return ImageFont.truetype(KR_FONT, int(size), index=1)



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


def rglow(img, x, y, R, col, k):
    R = int(R)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / R, 0, 1) ** 2 * k
    lay = np.zeros((2 * R + 1, 2 * R + 1, 4), np.float32); lay[..., :3] = col; lay[..., 3] = a * 255
    img.alpha_composite(Image.fromarray(np.clip(lay, 0, 255).astype(np.uint8), "RGBA"), (int(x - R), int(y - R)))
    return img


# ============================================================ flag + UI
_FLAG = None


def flag_base():
    """Indonesia (Sang Saka Merah-Putih): red over white, 2:3."""
    global _FLAG
    if _FLAG is None:
        im = Image.new("RGBA", (300, 200), (250, 250, 248, 255))
        ImageDraw.Draw(im).rectangle([0, 0, 300, 100], fill=(206, 17, 38, 255))
        _FLAG = im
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
    ImageDraw.Draw(im2).line([(4, 0), (4, h + 20)], fill=(120, 110, 100, 255), width=5)
    sc = width / im2.width
    return im2.resize((width, int(im2.height * sc)), Image.LANCZOS)


def put_header(out, hdr, t, flag=True):
    for im, (x, y), al in header_layers(hdr, t):
        if al > 0.01:
            out.alpha_composite(with_alpha(im, al), (int(x), int(y)))
    if flag:
        fw = flag_wave(t, 170)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))


def pebble_icon(d, x, y, r, col):
    d.polygon([(x - r, y + r * 0.2), (x - r * 0.6, y - r * 0.7), (x + r * 0.3, y - r * 0.9), (x + r, y - r * 0.1),
               (x + r * 0.7, y + r * 0.7), (x - r * 0.3, y + r * 0.8)], fill=col)


def tick_ui(km, stones, t, k=1.0, danger=False, clock="03:04"):
    """Left: a walking figure + HOME / n.n KM. Middle: the time. Right: STONES + five pebble marks (lit = stones thrown)."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24); f3 = font(INTER_SB, 30)
    w, h = 860, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2)
    red = danger or stones >= 3
    oc = (255, 60, 40) if red else (226, 214, 200)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(195 * k)), outline=oc + (int(220 * k),), width=3)
    x, y = 56, 56
    ph = math.sin(t * 7)
    for a_, b_, wd in (((x, y - 20), (x, y + 6), 8), ((x, y + 6), (x - 10 * ph, y + 32), 7), ((x, y + 6), (x + 10 * ph, y + 32), 7), ((x, y - 14), (x + 12 * ph, y + 4), 6)):
        d.line([a_, b_], fill=(246, 240, 226, A), width=wd)
    d.ellipse([x - 9, y - 38, x + 9, y - 20], fill=(246, 240, 226, A))
    d.text((104, 32), "HOME", font=f2, fill=(226, 214, 200, A), anchor="lm")
    vc = ((255, 70, 55) if (danger and blink) else (250, 242, 230)) + (A,)
    d.text((104, 76), f"{max(0.0, km):.1f} KM", font=f1, fill=vc, anchor="lm")
    d.line([(318, 22), (318, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((340, 32), "TIME", font=f2, fill=(226, 214, 200, A), anchor="lm")
    d.text((340, 76), clock, font=f1, fill=(250, 242, 230, A), anchor="lm")
    d.line([(500, 22), (500, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((524, 32), "STONES", font=f2, fill=(226, 214, 200, A), anchor="lm")
    for i in range(5):
        on = i < stones
        c = ((255, 90, 60) if red else (230, 200, 150)) if on else (80, 72, 70)
        pebble_icon(d, 540 + i * 34, 78, 12, c + (A,))
    lc = ((255, 70, 55) if blink else (255, 150, 130)) if red else (250, 242, 230)
    d.text((714, 74), f"{stones}" if stones < 9 else "!!", font=f3, fill=lc + (A,), anchor="lm")
    if stones >= 5:
        d.text((754, 74), "+", font=f3, fill=lc + (A,), anchor="lm")
    return im


def put_ui(out, km, stones, t, k=1.0, y=200, danger=False, clock="03:04"):
    if k <= 0.01:
        return
    ui = tick_ui(km, stones, t, k, danger, clock)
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


def red_eye(img, x, y, k, sc=1.0):
    """A glowing red genderuwo eye: a hot core with a wide red bloom."""
    if k <= 0:
        return img
    rglow(img, x, y, 46 * sc, (255, 40, 20), 0.7 * k)
    r = 9 * sc
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 60, 30, int(255 * min(1, k))))
    d.ellipse([x - r * 0.4, y - r * 0.35, x + r * 0.4, y + r * 0.35], fill=(255, 220, 170, int(255 * min(1, k))))
    return img


def pebbles_fall(img, t, events, x0=0, y_ground=1700, sc=1.0):
    """events: list of (t_hit, x, y_ground). Each pebble drops from above and bounces once, with a dust puff."""
    d = ImageDraw.Draw(img)
    for th, x, yg in events:
        u = t - th
        if -0.35 < u < 0:
            y = yg - (-u / 0.35) ** 2 * (yg + 200)
            pebble_icon(d, x - x0, y, 11 * sc, (150, 130, 110, 255))
        elif 0 <= u < 0.7:
            by = yg - 60 * sc * math.sin(math.pi * min(1, u / 0.35)) if u < 0.35 else yg
            bx = x + 70 * sc * min(1, u / 0.35)
            pebble_icon(d, bx - x0, by, 11 * sc, (150, 130, 110, 255))
            if u < 0.4:
                k = 1 - u / 0.4
                for j in range(6):
                    a = math.pi * (0.1 + 0.8 * j / 5)
                    rr = 50 * sc * (1 - k + 0.3)
                    d.ellipse([x - x0 + math.cos(a) * rr - 6, yg - math.sin(a) * rr * 0.6 - 6, x - x0 + math.cos(a) * rr + 6, yg - math.sin(a) * rr * 0.6 + 6], fill=(170, 140, 110, int(160 * k)))
        elif u >= 0.7:
            pebble_icon(d, x + 70 * sc - x0, yg, 11 * sc, (120, 104, 90, 255))
    return img


# ============================================================ colours
SKIN = (176, 122, 84)           # Bima
FLAN = (150, 30, 34)            # red flannel
FLAN2 = (28, 18, 20)            # black checks
TEE = (24, 22, 24)
PANTS = (92, 92, 84)            # grey cargo pants
HAIR = (14, 10, 10)
SHOE = (40, 38, 40)
RIM = (255, 80, 40)             # smoky orange-red moon edge light
WARM = (255, 190, 110)          # lamp light
MSKIN = (150, 104, 74)          # Mbah
KOKO = (226, 220, 204)          # white koko shirt
SARUNG = (70, 86, 60)           # green-brown checked sarung
FUR = (54, 36, 28)              # genderuwo fur
FUR2 = (30, 20, 16)
BRICK = (112, 46, 34)
BRICK2 = (78, 30, 24)


# ============================================================ Bima
_BM = {}


def bima(pose="stand", gasp=0.0, phase=0.0, back=True, phone=False):
    """Bima: short black hair, a red-and-black flannel shirt open over a black tee, grey cargo pants, dark sneakers.
    pose: stand / walk / run / crouch / throw. back = seen from behind. phone = a lit phone in his right hand.
    Returns (RGBA, feet_x, feet_y)."""
    q = (pose, round(gasp, 1), round(phase * 12) % 12, back, phone)
    if q in _BM:
        return _BM[q]
    w, h = 700, 1000
    cx = 300
    ph = 2 * math.pi * q[2] / 12
    mv = pose in ("run", "walk")
    amp = 110 if pose == "run" else 46
    sw = math.sin(ph) if mv else 0.0
    crouch = pose == "crouch"
    hy, by = (430, 510) if crouch else (150, 236)
    bob = -(12 if pose == "run" else 5) * abs(math.sin(ph)) if mv else 0

    def legs(d, s):
        if crouch:
            for sg in (-1, 1):
                d.line([((cx + sg * 50) * s, 720 * s), ((cx + sg * 96) * s, 600 * s), ((cx + sg * 70) * s, 880 * s)], fill=255, width=int(66 * s), joint="curve")
            return
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.line([((cx + sg * 38) * s, (600 + bob) * s), ((cx + sg * 46) * s, (740 - up * .7 + bob) * s), ((cx + sg * 38) * s, (880 - up + bob) * s)],
                   fill=255, width=int(60 * s), joint="curve")

    def feet(d, s):
        for sg in (-1, 1):
            if crouch:
                y = 890; x = cx + sg * 76
            else:
                y = 890 - max(0, sg * sw) * (amp if mv else 0) + bob; x = cx + sg * 40
            d.rounded_rectangle([(x - 44) * s, (y - 18) * s, (x + 46) * s, (y + 16) * s], int(14 * s), fill=255)

    def body(d, s):
        if crouch:
            d.polygon(P_((cx - 104, by), (cx + 104, by), (cx + 120, 770), (cx - 120, 770), s=s), fill=255)
            return
        d.polygon(P_((cx - 104, by + bob), (cx + 104, by + bob), (cx + 116, 640 + bob), (cx - 116, 640 + bob), s=s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 98, by + 30 + bob
        if crouch:
            arms[sg] = ((sx, sy), (cx + sg * 130, sy + 150), (cx + sg * 30, sy + 130))
        elif pose == "run":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 50, sy + 110 + a * 30), (sx + sg * 28, sy + 150 - a * 90))
        elif pose == "walk":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 28, sy + 140), (sx + sg * 22 + a * 30, sy + 268))
        elif pose == "throw" and sg == 1:
            arms[sg] = ((sx, sy), (sx + 110, sy - 60), (sx + 170, sy - 190))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 24, sy + 140), (sx + sg * 20, sy + 270))
        if phone and sg == 1 and pose in ("stand", "walk", "crouch"):
            arms[sg] = ((sx, sy), (sx + 30, sy + 150), (cx + 60, hy + 150 if not crouch else hy + 120))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(56 * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 21) * s, (y - 20) * s, (x + 21) * s, (y + 21) * s], fill=255)

    def head(d, s):
        d.rectangle([(cx - 22) * s, (hy + 50 + bob) * s, (cx + 22) * s, (by + 10 + bob) * s], fill=255)
        d.ellipse([(cx - 54) * s, (hy - 72 + bob) * s, (cx + 54) * s, (hy + 72 + bob) * s], fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 54 - 11) * s, (hy - 4 + bob) * s, (cx + sg * 54 + 11) * s, (hy + 26 + bob) * s], fill=255)

    def hairm(d, s):
        if back:
            d.ellipse([(cx - 60) * s, (hy - 84 + bob) * s, (cx + 60) * s, (hy + 40 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 60) * s, (hy - 86 + bob) * s, (cx + 60) * s, (hy + 16 + bob) * s], 180, 360, fill=255)
            d.polygon(P_((cx - 60, hy - 34 + bob), (cx - 20, hy - 6 + bob), (cx + 10, hy - 22 + bob), (cx + 40, hy - 2 + bob), (cx + 60, hy - 30 + bob), (cx + 60, hy - 50 + bob), (cx - 60, hy - 50 + bob), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legs, (w, h), PANTS, 22, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not crouch:                                                      # cargo pockets
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.rounded_rectangle([cx + sg * 52 - 20, 700 - up * .4 + bob, cx + sg * 52 + 20, 760 - up * .4 + bob], 6, fill=(70, 70, 64, 255))
    img.alpha_composite(shade(feet, (w, h), SHOE, 10, rim=RIM))
    bd = shade(body, (w, h), FLAN, 50, rim=RIM, rim_strength=1.0)
    m_ = bd.split()[3]
    dd = ImageDraw.Draw(bd)
    y0 = by + bob if not crouch else by
    for k in range(-6, 7):                                              # flannel checks
        dd.line([(cx + k * 34, y0), (cx + k * 34, 800)], fill=FLAN2 + (255,), width=9)
    for k in range(0, 16):
        dd.line([(cx - 140, y0 + 20 + k * 34), (cx + 140, y0 + 20 + k * 34)], fill=FLAN2 + (255,), width=7)
    if not back:
        dd.polygon([(cx - 46, y0), (cx + 46, y0), (cx + 40, (640 if not crouch else 770) + bob), (cx - 40, (640 if not crouch else 770) + bob)], fill=TEE + (255,))
    bd.putalpha(m_)
    img.alpha_composite(bd)
    ar = shade(armf, (w, h), FLAN, 24, rim=RIM, rim_strength=1.0)
    m_ = ar.split()[3]; da = ImageDraw.Draw(ar)
    for k in range(0, 30):
        da.line([(0, 140 + k * 30), (w, 140 + k * 30 + 40)], fill=FLAN2 + (255,), width=6)
    ar.putalpha(m_)
    img.alpha_composite(ar)
    img.alpha_composite(shade(head, (w, h), SKIN, 26, rim=RIM))
    img.alpha_composite(shade(hairm, (w, h), HAIR, 14, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        for sg in (-1, 1):
            ex_, ey_ = cx + sg * 22, hy + 10 + bob
            r_ = 10 + 5 * max(0, gasp)
            d.ellipse([ex_ - r_, ey_ - r_ * .7, ex_ + r_, ey_ + r_ * .7], fill=(240, 234, 226, 255))
            d.ellipse([ex_ - 5, ey_ - 5, ex_ + 5, ey_ + 4], fill=(15, 10, 10, 255))
            d.line([(ex_ - 15, ey_ - 20 - 6 * gasp), (ex_ + 15, ey_ - 18 - 3 * sg - 6 * gasp)], fill=(14, 10, 10, 255), width=6)
        if gasp > 0.3:
            d.ellipse([cx - 11, hy + 40 + bob, cx + 11, hy + 40 + 24 * gasp + bob], fill=(50, 16, 16, 255))
        else:
            d.line([(cx - 11, hy + 46 + bob), (cx + 11, hy + 46 + bob)], fill=(100, 50, 40, 255), width=4)
    img.alpha_composite(shade(hands, (w, h), SKIN, 10, rim=RIM))
    if phone:
        x, y = arms[1][2]
        ImageDraw.Draw(img).rounded_rectangle([x - 8, y - 62, x + 22, y + 8], 6, fill=(200, 220, 255, 255) if not back else (20, 20, 24, 255), outline=(60, 60, 70, 255), width=3)
        img = rglow(img, x + 6, y - 30, 120, (160, 200, 255), 0.35)
    if pose == "throw":
        x, y = arms[1][2]
        pebble_icon(ImageDraw.Draw(img), x, y - 10, 14, (150, 130, 110, 255))
    out = (img, cx, 900)
    _BM[q] = out
    return out


def put_bima(img, x, y, sc, pose="stand", alpha=1.0, flip=False, **kw):
    spr, fx, fy = bima(pose, **kw)
    if flip:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT); fx = spr.width - fx
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ Mbah Kung
_MB = None


def mbah():
    """Grandpa: thin, black velvet peci, grey stubble beard, white koko shirt, green-brown checked sarung, sandals,
    an oil lantern (ublik) held up in his right hand. Front view. Returns (RGBA, fx, fy, lamp_xy)."""
    global _MB
    if _MB is not None:
        return _MB
    w, h = 600, 1000
    cx, hy, by = 280, 170, 250

    def body(d, s):
        d.polygon(P_((cx - 92, by), (cx + 92, by), (cx + 100, 560), (cx - 100, 560), s=s), fill=255)

    def sarung(d, s):
        d.polygon(P_((cx - 100, 540), (cx + 100, 540), (cx + 112, 880), (cx - 112, 880), s=s), fill=255)

    def legs(d, s):
        for sg in (-1, 1):
            d.rectangle([(cx + sg * 40 - 20) * s, 870 * s, (cx + sg * 40 + 20) * s, 900 * s], fill=255)
            d.rounded_rectangle([(cx + sg * 44 - 34) * s, 892 * s, (cx + sg * 44 + 34) * s, 912 * s], int(8 * s), fill=255)
    arms = {-1: ((cx - 90, by + 30), (cx - 112, by + 160), (cx - 100, by + 290)), 1: ((cx + 90, by + 30), (cx + 170, by + 140), (cx + 200, by + 40))}

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(44 * s), joint="curve")

    def head(d, s):
        d.rectangle([(cx - 18) * s, (hy + 40) * s, (cx + 18) * s, (by + 6) * s], fill=255)
        d.ellipse([(cx - 50) * s, (hy - 66) * s, (cx + 50) * s, (hy + 66) * s], fill=255)
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 17) * s, (y - 17) * s, (x + 17) * s, (y + 17) * s], fill=255)

    def peci(d, s):
        d.rounded_rectangle([(cx - 50) * s, (hy - 104) * s, (cx + 50) * s, (hy - 40) * s], int(10 * s), fill=255)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legs, (w, h), (60, 40, 30), 8, rim=WARM))
    sr = shade(sarung, (w, h), SARUNG, 30, rim=WARM, rim_strength=0.8)
    m_ = sr.split()[3]; ds = ImageDraw.Draw(sr)
    for k in range(-5, 6):
        ds.line([(cx + k * 26, 540), (cx + k * 28, 880)], fill=(40, 50, 34, 255), width=6)
    for k in range(10):
        ds.line([(cx - 120, 560 + k * 32), (cx + 120, 560 + k * 32)], fill=(110, 70, 40, 255), width=4)
    sr.putalpha(m_); img.alpha_composite(sr)
    img.alpha_composite(shade(body, (w, h), KOKO, 40, rim=WARM, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    d.line([(cx, by + 10), (cx, by + 160)], fill=(170, 160, 140, 255), width=3)
    for k in range(4):
        d.ellipse([cx - 5, by + 30 + k * 34, cx + 5, by + 40 + k * 34], fill=(120, 110, 96, 255))
    img.alpha_composite(shade(armf, (w, h), KOKO, 20, rim=WARM, rim_strength=0.8))
    img.alpha_composite(shade(head, (w, h), MSKIN, 24, rim=WARM))
    img.alpha_composite(shade(peci, (w, h), (16, 14, 16), 12, rim=WARM, rim_strength=0.6))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):                                                  # kind tired eyes, grey brows
        d.arc([cx + sg * 22 - 12, hy - 4, cx + sg * 22 + 12, hy + 12], 200, 340, fill=(20, 12, 10, 255), width=5)
        d.line([(cx + sg * 22 - 14, hy - 18), (cx + sg * 22 + 14, hy - 20)], fill=(200, 196, 190, 255), width=6)
    for k in range(40):                                                 # grey stubble
        a = math.pi * (0.1 + 0.8 * k / 39)
        d.ellipse([cx + math.cos(a) * 40 - 2, hy + 20 + math.sin(a) * 40 - 2, cx + math.cos(a) * 40 + 2, hy + 20 + math.sin(a) * 40 + 2], fill=(210, 206, 200, 255))
    d.line([(cx - 14, hy + 36), (cx + 14, hy + 36)], fill=(90, 50, 40, 255), width=4)
    lx, ly = arms[1][2]                                                 # the lantern
    d.line([(lx, ly), (lx, ly - 40)], fill=(60, 60, 60, 255), width=3)
    d.rounded_rectangle([lx - 26, ly - 10, lx + 26, ly + 70], 8, outline=(80, 70, 50, 255), width=5, fill=(255, 200, 120, 200))
    d.polygon([(lx, ly + 8), (lx - 9, ly + 40), (lx + 9, ly + 40)], fill=(255, 250, 220, 255))
    img = rglow(img, lx, ly + 30, 160, (255, 180, 90), 0.5)
    _MB = (img, cx, 905, (lx, ly + 30))
    return _MB


def put_mbah(img, x, y, sc, alpha=1.0):
    spr, fx, fy, _ = mbah()
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ the Genderuwo
_GD = {}


def genderuwo(pose="stand", phase=0.0, eyes=1.0):
    """Hunched three-metre giant covered in shaggy dark-brown hair: thick legs, a barrel body, huge shoulders, arms that
    hang to the ground with big hairy hands and dark nails, a small head sunk between the shoulders, glowing red eyes.
    pose: stand / stride / reach (right arm forward). Canvas 1200x1800, feet at (600, 1740)."""
    q = (pose, round(phase * 8) % 8, round(eyes, 1))
    if q in _GD:
        return _GD[q]
    w, h = 1200, 1800
    cx = 600
    rnd = np.random.default_rng(27 + q[1])
    ph = 2 * math.pi * q[1] / 8
    sw = math.sin(ph) if pose == "stride" else 0.0

    def shag(d, pts, s, amp=26, n=10):
        """A polygon outline made shaggy: every edge becomes a zig-zag of hair tufts."""
        out = []
        for i in range(len(pts)):
            out += zig(pts[i], pts[(i + 1) % len(pts)], n, amp, rnd, side=1)
        d.polygon(P_(*out, s=s), fill=255)

    def body(d, s):
        for sg in (-1, 1):                                              # legs
            up = max(0, sg * sw) * 90
            shag(d, [(cx + sg * 60, 1100), (cx + sg * 250, 1120), (cx + sg * 230 + sg * 30 * sw, 1700 - up), (cx + sg * 90 + sg * 30 * sw, 1720 - up)], s, 22, 8)
        shag(d, [(cx - 330, 520), (cx - 150, 400), (cx + 150, 400), (cx + 330, 520), (cx + 300, 1000), (cx + 230, 1180), (cx - 230, 1180), (cx - 300, 1000)], s, 30, 10)
        shag(d, [(cx - 130, 280), (cx + 130, 280), (cx + 160, 470), (cx - 160, 470)], s, 22, 6)      # neck / head mass

    def arms(d, s):
        for sg in (-1, 1):
            a = -sg * sw
            if pose == "reach" and sg == 1:
                pts = [(cx + 270, 520), (cx + 380, 560), (cx + 560, 900), (cx + 520, 960), (cx + 300, 720)]
            else:
                hx = cx + sg * (420 + 30 * a)
                pts = [(cx + sg * 260, 480), (cx + sg * 390, 540), (hx + sg * 50, 1350 + 40 * a), (hx - sg * 60, 1360 + 40 * a), (cx + sg * 270, 760)]
            shag(d, pts, s, 24, 8)

    def handm(d, s):
        for sg in (-1, 1):
            a = -sg * sw
            if pose == "reach" and sg == 1:
                x, y = cx + 560, 960
            else:
                x, y = cx + sg * (420 + 30 * a), 1400 + 40 * a
            d.ellipse([(x - 80) * s, (y - 70) * s, (x + 80) * s, (y + 60) * s], fill=255)
            for k in range(4):
                fx = x - 60 + k * 40
                d.line([(fx * s, (y + 20) * s), ((fx + sg * 6) * s, (y + 120 + (10 if k in (1, 2) else 0)) * s)], fill=255, width=int(30 * s))

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(arms, (w, h), FUR2, 40, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(body, (w, h), FUR, 90, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(handm, (w, h), FUR2, 24, rim=RIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    for k in range(220):                                                # hair strands
        x = rnd.uniform(cx - 300, cx + 300); y = rnd.uniform(420, 1150)
        if img.getpixel((int(x), int(y)))[3] < 200:
            continue
        ln = rnd.uniform(30, 70)
        c = (84, 58, 44, 255) if rnd.random() < 0.5 else (22, 14, 12, 255)
        d.line([(x, y), (x + rnd.uniform(-10, 10), y + ln)], fill=c, width=3)
    for sg in (-1, 1):                                                  # nails
        a = -sg * sw
        if pose == "reach" and sg == 1:
            x, y = cx + 560, 960
        else:
            x, y = cx + sg * (420 + 30 * a), 1400 + 40 * a
        for k in range(4):
            fx = x - 60 + k * 40 + sg * 6
            fy = y + 120 + (10 if k in (1, 2) else 0)
            d.polygon([(fx - 10, fy), (fx + 10, fy), (fx, fy + 34)], fill=(20, 16, 14, 255))
    hy = 330                                                            # the small sunk head: a darker face patch
    d.ellipse([cx - 90, hy - 50, cx + 90, hy + 90], fill=(26, 16, 12, 255))
    d.line([(cx - 80, hy - 6), (cx + 80, hy - 6)], fill=(14, 8, 6, 255), width=16)        # heavy brow
    if eyes > 0:
        red_eye(img, cx - 42, hy + 18, eyes, 1.4); red_eye(img, cx + 42, hy + 18, eyes, 1.4)
    _GD[q] = img
    return img


def put_gend(img, x, y, sc, pose="stand", phase=0.0, eyes=1.0, alpha=1.0, aura=0.0, dark=0.0):
    spr = genderuwo(pose, phase, eyes)
    if dark:
        spr = tint(spr, (1 - dark, 1 - dark, 1 - dark))
        if eyes > 0:
            pass
    sp = sc_spr(spr, sc)
    if aura > 0:
        rglow(img, x, y - 1000 * sc, 700 * sc, (200, 40, 20), aura * 0.35)
    put_sprite(img, sp, x, y, 600 * sc, 1740 * sc, alpha)
    if dark and eyes > 0:                                               # eyes stay bright on a dark silhouette
        red_eye(img, x - 42 * sc, y - (1740 - 348) * sc, eyes, 1.4 * sc / 0.7 * 0.7 + 0.3)
        red_eye(img, x + 42 * sc, y - (1740 - 348) * sc, eyes, 1.4 * sc / 0.7 * 0.7 + 0.3)
    return img


_HD = {}


def hairy_hand(close=0.0):
    """A huge hairy hand coming from the top-left, curling its fingers over a brick edge. Canvas 900x900."""
    k = round(close, 1)
    if k in _HD:
        return _HD[k]
    w, h = 900, 900
    rnd = np.random.default_rng(5)

    def m(d, s):
        pts = zig((0, 80), (420, 330), 12, 26, rnd, 1) + zig((420, 330), (430, 560), 6, 20, rnd, 1) + zig((430, 560), (0, 560), 10, 26, rnd, 1)
        d.polygon(P_(*pts, s=s), fill=255)
        d.ellipse([340 * s, 300 * s, 620 * s, 560 * s], fill=255)
        for i in range(4):
            x0 = 420 + i * 52
            ln = 220 - i * 18
            ang = math.radians(70 + 40 * k)
            x1 = x0 + math.cos(ang) * ln * 0.4 + 40; y1 = 520 + math.sin(ang) * ln
            d.line([(x0 * s, 500 * s), (x1 * s, y1 * s)], fill=255, width=int(56 * s))
            d.ellipse([(x1 - 28) * s, (y1 - 28) * s, (x1 + 28) * s, (y1 + 28) * s], fill=255)
    img = shade(m, (w, h), (96, 66, 50), 50, rim=(255, 110, 60), rim_strength=1.2)
    d = ImageDraw.Draw(img)
    for i in range(160):
        x, y = rnd.uniform(0, 560), rnd.uniform(80, 560)
        if img.getpixel((int(x), int(y)))[3] > 200:
            d.line([(x, y), (x + rnd.uniform(10, 30), y + rnd.uniform(-8, 20))], fill=(84, 58, 44, 255) if i % 2 else (14, 10, 8, 255), width=3)
    for i in range(4):
        x0 = 420 + i * 52; ln = 220 - i * 18; ang = math.radians(70 + 40 * k)
        x1 = x0 + math.cos(ang) * ln * 0.4 + 40; y1 = 520 + math.sin(ang) * ln
        d.polygon([(x1 - 16, y1 + 10), (x1 + 16, y1 + 10), (x1 + 4, y1 + 56)], fill=(18, 14, 12, 255))
    _HD[k] = img
    return img


_BF = {}


def gface():
    """The jump-scare face: a broad dark hairy face filling the frame - a heavy brow, deep sockets with glowing red eyes,
    a wide flat nose, a huge grin of big flat teeth with two longer ones (no blood). Face centre (450, 560)."""
    if "f" in _BF:
        return _BF["f"]
    w, h = 900, 1300
    cx, cy = 450, 560
    rnd = np.random.default_rng(9)

    def hairm(d, s):
        pts = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            r = (430 if i % 2 else 380) * rnd.uniform(0.9, 1.1)
            pts.append((cx + math.cos(a) * r, cy - 40 + math.sin(a) * r * 1.2))
        d.polygon(P_(*pts, s=s), fill=255)

    def facem(d, s):
        d.ellipse([(cx - 250) * s, (cy - 300) * s, (cx + 250) * s, (cy + 330) * s], fill=255)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hairm, (w, h), FUR2, 100, rim=RIM, rim_strength=0.8))
    img.alpha_composite(shade(facem, (w, h), (70, 46, 34), 140, rim=RIM, rim_strength=0.6))
    d = ImageDraw.Draw(img)
    for i in range(300):                                                # hair over the face edges
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(200, 300)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 1.2
        d.line([(x, y), (x + math.cos(a) * -40, y + math.sin(a) * -40 + 20)], fill=(30, 20, 16, 255), width=4)
    d.polygon([(cx - 240, cy - 170), (cx + 240, cy - 170), (cx + 200, cy - 90), (cx - 200, cy - 90)], fill=(26, 16, 12, 255))   # brow
    for sg in (-1, 1):
        d.ellipse([cx + sg * 100 - 70, cy - 120, cx + sg * 100 + 70, cy + 0], fill=(12, 6, 6, 255))                         # sockets
    d.polygon([(cx - 40, cy - 30), (cx + 40, cy - 30), (cx + 90, cy + 90), (cx - 90, cy + 90)], fill=(46, 28, 22, 255))      # wide flat nose
    for sg in (-1, 1):
        d.ellipse([cx + sg * 46 - 22, cy + 60, cx + sg * 46 + 22, cy + 90], fill=(10, 6, 6, 255))
    d.chord([cx - 210, cy + 110, cx + 210, cy + 300], 0, 180, fill=(30, 6, 8, 255))
    for k in range(12):
        x = cx - 192 + k * 32
        ln = 58 if k in (2, 9) else 34
        d.rounded_rectangle([x + 2, cy + 200, x + 30, cy + 200 + ln], 6, fill=(214, 200, 170, 255))
    red_eye(img, cx - 100, cy - 60, 1.0, 3.0); red_eye(img, cx + 100, cy - 60, 1.0, 3.0)
    _BF["f"] = img
    return img


def put_gface(img, x, y, scale, tilt=0.0, aura=0.7, alpha=1.0):
    fimg = gface()
    cxf, cyf = 450, 560
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (255, 60, 20, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.6)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    return img


def gface_full(t, t0, scale=1.3, y=880, bg=(5, 3, 3), tilt=0.0, x=540):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_gface(img, x, y + 120 * ss(t, t0, t0 + 0.15), scale, tilt=tilt, aura=0.9)


# ============================================================ props
def brick_tex(w, h, bw=56, bh=24, base=BRICK, mortar=(40, 20, 16), seed=1, soot=0.5):
    """A brick wall texture (RGB float array) with running bond, per-brick colour jitter and soot streaks from the top."""
    r = np.random.default_rng(seed)
    a = np.zeros((h, w, 3), np.float32); a[:] = mortar
    yy = np.arange(h)[:, None]
    for row in range(h // bh + 1):
        off = (bw // 2) * (row % 2)
        for col in range(-1, w // bw + 2):
            x0 = col * bw + off; y0 = row * bh
            j = r.uniform(0.7, 1.15)
            c = np.array(base, np.float32) * j
            a[y0 + 2:y0 + bh - 2, max(0, x0 + 2):max(0, min(w, x0 + bw - 2))] = c
    s = np.clip(1 - soot * np.exp(-yy / (h * 0.35)) * (0.6 + 0.4 * np.sin(np.arange(w)[None, :] / 23.0) ** 2), 0.25, 1)
    return a * s[..., None]


def gayam_tree(h=1300, seed=4):
    """The giant gayam tree: a thick trunk with flaring buttress roots and a dense, dark, lumpy round crown."""
    w = int(h * 1.0)
    r = np.random.default_rng(seed)
    cx = w // 2

    def trunk(d, s):
        d.polygon(P_((cx - 70, h * 0.45), (cx + 70, h * 0.45), (cx + 110, h - 120), (cx + 300, h), (cx - 300, h), (cx - 120, h - 120), s=s), fill=255)
        for sg in (-1, 1):
            d.line([((cx + sg * 30) * s, h * 0.5 * s), ((cx + sg * 260) * s, h * 0.3 * s)], fill=255, width=int(44 * s))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tr = shade(trunk, (w, h), (40, 30, 26), 50, rim=RIM, rim_strength=0.9)
    dt = ImageDraw.Draw(tr)
    for k in range(14):                                                 # bark lines
        x = cx - 90 + k * 13 + r.uniform(-4, 4)
        dt.line([(x, h * 0.48), (x + r.uniform(-30, 30), h - 40)], fill=(24, 18, 16, 255), width=3)
    img.alpha_composite(tr)

    def crown(d, s):
        for k in range(26):
            a = r.uniform(0, 2 * math.pi); rr = r.uniform(0, 0.33) * w
            x = cx + math.cos(a) * rr; y = h * 0.28 + math.sin(a) * rr * 0.55
            R = r.uniform(0.12, 0.2) * w
            d.ellipse([(x - R) * s, (y - R * 0.8) * s, (x + R) * s, (y + R * 0.8) * s], fill=255)
    cr = shade(crown, (w, h), (26, 34, 22), 80, rim=RIM, rim_strength=0.8)
    dc = ImageDraw.Draw(cr)
    for k in range(400):                                                # leaf speckle
        x, y = r.uniform(0, w), r.uniform(0, h * 0.6)
        if cr.getpixel((int(x), int(y)))[3] > 200:
            c = (48, 56, 34, 255) if r.random() < 0.6 else (12, 16, 10, 255)
            dc.ellipse([x - 7, y - 4, x + 7, y + 4], fill=c)
    img.alpha_composite(cr)
    return img


def palm(h=700, seed=0, col=(16, 8, 8, 255)):
    r = np.random.default_rng(seed)
    w = int(h * 0.9); img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    bx, tx = w / 2, w / 2 + r.uniform(-60, 60)
    d.line([(bx, h), (tx, h * 0.18)], fill=col, width=int(h * 0.025))
    for k in range(9):
        a = math.pi * (k / 8) + r.uniform(-.1, .1)
        L = h * r.uniform(0.28, 0.38)
        ex, ey = tx - math.cos(a) * L, h * 0.18 - math.sin(a) * L * 0.4 + L * 0.35
        d.line([(tx, h * 0.18), ((tx + ex) / 2, h * 0.18 - L * 0.15), (ex, ey)], fill=col, width=int(h * 0.016), joint="curve")
    return img


def bike(smoke=0.0):
    """Bima's old underbone motorbike, side view, facing right. Canvas 620x420, wheels on y=400."""
    w, h = 620, 420
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def m(d, s):
        d.polygon(P_((150, 260), (300, 230), (380, 150), (470, 150), (480, 210), (420, 300), (180, 320), s=s), fill=255)
        d.rounded_rectangle([120 * s, 210 * s, 300 * s, 250 * s], int(16 * s), fill=255)      # seat
        d.line([(450 * s, 150 * s), (510 * s, 300 * s)], fill=255, width=int(18 * s))            # fork
        d.line([(440 * s, 140 * s), (500 * s, 110 * s)], fill=255, width=int(14 * s))            # handlebar
    body = shade(m, (w, h), (40, 70, 130), 30, rim=RIM, rim_strength=0.9)
    d = ImageDraw.Draw(img)
    for x in (140, 510):
        d.ellipse([x - 80, 320, x + 80, 480 - 80], fill=(14, 12, 12, 255))
        d.ellipse([x - 82, 320 - 2, x + 82, 400 + 2], outline=(30, 28, 28, 255), width=26)
        d.ellipse([x - 22, 338, x + 22, 382], fill=(120, 116, 110, 255))
    img.alpha_composite(body)
    d = ImageDraw.Draw(img)
    d.polygon([(470, 140), (520, 150), (520, 180), (476, 176)], fill=(210, 200, 170, 255))                 # dead headlight
    d.line([(100, 320), (20, 330)], fill=(120, 116, 110, 255), width=12)                                    # exhaust
    if smoke > 0:
        rglow(img, 30, 320, 60, (110, 100, 96), 0.5 * smoke)
    return img


# ============================================================ the factory yard (one wide plate the camera pans across)
class Yard:
    """A wide (2160 px) night plate: smoky maroon sky with a low orange-red moon, coconut palms and cane on the horizon,
    the brick sugar factory with arched windows, a rusted roof and the giant chimney, the gayam tree on the left, the
    narrow-gauge rails curving in, a rusted cane wagon, the broken gate with a sodium lamp and the road in front."""
    PW = 2160
    GY = 1300

    def __init__(self):
        PW, GY = self.PW, self.GY
        sky = to_img(moon_sky(moon=(1500, 520), r=150, top=(6, 2, 3), mid=(52, 14, 12), bot=(138, 44, 24), ym=0.5, w=PW, h=H))
        d = ImageDraw.Draw(sky)
        r = np.random.default_rng(3)
        for k in range(14):                                             # horizon palms + cane
            sp = palm(int(r.uniform(380, 620)), k)
            sky.alpha_composite(sp, (int(r.uniform(-100, PW)), int(GY - 120 - sp.height + 40)))
        d.rectangle([0, GY - 130, PW, GY], fill=(18, 8, 8, 255))
        for x in range(0, PW, 9):
            d.line([(x, GY - 130), (x + r.uniform(-8, 8), GY - 130 - r.uniform(20, 70))], fill=(18, 8, 8, 255), width=4)
        self.far = sky
        main = Image.new("RGBA", (PW, H), (0, 0, 0, 0))
        fx0, fx1, fy0 = 980, 1980, 760                                  # the factory
        wall = brick_tex(fx1 - fx0, GY - fy0, seed=2, soot=0.7) * 0.8
        wi = Image.fromarray(np.dstack([wall, np.full(wall.shape[:2], 255, np.float32)]).astype(np.uint8), "RGBA")
        dw = ImageDraw.Draw(wi)
        self.windows = []
        for k in range(6):                                              # tall arched windows (some broken, black)
            x = 70 + k * 160
            dw.rectangle([x, 150, x + 90, 400], fill=(10, 4, 4, 255))
            dw.pieslice([x, 105, x + 90, 195], 180, 360, fill=(10, 4, 4, 255))
            dw.arc([x - 10, 95, x + 100, 205], 180, 360, fill=(150, 80, 60, 255), width=10)
            for j in range(1, 4):
                dw.line([(x, 150 + j * 62), (x + 90, 150 + j * 62)], fill=(40, 30, 28, 255), width=4)
            dw.line([(x + 45, 105), (x + 45, 400)], fill=(40, 30, 28, 255), width=4)
            self.windows.append((fx0 + x + 45, fy0 + 260))
        dw.rectangle([430, 330, 590, 540], fill=(6, 2, 2, 255))          # the big doorway
        dw.pieslice([430, 250, 590, 410], 180, 360, fill=(6, 2, 2, 255))
        dw.rectangle([300, 30, 720, 80], fill=(196, 186, 160, 255))      # the old name plate
        dw.text((510, 55), "PG  SEKARWANGI  1891", font=font(INTER_SB, 34), fill=(60, 30, 24, 255), anchor="mm")
        main.alpha_composite(wi, (fx0, fy0))
        d = ImageDraw.Draw(main)
        d.polygon([(fx0 - 40, fy0 + 10), (fx1 + 40, fy0 + 10), (fx1 - 60, fy0 - 180), (fx0 + 60, fy0 - 180)], fill=(96, 50, 34, 255))   # rusty roof
        for x in range(fx0, fx1, 26):
            d.line([(x, fy0 + 8), (x + 40, fy0 - 178)], fill=(70, 34, 24, 255), width=6)
        for k in range(6):                                              # holes in the roof
            x = r.uniform(fx0 + 100, fx1 - 200); y = r.uniform(fy0 - 150, fy0 - 30)
            d.polygon([(x, y), (x + 60, y - 10), (x + 80, y + 30), (x + 20, y + 40)], fill=(60, 16, 12, 255))
        cx_, ct, cb = 1300, 150, fy0 + 20                               # the chimney
        ch = brick_tex(200, cb - ct, bw=40, bh=18, seed=5, soot=0.9) * 0.85
        chm = Image.new("L", (200, cb - ct), 0)
        ImageDraw.Draw(chm).polygon([(40, 0), (160, 0), (200, cb - ct), (0, cb - ct)], fill=255)
        ci = Image.fromarray(np.dstack([ch, np.asarray(chm, np.float32)]).astype(np.uint8), "RGBA")
        dci = ImageDraw.Draw(ci)
        for y in (30, 180, 360):
            dci.line([(0, y), (200, y)], fill=(40, 36, 34, 255), width=10)
        main.alpha_composite(ci, (cx_ - 100, ct))
        d.rectangle([cx_ - 70, ct - 30, cx_ + 70, ct + 6], fill=(60, 26, 20, 255))
        self.chimney_top = (cx_, ct - 30)
        tree = gayam_tree(1500)                                         # the gayam tree
        self.tree_xy = (420, GY + 120)
        main.alpha_composite(tree, (int(self.tree_xy[0] - tree.width / 2), int(self.tree_xy[1] - tree.height)))
        self.crown = (420, GY + 120 - 1500 + int(1500 * 0.28))
        d = ImageDraw.Draw(main)
        d.rectangle([0, GY, PW, H], fill=(44, 26, 20, 255))             # ground
        for k in range(500):
            x, y = r.uniform(0, PW), r.uniform(GY, H)
            d.ellipse([x - 4, y - 2, x + 4, y + 2], fill=(70, 46, 34, 255) if k % 2 else (26, 16, 12, 255))
        # rails: two long curves from the bottom left into the factory door
        for off in (-40, 40):
            pts = [(300 + off * 3 + u * 1200 + 180 * math.sin(u * 2.2), H + 20 - u * (H + 20 - (GY + 240)) + off * (1 - u) * 0.0) for u in np.linspace(0, 1, 40)]
            pts = [(x + off * (1.6 - 1.2 * (i / 39)), y) for i, (x, y) in enumerate(pts)]
            d.line(pts, fill=(120, 70, 46, 255), width=10, joint="curve")
        for u in np.linspace(0.02, 0.98, 28):                            # sleepers
            x = 300 + u * 1200 + 180 * math.sin(u * 2.2); y = H + 20 - u * (H + 20 - (GY + 240))
            sw = 110 * (1.6 - 1.2 * u)
            d.line([(x - sw, y), (x + sw, y)], fill=(54, 34, 24, 255), width=int(14 * (1.4 - u)))
        wx, wy = 1650, GY + 260                                         # the rusted cane wagon
        d.rectangle([wx - 160, wy - 150, wx + 160, wy - 20], fill=(96, 48, 30, 255))
        for k in range(6):
            d.line([(wx - 160 + k * 64, wy - 150), (wx - 160 + k * 64, wy - 20)], fill=(64, 30, 20, 255), width=8)
        for x in (wx - 100, wx + 100):
            d.ellipse([x - 34, wy - 40, x + 34, wy + 28], fill=(30, 20, 16, 255))
        gx = 760                                                        # the broken gate + sodium lamp
        d.line([(gx, GY + 60), (gx, GY - 260)], fill=(60, 50, 46, 255), width=14)
        for k in range(9):
            d.line([(gx + 10 + k * 22, GY + 50), (gx + 30 + k * 22, GY - 200 + (k % 3) * 20)], fill=(70, 56, 48, 255), width=6)
        d.line([(gx + 10, GY - 190), (gx + 220, GY - 160)], fill=(70, 56, 48, 255), width=8)
        self.lamp = (gx - 60, GY - 420)
        d.line([(gx - 60, GY + 60), (gx - 60, GY - 400)], fill=(50, 46, 44, 255), width=12)
        d.rectangle([gx - 90, GY - 430, gx - 30, GY - 410], fill=(255, 190, 90, 255))
        self.main = main

    def frame(self, cam, t, mid=None, front=None, lamp=1.0, wins=None, fog_k=0.5, bats=None, y_off=0):
        """cam = left edge of the 1080 view in plate px (0 .. PW-1080). Far layer moves at 0.4x."""
        cam = max(0, min(self.PW - W, cam))
        fc = int(cam * 0.4)
        img = self.far.crop((fc, 0, fc + W, H)).copy()
        img.alpha_composite(self.main.crop((int(cam), 0, int(cam) + W, H)))
        a = to_arr(img)
        lx, ly = self.lamp
        fl = lamp * (0.85 + 0.15 * (math.sin(t * 37) * math.sin(t * 11) > 0.2))
        add_glow(a, gsp(260, (255, 170, 80), 2.0), lx - cam, ly + 40, 0.6 * fl)
        add_glow(a, gsp(420, (255, 140, 60), 2.4), lx - cam, self.GY + 100, 0.3 * fl)
        img = to_img(a)
        if wins:                                                        # faint red glow in the windows (something inside)
            for (wx, wy), k in zip(self.windows, wins):
                if k > 0:
                    rglow(img, wx - cam, wy, 90, (220, 40, 20), 0.5 * k)
        if bats is not None:
            self.draw_bats(img, t, bats, cam)
        for fn in (mid or []):
            img = fn(img, t, cam) or img
        fog(img, t, fog_k, 1050, 1450, speed=14, col=(120, 50, 40))
        for fn in (front or []):
            img = fn(img, t, cam) or img
        return img

    def draw_bats(self, img, t, t0, cam):
        if t < t0 or t > t0 + 2.2:
            return
        d = ImageDraw.Draw(img)
        u = t - t0
        x0, y0 = 1330, 640
        for i in range(14):
            x = x0 - cam + (i - 7) * 18 + u * (300 + 60 * math.sin(i * 3)) * (1 if i % 2 else -0.8)
            y = y0 - 10 + u * (120 - 40 * (i % 4)) - 300 * u * u * (0.2 + (i % 3) * 0.2) + 400 * u * (i % 2) * 0.3
            f = math.sin(t * 34 + i) * 22
            d.polygon([(x - 34, y - f), (x - 10, y + 4), (x, y - 4), (x + 10, y + 4), (x + 34, y - f), (x, y + 12)], fill=(6, 3, 3, 255))


_YD = None


def yard():
    global _YD
    if _YD is None:
        _YD = Yard()
    return _YD


def grass_front(img, t, k=1.0, y0=1650, seed=2, col=(10, 6, 6)):
    """Blurred tall grass blades in the foreground."""
    r = np.random.default_rng(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(46):
        x = r.uniform(-40, W + 40); hh = r.uniform(220, 520); sw = 26 * math.sin(t * 1.3 + i)
        d.polygon([(x - 14, H), (x + 14, H), (x + sw + r.uniform(-60, 60), H - hh)], fill=col + (255,))
    lay = lay.filter(ImageFilter.GaussianBlur(9))
    img.alpha_composite(with_alpha(lay, k))
    return img


# ============================================================ inside the furnace, looking out
class Furnace:
    """POV from inside the old brick furnace: the brick vault walls converge to an arched mouth; outside, the red yard
    (a darkened crop of the Yard); on the floor ash, old burnt sugar crust and pebbles."""
    def __init__(self):
        self.ax0, self.ax1, self.ay0, self.ay1 = 220, 860, 560, 1500    # arch mouth box
        bt = brick_tex(W, H, bw=90, bh=38, base=(70, 32, 24), seed=8, soot=0.2) * 0.55
        m = Image.new("L", (W, H), 255); dm = ImageDraw.Draw(m)
        dm.rectangle([self.ax0, self.ay0 + 160, self.ax1, self.ay1], fill=0)
        dm.pieslice([self.ax0, self.ay0, self.ax1, self.ay0 + 320 + 0], 180, 360, fill=0)
        self.mask = m
        lay = Image.fromarray(np.dstack([bt, np.asarray(m, np.float32)]).astype(np.uint8), "RGBA")
        d = ImageDraw.Draw(lay)
        for (x0, y0), (x1, y1) in (((0, 0), (self.ax0, self.ay0 + 60)), ((W, 0), (self.ax1, self.ay0 + 60)), ((0, H), (self.ax0, self.ay1)), ((W, H), (self.ax1, self.ay1))):
            d.line([(x0, y0), (x1, y1)], fill=(20, 8, 6, 255), width=8)  # vault edges
        d.arc([self.ax0 - 30, self.ay0 - 30, self.ax1 + 30, self.ay0 + 350], 180, 360, fill=(150, 70, 46, 255), width=30)
        for x in (self.ax0 - 15, self.ax1 + 15):
            d.line([(x, self.ay0 + 160), (x, self.ay1)], fill=(150, 70, 46, 255), width=30)
        d.polygon([(0, H), (W, H), (self.ax1, self.ay1), (self.ax0, self.ay1)], fill=(36, 24, 20, 255))   # ash floor
        r = np.random.default_rng(4)
        for k in range(140):
            y = r.uniform(self.ay1, H); sp = (y - self.ay1) / (H - self.ay1)
            x = W / 2 + r.uniform(-1, 1) * (320 + 220 * sp)
            rr = 4 + 10 * sp
            if k % 3 == 0:
                pebble_icon(d, x, y, rr, (110, 96, 84, 255))
            else:
                d.ellipse([x - rr, y - rr * 0.4, x + rr, y + rr * 0.4], fill=(60, 44, 36, 255) if k % 2 else (90, 70, 40, 255))
        self.walls = lay

    def frame(self, t, outside=None, mid=None, front=None, breath=0.0, cam=1180):
        Y = yard()
        out = Y.frame(cam, t, fog_k=0.6, lamp=0.6)
        out = to_img(to_arr(out) * 0.8)
        for fn in (outside or []):
            out = fn(out, t) or out
        out.alpha_composite(self.walls)
        a = to_arr(out)
        add_glow(a, gsp(380, (255, 70, 40), 2.0), W / 2, self.ay1 - 60, 0.35)
        out = to_img(a)
        for fn in (mid or []):
            out = fn(out, t) or out
        if breath > 0:
            rglow(out, W / 2, 1700, 300, (200, 200, 210), 0.1 * breath * max(0, math.sin(t * 3.0)))
        for fn in (front or []):
            out = fn(out, t) or out
        return out


_FU = None


def furnace():
    global _FU
    if _FU is None:
        _FU = Furnace()
    return _FU


# ============================================================ the village gate at dawn + the langgar with its bedug
class Gate:
    def __init__(self):
        self.base = {}

    def plate(self, dawn):
        k = round(dawn, 1)
        if k in self.base:
            return self.base[k]
        top = np.array((6, 2, 3)) * (1 - k) + np.array((60, 54, 70)) * k
        mid = np.array((52, 14, 12)) * (1 - k) + np.array((170, 120, 120)) * k
        bot = np.array((120, 40, 22)) * (1 - k) + np.array((240, 170, 130)) * k
        img = to_img(moon_sky(moon=(860, 380), r=90 * (1 - k) + 1, top=tuple(top), mid=tuple(mid), bot=tuple(bot), ym=0.55))
        d = ImageDraw.Draw(img)
        GY = 1320
        r = np.random.default_rng(6)
        for i in range(8):
            sp = palm(int(r.uniform(500, 760)), i + 30, col=(int(18 + 50 * k), int(8 + 40 * k), int(8 + 40 * k), 255))
            img.alpha_composite(sp, (int(r.uniform(-100, W)), int(GY - sp.height + 30)))
        # the langgar (small mosque) behind the gate on the right: a raised floor, a tiered roof, the bedug under the porch
        lx = 760
        wc = tuple(int(c) for c in np.array((150, 140, 120)) * (0.4 + 0.6 * k))
        d.rectangle([lx - 230, GY - 380, lx + 230, GY], fill=wc + (255,))
        d.polygon([(lx - 290, GY - 380), (lx + 290, GY - 380), (lx + 160, GY - 500), (lx - 160, GY - 500)], fill=(60, 40, 36, 255))
        d.polygon([(lx - 170, GY - 500), (lx + 170, GY - 500), (lx, GY - 640)], fill=(50, 34, 30, 255))
        d.ellipse([lx - 14, GY - 680, lx + 14, GY - 652], fill=(220, 190, 90, 255))
        for x in (lx - 160, lx + 40):
            d.rectangle([x, GY - 300, x + 110, GY - 110], fill=(30, 20, 16, 255))
            d.pieslice([x, GY - 350, x + 110, GY - 250], 180, 360, fill=(30, 20, 16, 255))
        self.bedug = (lx + 175, GY - 220)
        bx, by = self.bedug                                             # the bedug drum, hung on its side
        d.line([(bx - 70, GY - 330), (bx - 70, GY - 210)], fill=(60, 40, 28, 255), width=8)
        d.line([(bx + 70, GY - 330), (bx + 70, GY - 210)], fill=(60, 40, 28, 255), width=8)
        d.ellipse([bx - 90, by - 70, bx + 90, by + 70], fill=(120, 60, 30, 255))
        d.ellipse([bx - 50, by - 70, bx + 90, by + 70], fill=(200, 170, 120, 255))
        d.rectangle([0, GY, W, H], fill=(52, 40, 34, 255))
        d.polygon([(W / 2 - 120, H), (W / 2 + 120, H), (W / 2 + 40, GY), (W / 2 - 40, GY)], fill=(80, 70, 62, 255))
        # the gapura: two white-and-red pillars and a beam with the village name
        for x in (160, 920):
            d.rectangle([x - 50, GY - 620, x + 50, GY + 40], fill=(210, 206, 196, 255))
            for j in range(6):
                if j % 2 == 0:
                    d.rectangle([x - 50, GY - 620 + j * 110, x + 50, GY - 620 + (j + 1) * 110], fill=(190, 40, 40, 255))
            d.polygon([(x - 70, GY - 620), (x + 70, GY - 620), (x, GY - 720)], fill=(120, 40, 34, 255))
        d.rectangle([110, GY - 600, 970, GY - 520], fill=(28, 70, 40, 255))
        d.text((540, GY - 560), "DESA  KARANGSARI", font=font(INTER_SB, 46), fill=(250, 244, 220, 255), anchor="mm")
        a = to_arr(img) * (0.55 + 0.45 * k)
        img = to_img(a)
        self.base[k] = img
        return img

    def frame(self, t, dawn=0.0, mid=None, front=None):
        img = self.plate(dawn).copy()
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, 0.4 * (1 - dawn) + 0.2, 1150, 1500, speed=10, col=(120, 60, 50) if dawn < 0.5 else (200, 170, 160))
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_GT = None


def gate():
    global _GT
    if _GT is None:
        _GT = Gate()
    return _GT


# ============================================================ Bima's room
class Room:
    """Plank walls, a window with wooden shutters open onto the night and four iron bars, a kerosene lamp on a stool,
    a calendar, a thin mattress on the floor where Sari sleeps under a batik blanket and Bima sits up."""
    def __init__(self):
        a = np.zeros((H, W, 3), np.float32)
        r = np.random.default_rng(2)
        for k in range(W // 90 + 1):                                     # planks
            c = np.array((92, 58, 40), np.float32) * r.uniform(0.75, 1.1)
            a[:, k * 90:k * 90 + 86] = c
            a[:, k * 90 + 86:k * 90 + 90] = (30, 18, 12)
        img = to_img(a)
        d = ImageDraw.Draw(img)
        self.win = (560, 360, 960, 900)
        x0, y0, x1, y1 = self.win
        d.rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], fill=(60, 36, 24, 255))
        d.rectangle([x0, y0, x1, y1], fill=(14, 4, 6, 255))
        d.polygon([(x0 - 26, y0), (x0 - 150, y0 + 40), (x0 - 150, y1 - 40), (x0 - 26, y1)], fill=(80, 50, 32, 255))   # open shutter
        d.rectangle([90, 420, 330, 700], fill=(220, 214, 200, 255))      # calendar
        d.rectangle([90, 420, 330, 500], fill=(170, 40, 40, 255))
        d.text((210, 460), "DESEMBER", font=font(INTER_SB, 30), fill=(250, 240, 230, 255), anchor="mm")
        for i in range(5):
            for j in range(4):
                d.rectangle([108 + i * 44, 520 + j * 42, 140 + i * 44, 548 + j * 42], fill=(170, 160, 150, 255))
        d.rectangle([0, 1240, W, H], fill=(50, 32, 24, 255))             # floor
        d.rectangle([0, 1160, W, 1320], fill=(150, 140, 120, 255))      # mattress
        self.plate = img
        self.lamp = (940, 1040)

    def frame(self, t, outside=None, mid=None, front=None, lamp=1.0):
        img = self.plate.copy()
        x0, y0, x1, y1 = self.win
        for fn in (outside or []):
            img = fn(img, t) or img
        d = ImageDraw.Draw(img)
        for k in range(1, 5):                                           # iron bars
            x = x0 + k * (x1 - x0) / 5
            d.line([(x, y0), (x, y1)], fill=(30, 26, 26, 255), width=14)
        lx, ly = self.lamp
        d.rectangle([lx - 50, ly + 40, lx + 50, 1240], fill=(60, 40, 28, 255))
        d.ellipse([lx - 36, ly - 10, lx + 36, ly + 50], fill=(200, 160, 80, 255))
        d.polygon([(lx - 18, ly - 10), (lx + 18, ly - 10), (lx + 12, ly - 110), (lx - 12, ly - 110)], fill=(240, 220, 180, 120))
        fl = lamp * (0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7))
        a = to_arr(img)
        light = light_map(W, H, lx, ly - 50, 700, amb=0.18)
        a *= (0.3 + 0.9 * fl * light)[..., None]
        add_glow(a, gsp(180, (255, 190, 100), 2.0), lx, ly - 60, 0.7 * fl)
        img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_RM = None


def room():
    global _RM
    if _RM is None:
        _RM = Room()
    return _RM


def sari(img, x, y, sc=1.0):
    """Little Sari asleep on her side under a batik blanket (brown parang stripes), black hair on a white pillow."""
    w, h = 700, 300
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def bl(d, s):
        d.rounded_rectangle([150 * s, 90 * s, 690 * s, 280 * s], int(80 * s), fill=255)
    b = shade(bl, (w, h), (130, 80, 40), 40, rim=WARM, rim_strength=0.6)
    m_ = b.split()[3]; db = ImageDraw.Draw(b)
    for k in range(-10, 20):
        db.line([(150 + k * 40, 280), (150 + k * 40 + 150, 90)], fill=(60, 30, 16, 255), width=10)
        db.line([(170 + k * 40, 280), (170 + k * 40 + 150, 90)], fill=(220, 190, 130, 255), width=4)
    b.putalpha(m_)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 120, 220, 230], 40, fill=(236, 232, 222, 255))
    lay.alpha_composite(b)

    def hd(d_, s):
        d_.ellipse([60 * s, 70 * s, 200 * s, 200 * s], fill=255)
    lay.alpha_composite(shade(hd, (w, h), (176, 122, 84), 20, rim=WARM))
    d = ImageDraw.Draw(lay)
    d.pieslice([50, 60, 210, 200], 90, 300, fill=(16, 10, 10, 255))
    d.arc([120, 120, 150, 140], 20, 160, fill=(30, 16, 12, 255), width=4)
    put_sprite(img, sc_spr(lay, sc), x, y, 350 * sc, 280 * sc)
    return img


# ============================================================ phone chat (Mbah's texts)
def chat_screen(msgs, shown, t, battery=6, typing=False, title="Mbah Kung"):
    """A phone in a hand-free frame: header with the contact, bubbles that pop in (shown = how many), battery %."""
    w, h = 820, 1180
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 70, fill=(12, 12, 14, 255), outline=(70, 70, 76, 255), width=8)
    d.rounded_rectangle([24, 24, w - 25, h - 25], 54, fill=(24, 28, 26, 255))
    d.rectangle([24, 80, w - 25, 200], fill=(20, 84, 70, 255))
    d.text((60, 52), "03:04", font=font(INTER_SB, 30), fill=(240, 240, 240, 255), anchor="lm")
    bc = (255, 70, 60) if battery <= 10 else (240, 240, 240)
    d.rounded_rectangle([w - 190, 38, w - 110, 66], 6, outline=bc + (255,), width=3)
    d.rectangle([w - 186, 42, w - 186 + 72 * battery / 100, 62], fill=bc + (255,))
    d.text((w - 96, 52), f"{battery}%", font=font(INTER_SB, 28), fill=bc + (255,), anchor="lm")
    d.ellipse([60, 102, 136, 178], fill=(200, 190, 170, 255))
    d.text((98, 140), "M", font=font(INTER_SB, 40), fill=(40, 60, 50, 255), anchor="mm")
    d.text((160, 124), title, font=font(INTER_SB, 40), fill=(250, 250, 250, 255), anchor="lm")
    d.text((160, 166), "online", font=font(INTER_M, 26), fill=(200, 230, 210, 255), anchor="lm")
    y = 240
    f = font(INTER_M, 36)
    for i, m in enumerate(msgs[:shown]):
        lines = wrap(m, f, 560)
        bh = 30 + 48 * len(lines)
        hot = i == shown - 1
        d.rounded_rectangle([60, y, 60 + 620, y + bh], 28, fill=(46, 54, 50, 255) if not hot else (60, 74, 66, 255))
        for j, ln in enumerate(lines):
            col = (255, 230, 200) if ("NEVER" in m or "DON'T" in m or "ONLY" in m) else (240, 240, 236)
            d.text((88, y + 20 + j * 48), ln, font=f, fill=col + (255,))
        y += bh + 26
    if typing:
        d.rounded_rectangle([60, y, 200, y + 66], 28, fill=(46, 54, 50, 255))
        for k in range(3):
            a = 0.5 + 0.5 * math.sin(t * 8 - k)
            d.ellipse([92 + k * 34 - 9, y + 24, 92 + k * 34 + 9, y + 42], fill=(200, 200, 200, int(120 + 135 * a)))
    return im
