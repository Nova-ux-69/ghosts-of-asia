"""Ep26 South Korea / Gumiho - art: the world, the people and the nine-tailed fox (2.1D flat21 style).
New world: Gangwon Province in late autumn at midnight - the Daljae mountain pass: a two-lane road with a double yellow
line, a W-beam guardrail, lamp posts, a green DALJAE PASS sign, crimson maples under a red moon and three layered ridges;
a little blue-roofed rural bus shelter (timetable, 버스정류장) with one cold fluorescent tube; the seonangdang shrine by the
road (an old zelkova with a straw geumjul rope, five-colour obangsaek cloths, a stone cairn, two jangseung guardian
posts); a harvested rice field with white silage bales at the bottom of the pass; Grandma's hanok (stone wall, tiled
gate, persimmon tree, jangdokdae onggi jars) at night and dawn; the ondol room with changhoji paper doors in the morning.
Hero: Min-jun (navy long puffer, backpack, jeans, white sneakers). Halmeoni (grey perm, purple quilted vest, flowery
momppae pants). The Gumiho: a too-pale woman in a white hanbok with a red ribbon, long black hair - whose SHADOW has nine
tails; amber slit fox eyes, fox ears; a white nine-tailed fox; her glowing fox bead. Nureongi: Grandma's yellow dog."""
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


# ============================================================ flag + UI
_FLAG = None


def flag_base():
    """South Korea (Taegukgi): white field, the red-over-blue taegeuk in the middle, tilted along the diagonal, and the
    four black trigrams in the corners (geon top-left, gam top-right, ri bottom-left, gon bottom-right)."""
    global _FLAG
    if _FLAG is None:
        w, h, s = 300, 200, 4
        W2, H2 = w * s, h * s
        im = Image.new("RGBA", (W2, H2), (250, 250, 248, 255))
        cx, cy = W2 / 2, H2 / 2
        R = H2 / 4
        tg = Image.new("RGBA", (int(2 * R + 8), int(2 * R + 8)), (0, 0, 0, 0)); d = ImageDraw.Draw(tg)
        c = R + 4
        red, blue = (205, 46, 58, 255), (0, 71, 160, 255)
        d.pieslice([c - R, c - R, c + R, c + R], 180, 360, fill=red)
        d.pieslice([c - R, c - R, c + R, c + R], 0, 180, fill=blue)
        d.ellipse([c - R, c - R / 2, c, c + R / 2], fill=red)
        d.ellipse([c, c - R / 2, c + R, c + R / 2], fill=blue)
        ang = math.degrees(math.atan2(2, 3))
        tg = tg.rotate(ang, resample=Image.BICUBIC)
        im.alpha_composite(tg, (int(cx - tg.width / 2), int(cy - tg.height / 2)))
        L, bt, gp = H2 * 0.25, H2 / 24, H2 / 48
        dist = R + H2 * 0.17

        def trigram(bars):
            th = int(3 * bt + 2 * gp)
            t_ = Image.new("RGBA", (int(L), th), (0, 0, 0, 0)); dd = ImageDraw.Draw(t_)
            for i, solid in enumerate(bars):
                y0 = i * (bt + gp)
                if solid:
                    dd.rectangle([0, y0, L, y0 + bt], fill=(0, 0, 0, 255))
                else:
                    dd.rectangle([0, y0, L * 0.46, y0 + bt], fill=(0, 0, 0, 255)); dd.rectangle([L * 0.54, y0, L, y0 + bt], fill=(0, 0, 0, 255))
            return t_
        a0 = math.atan2(2, 3)
        for bars, (sx, sy) in (((1, 1, 1), (-1, -1)), ((0, 1, 0), (1, -1)), ((1, 0, 1), (-1, 1)), ((0, 0, 0), (1, 1))):
            dx, dy = sx * math.cos(a0), sy * math.sin(a0)
            px, py = cx + dx * dist, cy + dy * dist
            rot_deg = -math.degrees(math.atan2(dy, dx)) + 90
            tr = trigram(bars).rotate(rot_deg, resample=Image.BICUBIC, expand=True)
            im.alpha_composite(tr, (int(px - tr.width / 2), int(py - tr.height / 2)))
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


# ============================================================ the ticking clock: VILLAGE distance + the TAILS counter
def tick_ui(km, tails, t, k=1.0, danger=False):
    """Left: a walking figure + VILLAGE / n.n KM. Right: TAILS + nine little tail marks (lit = tails seen)."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24); f3 = font(INTER_SB, 30)
    w, h = 860, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2)
    red = tails >= 3
    oc = (255, 60, 40) if (danger or red) else (226, 214, 200)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(195 * k)), outline=oc + (int(220 * k),), width=3)
    x, y = 56, 56                                                       # a small walking figure
    ph = math.sin(t * 7)
    d.ellipse([x - 9, y - 38, x + 9, y - 20], fill=(246, 240, 226, A))
    d.line([(x, y - 20), (x, y + 6)], fill=(246, 240, 226, A), width=8)
    d.line([(x, y + 6), (x - 10 * ph, y + 32)], fill=(246, 240, 226, A), width=7)
    d.line([(x, y + 6), (x + 10 * ph, y + 32)], fill=(246, 240, 226, A), width=7)
    d.line([(x, y - 14), (x + 12 * ph, y + 4)], fill=(246, 240, 226, A), width=6)
    d.text((104, 32), "VILLAGE", font=f2, fill=(226, 214, 200, A), anchor="lm")
    vc = ((255, 70, 55) if (danger and blink) else (250, 242, 230)) + (A,)
    d.text((104, 76), f"{max(0.0, km):.1f} KM", font=f1, fill=vc, anchor="lm")
    d.line([(360, 22), (360, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((388, 32), "TAILS", font=f2, fill=(226, 214, 200, A), anchor="lm")
    for i in range(9):                                                  # nine little tails
        on = i < tails
        c = ((255, 196, 80) if not red else (255, 90, 60)) if on else (80, 72, 70)
        bx = 392 + i * 30
        d.polygon([(bx, 92), (bx + 10, 92), (bx + 20, 62), (bx + 14, 52), (bx + 8, 66)], fill=c + (A,))
    lc = ((255, 70, 55) if blink else (255, 150, 130)) if red else (250, 242, 230)
    lab = f"{tails}/9" if tails else "0/9"
    d.text((680, 70), lab, font=f3, fill=lc + (A,), anchor="lm")
    return im


def put_ui(out, km, tails, t, k=1.0, y=200, danger=False):
    if k <= 0.01:
        return
    ui = tick_ui(km, tails, t, k, danger)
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


def fox_eye(img, x, y, k, sc=1.0):
    """A glowing amber fox eye with a black slit pupil."""
    if k <= 0:
        return
    r = max(4, 13 * sc); R = int(70 * max(sc, 0.35))
    spr = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(spr)
    d.polygon([(R - r * 1.3, R + r * 0.2), (R - r * 0.2, R - r * 0.75), (R + r * 1.3, R - r * 0.35), (R + r * 0.3, R + r * 0.7)], fill=(255, 178, 40, int(255 * min(1, k))))
    g = spr.filter(ImageFilter.GaussianBlur(R / 5))
    img.alpha_composite(g, (int(x - R), int(y - R))); img.alpha_composite(g, (int(x - R), int(y - R)))
    img.alpha_composite(spr, (int(x - R), int(y - R)))
    ImageDraw.Draw(img).ellipse([x - r * 0.16, y - r * 0.62, x + r * 0.16, y + r * 0.5], fill=(10, 4, 2, int(255 * min(1, k))))


def leaf_shape(d, x, y, s, ang, col):
    """A five-pointed maple leaf."""
    pts = []
    for k in range(10):
        rr = s if k % 2 == 0 else s * 0.45
        a = ang - math.pi / 2 + k * math.pi / 5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)


LEAFC = [(176, 18, 24), (206, 40, 30), (150, 14, 20), (226, 90, 30), (120, 10, 16)]


def falling_leaves(img, t, n=26, seed=3, k=1.0, big=1.0):
    r = np.random.default_rng(seed)
    d = ImageDraw.Draw(img)
    for i in range(n):
        x0 = r.uniform(-100, W + 100); sp = r.uniform(60, 150); ph = r.uniform(0, 10); s = r.uniform(9, 22) * big
        y = (r.uniform(0, H) + t * sp) % (H + 100) - 50
        x = x0 + 60 * math.sin(t * 1.3 + ph) + t * 20
        c = LEAFC[i % len(LEAFC)]
        leaf_shape(d, x % (W + 200) - 100, y, s, t * 2 + ph, c + (int(230 * k),))
    return img


# ============================================================ palette
SKIN = (196, 150, 118)          # Min-jun
PADDING = (26, 34, 58)          # navy "long padding" puffer jacket
JEANS = (34, 44, 66)
HAIR = (12, 10, 12)
SHOE = (226, 222, 214)
RIM = (255, 70, 50)             # red moon edge light
WARM = (255, 196, 120)          # lamp light rim
GSKIN = (186, 140, 112)         # Halmeoni
VEST = (92, 40, 86)             # purple quilted vest
MOMPPAE = (120, 52, 70)         # flowery baggy pants
WSKIN = (236, 226, 218)         # the gumiho woman: too pale
WHITE = (232, 228, 222)         # white hanbok
FOXW = (238, 232, 222)          # white fox fur
DOGY = (196, 140, 64)           # Nureongi, the yellow dog
GOLD = (255, 178, 40)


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
    """An additive-looking soft glow that keeps the image's alpha (works on sprites and on frames)."""
    R = int(R)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / R, 0, 1) ** 2 * k
    lay = np.zeros((2 * R + 1, 2 * R + 1, 4), np.float32); lay[..., :3] = col; lay[..., 3] = a * 255
    img.alpha_composite(Image.fromarray(np.clip(lay, 0, 255).astype(np.uint8), "RGBA"), (int(x - R), int(y - R)))
    return img


def bead_glow(img, x, y, k=1.0, r=14):
    """The fox bead (yeowu guseul): a small pearl with a cold blue-white fire inside."""
    if k <= 0:
        return img
    rglow(img, x, y, r * 7, (110, 180, 255), 0.75 * k)
    rglow(img, x, y, r * 2.6, (220, 240, 255), 0.9 * k)
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 246, 255, int(255 * k)))
    d.ellipse([x - r * 0.45, y - r * 0.6, x - r * 0.05, y - r * 0.2], fill=(255, 255, 255, int(255 * k)))
    return img


# ============================================================ Min-jun
_MS = {}


def minjun(pose="stand", gasp=0.0, phase=0.0, back=True, scale=1.0, fist=False):
    """Min-jun: a long navy puffer ("long padding") with quilted lines and a fur-trim hood down, black backpack, dark
    jeans, white sneakers, short black hair. pose: stand / walk / run / crouch / phone. back = seen from behind.
    fist = the glowing bead held in his right fist. Returns (RGBA, feet_x, feet_y)."""
    q = (pose, round(gasp, 1), round(phase * 12) % 12, back, round(scale, 2), fist)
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
                d.line([((cx + sg * 50) * s, 700 * s), ((cx + sg * 80) * s, 580 * s), ((cx + sg * 64) * s, 880 * s)], fill=255, width=int(62 * s), joint="curve")
            return
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.line([((cx + sg * 38) * s, (600 + bob) * s), ((cx + sg * 44) * s, (740 - up * .7 + bob) * s), ((cx + sg * 38) * s, (880 - up + bob) * s)],
                   fill=255, width=int(56 * s), joint="curve")

    def feet(d, s):
        for sg in (-1, 1):
            if crouch:
                y = 890; x = cx + sg * 70
            else:
                y = 890 - max(0, sg * sw) * (amp if mv else 0) + bob; x = cx + sg * 40
            d.rounded_rectangle([(x - 46) * s, (y - 18) * s, (x + 48) * s, (y + 16) * s], int(14 * s), fill=255)

    def body(d, s):
        if crouch:
            d.polygon(P_((cx - 112, by), (cx + 112, by), (cx + 130, 760), (cx - 130, 760), s=s), fill=255)
            return
        d.polygon(P_((cx - 112, by + bob), (cx + 112, by + bob), (cx + 128, 680 + bob), (cx - 128, 680 + bob), s=s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 106, by + 34 + bob
        if crouch:
            arms[sg] = ((sx, sy), (cx + sg * 130, sy + 150), (cx + sg * 34, sy + 130))
        elif pose == "run":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 50, sy + 110 + a * 30), (sx + sg * 28, sy + 150 - a * 90))
        elif pose == "walk":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 28, sy + 140), (sx + sg * 22 + a * 30, sy + 268))
        elif pose == "phone" and sg == 1:
            arms[sg] = ((sx, sy), (sx + 40, sy + 150), (cx + 66, hy + 20))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 24, sy + 140), (sx + sg * 20, sy + 270))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(58 * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 22) * s, (y - 20) * s, (x + 22) * s, (y + 22) * s], fill=255)

    def head(d, s):
        d.rectangle([(cx - 22) * s, (hy + 50 + bob) * s, (cx + 22) * s, (by + 10 + bob) * s], fill=255)
        d.ellipse([(cx - 56) * s, (hy - 74 + bob) * s, (cx + 56) * s, (hy + 72 + bob) * s], fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 56 - 11) * s, (hy - 4 + bob) * s, (cx + sg * 56 + 11) * s, (hy + 26 + bob) * s], fill=255)

    def hairm(d, s):
        if back:
            d.ellipse([(cx - 62) * s, (hy - 86 + bob) * s, (cx + 62) * s, (hy + 44 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 62) * s, (hy - 88 + bob) * s, (cx + 62) * s, (hy + 20 + bob) * s], 180, 360, fill=255)
            d.polygon(P_((cx - 62, hy - 34 + bob), (cx - 30, hy - 10 + bob), (cx, hy - 26 + bob), (cx + 34, hy - 8 + bob), (cx + 62, hy - 34 + bob), (cx + 62, hy - 50 + bob), (cx - 62, hy - 50 + bob), s=s), fill=255)

    def hood(d, s):
        d.ellipse([(cx - 120) * s, (by - 30 + bob) * s, (cx + 120) * s, (by + 60 + bob) * s], fill=255)

    def pack(d, s):
        d.rounded_rectangle([(cx - 92) * s, (by + 40 + bob) * s, (cx + 92) * s, (by + 330 + bob) * s], int(40 * s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legs, (w, h), JEANS, 22, rim=RIM, rim_strength=1.0))
    img.alpha_composite(shade(feet, (w, h), SHOE, 10, rim=RIM))
    bd = shade(body, (w, h), PADDING, 50, rim=RIM, rim_strength=1.0)
    bdm = bd.split()[3]
    dd = ImageDraw.Draw(bd)
    y0 = by + 60 + bob if not crouch else by + 50
    for k in range(9):                                                  # quilted lines
        yy = y0 + k * 52
        dd.arc([cx - 140, yy - 20, cx + 140, yy + 20], 20, 160, fill=(14, 18, 32, 255), width=5)
    if not back:
        dd.line([(cx, by + 20 + bob), (cx, 680 + bob)], fill=(150, 150, 160, 255), width=4)   # zip
    bd.putalpha(bdm)
    img.alpha_composite(bd)
    if back and not crouch:
        pk = shade(pack, (w, h), (18, 18, 22), 40, rim=RIM, rim_strength=1.0)
        img.alpha_composite(pk)
        ImageDraw.Draw(img).rounded_rectangle([cx - 54, by + 200 + bob, cx + 54, by + 290 + bob], 18, outline=(50, 50, 56, 255), width=5)
    img.alpha_composite(shade(armf, (w, h), PADDING, 24, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):                                                  # sleeve quilt marks
        (x0, y0_), (x1, y1), (x2, y2) = arms[sg]
        for u in (0.3, 0.6, 0.9):
            px, py = x0 + (x1 - x0) * u, y0_ + (y1 - y0_) * u
            d.line([(px - 22, py), (px + 22, py)], fill=(14, 18, 32, 255), width=4)
    img.alpha_composite(shade(hood, (w, h), (110, 96, 80), 20, rim=RIM, rim_strength=0.8))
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
            d.line([(cx - 11, hy + 46 + bob), (cx + 11, hy + 46 + bob)], fill=(110, 50, 44, 255), width=4)
    img.alpha_composite(shade(hands, (w, h), SKIN, 10, rim=RIM))
    if pose == "phone":
        x, y = arms[1][2]
        ImageDraw.Draw(img).rounded_rectangle([x - 6, y - 60, x + 22, y + 10], 6, fill=(20, 20, 24, 255), outline=(90, 90, 100, 255), width=2)
    if fist:
        x, y = arms[1][2]
        img = bead_glow(img, x, y, 0.8, 10)
    if scale != 1.0:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    out = (img, cx * scale, 900 * scale)
    _MS[q] = out
    return out


def put_minjun(img, x, y, sc, pose="stand", alpha=1.0, **kw):
    spr, fx, fy = minjun(pose, **kw)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ Halmeoni
_HS = {}


def halmeoni(pose="stand", eyes="kind", rim=RIM, smile=1.0):
    """Grandma: a short tight grey perm, a purple quilted vest over a pink blouse, baggy flowery momppae pants, rubber
    slippers. pose: stand / phone / bowl (a steaming bowl of rice soup) / gate (both arms pushing). eyes: kind / open /
    gold (the fox's eyes). Returns (RGBA, feet_x, feet_y)."""
    q = (pose, eyes, rim, round(smile, 1))
    if q in _HS:
        return _HS[q]
    w, h = 700, 1200
    cx, F = 350, 1160
    rnd = np.random.default_rng(41)
    hy = 300; sy = hy + 120

    def bodyf(d, s):
        d.polygon(P_((cx - 120, sy), (cx + 120, sy), (cx + 140, 760), (cx - 140, 760), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 100 - 46) * s, (sy - 18) * s, (cx + sg * 100 + 46) * s, (sy + 70) * s], fill=255)

    def pants(d, s):
        d.polygon(P_((cx - 140, 740), (cx + 140, 740), (cx + 150, F - 50), (cx + 20, F - 50), (cx, 900), (cx - 20, F - 50), (cx - 150, F - 50), s=s), fill=255)

    def feetf(d, s):
        for sg in (-1, 1):
            x = cx + sg * 80
            d.rounded_rectangle([(x - 50) * s, (F - 40) * s, (x + 50) * s, (F + 6) * s], int(14 * s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy_ = cx + sg * 118, sy + 30
        if pose == "phone" and sg == 1:
            arms[sg] = ((sx, sy_), (sx + 50, sy_ + 140), (cx + 74, hy + 30))
        elif pose == "bowl":
            arms[sg] = ((sx, sy_), (sx + sg * 40, sy_ + 170), (cx + sg * 56, sy_ + 220))
        elif pose == "gate":
            arms[sg] = ((sx, sy_), (sx + sg * 80, sy_ + 60), (sx + sg * 160, sy_ - 10))
        else:
            arms[sg] = ((sx, sy_), (sx + sg * 26, sy_ + 160), (sx + sg * 22, sy_ + 300))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(50 * s), joint="curve")

    def handsf(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 24) * s, (y - 22) * s, (x + 24) * s, (y + 24) * s], fill=255)

    def headf(d, s):
        d.rectangle([(cx - 26) * s, (hy + 50) * s, (cx + 26) * s, (sy + 10) * s], fill=255)
        d.ellipse([(cx - 72) * s, (hy - 84) * s, (cx + 72) * s, (hy + 88) * s], fill=255)

    def perm(d, s):                                                     # the short tight grey perm: a cloud of curls
        r2 = np.random.default_rng(5)
        for k in range(70):
            a = r2.uniform(math.pi * 0.95, math.pi * 2.05)
            rr = r2.uniform(50, 92)
            x, y = cx + math.cos(a) * rr * 1.05, hy - 10 + math.sin(a) * rr * 1.0
            c = r2.uniform(18, 28)
            d.ellipse([(x - c) * s, (y - c) * s, (x + c) * s, (y + c) * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(feetf, (w, h), (60, 90, 140), 8, rim=rim))
    pt = shade(pants, (w, h), MOMPPAE, 40, rim=rim)
    pm = pt.split()[3]
    pd = ImageDraw.Draw(pt)
    for k in range(70):                                                 # flowery momppae
        x, y = rnd.uniform(cx - 150, cx + 150), rnd.uniform(750, F - 60)
        cc = [(240, 170, 60), (250, 230, 220), (90, 160, 120)][k % 3]
        for j in range(5):
            an = j * 2 * math.pi / 5
            pd.ellipse([x + math.cos(an) * 7 - 5, y + math.sin(an) * 7 - 5, x + math.cos(an) * 7 + 5, y + math.sin(an) * 7 + 5], fill=cc + (255,))
    pt.putalpha(pm); img.alpha_composite(pt)
    bl = shade(bodyf, (w, h), (220, 140, 150), 56, rim=rim)              # pink blouse
    img.alpha_composite(bl)
    vs = Image.new("RGBA", (w, h), (0, 0, 0, 0))                        # quilted purple vest over it

    def vestf(d, s):
        d.polygon(P_((cx - 126, sy - 6), (cx - 40, sy - 10), (cx - 20, 760), (cx - 142, 760), s=s), fill=255)
        d.polygon(P_((cx + 126, sy - 6), (cx + 40, sy - 10), (cx + 20, 760), (cx + 142, 760), s=s), fill=255)
    vs = shade(vestf, (w, h), VEST, 30, rim=rim)
    vd = ImageDraw.Draw(vs)
    for k in range(8):
        y = sy + 30 + k * 44
        vd.line([(cx - 140, y), (cx - 24, y + 6)], fill=(60, 22, 58, 255), width=4)
        vd.line([(cx + 24, y + 6), (cx + 140, y)], fill=(60, 22, 58, 255), width=4)
    img.alpha_composite(vs)
    img.alpha_composite(shade(armf, (w, h), (220, 140, 150), 20, rim=rim))
    img.alpha_composite(shade(headf, (w, h), GSKIN, 34, rim=rim))
    img.alpha_composite(shade(perm, (w, h), (176, 172, 170), 22, rim=rim, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    ey = hy + 14
    for sg in (-1, 1):
        ex = cx + sg * 30
        if eyes == "kind":
            d.arc([ex - 16, ey - 10, ex + 16, ey + 12], 200, 340, fill=(30, 18, 16, 255), width=5)
        elif eyes == "gold":
            pass
        else:
            d.ellipse([ex - 13, ey - 8, ex + 13, ey + 8], fill=(236, 228, 214, 255))
            d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(30, 18, 14, 255))
        d.arc([ex - 26, ey + 14, ex + 6, ey + 34], 200, 330, fill=(120, 84, 66, 255), width=3)
    if eyes == "gold":
        fox_eye(img, cx - 30, ey, 1.0, 0.9); fox_eye(img, cx + 30, ey, 1.0, 0.9)
        d = ImageDraw.Draw(img)
    d.line([(cx, ey + 14), (cx - 6, ey + 40), (cx + 4, ey + 42)], fill=(130, 90, 70, 255), width=4)
    if smile > 0:
        d.arc([cx - 30, ey + 36, cx + 30, ey + 36 + 30 * smile], 15, 165, fill=(100, 34, 34, 255), width=5)
    img.alpha_composite(shade(handsf, (w, h), GSKIN, 10, rim=rim))
    d = ImageDraw.Draw(img)
    if pose == "phone":
        x, y = arms[1][2]
        d.rounded_rectangle([x - 4, y - 56, x + 26, y + 14], 6, fill=(200, 40, 50, 255), outline=(240, 200, 200, 255), width=2)
    if pose == "bowl":
        x, y = cx, sy + 236
        d.chord([x - 90, y - 50, x + 90, y + 70], 0, 180, fill=(236, 232, 222, 255), outline=(170, 160, 150, 255), width=3)
        d.ellipse([x - 90, y - 18, x + 90, y + 22], fill=(220, 200, 160, 255))
        d.line([(x - 70, y - 2), (x + 70, y - 2)], fill=(250, 246, 236, 255), width=6)
    out = (img, cx, F)
    _HS[q] = out
    return out


def put_halmeoni(img, x, y, sc, alpha=1.0, **kw):
    spr, fx, fy = halmeoni(**kw)
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ the Gumiho: a woman in a white hanbok... and nine tails
_TL = {}


def tails_spr(n=9, phase=0, col=FOXW, rim=RIM, size=1.0):
    """n big fluffy fox tails fanning up and out from one point (the base at (500, 900) of a 1000x1000 canvas)."""
    key = (n, phase % 4, col, rim, round(size, 2))
    if key in _TL:
        return _TL[key]
    w, h = 1400, 1100
    bx, by = 700, 1000
    angs = [(-math.pi / 2) + (i - (n - 1) / 2) * (0.21 if n > 1 else 0) for i in range(n)]
    sway = math.sin(phase * math.pi / 2) * 0.06

    def tailsf(d, s):
        for i, a in enumerate(angs):
            a += sway * (1 if i % 2 else -1)
            L = 860 * (0.86 + 0.14 * math.cos(i * 1.7))
            pts_l, pts_r = [], []
            for u in np.linspace(0, 1, 18):
                bend = 0.4 * u * u * (1 if a > -math.pi / 2 else -1)
                aa = a + bend
                px = bx + math.cos(a) * L * u * 0.6 + math.cos(aa) * L * u * 0.4
                py = by + math.sin(a) * L * u * 0.6 + math.sin(aa) * L * u * 0.4
                wd = 14 + 58 * math.sin(math.pi * min(1, u * 0.92)) ** 0.6 * (1 - 0.3 * u)
                nx, ny = -math.sin(aa), math.cos(aa)
                pts_l.append((px + nx * wd, py + ny * wd)); pts_r.append((px - nx * wd, py - ny * wd))
            d.polygon([(x * s, y * s) for x, y in pts_l + pts_r[::-1]], fill=255)
    im = shade(tailsf, (w, h), col, 40, rim=rim, rim_strength=1.0)
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(9)
    a_ = np.asarray(im)[..., 3]
    for k in range(260):                                                # fur strokes
        x, y = r.uniform(0, w), r.uniform(0, h)
        if a_[int(y), int(x)] < 200:
            continue
        an = math.atan2(y - by, x - bx)
        d.line([(x, y), (x + math.cos(an) * 18, y + math.sin(an) * 18)], fill=tuple(int(c * 0.8) for c in col) + (255,), width=3)
    if size != 1.0:
        im = sc_spr(im, size)
    _TL[key] = im
    return im


_GS = {}


def gumiho(pose="stand", eyes="kind", tails=0, phase=0, ears=False, smile=1.0):
    """Front view, full body: a short white jeogori with a long red otgoreum ribbon, a full white chima to the ground,
    white kkotsin shoes peeking out, long straight black hair to the waist with a red daenggi ribbon, a too-pale face,
    red lips. eyes: kind (closed smiling arcs) / gold (glowing fox eyes). tails 0..9 fan out behind her hips. ears = fox
    ears rising out of her hair. pose: stand / reach. Returns (RGBA, feet_x, feet_y)."""
    q = (pose, eyes, tails, phase % 4, ears, round(smile, 1))
    if q in _GS:
        return _GS[q]
    w, h = 1400, 1700
    cx, F = 700, 1640
    hy, sy = 250, 400

    def hairb(d, s):
        d.ellipse([(cx - 92) * s, (hy - 112) * s, (cx + 92) * s, (hy + 70) * s], fill=255)
        d.polygon(P_((cx - 96, hy - 30), (cx - 120, 840), (cx + 120, 840), (cx + 96, hy - 30), s=s), fill=255)
        if ears:
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 40, hy - 90), (cx + sg * 110, hy - 250), (cx + sg * 100, hy - 60), s=s), fill=255)

    def chima(d, s):
        d.polygon(P_((cx - 120, 560), (cx + 120, 560), (cx + 230, F - 30), (cx + 200, F + 4), (cx - 200, F + 4), (cx - 230, F - 30), s=s), fill=255)

    def jeogori(d, s):
        d.polygon(P_((cx - 118, sy), (cx + 118, sy), (cx + 132, 600), (cx - 132, 600), s=s), fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 100 - 44) * s, (sy - 16) * s, (cx + sg * 100 + 44) * s, (sy + 64) * s], fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy_ = cx + sg * 116, sy + 30
        if pose == "reach" and sg == 1:
            arms[sg] = ((sx, sy_), (sx + 140, sy_ + 120), (sx + 260, sy_ + 120))
        else:
            arms[sg] = ((sx, sy_), (sx + sg * 40, sy_ + 170), (cx + sg * 40, sy_ + 300))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(56 * s), joint="curve")

    def handsf(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 20) * s, (y - 20) * s, (x + 20) * s, (y + 22) * s], fill=255)
            if pose == "reach" and sg == 1:
                for k in range(4):
                    d.line([(x * s, y * s), ((x + 60) * s, (y - 20 + k * 14) * s)], fill=255, width=int(10 * s))

    def headf(d, s):
        d.rectangle([(cx - 22) * s, (hy + 50) * s, (cx + 22) * s, (sy + 10) * s], fill=255)
        d.ellipse([(cx - 64) * s, (hy - 84) * s, (cx + 64) * s, (hy + 84) * s], fill=255)

    def hairf(d, s):
        d.chord([(cx - 72) * s, (hy - 100) * s, (cx + 72) * s, (hy + 10) * s], 180, 360, fill=255)
        for sg in (-1, 1):
            d.polygon(P_((cx + sg * 6, hy - 96), (cx + sg * 72, hy - 50), (cx + sg * 76, hy + 140), (cx + sg * 56, hy + 120), (cx + sg * 50, hy - 40), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(hairb, (w, h), (10, 8, 12), 40, rim=RIM, rim_strength=0.9))
    ch = shade(chima, (w, h), WHITE, 90, rim=RIM, rim_strength=0.8)
    cd = ImageDraw.Draw(ch)
    for k in range(7):                                                  # pleats
        x0 = cx - 100 + k * 33
        cd.line([(x0, 580), (cx - 200 + k * 67, F - 10)], fill=(196, 190, 184, 255), width=4)
    img.alpha_composite(ch)
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):                                                  # kkotsin shoes peeking out
        d.chord([cx + sg * 70 - 46, F - 22, cx + sg * 70 + 46, F + 14], 180, 360, fill=(246, 244, 240, 255))
    jg = shade(jeogori, (w, h), (246, 244, 240), 50, rim=RIM, rim_strength=0.8)
    img.alpha_composite(jg)
    img.alpha_composite(shade(armf, (w, h), (246, 244, 240), 22, rim=RIM, rim_strength=0.8))
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 70, sy - 6), (cx, sy + 120), (cx + 70, sy - 6), (cx + 40, sy - 6), (cx, sy + 70), (cx - 40, sy - 6)], fill=(236, 232, 226, 255))   # git collar
    d.ellipse([cx + 10, sy + 150, cx + 44, sy + 176], fill=(176, 20, 30, 255))     # otgoreum bow + long ribbons
    d.polygon([(cx + 24, sy + 164), (cx + 4, 600), (cx + 26, 600), (cx + 34, sy + 168)], fill=(170, 18, 28, 255))
    d.polygon([(cx + 30, sy + 164), (cx + 40, 560), (cx + 60, 560), (cx + 40, sy + 166)], fill=(150, 14, 24, 255))
    img.alpha_composite(shade(headf, (w, h), WSKIN, 30, rim=RIM, rim_strength=0.6))
    img.alpha_composite(shade(hairf, (w, h), (10, 8, 12), 20, rim=RIM, rim_strength=0.9))
    img.alpha_composite(shade(handsf, (w, h), WSKIN, 8, rim=RIM, rim_strength=0.6))
    d = ImageDraw.Draw(img)
    ey = hy + 6
    for sg in (-1, 1):
        ex = cx + sg * 28
        if eyes == "kind":
            d.arc([ex - 16, ey - 10, ex + 16, ey + 12], 200, 340, fill=(30, 18, 16, 255), width=5)
            d.line([(ex + sg * 14, ey - 2), (ex + sg * 26, ey - 10)], fill=(30, 18, 16, 255), width=4)   # a fox flick
        d.line([(ex - 18, ey - 26), (ex + 16, ey - 28 + 2 * sg)], fill=(40, 30, 30, 255), width=4)
    if eyes == "gold":
        fox_eye(img, cx - 28, ey, 1.0, 1.0); fox_eye(img, cx + 28, ey, 1.0, 1.0)
        d = ImageDraw.Draw(img)
    if smile > 0:
        d.chord([cx - 22, ey + 40, cx + 22, ey + 40 + 18 * smile + 6], 0, 180, fill=(176, 20, 34, 255))
    else:
        d.ellipse([cx - 14, ey + 44, cx + 14, ey + 58], fill=(176, 20, 34, 255))
    # the red daenggi ribbon at the end of the hair (seen as a little red tab under her hand line)
    d.rectangle([cx - 14, 800, cx + 14, 860], fill=(176, 20, 30, 255))
    TOP = 320                                                           # head-room for the tails
    full = Image.new("RGBA", (w, h + TOP), (0, 0, 0, 0))
    if tails:
        full.alpha_composite(tails_spr(tails, phase), (int(cx - 700), int(760 - 1000 + TOP)))
    full.alpha_composite(img, (0, TOP))
    out = (full, cx, F + TOP)
    _GS[q] = out
    return out


def put_gumiho(img, x, y, sc, alpha=1.0, aura=0.0, **kw):
    spr, fx, fy = gumiho(**kw)
    s_ = sc_spr(spr, sc)
    if aura > 0:
        al = s_.split()[3].filter(ImageFilter.GaussianBlur(max(4, 30 * sc)))
        lay = Image.new("RGBA", s_.size, (255, 170, 60, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.6)))
        img.alpha_composite(lay, (int(x - fx * sc), int(y - fy * sc)))
    return put_sprite(img, s_, x, y, fx * sc, fy * sc, alpha)


_SH = {}


def shadow_of(kind, tails, phase=0, length=1.25, widen=0.45, alpha=0.85):
    """The cast shadow of a figure, falling TOWARD the camera on the ground: the silhouette flipped at the feet,
    stretched long and widening (a trapezoid). kind: gumiho / halmeoni. Returns (RGBA, feet_x, feet_y=0)."""
    key = (kind, tails, phase % 4, length, widen)
    if key not in _SH:
        if kind == "gumiho":
            spr, fx, fy = gumiho("stand", "kind", tails, phase)
        else:
            spr, fx, fy = halmeoni("stand")
            if tails:
                ts = tails_spr(tails, phase, size=1.0)
                big = Image.new("RGBA", (1400, spr.height), (0, 0, 0, 0))
                big.alpha_composite(ts, (0, int(fy - 420 - 1000)))
                big.alpha_composite(spr, (int(700 - fx), 0)); spr = big; fx = 700
        al = spr.split()[3].crop((0, 0, spr.width, int(fy)))
        al = al.transpose(Image.FLIP_TOP_BOTTOM)
        w0, h0 = al.size
        ow, oh = int(w0 * (1 + widen)), int(h0 * length)
        a = widen * w0 / 2
        al = al.transform((ow, oh), Image.QUAD, data=(-a, 0, 0, h0, w0, h0, w0 + a, 0), resample=Image.BICUBIC)
        al = al.filter(ImageFilter.GaussianBlur(4))
        lay = Image.new("RGBA", (ow, oh), (4, 1, 2, 0)); lay.putalpha(al.point(lambda v: int(v * alpha)))
        _SH[key] = (lay, fx + a, 0)
    return _SH[key]


def put_wall_shadow(img, x, y, sc, box, tails=0, phase=0, alpha=0.85, dx=150, dy=250, grow=1.2):
    """Her shadow thrown UP onto the wall behind her by a light in front: the same silhouette, a little bigger and
    offset, clipped to the wall - and the tails show in it even when they do not show on her."""
    spr, fx, fy = gumiho("stand", "kind", tails, phase)
    s2 = sc * grow
    al = sc_spr(spr, s2).split()[3].filter(ImageFilter.GaussianBlur(3))
    ox, oy = int(x + dx - fx * s2), int(y + dy - fy * s2)
    lay = Image.new("L", (W, H), 0); lay.paste(al, (ox, oy))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle(box, fill=255)
    a = np.minimum(np.asarray(lay, np.float32), np.asarray(m, np.float32)) * alpha
    sh = Image.new("RGBA", (W, H), (6, 2, 4, 0)); sh.putalpha(Image.fromarray(a.astype(np.uint8)))
    img.alpha_composite(sh)
    return img


def put_shadow(img, x, y, sc, kind="gumiho", tails=0, phase=0, alpha=1.0, **kw):
    lay, fx, fy = shadow_of(kind, tails, phase, **kw)
    s_ = sc_spr(lay, sc)
    return put_sprite(img, s_, x, y, fx * sc, 0, alpha)


# ============================================================ the white fox (running, side view) + Nureongi the yellow dog
_FX = {}


def fox(phase=0.0, tails=9, dark=False):
    """A lean white fox running to the right, nine tails streaming behind. dark = a black shadow-fox."""
    q = (round(phase * 8) % 8, tails, dark)
    if q in _FX:
        return _FX[q]
    w, h = 1300, 700
    ph = 2 * math.pi * q[0] / 8
    G = 620
    col = (12, 6, 8) if dark else FOXW
    hx, hy = 1000, 330

    def bodyf(d, s):
        d.ellipse([560 * s, 300 * s, 920 * s, 450 * s], fill=255)
        d.polygon(P_((900, 320), (hx - 20, hy - 30), (hx + 40, hy + 30), (900, 430), s=s), fill=255)
        d.ellipse([(hx - 50) * s, (hy - 50) * s, (hx + 50) * s, (hy + 44) * s], fill=255)
        d.polygon(P_((hx + 20, hy - 30), (hx + 150, hy + 14), (hx + 20, hy + 40), s=s), fill=255)
        d.polygon(P_((hx - 40, hy - 30), (hx - 30, hy - 120), (hx + 6, hy - 40), s=s), fill=255)
        d.polygon(P_((hx - 6, hy - 40), (hx + 20, hy - 118), (hx + 34, hy - 30), s=s), fill=255)
        for k, (x0, sgn) in enumerate(((860, 1), (820, -1), (620, 1), (590, -1))):
            a = math.sin(ph + (0 if k % 2 == 0 else math.pi) + (k // 2) * 1.2)
            d.line([(x0 * s, 400 * s), ((x0 + 50 * a) * s, 510 * s), ((x0 + 90 * a) * s, (G - max(0, -a) * 50) * s)], fill=255, width=int(26 * s), joint="curve")

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for i in range(tails):                                              # tails streaming back
        def tl(d, s, i=i):
            a = math.pi + (i - (tails - 1) / 2) * 0.13
            pts_l, pts_r = [], []
            for u in np.linspace(0, 1, 14):
                wv = math.sin(ph * 1 + u * 4 + i) * 40 * u
                px = 600 + math.cos(a) * 560 * u; py = 360 + math.sin(a) * 560 * u + wv - 60 * u
                wd = 14 + 34 * math.sin(math.pi * min(1, u * 1.1)) * (1 - 0.5 * u)
                pts_l.append((px, py - wd)); pts_r.append((px, py + wd))
            d.polygon([(x * s, y * s) for x, y in pts_l + pts_r[::-1]], fill=255)
        img.alpha_composite(shade(tl, (w, h), col, 18, rim=RIM, rim_strength=1.0 if dark else 0.8))
    img.alpha_composite(shade(bodyf, (w, h), col, 40, rim=RIM, rim_strength=1.0 if dark else 0.9))
    fox_eye(img, hx + 30, hy - 6, 1.0, 0.7)
    out = (img, 800, G)
    _FX[q] = out
    return out


def put_fox(img, x, y, sc, phase=0.0, tails=9, dark=False, flip=False, alpha=1.0):
    spr, fx, fy = fox(phase, tails, dark)
    if flip:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT); fx = spr.width - fx
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


_DG = {}


def dog(phase=0.0, pose="stand", bark=0.0):
    """Nureongi: a sturdy yellow-tan Korean village dog seen from the side, facing right: pointed ears, a curled tail
    over its back, a pale chest. pose: stand / run / bark (front legs braced, head up, mouth open)."""
    q = (round(phase * 8) % 8, pose, round(bark, 1))
    if q in _DG:
        return _DG[q]
    w, h = 900, 700
    ph = 2 * math.pi * q[0] / 8
    G = 640
    hx, hy = (690, 250) if pose != "bark" else (700, 220)

    def bodyf(d, s):
        d.ellipse([230 * s, 240 * s, 640 * s, 440 * s], fill=255)
        d.ellipse([480 * s, 230 * s, 640 * s, 450 * s], fill=255)
        d.polygon(P_((560, 260), (620, 240), (hx - 10, hy - 30), (hx + 20, hy + 40), (620, 400), s=s), fill=255)
        tc = [(260, 290), (200, 220), (210, 150), (270, 140), (300, 190), (270, 240)]   # the curled tail
        d.line([(x * s, y * s) for x, y in tc], fill=255, width=int(44 * s), joint="curve")

    def headf(d, s):
        d.ellipse([(hx - 64) * s, (hy - 62) * s, (hx + 64) * s, (hy + 54) * s], fill=255)
        d.polygon(P_((hx + 20, hy - 30), (hx + 150, hy + 6), (hx + 150, hy + 36), (hx + 20, hy + 50), s=s), fill=255)
        d.polygon(P_((hx - 46, hy - 40), (hx - 30, hy - 130), (hx + 4, hy - 50), s=s), fill=255)
        d.polygon(P_((hx - 4, hy - 50), (hx + 26, hy - 126), (hx + 40, hy - 40), s=s), fill=255)

    def legsf(d, s):
        for k, (x0, side) in enumerate(((580, 1), (540, -1), (290, 1), (250, -1))):
            a = math.sin(ph + (0 if k % 2 == 0 else math.pi) + (k // 2) * math.pi / 2) * (1.0 if pose == "run" else 0.0)
            fx = x0 + 60 * a + (40 if pose == "bark" and k < 2 else 0)
            lift = max(0, -a) * 40
            pts = [(x0, 360), (x0 + 10 + 30 * a, 500), (fx + 10, G - lift)] if k < 2 else [(x0, 340), (x0 + 50 + 20 * a, 460), (x0 - 10 + 30 * a, 540), (fx, G - lift)]
            d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(40 * s), joint="curve")
            fxx, fyy = pts[-1]
            d.ellipse([(fxx - 24) * s, (fyy - 14) * s, (fxx + 28) * s, (fyy + 10) * s], fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(shade(legsf, (w, h), tuple(int(c * 0.85) for c in DOGY), 16, rim=RIM, rim_strength=0.9))
    img.alpha_composite(shade(bodyf, (w, h), DOGY, 60, rim=RIM, rim_strength=0.9))
    img.alpha_composite(shade(headf, (w, h), DOGY, 30, rim=RIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    d.chord([480, 330, 640, 450], 0, 180, fill=(236, 210, 170, 255))      # pale chest
    d.ellipse([hx + 136, hy + 2, hx + 162, hy + 26], fill=(20, 12, 10, 255))
    if bark > 0.2:
        d.polygon([(hx + 40, hy + 40), (hx + 150, hy + 36), (hx + 140, hy + 40 + 60 * bark), (hx + 40, hy + 48)], fill=(70, 20, 24, 255))
        for k in range(3):
            d.polygon([(hx + 100 + k * 16, hy + 36), (hx + 106 + k * 16, hy + 52), (hx + 112 + k * 16, hy + 36)], fill=(240, 236, 226, 255))
    else:
        d.line([(hx + 40, hy + 42), (hx + 140, hy + 34)], fill=(70, 40, 30, 255), width=4)
    d.ellipse([hx + 14, hy - 20, hx + 36, hy - 2], fill=(20, 12, 10, 255))
    d.ellipse([hx + 20, hy - 17, hx + 26, hy - 11], fill=(250, 240, 220, 255))
    out = (img, 440, G)
    _DG[q] = out
    return out


def put_dog(img, x, y, sc, phase=0.0, pose="stand", flip=False, alpha=1.0, bark=0.0):
    spr, fx, fy = dog(phase, pose, bark)
    if flip:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT); fx = spr.width - fx
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


# ============================================================ the big face (jump scares)
_BF = {}


def bface(kind="woman"):
    """kind: woman (her too-pale face up close, black hair, fox ears rising out of it, glowing amber slit eyes, a grin
    that is too wide with small fox fangs - no blood) / fox (a white fox head-on, snarling, ears back, amber eyes).
    Face centre (450, 560)."""
    if kind in _BF:
        return _BF[kind]
    w, h = 900, 1300
    cx, cy = 450, 560
    rnd = np.random.default_rng(17)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if kind == "woman":
        def hairb(d, s):
            d.ellipse([(cx - 280) * s, (cy - 460) * s, (cx + 280) * s, (cy + 80) * s], fill=255)
            d.polygon(P_((cx - 290, cy - 200), (cx - 330, h), (cx + 330, h), (cx + 290, cy - 200), s=s), fill=255)
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 110, cy - 380), (cx + sg * 300, cy - 700), (cx + sg * 290, cy - 300), s=s), fill=255)

        def facef(d, s):
            d.polygon(P_((cx - 190, cy - 300), (cx + 190, cy - 300), (cx + 210, cy - 40), (cx + 120, cy + 300), (cx, cy + 370), (cx - 120, cy + 300), (cx - 210, cy - 40), s=s), fill=255)
            d.ellipse([(cx - 205) * s, (cy - 380) * s, (cx + 205) * s, (cy + 40) * s], fill=255)
        img.alpha_composite(shade(hairb, (w, h), (10, 8, 12), 50, rim=RIM, rim_strength=0.7))
        d = ImageDraw.Draw(img)
        for sg in (-1, 1):                                              # white fur inside the ears
            d.polygon([(cx + sg * 150, cy - 400), (cx + sg * 280, cy - 640), (cx + sg * 260, cy - 360)], fill=(220, 214, 206, 255))
        img.alpha_composite(shade(facef, (w, h), (226, 218, 212), 120, rim=RIM, rim_strength=0.5))
        d = ImageDraw.Draw(img)
        d.polygon([(cx - 10, cy - 30), (cx + 10, cy - 30), (cx + 18, cy + 60), (cx - 18, cy + 60)], fill=(204, 194, 188, 255))
        d.chord([cx - 190, cy + 80, cx + 190, cy + 250], 0, 180, fill=(40, 6, 12, 255))   # the too-wide grin
        d.arc([cx - 192, cy + 60, cx + 192, cy + 252], 0, 180, fill=(160, 16, 30, 255), width=12)
        for k in range(16):
            x = cx - 170 + k * 21.5
            ln = 30 if k in (2, 13) else 16
            d.polygon([(x, cy + 162), (x + 10, cy + 162 + ln + 6 - abs(k - 7.5)), (x + 21, cy + 162)], fill=(236, 228, 214, 255))
        def hairf(d_, s):
            for sg in (-1, 1):
                pts = [(cx + sg * 10, cy - 460), (cx + sg * 230, cy - 380)]
                pts += zig((cx + sg * 240, cy - 300), (cx + sg * 250, h), 16, 18, rnd, side=sg)
                pts += [(cx + sg * 190, h)] + zig((cx + sg * 190, h - 40), (cx + sg * 160, cy - 240), 10, 12, rnd, side=sg) + [(cx + sg * 40, cy - 330)]
                d_.polygon(P_(*pts, s=s), fill=255)
        img.alpha_composite(shade(hairf, (w, h), (10, 8, 12), 30, rim=RIM, rim_strength=0.8))
        fox_eye(img, cx - 92, cy - 90, 1.0, 3.0); fox_eye(img, cx + 92, cy - 90, 1.0, 3.0)
    else:
        def headf(d, s):
            d.ellipse([(cx - 250) * s, (cy - 260) * s, (cx + 250) * s, (cy + 120) * s], fill=255)
            d.polygon(P_((cx - 250, cy - 100), (cx - 320, cy + 90), (cx - 70, cy + 320), (cx, cy + 350), (cx + 70, cy + 320), (cx + 320, cy + 90), (cx + 250, cy - 100), s=s), fill=255)
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 90, cy - 200), (cx + sg * 330, cy - 520), (cx + sg * 250, cy - 90), s=s), fill=255)
        tl = tails_spr(9, 1, size=1.3)
        img.alpha_composite(tint(tl, (0.7, 0.66, 0.64)), (int(cx - tl.width / 2), int(cy - 1000)))
        img.alpha_composite(shade(headf, (w, h), FOXW, 120, rim=RIM, rim_strength=0.9))
        d = ImageDraw.Draw(img)
        for sg in (-1, 1):
            d.polygon([(cx + sg * 130, cy - 230), (cx + sg * 300, cy - 470), (cx + sg * 240, cy - 140)], fill=(60, 30, 30, 255))
            d.polygon([(cx + sg * 300, cy - 470), (cx + sg * 330, cy - 520), (cx + sg * 310, cy - 420)], fill=(20, 12, 12, 255))
            d.line([(cx + sg * 60, cy + 250), (cx + sg * 230, cy + 200)], fill=(120, 110, 104, 255), width=4)
            d.line([(cx + sg * 60, cy + 262), (cx + sg * 220, cy + 250)], fill=(120, 110, 104, 255), width=4)
        d.chord([cx - 120, cy + 240, cx + 120, cy + 440], 0, 180, fill=(40, 8, 12, 255))       # the snarl
        for k in range(9):
            x = cx - 108 + k * 24
            d.polygon([(x, cy + 340), (x + 12, cy + 372 + (16 if k in (1, 7) else 0)), (x + 24, cy + 340)], fill=(236, 228, 214, 255))
        d.polygon([(cx - 40, cy + 280), (cx + 40, cy + 280), (cx, cy + 330)], fill=(10, 6, 6, 255))
        fox_eye(img, cx - 110, cy - 50, 1.0, 2.6); fox_eye(img, cx + 110, cy - 50, 1.0, 2.6)
    _BF[kind] = img
    return img


def put_bface(img, x, y, scale, t, kind="woman", tilt=0.0, aura=0.7, alpha=1.0):
    fimg = bface(kind)
    cxf, cyf = 450, 560
    g = fimg.rotate(tilt, resample=Image.BICUBIC, center=(cxf, cyf)) if tilt else fimg
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    if alpha < 1:
        g = with_alpha(g, alpha)
    gx, gy = int(x - cxf * scale), int(y - cyf * scale)
    if aura > 0:
        al = g.split()[3].filter(ImageFilter.GaussianBlur(30))
        lay = Image.new("RGBA", g.size, (255, 150, 40, 0)); lay.putalpha(al.point(lambda v: int(v * aura * alpha * 0.6)))
        img.alpha_composite(lay, (gx, gy))
    img.alpha_composite(g, (gx, gy))
    return img


def bface_full(t, t0, kind="woman", scale=1.3, y=880, bg=(5, 3, 3), tilt=0.0, x=540):
    img = Image.new("RGBA", (W, H), bg + (255,))
    return put_bface(img, x, y + 120 * ss(t, t0, t0 + 0.15), scale, t, kind=kind, aura=0.9, tilt=tilt)


# ============================================================ maples, ridges, shrine props
_MP = {}


def maple(h=900, seed=0, lit=1.0, bare=0.0):
    """An autumn maple: a dark crooked trunk and branches, a canopy of crimson leaf clusters, the moon side brighter,
    a few orange leaves. bare 0..1 thins the canopy."""
    key = (h, seed, round(lit, 1), round(bare, 1))
    if key in _MP:
        return _MP[key]
    r = np.random.default_rng(seed)
    w = int(h * 0.9)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx = w * 0.5 + r.uniform(-w * 0.05, w * 0.05)
    tw = max(3, int(h * 0.05))
    top = (bx + r.uniform(-w * 0.08, w * 0.08), h * 0.45)
    d.line([(bx, h), (bx + r.uniform(-10, 10) * h / 900, h * 0.75), top], fill=(14, 8, 10, 255), width=tw, joint="curve")
    ends = []
    for k in range(7):
        a = -math.pi / 2 + r.uniform(-1.2, 1.2)
        L = h * r.uniform(0.18, 0.32)
        p1 = (top[0] + math.cos(a) * L, top[1] + math.sin(a) * L * 0.9)
        d.line([top, p1], fill=(14, 8, 10, 255), width=max(2, tw // 2))
        ends.append(p1)
    ncl = int(60 * (1 - 0.7 * bare))
    for k in range(ncl):
        ex, ey = ends[k % len(ends)]
        x = ex + r.normal(0, h * 0.09); y = ey + r.normal(0, h * 0.06) - h * 0.02
        rr = h * r.uniform(0.04, 0.08)
        g = r.uniform(0.35, 0.6)
        c = (int(120 * g), int(14 * g), int(20 * g), 255)
        d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=c)
    for k in range(int(ncl * 3)):                                       # lit leaves on the moon side (upper left)
        ex, ey = ends[k % len(ends)]
        x = ex + r.normal(0, h * 0.1); y = ey + r.normal(0, h * 0.07) - h * 0.04
        if x > bx + h * 0.05 and r.random() < 0.7:
            continue
        s = h * r.uniform(0.008, 0.016)
        c = LEAFC[int(r.integers(0, len(LEAFC)))]
        k_ = lit * r.uniform(0.6, 1.0)
        leaf_shape(d, x, y, s, r.uniform(0, 6), (int(c[0] * k_), int(c[1] * k_), int(c[2] * k_), 255))
    _MP[key] = im
    return im


def ridges(img, y0, seed=1, cols=((30, 10, 20), (20, 8, 14), (12, 5, 9)), amp=160, fogk=0.5, t=0.0):
    """Three layered Korean mountain ridges with pine bumps, fog between them."""
    r = np.random.default_rng(seed)
    for i, c in enumerate(cols):
        d = ImageDraw.Draw(img)
        base = y0 + i * 70
        pts = [(0, H)]
        ph = r.uniform(0, 6)
        for x in range(-20, W + 40, 20):
            y = base - amp * (0.55 + 0.45 * math.sin(x / (260 - i * 40) + ph)) * (1 - 0.25 * i) - 18 * math.sin(x / 37 + ph * 2)
            pts.append((x, y))
            if r.random() < 0.5:                                        # pine bumps
                d.ellipse([x - 10, y - 16, x + 10, y + 4], fill=c + (255,))
        pts.append((W, H))
        d.polygon(pts, fill=c + (255,))
        if i < 2:
            fog(img, t, fogk * 0.5, int(base - 30), int(base + 90), speed=10 + 4 * i, col=(120, 40, 40), off=i * 200)


def obang_strips(d, x0, y0, x1, y1, n, t, rnd, sag=40, length=(40, 90), width=12, wind=1.0):
    """A rope with five-colour (obangsaek) cloth strips hanging from it, moving even with no wind."""
    cols = [(30, 70, 170), (200, 30, 36), (230, 190, 40), (240, 236, 228), (20, 18, 22)]
    pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + math.sin(u * math.pi) * sag) for u in np.linspace(0, 1, 24)]
    d.line(pts, fill=(170, 150, 110, 255), width=int(max(2, width // 3)))
    for i in range(n):
        u = (i + 0.5) / n
        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + math.sin(u * math.pi) * sag
        L = rnd.uniform(*length)
        sw_ = math.sin(t * 3 + i * 1.3) * L * 0.25 * wind
        c = cols[i % 5]
        d.polygon([(px - width / 2, py), (px + width / 2, py), (px + width / 2 + sw_, py + L), (px - width / 2 + sw_ * 0.8, py + L * 0.95)], fill=c + (255,))


def jangseung(h=700, kind="male"):
    """A carved wooden village guardian post: a tall hat (male) or a plain crown (female), huge round bulging eyes, a
    big nose, a toothy grin, a red-painted face, and a column of characters down the pole."""
    w = int(h * 0.32)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w / 2
    d.rectangle([cx - w * 0.36, h * 0.12, cx + w * 0.36, h], fill=(70, 46, 34, 255))
    if kind == "male":
        d.rectangle([cx - w * 0.3, 0, cx + w * 0.3, h * 0.12], fill=(16, 12, 12, 255))
        d.rectangle([cx - w * 0.48, h * 0.1, cx + w * 0.48, h * 0.14], fill=(16, 12, 12, 255))
    else:
        d.ellipse([cx - w * 0.36, h * 0.04, cx + w * 0.36, h * 0.2], fill=(60, 40, 30, 255))
    fc = (150, 40, 34, 255) if kind == "male" else (200, 120, 100, 255)
    d.rectangle([cx - w * 0.36, h * 0.14, cx + w * 0.36, h * 0.42], fill=fc)
    for sg in (-1, 1):
        ex, ey, er = cx + sg * w * 0.17, h * 0.21, w * 0.13
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(240, 232, 214, 255), outline=(10, 8, 8, 255), width=3)
        d.ellipse([ex - er * 0.45, ey - er * 0.45, ex + er * 0.45, ey + er * 0.45], fill=(10, 8, 8, 255))
        d.arc([ex - er * 1.5, ey - er * 1.9, ex + er * 1.5, ey + er * 0.2], 200, 340, fill=(10, 8, 8, 255), width=4)
    d.polygon([(cx, h * 0.24), (cx - w * 0.1, h * 0.33), (cx + w * 0.1, h * 0.33)], fill=(120, 30, 26, 255))
    d.rectangle([cx - w * 0.22, h * 0.355, cx + w * 0.22, h * 0.395], fill=(240, 232, 214, 255))
    for k in range(6):
        d.line([(cx - w * 0.22 + k * w * 0.088, h * 0.355), (cx - w * 0.22 + k * w * 0.088, h * 0.395)], fill=(10, 8, 8, 255), width=2)
    txt = "天下大將軍" if kind == "male" else "地下女將軍"
    f = kfont(max(10, int(w * 0.36)))
    for i, ch in enumerate(txt):
        d.text((cx, h * 0.48 + i * w * 0.42), ch, font=f, fill=(14, 10, 10, 255), anchor="mm")
    return im


def cairn(w=520, seed=3, lit=1.0):
    """A dolmudi: a mound of round field stones piled up by passers-by at the shrine."""
    r = np.random.default_rng(seed)
    h = int(w * 0.75)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(70):
        u = k / 70
        y = h - u * h * 0.85 - r.uniform(0, h * 0.08)
        half = (1 - u ** 1.3) * w * 0.48
        x = w / 2 + r.uniform(-half, half)
        rr = w * r.uniform(0.04, 0.08) * (1.2 - 0.5 * u)
        g = r.uniform(0.55, 1.0) * lit
        d.ellipse([x - rr, y - rr * 0.75, x + rr, y + rr * 0.75], fill=(int(64 * g), int(54 * g), int(56 * g), 255), outline=(14, 10, 10, 255), width=2)
        d.arc([x - rr * 0.8, y - rr * 0.7, x + rr * 0.4, y + rr * 0.2], 180, 270, fill=(int(160 * lit), 50, 40, 255), width=2)
    return im


def zelkova(h=1600, seed=5):
    """The shrine's old zelkova: a huge gnarled trunk, thick bare-ish limbs, a straw geumjul rope with white paper
    zigzags around it."""
    r = np.random.default_rng(seed)
    w = int(h * 1.1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx = w * 0.45
    tw = h * 0.16
    d.polygon([(bx - tw * 0.8, h), (bx - tw * 0.45, h * 0.55), (bx - tw * 0.3, h * 0.35), (bx + tw * 0.35, h * 0.35), (bx + tw * 0.5, h * 0.6), (bx + tw * 0.9, h)], fill=(22, 14, 14, 255))
    for k in range(9):
        a = -math.pi / 2 + r.uniform(-1.3, 1.3)
        p0 = (bx + r.uniform(-tw * 0.2, tw * 0.2), h * 0.4)
        L = h * r.uniform(0.3, 0.55)
        p1 = (p0[0] + math.cos(a) * L * 0.6, p0[1] + math.sin(a) * L * 0.6)
        p2 = (p1[0] + math.cos(a + r.uniform(-0.5, 0.5)) * L * 0.5, p1[1] + math.sin(a) * L * 0.4)
        d.line([p0, p1, p2], fill=(20, 12, 12, 255), width=int(tw * r.uniform(0.12, 0.25)), joint="curve")
        for j in range(4):
            q = (p2[0] + r.uniform(-80, 80), p2[1] + r.uniform(-90, 10))
            d.line([p2, q], fill=(20, 12, 12, 255), width=4)
    for k in range(40):                                                 # bark ridges lit red
        x = bx + r.uniform(-tw * 0.6, tw * 0.2); y = r.uniform(h * 0.4, h)
        d.line([(x, y), (x + r.uniform(-8, 8), y + r.uniform(40, 120))], fill=(70, 24, 20, 255), width=4)
    ry = h * 0.66                                                       # the straw rope + white paper zigzags
    d.line([(bx - tw * 0.62, ry - 10), (bx + tw * 0.68, ry + 14)], fill=(176, 150, 90, 255), width=int(h * 0.018))
    for k in range(6):
        x = bx - tw * 0.5 + k * tw * 0.22
        y = ry + k * 4
        d.polygon([(x, y), (x + 16, y + 26), (x + 4, y + 30), (x + 20, y + 60), (x + 8, y + 64), (x + 18, y + 90), (x - 6, y + 40), (x + 6, y + 36), (x - 8, y + 10)], fill=(240, 236, 226, 255))
    return im


# ============================================================ the mountain road (one-point perspective)
class Road:
    """Down the middle of a two-lane mountain road at night: asphalt, a double yellow centre line, white edge lines, a
    W-beam guardrail on the right, sodium-white lamps on the left, a green DALJAE sign, autumn maples on both sides,
    three ridges and the red moon. far='village': the bottom of the pass - rice stubble on both sides, a few hanok roofs
    with lit windows at the end of the road. z = distance, side = metres right of the centre."""
    VX, VY, F, EYE = 540, 820, 360, 1180

    def x(self, z, side):
        return self.VX + side * self.F / z

    def y(self, z, hgt=0.0):
        return self.VY + (self.EYE - hgt * self.F) / z

    def at(self, z, side):
        return self.x(z, side), self.y(z), 0.7 / z

    def __init__(self, far="pass"):
        self.far = far
        out = to_img(moon_sky(moon=(760, 360), r=104, top=(4, 2, 6), mid=(38, 8, 16), bot=(104, 24, 26), ym=0.5))
        ridges(out, self.VY - 40, seed=4 if far == "pass" else 8)
        d = ImageDraw.Draw(out)
        r = np.random.default_rng(23)
        zs = [1.02, 120]
        if far == "village":
            for sg in (-1, 1):                                          # rice stubble fields
                d.polygon([(self.x(1.02, sg * 2.2), self.y(1.02)), (self.x(120, sg * 2.2), self.y(120)), (W / 2 + sg * 3000, self.y(120)), (W / 2 + sg * 3000, H)], fill=(40, 30, 16, 255))
            for k in range(60):
                z = 1.3 * 1.07 ** k
                for sg in (-1, 1):
                    xa, xb = self.x(z, sg * 2.4), W / 2 + sg * 2000
                    d.line([(xa, self.y(z)), (xb, self.y(z))], fill=(64, 46, 22, 255), width=max(1, int(6 / z)))
            for k in range(7):                                          # hanok roofs at the end of the road
                xx = self.x(70, -10 + k * 3.4); yy = self.y(70)
                d.rectangle([xx - 30, yy - 40, xx + 30, yy], fill=(30, 22, 20, 255))
                d.polygon([(xx - 50, yy - 36), (xx - 30, yy - 62), (xx + 30, yy - 62), (xx + 50, yy - 36), (xx + 54, yy - 44), (xx - 54, yy - 44)], fill=(14, 12, 16, 255))
            self.windows = [(self.x(70, -10 + k * 3.4) + 8, self.y(70) - 18) for k in range(7) if k % 2 == 0]
        L_ = [(self.x(z, -1.9), self.y(z)) for z in zs]; R_ = [(self.x(z, 1.9), self.y(z)) for z in zs]
        d.polygon([L_[0], L_[1], R_[1], R_[0]], fill=(30, 28, 32, 255))
        for sd in (-1.75, 1.75):
            d.line([(self.x(1.02, sd), self.y(1.02)), (self.x(120, sd), self.y(120))], fill=(150, 146, 140, 255), width=8)
        for sd in (-0.06, 0.06):
            d.line([(self.x(1.02, sd), self.y(1.02)), (self.x(120, sd), self.y(120))], fill=(220, 170, 30, 255), width=7)
        a = to_arr(out)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        road = (np.abs(xx - self.VX) < (yy - self.VY) * 1.9 * self.F / self.EYE) & (yy > self.VY)
        a += (road * np.clip((yy - self.VY) / 900, 0, 1) * 16)[..., None] * np.array([1.4, 0.8, 0.8], np.float32)
        out = to_img(a)
        d = ImageDraw.Draw(out)
        if far == "pass":                                               # the guardrail on the right
            pz = [1.6 * 1.25 ** k for k in range(22)]
            for z in pz:
                x0, yb, yt = self.x(z, 2.3), self.y(z), self.y(z, 0.8)
                d.line([(x0, yb), (x0, yt)], fill=(70, 64, 66, 255), width=max(2, int(0.12 * self.F / z)))
            for hgt, wd in ((0.72, 0.16), (0.55, 0.1)):
                pts = [(self.x(z, 2.25), self.y(z, hgt)) for z in [1.02] + pz]
                d.line(pts, fill=(118, 112, 112, 255), width=max(3, int(wd * self.F / 1.5)))
                d.line([(p[0], p[1] - 3) for p in pts], fill=(200, 70, 56, 255), width=2)
        # maples (and in the village, a persimmon or two), far to near
        trees = []
        z = 80.0
        while z > 1.7:
            for sg in (-1, 1):
                if far == "pass" or r.random() < 0.25:
                    trees.append((z * r.uniform(0.95, 1.05), sg * (2.8 + r.uniform(0, 1.6)), int(r.integers(0, 999))))
            z *= 0.86
        trees.sort(key=lambda c: -c[0])
        for (z, side, seed) in trees:
            hh = 7.5 * self.F / z
            if hh < 14:
                continue
            sp = maple(int(min(hh, 1500)), seed % 30, lit=1.0 if z > 3 else 0.7)
            if sp.height != int(hh):
                sp = sc_spr(sp, hh / sp.height)
            out.alpha_composite(sp, (int(self.x(z, side) - sp.width / 2), int(self.y(z) - sp.height)))
        d = ImageDraw.Draw(out)
        self.lamps = []
        for z in (4.0, 11.0, 26.0, 55.0):                               # lamp posts on the left
            xx, yb, yt = self.x(z, -2.4), self.y(z), self.y(z, 8.0)
            s_ = self.F / z
            d.line([(xx, yb), (xx, yt)], fill=(40, 38, 42, 255), width=max(2, int(0.16 * s_)))
            d.line([(xx, yt), (xx + 1.0 * s_, yt + 0.1 * s_)], fill=(40, 38, 42, 255), width=max(2, int(0.12 * s_)))
            self.lamps.append((xx + 1.0 * s_, yt + 0.25 * s_, s_))
        if far == "pass":                                               # the green road sign
            z = 6.0; s_ = self.F / z
            xx, yb = self.x(z, 2.9), self.y(z)
            d.line([(xx, yb), (xx, self.y(z, 3.2))], fill=(60, 60, 64, 255), width=max(2, int(0.1 * s_)))
            bx0, by0 = xx - 1.3 * s_, self.y(z, 4.4)
            d.rounded_rectangle([bx0, by0, bx0 + 2.6 * s_, by0 + 1.3 * s_], int(0.12 * s_), fill=(14, 100, 70, 255), outline=(230, 236, 230, 255), width=3)
            d.text((bx0 + 1.3 * s_, by0 + 0.42 * s_), "달재", font=kfont(0.5 * s_), fill=(246, 246, 240, 255), anchor="mm")
            d.text((bx0 + 1.3 * s_, by0 + 0.95 * s_), "DALJAE PASS", font=font(INTER_SB, int(0.26 * s_)), fill=(246, 246, 240, 255), anchor="mm")
        self.plate = out

    def frame(self, t, mid=None, front=None, fog_k=0.5, lamp_k=1.0, flicker=0.0, taillights=None, leaves=1.0, windows=1.0):
        img = self.plate.copy()
        a = to_arr(img)
        for i, (lx, ly, s_) in enumerate(self.lamps):
            fl = 1.0 - (flicker * (math.sin(t * 37 + i * 3) > 0.6) if i == 0 else 0)
            add_glow(a, gsp(max(6, int(0.35 * s_)), (255, 236, 210), 1.4), lx, ly, 0.9 * lamp_k * fl)
            add_glow(a, gsp(max(20, int(2.2 * s_)), (255, 170, 120), 2.0), lx, ly + 0.5 * s_, 0.35 * lamp_k * fl)
        if self.far == "village":
            for (wx, wy) in self.windows:
                add_glow(a, gsp(10, (255, 200, 120), 1.4), wx, wy, 0.9 * windows)
                add_glow(a, gsp(40, (255, 160, 80), 2.0), wx, wy, 0.3 * windows)
        if taillights is not None:                                      # the last bus pulling away
            z = taillights
            for sd in (-0.7, 0.7):
                add_glow(a, gsp(max(5, int(8 / z * 6)), (255, 40, 30), 1.3), self.x(z, 0.9 + sd), self.y(z, 0.8), 1.0)
        img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, fog_k * 0.6, self.VY - 140, self.VY + 160, speed=14, col=(130, 50, 44))
        fog(img, t, fog_k * 0.35, self.VY + 200, 1700, speed=22, col=(80, 50, 50), off=260)
        if leaves:
            falling_leaves(img, t, n=int(24 * leaves), seed=5)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_RD = {}


def road(far="pass"):
    if far not in _RD:
        _RD[far] = Road(far)
    return _RD[far]


def shrine_spr(h=900, t=0.0):
    """The seonangdang by the road: the old zelkova, a cairn, two jangseung posts and five-colour cloths."""
    w = int(h * 1.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    z = zelkova(h, 5)
    im.alpha_composite(z, (int(w * 0.45 - z.width * 0.45), 0))
    d = ImageDraw.Draw(im)
    obang_strips(d, w * 0.18, h * 0.32, w * 0.75, h * 0.28, 16, t, np.random.default_rng(2), sag=h * 0.06, length=(h * 0.05, h * 0.12), width=max(4, h * 0.016))
    c = cairn(int(h * 0.5), 3)
    im.alpha_composite(c, (int(w * 0.55), int(h - c.height)))
    for k, kind in enumerate(("male", "female")):
        j = jangseung(int(h * 0.55), kind)
        im.alpha_composite(j, (int(w * 0.08 + k * j.width * 1.3), int(h - j.height)))
    return im


# ============================================================ the bus stop at the top of the pass
class BusStop:
    """Front view of a little rural bus shelter at the top of the pass: a blue tin roof on two posts, a back panel with a
    faded timetable and 버스정류장, a wooden bench, one cold fluorescent tube; the round blue bus-stop sign on a pole;
    maples and a ridge behind, the red moon; the road in front, where shadows fall toward you."""
    GY = 1260

    def __init__(self):
        out = to_img(moon_sky(moon=(250, 330), r=96, top=(4, 2, 6), mid=(36, 8, 16), bot=(96, 22, 26), ym=0.5))
        ridges(out, 900, seed=11)
        r = np.random.default_rng(7)
        for k in range(9):
            x = r.uniform(-80, W + 80); hh = r.uniform(700, 1000)
            sp = maple(int(hh), int(r.integers(0, 30)), lit=0.8)
            out.alpha_composite(sp, (int(x - sp.width / 2), int(self.GY + 40 - sp.height)))
        d = ImageDraw.Draw(out)
        d.rectangle([0, self.GY, W, H], fill=(28, 26, 30, 255))          # road
        d.line([(0, self.GY + 4), (W, self.GY + 4)], fill=(120, 116, 110, 255), width=6)
        for k in range(2):
            d.line([(0, 1560 + k * 16), (W, 1560 + k * 16)], fill=(200, 156, 30, 255), width=8)
        x0, x1, yt = 250, 830, 720
        d.rectangle([x0 + 20, yt + 40, x1 - 20, self.GY - 10], fill=(96, 92, 98, 255))     # back panel (lit by headlights)
        d.rectangle([x0 + 60, yt + 120, x0 + 250, yt + 380], fill=(150, 146, 132, 255))     # timetable
        for k in range(9):
            d.line([(x0 + 76, yt + 150 + k * 24), (x0 + 234, yt + 150 + k * 24)], fill=(80, 78, 72, 255), width=4)
        d.text((x0 + 155, yt + 132), "시간표", font=kfont(26), fill=(40, 40, 40, 255), anchor="mm")
        d.rectangle([x0 + 300, yt + 48, x1 - 40, yt + 88], fill=(30, 90, 160, 255))
        d.text(((x0 + 300 + x1 - 40) / 2, yt + 68), "버스정류장  달재", font=kfont(26), fill=(250, 250, 246, 255), anchor="mm")
        self.panel = (x0 + 20, yt + 40, x1 - 20, self.GY - 10)
        for xx in (x0, x1):                                             # posts
            d.rectangle([xx - 12, yt, xx + 12, self.GY], fill=(90, 96, 104, 255))
        d.polygon([(x0 - 70, yt), (x1 + 70, yt), (x1 + 50, yt - 60), (x0 - 50, yt - 60)], fill=(30, 80, 140, 255))   # tin roof
        d.line([(x0 - 70, yt), (x1 + 70, yt)], fill=(200, 80, 60, 255), width=4)
        d.rectangle([x0 + 40, self.GY - 150, x1 - 40, self.GY - 120], fill=(110, 70, 40, 255))    # bench
        for xx in (x0 + 80, x1 - 80):
            d.rectangle([xx - 8, self.GY - 120, xx + 8, self.GY - 10], fill=(60, 60, 64, 255))
        sx = 950                                                        # bus stop sign
        d.line([(sx, self.GY + 40), (sx, 760)], fill=(140, 140, 146, 255), width=12)
        d.ellipse([sx - 70, 640, sx + 70, 780], fill=(30, 90, 170, 255), outline=(240, 240, 240, 255), width=6)
        d.rounded_rectangle([sx - 38, 676, sx + 38, 740], 10, fill=(250, 250, 250, 255))
        d.rectangle([sx - 30, 684, sx + 30, 706], fill=(30, 90, 170, 255))
        for sg in (-1, 1):
            d.ellipse([sx + sg * 20 - 8, 732, sx + sg * 20 + 8, 748], fill=(20, 20, 20, 255))
        self.plate = out
        self.tube = ((x0 + x1) / 2, yt + 20)

    def frame(self, t, mid=None, front=None, tube=1.0, flicker=0.0, leaves=0.6):
        img = self.plate.copy()
        d = ImageDraw.Draw(img)
        on = tube * (1.0 - (flicker * (math.sin(t * 41) * math.sin(t * 13) > 0.25)))
        tx, ty = self.tube
        d.rounded_rectangle([tx - 180, ty - 8, tx + 180, ty + 8], 6, fill=(int(120 + 130 * on), int(120 + 130 * on), int(130 + 125 * on), 255))
        a = to_arr(img)
        add_glow(a, gsp(220, (190, 220, 255), 2.0), tx, ty + 140, 0.55 * on)
        add_glow(a, gsp(380, (160, 190, 230), 2.2), tx, self.GY + 60, 0.35 * on)
        img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, 0.35, 950, 1300, speed=12, col=(120, 50, 46))
        if leaves:
            falling_leaves(img, t, n=int(20 * leaves), seed=8)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_BS = None


def busstop():
    global _BS
    if _BS is None:
        _BS = BusStop()
    return _BS


# ============================================================ hiding behind the shrine's stone cairn
class ShrineHide:
    """A low close view at the shrine: the zelkova's trunk with its straw rope rising out of frame, five-colour cloths
    on a rope across the branches, the two jangseung posts staring, the red moon through the limbs, fallen maple
    leaves on the ground; a big stone cairn on the left that Min-jun hides behind; the road on the right."""
    GY = 1700

    def __init__(self):
        out = to_img(moon_sky(moon=(820, 300), r=110, top=(4, 2, 6), mid=(40, 8, 16), bot=(90, 22, 24), ym=0.45))
        ridges(out, 1000, seed=17)
        z = zelkova(2300, 9)
        out.alpha_composite(z, (-560, self.GY - 2300 + 60))
        for k, (kind, x) in enumerate((("male", 640), ("female", 840))):
            j = jangseung(820 - 60 * k, kind)
            out.alpha_composite(tint(j, (0.85, 0.8, 0.8)), (int(x - j.width / 2), int(self.GY - 120 - j.height)))
        d = ImageDraw.Draw(out)
        d.rectangle([0, self.GY - 140, W, H], fill=(26, 16, 14, 255))
        d.polygon([(560, self.GY - 140), (W, self.GY - 160), (W, H), (760, H)], fill=(32, 30, 34, 255))   # the road edge
        r = np.random.default_rng(12)
        for k in range(140):
            x, y = r.uniform(0, W), r.uniform(self.GY - 120, H)
            c = LEAFC[k % len(LEAFC)]
            g = r.uniform(0.35, 0.8)
            leaf_shape(d, x, y, r.uniform(7, 15), r.uniform(0, 6), (int(c[0] * g), int(c[1] * g), int(c[2] * g), 255))
        self.plate = out
        self.cairn = cairn(720, 7, lit=0.8)

    def frame(self, t, mid=None, wind=1.0, moon_k=1.0):
        img = self.plate.copy()
        d = ImageDraw.Draw(img)
        obang_strips(d, 120, 360, 1000, 470, 22, t, np.random.default_rng(3), sag=90, length=(90, 200), width=26, wind=wind)
        a = to_arr(img); add_glow(a, gsp(380, (200, 40, 30), 2.0), 820, 360, 0.5 * moon_k); img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, 0.4, 1350, 1800, speed=16, col=(110, 46, 40))
        return img

    def front(self, img, t):
        img.alpha_composite(self.cairn, (400, self.GY + 170 - self.cairn.height))
        lf = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lf)
        for k in range(8):                                              # blurred foreground leaves
            x = (k * 170 + t * 30) % (W + 200) - 100
            leaf_shape(d, x, 1820 + 40 * math.sin(k), 60, k + t * 0.3, LEAFC[k % 5] + (230,))
        img.alpha_composite(lf.filter(ImageFilter.GaussianBlur(8)))
        return img


_SHH = None


def shrinehide():
    global _SHH
    if _SHH is None:
        _SHH = ShrineHide()
    return _SHH


# ============================================================ the rice field at the bottom of the pass (side view)
def hanok_house(w=700, lit=1.0, gate=0.0):
    """A hanok seen from the side of the field: a stone-and-clay wall with a tile cap, a wooden double gate under a little
    tiled roof (gate 0..1 = how open), the curved tiled roof of the house behind with one lit paper window, a persimmon
    tree heavy with orange fruit leaning over the wall."""
    h = int(w * 0.9)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(4)
    ry = h * 0.25                                                       # main roof
    d.rectangle([w * 0.15, ry + h * 0.08, w * 0.85, h * 0.62], fill=(52, 40, 34, 255))
    d.rectangle([w * 0.55, ry + h * 0.12, w * 0.7, ry + h * 0.28], fill=(int(120 + 120 * lit), int(90 + 100 * lit), int(50 + 60 * lit), 255))
    for k in range(4):
        d.line([(w * 0.55 + k * w * 0.05, ry + h * 0.12), (w * 0.55 + k * w * 0.05, ry + h * 0.28)], fill=(50, 34, 24, 255), width=3)
    pts = [(w * 0.02, ry + h * 0.02)]
    for u in np.linspace(0, 1, 30):
        pts.append((w * (0.02 + 0.96 * u), ry + h * 0.1 - math.sin(u * math.pi) * h * 0.02 - (abs(u - 0.5) * 2) ** 3 * h * 0.08))
    pts += [(w * 0.98, ry + h * 0.02), (w * 0.8, ry - h * 0.12), (w * 0.2, ry - h * 0.12)]
    d.polygon(pts, fill=(18, 18, 24, 255))
    for k in range(30):
        x = w * (0.05 + k * 0.031)
        d.line([(x, ry - h * 0.1), (x, ry + h * 0.08)], fill=(34, 34, 42, 255), width=3)
    wy = h * 0.6                                                        # the wall + tile cap
    d.rectangle([0, wy, w, h], fill=(70, 56, 46, 255))
    for k in range(40):
        x, y = r.uniform(0, w), r.uniform(wy + 10, h - 10)
        rr = r.uniform(10, 22)
        d.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=(96, 82, 70, 255), outline=(40, 30, 26, 255), width=2)
    d.polygon([(-10, wy + 6), (w + 10, wy + 6), (w, wy - 24), (0, wy - 24)], fill=(18, 18, 24, 255))
    gx0, gx1 = w * 0.36, w * 0.64                                      # the gate
    d.rectangle([gx0 - 14, wy - 50, gx1 + 14, h], fill=(16, 10, 8, 255))
    d.polygon([(gx0 - 60, wy - 40), (gx1 + 60, wy - 40), (gx1 + 20, wy - 100), (gx0 - 20, wy - 100)], fill=(18, 18, 24, 255))
    gw = (gx1 - gx0) / 2
    for sg, xe in ((-1, gx0), (1, gx1)):
        ww = gw * (1 - 0.8 * gate)
        x0, x1 = (xe, xe + ww) if sg < 0 else (xe - ww, xe)
        d.rectangle([x0, wy - 30, x1, h], fill=(96, 64, 40, 255), outline=(40, 26, 18, 255), width=3)
        for k in range(3):
            d.line([(x0 + 4, wy + k * (h - wy) / 3), (x1 - 4, wy + k * (h - wy) / 3)], fill=(60, 60, 66, 255), width=5)
    if gate > 0:
        d.rectangle([gx0 + gw * 0.8 * gate * 0 + gw * (1 - 0.8 * gate), wy - 30, gx1 - gw * (1 - 0.8 * gate), h], fill=(255, 196, 110, 255))
    tx, ty = w * 0.9, wy                                               # persimmon tree
    d.line([(tx, h), (tx - 30, wy - 120), (tx - 120, wy - 260)], fill=(20, 12, 10, 255), width=18, joint="curve")
    d.line([(tx - 30, wy - 120), (tx + 60, wy - 240)], fill=(20, 12, 10, 255), width=12)
    for k in range(22):
        x = tx - 160 + r.uniform(0, 260); y = wy - 300 + r.uniform(0, 200)
        d.line([(x, y - 12), (x, y)], fill=(20, 12, 10, 255), width=3)
        d.ellipse([x - 12, y - 2, x + 12, y + 20], fill=(236, 110, 20, 255))
        d.ellipse([x - 6, y + 2, x, y + 8], fill=(255, 190, 110, 255))
    return im


class Field:
    """Side view across a harvested rice field at night: the red moon over three ridges, rows of stubble, round white
    silage bales, a dry irrigation ditch with reeds in the foreground; Grandma's hanok slides in from the right.
    Everything scrolls with the camera (cam = metres travelled)."""
    GY = 1160

    def __init__(self):
        out = to_img(moon_sky(moon=(300, 360), r=120, top=(4, 2, 6), mid=(40, 8, 16), bot=(110, 26, 26), ym=0.5))
        ridges(out, 820, seed=21, amp=200)
        self.sky = out
        r = np.random.default_rng(31)
        mid = Image.new("RGBA", (W * 3, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(mid)
        d.rectangle([0, 120, W * 3, 900], fill=(50, 36, 20, 255))
        for k in range(40):
            y = 130 + k ** 1.45 * 2.4
            d.line([(0, y), (W * 3, y)], fill=(74, 54, 28, 255), width=max(1, int(1 + k * 0.15)))
        for k in range(16):                                             # silage bales ("dinosaur eggs")
            x = r.uniform(0, W * 3); y = r.uniform(140, 300); s = r.uniform(40, 80)
            d.ellipse([x - s, y - s * 0.85, x + s, y + s * 0.35], fill=(214, 212, 206, 255))
            d.arc([x - s * 0.8, y - s * 0.7, x + s * 0.4, y + s * 0.1], 180, 270, fill=(255, 120, 90, 255), width=3)
            d.ellipse([x - s, y + s * 0.2, x + s, y + s * 0.5], fill=(20, 14, 10, 160))
        self.mid = mid
        fr = Image.new("RGBA", (W * 3, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        for k in range(260):                                            # reeds
            x = r.uniform(0, W * 3); hh = r.uniform(120, 380)
            lean = r.uniform(-40, 40)
            d.line([(x, 520), (x + lean, 520 - hh)], fill=(30, 22, 14, 255), width=int(r.uniform(3, 7)))
            if r.random() < 0.4:
                d.ellipse([x + lean - 8, 520 - hh - 30, x + lean + 8, 520 - hh + 4], fill=(150, 90, 70, 255))
        self.front_l = fr.filter(ImageFilter.GaussianBlur(5))
        self.house = hanok_house(760, 1.0, 0.0)

    def frame(self, t, cam, mid=None, front=None, house_x=None, gate=0.0):
        img = self.sky.copy()
        ox = int((cam * 60) % W)
        img.alpha_composite(self.mid.crop((ox, 0, ox + W, 900)), (0, self.GY - 120))
        if house_x is not None:
            hs = self.house if gate <= 0 else hanok_house(760, 1.0, gate)
            img.alpha_composite(hs, (int(house_x), int(self.GY + 20 - hs.height)))
            if gate > 0:
                a = to_arr(img); add_glow(a, gsp(220, (255, 190, 100), 2.0), house_x + 380, self.GY - 80, 0.7 * gate); img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        fog(img, t, 0.35, 950, 1300, speed=30, col=(110, 50, 44))
        of = int((cam * 150) % W)
        img.alpha_composite(self.front_l.crop((of, 0, of + W, 520)), (0, H - 520))
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_FD = None


def field():
    global _FD
    if _FD is None:
        _FD = Field()
    return _FD


# ============================================================ Grandma's courtyard (inside the gate)
class Yard:
    """From inside Grandma's courtyard toward the gate: the wooden double gate under its tiled roof, stone walls with tile
    caps, the jangdokdae (a stone platform crowded with brown onggi jars) on the left, the persimmon tree on the right,
    a bare bulb over the gate, the edge of the wooden maru porch in the foreground. dawn=True: grey-pink morning."""
    GY = 1500

    def __init__(self, dawn=False):
        self.dawn = dawn
        if dawn:
            out = to_img(vgrad((60, 56, 70), (150, 110, 110), (200, 150, 130), ym=0.55))
        else:
            out = to_img(moon_sky(moon=(830, 320), r=90, top=(4, 2, 6), mid=(36, 8, 16), bot=(90, 22, 24), ym=0.5))
        ridges(out, 820, seed=27, cols=((50, 40, 54), (40, 32, 44), (30, 24, 34)) if dawn else ((30, 10, 20), (20, 8, 14), (12, 5, 9)))
        d = ImageDraw.Draw(out)
        wy = 1050
        wc = (96, 84, 76) if dawn else (54, 42, 38)
        d.rectangle([0, wy, W, self.GY], fill=wc + (255,))
        r = np.random.default_rng(6)
        for k in range(90):
            x, y = r.uniform(0, W), r.uniform(wy + 10, self.GY - 10)
            rr = r.uniform(14, 30)
            g = 1.3 if dawn else 1.0
            d.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=(int(80 * g), int(68 * g), int(60 * g), 255), outline=(30, 22, 20, 255), width=2)
        d.polygon([(-10, wy + 8), (W + 10, wy + 8), (W, wy - 30), (0, wy - 30)], fill=(20, 20, 26, 255))
        gx0, gx1 = 370, 710
        d.rectangle([gx0 - 26, wy - 80, gx1 + 26, self.GY], fill=(18, 12, 10, 255))
        d.polygon([(gx0 - 110, wy - 70), (gx1 + 110, wy - 70), (gx1 + 40, wy - 170), (gx0 - 40, wy - 170)], fill=(18, 18, 24, 255))
        for k in range(16):
            x = gx0 - 90 + k * 34
            d.line([(x, wy - 160), (x, wy - 72)], fill=(34, 34, 42, 255), width=3)
        self.gate = (gx0, gx1, wy - 50)
        d.rectangle([0, self.GY, W, H], fill=((120, 100, 80) if dawn else (40, 30, 26)) + (255,))
        jx = 20                                                          # jangdokdae
        d.rectangle([jx, self.GY - 60, jx + 330, self.GY + 10], fill=(70, 66, 64, 255))
        for k, (x, s) in enumerate(((60, 1.0), (150, 1.3), (250, 1.1), (100, 0.7), (210, 0.75), (300, 0.8))):
            y = self.GY - 60 - (40 if k >= 3 else 0)
            ww, hh = 50 * s, 90 * s
            jc = (110, 60, 36) if dawn else (64, 34, 22)
            d.ellipse([x - ww, y - hh, x + ww, y], fill=jc + (255,))
            d.ellipse([x - ww * 0.6, y - hh - 12 * s, x + ww * 0.6, y - hh + 10 * s], fill=tuple(int(c * 0.7) for c in jc) + (255,))
            d.arc([x - ww * 0.8, y - hh * 0.9, x, y - hh * 0.2], 180, 260, fill=(255, 120, 80, 255) if not dawn else (240, 200, 170, 255), width=3)
        hp = hanok_house(700, 0.0, 0.0)                                 # (reuse the persimmon: crop its right part)
        out.alpha_composite(hp.crop((440, 0, 700, 420)), (850, wy - 360))
        self.plate = out

    def frame(self, t, mid=None, front=None, bulb=1.0, gate=0.0, light_under=0.0):
        img = self.plate.copy()
        d = ImageDraw.Draw(img)
        gx0, gx1, gy = self.gate
        gw = (gx1 - gx0) / 2
        for sg in (-1, 1):
            ww = gw * (1 - 0.85 * gate)
            x0, x1 = (gx0, gx0 + ww) if sg < 0 else (gx1 - ww, gx1)
            d.rectangle([x0, gy, x1, self.GY], fill=(110, 76, 48, 255) if self.dawn else (70, 46, 30, 255), outline=(30, 20, 14, 255), width=4)
            for k in range(4):
                yy = gy + 30 + k * (self.GY - gy - 40) / 3
                d.line([(x0 + 6, yy), (x1 - 6, yy)], fill=(40, 40, 46, 255), width=8)
        d.rectangle([gx0 + gw - 4, gy + 200, gx0 + gw + 4, gy + 260], fill=(20, 20, 22, 255))
        if light_under > 0:                                             # moonlight + a shadow moving under the gate
            d.rectangle([gx0, self.GY - 12, gx1, self.GY], fill=(int(180 * light_under), 40, 30, 255))
        a = to_arr(img)
        if not self.dawn and bulb > 0:
            add_glow(a, gsp(14, (255, 230, 180), 1.3), (gx0 + gx1) / 2, gy - 120, 1.0 * bulb)
            add_glow(a, gsp(360, (255, 170, 90), 2.0), (gx0 + gx1) / 2, gy + 200, 0.45 * bulb)
        img = to_img(a)
        for fn in (mid or []):
            img = fn(img, t) or img
        d = ImageDraw.Draw(img)                                         # the maru porch edge
        d.rectangle([0, 1760, W, H], fill=(70, 46, 28, 255) if not self.dawn else (140, 100, 64, 255))
        for k in range(12):
            d.line([(k * 100, 1760), (k * 100 - 30, H)], fill=(40, 26, 16, 255), width=4)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_YD = {}


def yard(dawn=False):
    if dawn not in _YD:
        _YD[dawn] = Yard(dawn)
    return _YD[dawn]


# ============================================================ Grandma's room in the morning
class Room:
    """Inside the ondol room in the morning: a wall of changhoji sliding doors (a wooden lattice glowing with paper and
    low sun) where shadows fall, a yellow oiled-paper floor with a sheen, a low round soban table with a bowl of rice
    soup and kimchi, a calendar on the side wall, the open door on the right with the yard outside."""
    def __init__(self):
        a = vgrad((70, 50, 36), (110, 80, 56), (150, 110, 64), ym=0.6)
        out = to_img(a); d = ImageDraw.Draw(out)
        d.rectangle([0, 200, W, 1260], fill=(84, 56, 36, 255))
        x0, x1, y0, y1 = 60, 820, 260, 1240                             # the paper doors
        d.rectangle([x0, y0, x1, y1], fill=(236, 220, 186, 255))
        self.paper = (x0, x1, y0, y1)
        lat = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lat)
        for x in range(x0, x1 + 1, 38):
            ld.line([(x, y0), (x, y1)], fill=(80, 52, 30, 255), width=6)
        for y in range(y0, y1 + 1, 38):
            ld.line([(x0, y), (x1, y)], fill=(80, 52, 30, 255), width=6)
        for xx in (x0, (x0 + x1) / 2, x1):
            ld.line([(xx, y0), (xx, y1)], fill=(60, 38, 22, 255), width=20)
        ld.rectangle([x0, y0, x1, y1], outline=(60, 38, 22, 255), width=22)
        self.lattice = lat
        d.rectangle([840, 200, W, 1260], fill=(70, 46, 30, 255))        # open door to the yard
        d.rectangle([880, 300, 1060, 1240], fill=(180, 160, 150, 255))
        d.rectangle([880, 900, 1060, 1240], fill=(150, 120, 90, 255))
        d.rectangle([0, 1240, W, H], fill=(196, 150, 70, 255))          # jangpanji floor
        for k in range(14):
            d.line([(0, 1260 + k * 50), (W, 1260 + k * 50)], fill=(176, 130, 56, 255), width=3)
        cx_ = 140                                                       # a calendar
        self.plate = out
        tab = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tab)
        td.ellipse([200, 1420, 880, 1600], fill=(110, 62, 30, 255))
        td.rectangle([200, 1510, 880, 1560], fill=(110, 62, 30, 255))
        td.ellipse([200, 1460, 880, 1640], fill=(80, 44, 20, 255))
        td.ellipse([200, 1400, 880, 1580], fill=(140, 84, 40, 255))
        for (x, y, s) in ((420, 1470, 1.0), (620, 1480, 0.8), (320, 1500, 0.6), (720, 1510, 0.6)):
            td.ellipse([x - 70 * s, y - 24 * s, x + 70 * s, y + 24 * s], fill=(240, 236, 226, 255))
            td.ellipse([x - 56 * s, y - 16 * s, x + 56 * s, y + 14 * s], fill=(230, 200, 150, 255) if s == 1.0 else (200, 50, 30, 255))
        self.table = tab

    def frame(self, t, mid=None, front=None, shadow=None, sun=1.0, steam=1.0):
        img = self.plate.copy()
        a = to_arr(img)
        x0, x1, y0, y1 = self.paper
        add_glow(a, gsp(500, (255, 230, 180), 2.0), (x0 + x1) / 2, (y0 + y1) / 2, 0.5 * sun)
        img = to_img(a)
        if shadow is not None:
            img = shadow(img, t) or img
        img.alpha_composite(self.lattice)
        for fn in (mid or []):
            img = fn(img, t) or img
        img.alpha_composite(self.table)
        if steam:
            d = ImageDraw.Draw(img)
            for k in range(3):
                pts = [(420 + 20 * math.sin(t * 2 + u * 6 + k) + (k - 1) * 22, 1450 - u * 220) for u in np.linspace(0, 1, 12)]
                d.line(pts, fill=(255, 255, 255, int(70 * steam)), width=8)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_RM = None


def room():
    global _RM
    if _RM is None:
        _RM = Room()
    return _RM


# ============================================================ the bead close-up
def hand_spr(close=0.0):
    """Min-jun's hand coming out of a navy puffer sleeve, palm up; close 0..1 curls the fingers into a fist."""
    w, h = 1080, 1300
    cx, cy = 560, 760

    def handf(d, s):
        d.rounded_rectangle([(cx - 180) * s, (cy - 150) * s, (cx + 180) * s, (cy + 200) * s], int(110 * s), fill=255)
        for k in range(4):
            ang = -math.pi / 2 + (k - 1.5) * 0.12
            L = 330 * (1 - 0.7 * close)
            bx, by = cx + (k - 1.5) * 96, cy - 110
            ex, ey = bx + math.cos(ang) * L, by + math.sin(ang) * L + 150 * close
            d.line([(bx * s, by * s), (ex * s, ey * s)], fill=255, width=int(74 * s))
            d.ellipse([(ex - 37) * s, (ey - 37) * s, (ex + 37) * s, (ey + 37) * s], fill=255)
        tx, ty = cx - 300 + 200 * close, cy - 40 + 60 * close
        d.line([((cx - 150) * s, (cy + 120) * s), (tx * s, ty * s)], fill=255, width=int(84 * s))
        d.ellipse([(tx - 42) * s, (ty - 42) * s, (tx + 42) * s, (ty + 42) * s], fill=255)

    def sleeve(d, s):
        d.polygon(P_((cx - 260, cy + 120), (cx + 260, cy + 120), (cx + 330, h), (cx - 330, h), s=s), fill=255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hm = shade(handf, (w, h), SKIN, 26, rim=RIM, rim_strength=1.0, light=(0.3, -0.8, 0.5))
    hd_ = ImageDraw.Draw(hm)
    for k in range(3):
        gx = cx + (k - 1) * 96
        hd_.line([(gx, cy - 120 - 200 * (1 - close)), (gx, cy - 100)], fill=(120, 80, 60, 255), width=5)
    im.alpha_composite(hm)
    sl = shade(sleeve, (w, h), PADDING, 80, rim=RIM, rim_strength=1.0)
    d = ImageDraw.Draw(sl)
    for k in range(5):
        d.arc([cx - 360, cy + 160 + k * 90, cx + 360, cy + 220 + k * 90], 20, 160, fill=(14, 18, 32, 255), width=8)
    im.alpha_composite(sl)
    return im


_HD = {}


def hand(close):
    k = round(close * 6) / 6
    if k not in _HD:
        _HD[k] = hand_spr(k)
    return _HD[k]
