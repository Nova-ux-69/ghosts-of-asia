"""Ep28 Japan / Rokurokubi - art: the world, the people and the rokurokubi (2.1D flat21 style).
New world: the Kiso Valley at night in cold autumn rain - Tsumago-juku, an Edo-period post town on the old Nakasendo road
(one-point street of dark two-storey wooden inns with vertical koshi lattices, deep eaves and tiled roofs, red-and-white
paper lanterns, wet stone paving with lantern reflections, cedar mountains in cloud); the inn "Kikyo-ya" (fictional);
Ren's tatami room (shoji wall to the corridor, a tokonoma with a hanging scroll and a branch in a vase, the oshiire
futon closet with painted fusuma, a tall andon paper lamp, a low table with the old guest book); the upstairs corridor
in one-point perspective (polished boards, shoji on one side, ceiling beams, a small corridor andon); the view from
inside the futon closet through the fusuma gap; the steep wooden stairs seen from the top; the genkan (earthen doma,
raised wooden step, a glass-and-lattice sliding door onto the rain, a red lantern outside, a furin wind chime); a
rural bus at dawn. Hero: Ren (navy raincoat + rust backpack outside; a white-and-indigo inn yukata inside). The
landlady (okami): plum kimono with small white bellflowers (kikyo), black hair in a bun with a comb, a lilac scarf.
At night her neck stretches - a pale bone-white rope with lilac shadows - and her head drifts at the end of it, hair
coming loose, smiling in her sleep; eyes that open pale gold with tiny red pupils (no gore). A schoolgirl (navy sailor
uniform, plaid scarf) on the dawn bus."""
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
    return ImageFont.truetype(KR_FONT, int(size), index=0)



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
    """Japan (Nisshoki): white field with a red disc in the centre (diameter 3/5 of the height), 2:3."""
    global _FLAG
    if _FLAG is None:
        w, h, s = 300, 200, 3
        im = Image.new("RGBA", (w * s, h * s), (246, 244, 238, 255)); d = ImageDraw.Draw(im)
        cx, cy, r = w * s / 2, h * s / 2, h * s * 0.3
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(188, 0, 45, 255))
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


def lamp_icon(d, x, y, s, col, oil):
    """A tiny andon: a tall paper box on legs; the paper glows in proportion to the oil left."""
    d.rectangle([x - 14 * s, y - 30 * s, x + 14 * s, y + 18 * s], outline=col, width=max(2, int(3 * s)))
    g = int(40 + 200 * oil)
    d.rectangle([x - 11 * s, y - 27 * s, x + 11 * s, y + 15 * s], fill=(255, 170, 80, g))
    d.line([(x - 14 * s, y + 18 * s), (x - 14 * s, y + 30 * s)], fill=col, width=max(2, int(3 * s)))
    d.line([(x + 14 * s, y + 18 * s), (x + 14 * s, y + 30 * s)], fill=col, width=max(2, int(3 * s)))


def tick_ui(oil, t, k=1.0, danger=False, clock="02:04", bus="05:52"):
    """Left: an andon icon + LAMP OIL bar (5 segments) + %. Middle: the time. Right: FIRST BUS time."""
    f1 = font(INTER_SB, 40); f2 = font(INTER_M, 24)
    w, h = 860, 112
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    blink = (math.sin(t * 10) > -0.2)
    red = danger or oil <= 0.4
    oc = (255, 60, 40) if red else (226, 214, 200)
    A = int(255 * k)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(0, 0, 0, int(195 * k)), outline=oc + (int(220 * k),), width=3)
    lamp_icon(d, 52, 54, 1.25, (246, 236, 220, A), oil * k)
    d.text((96, 32), "LAMP OIL", font=f2, fill=(226, 214, 200, A), anchor="lm")
    for i in range(5):
        on = oil > i / 5 + 0.02
        c = ((255, 80, 55) if red else (255, 186, 90)) if on else (70, 62, 60)
        d.rounded_rectangle([96 + i * 30, 62, 96 + i * 30 + 22, 92], 5, fill=c + (A,))
    vc = ((255, 70, 55) if (red and blink) else (250, 242, 230)) + (A,)
    d.text((250, 77), f"{int(round(oil * 100))}%", font=f1, fill=vc, anchor="lm")
    d.line([(372, 22), (372, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((396, 32), "TIME", font=f2, fill=(226, 214, 200, A), anchor="lm")
    d.text((396, 76), clock, font=f1, fill=(250, 242, 230, A), anchor="lm")
    d.line([(560, 22), (560, h - 22)], fill=(255, 255, 255, int(90 * k)), width=2)
    d.text((584, 32), "FIRST BUS", font=f2, fill=(226, 214, 200, A), anchor="lm")
    d.text((584, 76), bus, font=f1, fill=(250, 242, 230, A), anchor="lm")
    return im


def put_ui(out, oil, t, k=1.0, y=200, danger=False, clock="02:04", bus="05:52"):
    if k <= 0.01:
        return
    ui = tick_ui(oil, t, k, danger, clock, bus)
    out.alpha_composite(ui, (int(W / 2 - ui.width / 2), int(y)))


def big_text(img, s, x, y, k, red=False, sc=1.0, jp=False):
    if k <= 0:
        return img
    f = kfont(int(104 * sc)) if jp else font(INTER_SB, int(104 * sc))
    col = (255, 60, 50) if red else (250, 240, 225)
    ti = text_img(s, f, fill=col + (255,), glow=(200, 20, 20, 220) if red else (0, 0, 0, 220), pad=20)
    s2 = 0.6 + 0.4 * ease(min(1, k * 1.5))
    ti = ti.resize((max(1, int(ti.width * s2)), max(1, int(ti.height * s2))), Image.LANCZOS)
    img.alpha_composite(with_alpha(ti, min(1, k)), (int(x - ti.width / 2), int(y - ti.height / 2)))
    return img


def rain(img, t, k=1.0, seed=0, col=(170, 180, 200), n=260, slant=0.18, y0=0, y1=H, length=60, speed=2400):
    """Cold autumn rain: thin slanted streaks, a few brighter near-camera ones."""
    if k <= 0:
        return img
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = np.random.default_rng(seed)
    xs = r.uniform(-200, W + 200, n); ys = r.uniform(0, H, n); sp = r.uniform(0.7, 1.3, n); ln = r.uniform(0.5, 1.4, n)
    for i in range(n):
        y = (ys[i] + t * speed * sp[i]) % (y1 - y0 + 200) + y0 - 100
        x = xs[i] + (y - y0) * slant
        L = length * ln[i]
        near = ln[i] > 1.25
        a = int((150 if near else 80) * k)
        d.line([(x, y), (x + L * slant, y + L)], fill=col + (a,), width=3 if near else 2)
    img.alpha_composite(lay)
    return img


# ============================================================ colours
SKIN = (222, 178, 146)          # Ren
HAIR = (16, 12, 14)
COAT = (30, 40, 66)             # navy raincoat
PACK = (150, 66, 34)            # rust backpack
JEANS = (40, 44, 58)
YUKA = (232, 228, 220)          # inn yukata, white
YUKB = (34, 52, 100)            # indigo stripes / obi
RIM = (255, 70, 46)             # red edge light (lanterns)
WARM = (255, 168, 86)           # andon light
KIMO = (70, 22, 40)             # plum kimono
KIMO2 = (110, 36, 58)
OBI = (190, 150, 90)
SCARF = (150, 120, 170)         # lilac scarf
NECK = (232, 222, 214)          # her stretched neck: bone white
NECKS = (150, 128, 146)         # lilac shadow
FSKIN = (236, 226, 216)         # her face
WOOD = (64, 38, 26)
WOOD2 = (40, 24, 18)
PAPER = (226, 210, 178)


# ============================================================ the neck (drawn as a shaded tube along a path)
def bez(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        u = i / n
        a = (1 - u) ** 3; b = 3 * u * (1 - u) ** 2; c = 3 * u * u * (1 - u); e = u ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    return out


def wobble(pts, t, amp=14, freq=3.0, speed=2.0):
    """Add a slow snake-like sideways ripple along a path (none at the start)."""
    out = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        j0, j1 = max(0, i - 1), min(n - 1, i + 1)
        dx, dy = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        L = math.hypot(dx, dy) + 1e-6
        u = i / max(1, n - 1)
        o = amp * math.sin(u * freq * 2 * math.pi - t * speed) * min(1, u * 3)
        out.append((x - dy / L * o, y + dx / L * o))
    return out


def cut(pts, u):
    """The first fraction u (by length) of a path."""
    if u >= 1:
        return pts
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    tot = sum(seg) * max(0.0, u); acc = 0; out = [pts[0]]
    for i, s in enumerate(seg):
        if acc + s >= tot:
            f = (tot - acc) / max(s, 1e-6)
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
            return out
        out.append(pts[i + 1]); acc += s
    return out


def draw_neck(img, pts, w0, w1=None, alpha=1.0, light=1.0, shadow_only=False, col=None):
    """A pale tube along pts, width w0 at the start -> w1 at the end: dark outline, bone-white body, a lilac shadow side,
    a soft highlight and a thin red edge light. shadow_only = a soft black silhouette (for the shoji door)."""
    if len(pts) < 2:
        return img
    w1 = w0 if w1 is None else w1
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    pad = int(max(w0, w1)) + 30
    x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
    bw, bh = int(max(xs)) + pad - x0, int(max(ys)) + pad - y0
    if bw <= 0 or bh <= 0:
        return img
    n = len(pts)

    def stroke(d, off, scale, fill):
        for i in range(n - 1):
            u = i / max(1, n - 2)
            wb = (w0 + (w1 - w0) * u); wd = wb * scale
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            L = math.hypot(bx - ax, by - ay) + 1e-6
            nx, ny = -(by - ay) / L, (bx - ax) / L
            ox, oy = nx * off * wb, ny * off * wb
            d.line([(ax - x0 + ox, ay - y0 + oy), (bx - x0 + ox, by - y0 + oy)], fill=fill, width=max(1, int(wd)))
            d.ellipse([bx - x0 + ox - wd / 2, by - y0 + oy - wd / 2, bx - x0 + ox + wd / 2, by - y0 + oy + wd / 2], fill=fill)
    if shadow_only:
        lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        stroke(ImageDraw.Draw(lay), 0, 1.0, (8, 4, 6, int(235 * alpha)) if col is None else col)
        lay = lay.filter(ImageFilter.GaussianBlur(5))
        img.alpha_composite(lay, (x0, y0))
        return img
    base = Image.new("L", (bw, bh), 0)
    stroke(ImageDraw.Draw(base), 0, 1.0, 255)
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    stroke(ImageDraw.Draw(lay), 0, 1.0 + 10 / max(8, w0), (18, 8, 14, 255))
    bc = tuple(int(c * light) for c in NECK) + (255,)
    stroke(ImageDraw.Draw(lay), 0, 1.0, bc)
    sh = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    stroke(ImageDraw.Draw(sh), 0.3, 0.55, tuple(int(c * light) for c in NECKS) + (255,))
    hl = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    stroke(ImageDraw.Draw(hl), -0.22, 0.22, (255, 250, 244, 150))
    rimL = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    stroke(ImageDraw.Draw(rimL), 0.46, 0.1, RIM + (220,))
    for L_ in (sh.filter(ImageFilter.GaussianBlur(4)), hl.filter(ImageFilter.GaussianBlur(3)), rimL.filter(ImageFilter.GaussianBlur(1))):
        a = np.asarray(L_, np.float32).copy(); a[..., 3] *= np.asarray(base, np.float32) / 255
        lay.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    if alpha < 1:
        lay = with_alpha(lay, alpha)
    img.alpha_composite(lay, (x0, y0))
    return img


# ============================================================ heads (her, the schoolgirl)
_HEAD = {}


def head(state="sleep", hair="bun", s=1.0):
    """Front-view head on a short neck stub. state: day / sleep / awake / scream. hair: bun (neat, day) / loose (bun
    coming undone, strands falling) / bob (the schoolgirl). Returns (RGBA, attach_x, attach_y) - the attach point is the
    bottom of the neck stub, so the head can sit on the end of any neck path."""
    q = (state, hair, round(s, 2))
    if q in _HEAD:
        return _HEAD[q]
    w, h = int(440 * s), int(620 * s)
    cx, cy = 220, 300
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    HC = (14, 10, 14)

    def back_hair(d, S0):
        S = S0 * s
        if hair == "bob":
            d.ellipse([(cx - 150) * S, (cy - 175) * S, (cx + 150) * S, (cy + 120) * S], fill=255)
            d.rectangle([(cx - 150) * S, (cy - 40) * S, (cx + 150) * S, (cy + 110) * S], fill=255)
            return
        d.ellipse([(cx - 140) * S, (cy - 170) * S, (cx + 140) * S, (cy + 90) * S], fill=255)
        d.ellipse([(cx - 95) * S, (cy - 250) * S, (cx + 95) * S, (cy - 120) * S], fill=255)        # the bun
        if hair == "loose":
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 120, cy - 60), (cx + sg * 150, cy + 120), (cx + sg * 135, cy + 290), (cx + sg * 90, cy + 300),
                             (cx + sg * 95, cy + 80), s=S), fill=255)
    img.alpha_composite(shade(back_hair, (w, h), HC, int(30 * s), rim=RIM, rim_strength=0.8))

    def stub(d, S0):
        S = S0 * s
        d.rectangle([(cx - 42) * S, (cy + 90) * S, (cx + 42) * S, (cy + 320) * S], fill=255)
    img.alpha_composite(shade(stub, (w, h), NECK, int(20 * s), rim=RIM))

    def face(d, S0):
        S = S0 * s
        d.ellipse([(cx - 108) * S, (cy - 140) * S, (cx + 108) * S, (cy + 150) * S], fill=255)
        d.polygon(P_((cx - 100, cy + 30), (cx, cy + 172), (cx + 100, cy + 30), s=S), fill=255)
    img.alpha_composite(shade(face, (w, h), FSKIN, int(40 * s), rim=RIM, rim_strength=0.7))

    def fringe(d, S0):
        S = S0 * s
        if hair == "bob":
            d.pieslice([(cx - 128) * S, (cy - 178) * S, (cx + 128) * S, (cy - 10) * S], 180, 360, fill=255)
            d.rectangle([(cx - 128) * S, (cy - 100) * S, (cx + 128) * S, (cy - 52) * S], fill=255)
            for sg in (-1, 1):
                d.polygon(P_((cx + sg * 128, cy - 100), (cx + sg * 140, cy + 110), (cx + sg * 96, cy + 110), (cx + sg * 100, cy - 60), s=S), fill=255)
            return
        for sg in (-1, 1):                                                   # centre part, hair swept to the sides
            d.polygon(P_((cx, cy - 150), (cx + sg * 118, cy - 120), (cx + sg * 132, cy - 10), (cx + sg * 112, cy + 40),
                         (cx + sg * 96, cy - 50), (cx + sg * 30, cy - 112), s=S), fill=255)
        if hair == "loose":
            d.line([((cx - 20) * S, (cy - 140) * S), ((cx - 46) * S, (cy - 30) * S), ((cx - 30) * S, (cy + 120) * S)], fill=255, width=int(14 * S), joint="curve")
            d.line([((cx + 40) * S, (cy - 140) * S), ((cx + 70) * S, (cy + 10) * S), ((cx + 60) * S, (cy + 190) * S)], fill=255, width=int(10 * S), joint="curve")
    img.alpha_composite(shade(fringe, (w, h), HC, int(14 * s), rim=RIM, rim_strength=0.9))
    d = ImageDraw.Draw(img)
    S = s
    if hair != "bob":                                                        # red lacquer comb in the bun
        d.rounded_rectangle([(cx - 70) * S, (cy - 236) * S, (cx + 70) * S, (cy - 206) * S], int(10 * S), fill=(160, 24, 30, 255))
        for k in range(8):
            d.line([((cx - 60 + k * 17) * S, (cy - 206) * S), ((cx - 60 + k * 17) * S, (cy - 190) * S)], fill=(160, 24, 30, 255), width=max(2, int(4 * S)))
    ey = cy - 4
    for sg in (-1, 1):
        ex = cx + sg * 46
        d.line([((ex - 26) * S, (ey - 34) * S), ((ex + 24) * S, (ey - 38 - 4 * sg) * S)], fill=(40, 26, 26, 255), width=max(2, int(5 * S)))   # brow
        if state in ("sleep", "day"):
            d.arc([(ex - 26) * S, (ey - 18) * S, (ex + 26) * S, (ey + 16) * S], 20, 160, fill=(30, 18, 20, 255), width=max(2, int(6 * S)))
            for k in (-1, 0, 1):
                d.line([((ex + k * 12) * S, (ey + 12) * S), ((ex + k * 15) * S, (ey + 22) * S)], fill=(30, 18, 20, 255), width=max(1, int(3 * S)))
        else:
            r = 26 if state == "awake" else 32
            d.ellipse([(ex - r) * S, (ey - r * 0.72) * S, (ex + r) * S, (ey + r * 0.72) * S], fill=(250, 240, 214, 255))
            ri = 15 if state == "awake" else 11
            d.ellipse([(ex - ri) * S, (ey - ri) * S, (ex + ri) * S, (ey + ri) * S], fill=(222, 176, 70, 255))
            d.ellipse([(ex - 4) * S, (ey - 4) * S, (ex + 4) * S, (ey + 4) * S], fill=(200, 10, 10, 255))
            d.arc([(ex - r) * S, (ey - r * 0.8) * S, (ex + r) * S, (ey + r * 0.8) * S], 190, 350, fill=(20, 10, 12, 255), width=max(2, int(5 * S)))
    d.line([(cx * S, (cy + 30) * S), ((cx - 6) * S, (cy + 64) * S), ((cx + 6) * S, (cy + 66) * S)], fill=(190, 150, 140, 255), width=max(1, int(3 * S)))
    my = cy + 100
    if state == "day":
        d.arc([(cx - 30) * S, (my - 22) * S, (cx + 30) * S, (my + 8) * S], 20, 160, fill=(150, 40, 50, 255), width=max(2, int(6 * S)))
    elif state == "sleep":
        d.arc([(cx - 36) * S, (my - 24) * S, (cx + 36) * S, (my + 6) * S], 15, 165, fill=(140, 30, 44, 255), width=max(2, int(6 * S)))
    elif state == "awake":                                                   # a thin smile, far too wide
        d.arc([(cx - 78) * S, (my - 60) * S, (cx + 78) * S, (my + 14) * S], 18, 162, fill=(120, 20, 34, 255), width=max(2, int(7 * S)))
    else:
        d.ellipse([(cx - 30) * S, (my - 18) * S, (cx + 30) * S, (my + 40) * S], fill=(40, 8, 14, 255))
    if hair == "loose" and state in ("awake", "scream"):                    # a few strands over the face
        for x_, b_ in ((cx - 70, 30), (cx + 10, -40), (cx + 80, 20)):
            d.line([(x_ * S, (cy - 140) * S), ((x_ + b_) * S, (cy + 20) * S), ((x_ + b_ * 0.4) * S, (cy + 230) * S)], fill=(14, 10, 14, 235), width=max(2, int(5 * S)), joint="curve")
    out = (img, cx * s, (cy + 320) * s)
    _HEAD[q] = out
    return out


def put_head(img, x, y, sc, ang=0.0, state="sleep", hair="loose", alpha=1.0, glow=0.0, rimk=None):
    """Put a head so its neck stub ends at (x, y); ang (degrees) tilts it (0 = upright, 180 = upside down)."""
    spr, ax, ay = head(state, hair, 1.0)
    spr = sc_spr(spr, sc); ax *= sc; ay *= sc
    if ang:
        cxs, cys = spr.width / 2, spr.height / 2
        r_ = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
        a = math.radians(ang)
        dx, dy = ax - cxs, ay - cys
        rx, ry = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        ax, ay = r_.width / 2 + rx, r_.height / 2 + ry
        spr = r_
    if glow > 0:
        rglow(img, x - (ax - spr.width / 2), y - (ay - spr.height / 2), spr.width * 0.7, (255, 120, 60), 0.35 * glow)
    if alpha < 1:
        spr = with_alpha(spr, alpha)
    img.alpha_composite(spr, (int(x - ax), int(y - ay)))
    return img


def head_dir(pts):
    """Angle (degrees, PIL rotate sense) to point a head along the last segment of a path."""
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    return math.degrees(math.atan2(bx - ax, -(by - ay))) * -1


def neck_with_head(img, pts, w, sc, state="sleep", hair="loose", light=1.0, ang=None, glow=0.0):
    draw_neck(img, pts, w * 1.15, w, light=light)
    a = head_dir(pts) if ang is None else ang
    return put_head(img, pts[-1][0], pts[-1][1], sc, a, state, hair, glow=glow)


def face_close(state="awake", hair="loose", size=1000):
    """The jump-scare face: the same head drawn big and crisp."""
    spr, ax, ay = head(state, hair, size / 440)
    return spr


# ============================================================ the landlady (body)
_OK = {}


def okami_stand():
    """Day: the kind landlady, front view - plum kimono with small white bellflowers, gold obi, white under-collar,
    lilac scarf round her neck, hands folded, white tabi + zori. Returns (RGBA, fx, fy)."""
    if "stand" in _OK:
        return _OK["stand"]
    w, h = 640, 1500
    cx = 320
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def body(d, s):
        d.polygon(P_((cx - 120, 420), (cx + 120, 420), (cx + 150, 1380), (cx - 150, 1380), s=s), fill=255)
        for sg in (-1, 1):                                                   # sleeves
            d.polygon(P_((cx + sg * 110, 430), (cx + sg * 190, 520), (cx + sg * 196, 900), (cx + sg * 120, 900), s=s), fill=255)
    b = shade(body, (w, h), KIMO, 60, rim=RIM, rim_strength=0.8)
    m_ = b.split()[3]; d = ImageDraw.Draw(b)
    r = np.random.default_rng(3)
    for _ in range(70):                                                      # bellflowers
        x, y = r.uniform(150, 490), r.uniform(440, 1370)
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse([x + 9 * math.cos(a) - 6, y + 9 * math.sin(a) - 6, x + 9 * math.cos(a) + 6, y + 9 * math.sin(a) + 6], fill=(236, 228, 236, 255))
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 160, 90, 255))
    d.polygon([(cx - 60, 420), (cx + 60, 420), (cx + 8, 640), (cx - 8, 640)], fill=(244, 240, 232, 255))     # white collar V
    d.polygon([(cx - 40, 420), (cx + 40, 420), (cx + 4, 600), (cx - 4, 600)], fill=KIMO2 + (255,))
    d.rectangle([cx - 132, 640, cx + 132, 800], fill=OBI + (255,))                                            # obi
    d.line([(cx - 132, 720), (cx + 132, 720)], fill=(150, 30, 40, 255), width=10)
    d.line([(cx + 20, 420), (cx - 150, 1380)], fill=(40, 10, 22, 255), width=5)                               # overlap seam
    b.putalpha(m_)
    img.alpha_composite(b)

    def hands(d, s):
        d.ellipse([(cx - 60) * s, (840) * s, (cx + 20) * s, (900) * s], fill=255)
        d.ellipse([(cx - 20) * s, (850) * s, (cx + 60) * s, (905) * s], fill=255)
    img.alpha_composite(shade(hands, (w, h), FSKIN, 14, rim=RIM))

    def feet(d, s):
        for sg in (-1, 1):
            d.rounded_rectangle([(cx + sg * 50 - 34) * s, 1370 * s, (cx + sg * 50 + 34) * s, 1420 * s], int(16 * s), fill=255)
    img.alpha_composite(shade(feet, (w, h), (240, 236, 230), 10, rim=RIM))
    hd, ax, ay = head("day", "bun", 0.78)
    img.alpha_composite(hd, (int(cx - ax), int(440 - ay)))

    def scarf(d, s):
        d.rounded_rectangle([(cx - 64) * s, 330 * s, (cx + 64) * s, 430 * s], int(30 * s), fill=255)
        d.polygon(P_((cx + 20, 400), (cx + 70, 410), (cx + 60, 560), (cx + 26, 560), s=s), fill=255)
    img.alpha_composite(shade(scarf, (w, h), SCARF, 18, rim=RIM))
    out = (img, cx, 1410)
    _OK["stand"] = out
    return out


def okami_seiza():
    """Night: her body kneeling asleep (seiza), seen from the side-back, very straight; the kimono collar open at the
    back and a neck stub rising out of frame. Returns (RGBA, fx, fy, neck_x, neck_y)."""
    if "seiza" in _OK:
        return _OK["seiza"]
    w, h = 700, 900
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def body(d, s):
        d.ellipse([270 * s, 210 * s, 470 * s, 330 * s], fill=255)                       # shoulders
        d.polygon(P_((276, 270), (466, 270), (480, 600), (260, 620), s=s), fill=255)     # upright torso
        d.polygon(P_((250, 600), (520, 590), (660, 700), (670, 860), (230, 860), s=s), fill=255)   # folded legs / lap
        d.ellipse([210 * s, 700 * s, 360 * s, 870 * s], fill=255)
        d.ellipse([560 * s, 760 * s, 690 * s, 870 * s], fill=255)
        d.polygon(P_((440, 330), (560, 520), (560, 640), (470, 640), s=s), fill=255)    # sleeve hanging forward
    b = shade(body, (w, h), KIMO, 60, rim=RIM, rim_strength=0.9)
    m_ = b.split()[3]; d = ImageDraw.Draw(b)
    r = np.random.default_rng(5)
    for _ in range(40):
        x, y = r.uniform(240, 620), r.uniform(260, 840)
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse([x + 8 * math.cos(a) - 5, y + 8 * math.sin(a) - 5, x + 8 * math.cos(a) + 5, y + 8 * math.sin(a) + 5], fill=(236, 228, 236, 255))
    d.rectangle([262, 470, 478, 570], fill=OBI + (255,))
    d.line([(262, 520), (478, 520)], fill=(150, 30, 40, 255), width=8)
    d.rounded_rectangle([222, 440, 320, 600], 16, fill=(170, 130, 80, 255))      # obi bow (taiko knot) at the back
    d.polygon([(326, 222), (414, 222), (396, 300), (344, 300)], fill=(244, 240, 232, 255))
    b.putalpha(m_)
    img.alpha_composite(b)

    def stub(d, s):
        d.rectangle([336 * s, 0, 404 * s, 290 * s], fill=255)
    img.alpha_composite(shade(stub, (w, h), NECK, 20, rim=RIM), (0, 0))
    out = (img, 450, 862, 370, 0)
    _OK["seiza"] = out
    return out


# ============================================================ Ren
_RN = {}


def ren(pose="stand", outfit="coat", back=False, phase=0.0, fear=0.0):
    """Ren: short black hair. outfit coat = navy raincoat + rust backpack + dark jeans + sneakers; yukata = white inn
    yukata with indigo stripes and an indigo obi, bare feet. pose: stand / walk / run. Returns (RGBA, fx, fy)."""
    q = (pose, outfit, back, round(phase * 12) % 12, round(fear, 1))
    if q in _RN:
        return _RN[q]
    w, h = 700, 1000
    cx = 340
    ph = 2 * math.pi * q[3] / 12
    mv = pose in ("walk", "run")
    amp = 110 if pose == "run" else 46
    sw = math.sin(ph) if mv else 0.0
    hy, by = 150, 236
    bob = -(12 if pose == "run" else 5) * abs(math.sin(ph)) if mv else 0
    yk = outfit == "yukata"

    def legs(d, s):
        for sg in (-1, 1):
            up = max(0, sg * sw) * (amp if mv else 0)
            d.line([((cx + sg * 38) * s, (600 + bob) * s), ((cx + sg * 46) * s, (740 - up * .7 + bob) * s), ((cx + sg * 38) * s, (880 - up + bob) * s)],
                   fill=255, width=int(58 * s), joint="curve")

    def feet(d, s):
        for sg in (-1, 1):
            y = 890 - max(0, sg * sw) * (amp if mv else 0) + bob; x = cx + sg * 40
            d.rounded_rectangle([(x - 40) * s, (y - 16) * s, (x + 42) * s, (y + 14) * s], int(14 * s), fill=255)

    def body(d, s):
        if yk:
            d.polygon(P_((cx - 104, by + bob), (cx + 104, by + bob), (cx + 120, 760 + bob), (cx - 120, 760 + bob), s=s), fill=255)
        else:
            d.polygon(P_((cx - 110, by + bob), (cx + 110, by + bob), (cx + 130, 680 + bob), (cx - 130, 680 + bob), s=s), fill=255)

    arms = {}
    for sg in (-1, 1):
        sx, sy = cx + sg * 100, by + 30 + bob
        if pose == "run":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 50, sy + 110 + a * 30), (sx + sg * 28, sy + 150 - a * 90))
        elif pose == "walk":
            a = -sg * sw
            arms[sg] = ((sx, sy), (sx + sg * 28, sy + 140), (sx + sg * 22 + a * 30, sy + 268))
        else:
            arms[sg] = ((sx, sy), (sx + sg * 24, sy + 140), (sx + sg * 20, sy + 270))

    def armf(d, s):
        for sg in (-1, 1):
            d.line([(x * s, y * s) for x, y in arms[sg]], fill=255, width=int(60 * s if yk else 58 * s), joint="curve")

    def hands(d, s):
        for sg in (-1, 1):
            x, y = arms[sg][2]
            d.ellipse([(x - 21) * s, (y - 20) * s, (x + 21) * s, (y + 21) * s], fill=255)

    def headf(d, s):
        d.rectangle([(cx - 22) * s, (hy + 50 + bob) * s, (cx + 22) * s, (by + 10 + bob) * s], fill=255)
        d.ellipse([(cx - 54) * s, (hy - 72 + bob) * s, (cx + 54) * s, (hy + 72 + bob) * s], fill=255)

    def hairm(d, s):
        if back:
            d.ellipse([(cx - 60) * s, (hy - 84 + bob) * s, (cx + 60) * s, (hy + 44 + bob) * s], fill=255)
        else:
            d.pieslice([(cx - 60) * s, (hy - 86 + bob) * s, (cx + 60) * s, (hy + 16 + bob) * s], 180, 360, fill=255)
            d.polygon(P_((cx - 60, hy - 30 + bob), (cx - 30, hy - 2 + bob), (cx - 4, hy - 24 + bob), (cx + 30, hy - 4 + bob), (cx + 60, hy - 34 + bob), (cx + 60, hy - 50 + bob), (cx - 60, hy - 50 + bob), s=s), fill=255)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if not yk:
        img.alpha_composite(shade(legs, (w, h), JEANS, 22, rim=RIM, rim_strength=1.0))
        img.alpha_composite(shade(feet, (w, h), (220, 220, 214), 10, rim=RIM))
    else:
        img.alpha_composite(shade(legs, (w, h), SKIN, 20, rim=RIM))
        img.alpha_composite(shade(feet, (w, h), SKIN, 10, rim=RIM))
    if not yk and not back:                                                     # backpack straps seen from the front; pack behind
        pass
    if not yk and back:
        def pack(d, s):
            d.rounded_rectangle([(cx - 96) * s, (by + 20 + bob) * s, (cx + 96) * s, (by + 330 + bob) * s], int(40 * s), fill=255)
        img.alpha_composite(shade(body, (w, h), COAT, 50, rim=RIM, rim_strength=1.0))
        img.alpha_composite(shade(pack, (w, h), PACK, 40, rim=RIM, rim_strength=1.0))
    else:
        bd = shade(body, (w, h), YUKA if yk else COAT, 50, rim=RIM, rim_strength=1.0)
        if yk:
            m_ = bd.split()[3]; dd = ImageDraw.Draw(bd)
            for k in range(-8, 9):
                dd.line([(cx + k * 28, by), (cx + k * 28, 800)], fill=YUKB + (255,), width=5)
            dd.rectangle([cx - 130, 470 + bob, cx + 130, 530 + bob], fill=YUKB + (255,))
            if not back:
                dd.line([(cx - 60, by + bob), (cx + 30, 470 + bob)], fill=(30, 40, 80, 255), width=8)
                dd.polygon([(cx - 40, by + bob), (cx + 40, by + bob), (cx, by + 90 + bob)], fill=SKIN + (255,))
            bd.putalpha(m_)
        elif not back:
            dd = ImageDraw.Draw(bd)
            dd.line([(cx, by + bob), (cx, 680 + bob)], fill=(14, 18, 36, 255), width=6)
            for sg in (-1, 1):
                dd.line([(cx + sg * 70, by + bob), (cx + sg * 80, 440 + bob)], fill=PACK + (255,), width=18)
        img.alpha_composite(bd)
    ar = shade(armf, (w, h), YUKA if yk else COAT, 24, rim=RIM, rim_strength=1.0)
    if yk:
        m_ = ar.split()[3]; da = ImageDraw.Draw(ar)
        for k in range(-20, 20):
            da.line([(cx + k * 28, 0), (cx + k * 28, h)], fill=YUKB + (255,), width=5)
        ar.putalpha(m_)
    img.alpha_composite(ar)
    img.alpha_composite(shade(headf, (w, h), SKIN, 26, rim=RIM))
    img.alpha_composite(shade(hairm, (w, h), HAIR, 14, rim=RIM, rim_strength=1.0))
    d = ImageDraw.Draw(img)
    if not back:
        for sg in (-1, 1):
            ex_, ey_ = cx + sg * 22, hy + 10 + bob
            r_ = 9 + 5 * fear
            d.ellipse([ex_ - r_, ey_ - r_ * .7, ex_ + r_, ey_ + r_ * .7], fill=(240, 234, 226, 255))
            d.ellipse([ex_ - 5, ey_ - 5, ex_ + 5, ey_ + 4], fill=(15, 10, 10, 255))
            d.line([(ex_ - 15, ey_ - 20 - 6 * fear), (ex_ + 15, ey_ - 18 - 3 * sg - 6 * fear)], fill=(14, 10, 10, 255), width=6)
        if fear > 0.3:
            d.ellipse([cx - 10, hy + 40 + bob, cx + 10, hy + 40 + 22 * fear + bob], fill=(60, 20, 20, 255))
        else:
            d.line([(cx - 11, hy + 46 + bob), (cx + 11, hy + 46 + bob)], fill=(120, 60, 50, 255), width=4)
    img.alpha_composite(shade(hands, (w, h), SKIN, 10, rim=RIM))
    out = (img, cx, 900)
    _RN[q] = out
    return out


def put_ren(img, x, y, sc, pose="stand", alpha=1.0, flip=False, **kw):
    spr, fx, fy = ren(pose, **kw)
    if flip:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT); fx = spr.width - fx
    return put_sprite(img, sc_spr(spr, sc), x, y, fx * sc, fy * sc, alpha)


_RF = {}


def ren_face(state="shut", s=1.0):
    """Close-up of Ren's face in the dark (closet): shut = eyes squeezed shut pretending to sleep; wide = terrified."""
    q = (state, round(s, 2))
    if q in _RF:
        return _RF[q]
    w, h = int(700 * s), int(760 * s)
    cx, cy = 350, 380
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def f(d, S0):
        S = S0 * s
        d.ellipse([(cx - 210) * S, (cy - 270) * S, (cx + 210) * S, (cy + 290) * S], fill=255)
        for sg in (-1, 1):
            d.ellipse([(cx + sg * 210 - 34) * S, (cy - 30) * S, (cx + sg * 210 + 34) * S, (cy + 60) * S], fill=255)
    img.alpha_composite(shade(f, (w, h), SKIN, int(60 * s), rim=RIM))

    def hr(d, S0):
        S = S0 * s
        d.pieslice([(cx - 224) * S, (cy - 300) * S, (cx + 224) * S, (cy + 20) * S], 180, 360, fill=255)
        d.polygon(P_((cx - 224, cy - 120), (cx - 150, cy - 70), (cx - 60, cy - 120), (cx + 20, cy - 80), (cx + 120, cy - 120), (cx + 224, cy - 90), (cx + 224, cy - 160), (cx - 224, cy - 160), s=S), fill=255)
    img.alpha_composite(shade(hr, (w, h), HAIR, int(24 * s), rim=RIM))
    d = ImageDraw.Draw(img); S = s
    for sg in (-1, 1):
        ex, ey = cx + sg * 90, cy + 20
        if state == "shut":
            d.line([((ex - 44) * S, (ey) * S), ((ex) * S, (ey + 10) * S), ((ex + 44) * S, (ey) * S)], fill=(30, 18, 16, 255), width=max(2, int(9 * S)), joint="curve")
            d.line([((ex - 44) * S, (ey - 54) * S), ((ex + 40) * S, (ey - 44 - 10 * sg) * S)], fill=(20, 12, 10, 255), width=max(2, int(12 * S)))
        else:
            d.ellipse([(ex - 46) * S, (ey - 32) * S, (ex + 46) * S, (ey + 32) * S], fill=(244, 238, 228, 255))
            d.ellipse([(ex - 14) * S, (ey - 14) * S, (ex + 14) * S, (ey + 14) * S], fill=(20, 12, 10, 255))
            d.line([((ex - 44) * S, (ey - 70) * S), ((ex + 40) * S, (ey - 62 - 12 * sg) * S)], fill=(20, 12, 10, 255), width=max(2, int(12 * S)))
    d.line([((cx - 6) * S, (cy + 60) * S), ((cx - 16) * S, (cy + 130) * S), ((cx + 8) * S, (cy + 134) * S)], fill=(170, 110, 90, 255), width=max(2, int(5 * S)))
    if state == "shut":
        d.line([((cx - 40) * S, (cy + 200) * S), ((cx + 40) * S, (cy + 196) * S)], fill=(120, 50, 44, 255), width=max(2, int(7 * S)))
    else:
        d.ellipse([(cx - 26) * S, (cy + 180) * S, (cx + 26) * S, (cy + 240) * S], fill=(60, 20, 20, 255))
    out = img
    _RF[q] = out
    return out


# ============================================================ helpers for the sets
def quad(d, P, a, b, c, e, fill):
    d.polygon([P.p(*a), P.p(*b), P.p(*c), P.p(*e)], fill=fill)


def jitter(col, r, k=0.12):
    f = r.uniform(1 - k, 1 + k)
    return tuple(int(min(255, c * f)) for c in col[:3]) + ((col[3],) if len(col) > 3 else (255,))


def cedars(w, h, base_y, n, hmin, hmax, col, seed):
    """A ridge of cedar silhouettes (narrow pointed trees) on a mountain shape."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed)
    pts = [(0, h)]
    for x in range(0, w + 40, 40):
        pts.append((x, base_y - 120 * math.sin(x / w * math.pi * 1.3 + seed) - 60 * math.sin(x / 90 + seed)))
    pts.append((w, h))
    d.polygon(pts, fill=col)
    for _ in range(n):
        x = r.uniform(0, w)
        yb = base_y - 120 * math.sin(x / w * math.pi * 1.3 + seed) - 60 * math.sin(x / 90 + seed) + 20
        th = r.uniform(hmin, hmax); tw = th * 0.22
        d.polygon([(x, yb - th), (x - tw, yb), (x + tw, yb)], fill=col)
    return im


# ============================================================ 1. Tsumago at night, in the rain
class Street:
    """One-point street of Edo-era inns: dark wood, koshi lattices, deep eaves, tiled roofs, red lanterns, wet stone
    paving with lantern reflections, cedar mountains in cloud at the end of the street."""
    def __init__(self):
        self.P = P = Persp(540, 760, 900)
        a = vgrad((6, 6, 14), (26, 16, 30), (70, 26, 32), ym=0.7)
        img = to_img(a)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([200, 420, 880, 820], fill=(150, 40, 40, 110))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
        for i, (by, col, sd) in enumerate(((560, (46, 30, 44, 255), 1), (640, (28, 20, 30, 255), 2), (720, (16, 12, 18, 255), 3))):
            img.alpha_composite(cedars(W, H, by, 120, 50, 130, col, sd))
            if i < 2:
                fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(fl).rectangle([0, by + 40, W, by + 140], fill=(110, 60, 74, 80))
                img.alpha_composite(fl.filter(ImageFilter.GaussianBlur(30)))
        fogl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(fogl).rectangle([0, 640, W, 800], fill=(120, 70, 80, 70))
        img.alpha_composite(fogl.filter(ImageFilter.GaussianBlur(40)))
        d = ImageDraw.Draw(img)
        d.polygon([P.p(-3.4, 1.6, 0.4), P.p(3.4, 1.6, 0.4), P.p(3.4, 1.6, 80), P.p(-3.4, 1.6, 80)], fill=(30, 26, 30, 255))
        r = np.random.default_rng(4)
        z = 0.9
        while z < 70:                                                          # stone paving rows
            z2 = z * 1.12
            x = -3.0
            while x < 3.0:
                x2 = x + r.uniform(0.5, 1.1)
                c = jitter((46, 40, 44, 255), r, 0.25)
                quad(d, P, (x + 0.03, 1.6, z + 0.02), (min(x2, 3.0) - 0.03, 1.6, z + 0.02), (min(x2, 3.0) - 0.03, 1.6, z2 - 0.02), (x + 0.03, 1.6, z2 - 0.02), c)
                x = x2
            z = z2
        self.lanterns = []
        for side in (-1, 1):
            z = 1.2; k = 0
            while z < 60:
                zl = z * r.uniform(1.6, 2.0)
                c = jitter(WOOD, r, 0.2)
                sx = side * 3.0
                quad(d, P, (sx, 1.6, z), (sx, 1.6, zl), (sx, -4.6, zl), (sx, -4.6, z), c)
                quad(d, P, (sx, 1.6, z), (sx, 1.6, zl), (sx, -1.0, zl), (sx, -1.0, z), jitter((30, 18, 14, 255), r, 0.1))
                zz = z + 0.08                                                  # koshi lattice
                while zz < zl:
                    d.line([P.p(sx, 1.5, zz), P.p(sx, -0.9, zz)], fill=(84, 54, 36, 255), width=max(1, int(30 / zz)))
                    zz += 0.16
                for wz in np.arange(z + 0.4, zl - 0.4, 1.0):                   # upstairs shoji windows (some lit)
                    lit = r.random() < 0.55
                    col = (230, 150, 70, 255) if lit else (60, 44, 40, 255)
                    quad(d, P, (sx, -1.8, wz), (sx, -1.8, wz + 0.7), (sx, -3.4, wz + 0.7), (sx, -3.4, wz), col)
                    d.line([P.p(sx, -2.6, wz), P.p(sx, -2.6, wz + 0.7)], fill=(50, 30, 20, 255), width=max(1, int(20 / wz)))
                    d.line([P.p(sx, -1.8, wz + 0.35), P.p(sx, -3.4, wz + 0.35)], fill=(50, 30, 20, 255), width=max(1, int(20 / wz)))
                ex = side * 2.15                                               # deep eaves + tile edges
                quad(d, P, (sx, -1.0, z), (sx, -1.0, zl), (ex, -0.85, zl), (ex, -0.85, z), (18, 12, 14, 255))
                d.line([P.p(ex, -0.85, z), P.p(ex, -0.85, zl)], fill=(90, 80, 86, 255), width=max(2, int(60 / z)))
                quad(d, P, (sx, -4.6, z), (sx, -4.6, zl), (side * 1.9, -4.3, zl), (side * 1.9, -4.3, z), (14, 10, 14, 255))
                d.line([P.p(side * 1.9, -4.3, z), P.p(side * 1.9, -4.3, zl)], fill=(80, 74, 82, 255), width=max(2, int(50 / z)))
                if k % 1 == 0:
                    self.lanterns.append((side * 2.35, -0.45, (z + zl) / 2, side))
                z = zl; k += 1
        # the inn: Kikyo-ya, right side near (a vertical signboard + a big lantern with the character for "inn")
        sb = (2.9, -2.9, 3.2)
        x0, y0 = P.p(2.88, -3.6, 6.6); x1, y1 = P.p(2.88, -1.2, 6.6)
        d.rectangle([x0 - 46, y0, x0 + 46, y1], fill=(36, 22, 16, 255), outline=(120, 90, 60, 255), width=4)
        f = kfont(58)
        for i, ch in enumerate("ききょう屋"):
            d.text((x0, y0 + 46 + i * 60), ch, font=kfont(50), fill=(236, 220, 190, 255), anchor="mm")
        self.inn_door = P.p(3.0, 1.6, 4.6)
        self.plate = img
        a = to_arr(img)
        for (sx, hy, z, side) in self.lanterns:                                # warm pools + reflections (baked)
            x, y = P.p(sx, hy, z)
            add_glow(a, gsp(max(20, 900 / z), (255, 70, 40), 1.6), x, y, 0.55)
            gx, gy = P.p(sx, 1.6, z)
            add_glow(a, gsp(max(16, 500 / z), (255, 80, 50), 1.4), gx, gy, 0.25)
        refl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(refl)
        for (sx, hy, z, side) in self.lanterns:                                # broken, rippled reflections on the wet stone
            x, y0 = P.p(sx, 1.6, z); R = max(5, 0.28 * P.f / z)
            L = (1.6 - hy) * 1.1 * P.f / z
            for k in range(int(L / max(4, R * 0.35))):
                yy = y0 + 6 + k * max(4, R * 0.35)
                ww = R * (0.5 + 0.4 * r.random())
                dr.line([(x - ww + r.uniform(-R, R) * 0.3, yy), (x + ww + r.uniform(-R, R) * 0.3, yy)], fill=(200, 60, 44, int(120 * (1 - k * max(4, R * 0.35) / max(L, 1)))), width=max(2, int(R * 0.18)))
        a2 = to_arr(img) * 0
        img2 = to_img(a); img2.alpha_composite(refl.filter(ImageFilter.GaussianBlur(2)))
        self.base = to_arr(img2)

    def frame(self, t, cam=0.0, front=None, mid=None, rain_k=1.0, flick=1.0):
        a = self.base.copy()
        img = to_img(a)
        d = ImageDraw.Draw(img); P = self.P
        for (sx, hy, z, side) in sorted(self.lanterns, key=lambda q: -q[2]):
            x, y = P.p(sx, hy, z)
            R = max(5, 0.28 * P.f / z)
            fl = flick * (0.85 + 0.15 * math.sin(t * 9 + z) * math.sin(t * 5.3 + z * 2))
            d.line([(x, y - R * 1.6), (x, y - R)], fill=(20, 14, 14, 255), width=max(1, int(R / 6)))
            d.ellipse([x - R * 0.82, y - R, x + R * 0.82, y + R], fill=(int(220 * fl), int(46 * fl), int(36 * fl), 255))
            d.rectangle([x - R * 0.5, y - R * 1.08, x + R * 0.5, y - R * 0.86], fill=(20, 14, 14, 255))
            d.rectangle([x - R * 0.5, y + R * 0.86, x + R * 0.5, y + R * 1.08], fill=(20, 14, 14, 255))
            for k in (-0.5, 0, 0.5):
                d.line([(x - R * 0.8 * math.sqrt(1 - k * k), y + k * R), (x + R * 0.8 * math.sqrt(1 - k * k), y + k * R)], fill=(150, 26, 22, 255), width=max(1, int(R / 12)))

        x, y = P.p(2.35, -0.45, 5.2)                                           # the inn's big lantern with 宿
        R = 0.4 * P.f / 5.2
        fl = flick * (0.9 + 0.1 * math.sin(t * 7))
        d.ellipse([x - R * 0.7, y - R, x + R * 0.7, y + R], fill=(int(236 * fl), int(220 * fl), int(190 * fl), 255))
        d.text((x, y), "宿", font=kfont(int(R * 1.0)), fill=(30, 20, 20, 255), anchor="mm")
        for fn in (mid or []):
            img = fn(img, t) or img
        rain(img, t, rain_k * 0.8, seed=3, n=200, length=40, speed=1900)
        for fn in (front or []):
            img = fn(img, t) or img
        rain(img, t + 0.37, rain_k, seed=5, n=90, length=110, speed=2600, col=(190, 196, 214))
        return img


_ST = None


def street():
    global _ST
    if _ST is None:
        _ST = Street()
    return _ST


# ============================================================ 2. Ren's tatami room
class Room:
    """Front-on: tokonoma alcove (scroll + a branch in a vase) on the left, the shoji wall to the corridor in the middle
    (it lights up from behind and shows shadows), the oshiire futon closet with painted fusuma on the right, a carved
    ranma transom, a plank ceiling; tatami floor; a tall andon lamp; the futon."""
    SHOJI = (330, 420, 790, 1250)
    FUS = (800, 420, 1080, 1250)
    LAMP = (210, 1430)

    def __init__(self):
        a = np.zeros((H, W, 3), np.float32); a[:] = (52, 36, 28)
        img = to_img(a); d = ImageDraw.Draw(img)
        for k in range(0, 300, 34):                                            # plank ceiling
            d.rectangle([0, k, W, k + 30], fill=(44, 30, 24, 255))
        d.rectangle([0, 296, W, 320], fill=(30, 18, 14, 255))                   # beam
        d.rectangle([0, 320, W, 420], fill=(60, 42, 30, 255))                   # ranma band
        for k in range(12):                                                    # carved ranma: waves/clouds
            x = 30 + k * 90
            d.arc([x, 340, x + 90, 410], 180, 360, fill=(30, 18, 14, 255), width=8)
        d.rectangle([0, 410, W, 424], fill=(30, 18, 14, 255))
        d.rectangle([0, 424, 320, 1250], fill=(36, 26, 22, 255))               # tokonoma recess
        d.rectangle([0, 1180, 320, 1250], fill=(70, 46, 30, 255))               # its raised board
        d.rectangle([310, 424, 334, 1250], fill=(96, 66, 44, 255))              # natural-wood pillar
        d.rectangle([90, 470, 230, 1040], fill=(206, 196, 170, 255))           # hanging scroll
        d.rectangle([90, 470, 230, 500], fill=(80, 40, 40, 255)); d.rectangle([90, 1010, 230, 1040], fill=(80, 40, 40, 255))
        for k in range(5):                                                     # ink mountains on the scroll
            x = 104 + k * 26
            d.polygon([(x - 30, 800 - k * 12), (x, 660 + k * 14), (x + 30, 800 - k * 12)], fill=(90, 86, 80, 255))
        d.text((200, 560), "月", font=kfont(40), fill=(40, 30, 30, 255), anchor="mm")
        d.polygon([(130, 1180), (150, 1100), (190, 1100), (210, 1180)], fill=(40, 34, 40, 255))   # vase + branch
        d.line([(170, 1100), (150, 960), (110, 900)], fill=(30, 20, 16, 255), width=6)
        d.line([(150, 960), (200, 920)], fill=(30, 20, 16, 255), width=5)
        for (x, y) in ((110, 900), (200, 920), (140, 940), (126, 914)):
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(170, 40, 40, 255))
        x0, y0, x1, y1 = self.FUS                                               # painted fusuma (closet)
        d.rectangle([x0, y0, x1, y1], fill=(178, 160, 120, 255))
        for k in range(4):
            yy = 700 + k * 120
            d.polygon([(x0, yy + 80), (x0 + 90, yy), (x0 + 180, yy + 60), (x1, yy - 20), (x1, yy + 120), (x0, yy + 120)], fill=(150, 136, 110, 255))
        d.line([(x0 + (x1 - x0) / 2, y0), (x0 + (x1 - x0) / 2, y1)], fill=(60, 40, 30, 255), width=6)
        for xx in (x0 + 60, x1 - 60):
            d.ellipse([xx - 12, 820, xx + 12, 850], fill=(60, 50, 40, 255))
        d.rectangle([x0 - 8, y0, x0, y1], fill=(60, 40, 30, 255))
        d.polygon([(0, 1250), (W, 1250), (W, H), (0, H)], fill=(150, 130, 80, 255))   # tatami
        for yy in (1250, 1380, 1560, 1840):
            d.line([(0, yy), (W, yy)], fill=(40, 30, 24, 255), width=10 if yy > 1300 else 6)
        for xx in (-400, 140, 540, 940, 1480):
            d.line([(540 + (xx - 540) * 0.6, 1250), (xx, H)], fill=(40, 30, 24, 255), width=8)
        self.plate = img

    def shoji(self, img, back=0.0, shadows=None, t=0.0):
        """The shoji wall: paper lit from behind by `back` (0..1, the corridor andon), with shadows drawn on it."""
        x0, y0, x1, y1 = self.SHOJI
        d = ImageDraw.Draw(img)
        pc = tuple(int(c * (0.32 + 0.68 * back)) for c in (236, 196, 140))
        d.rectangle([x0, y0, x1, y1], fill=pc + (255,))
        if shadows:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for fn in shadows:
                lay = fn(lay, t) or lay
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)
            a = np.asarray(lay, np.float32).copy(); a[..., 3] *= np.asarray(m, np.float32) / 255 * (0.25 + 0.75 * back)
            img.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
        d = ImageDraw.Draw(img)
        for k in range(1, 6):                                                  # kumiko grid
            x = x0 + k * (x1 - x0) / 6
            d.line([(x, y0), (x, y1)], fill=(54, 34, 24, 255), width=7)
        for k in range(1, 10):
            y = y0 + k * (y1 - y0) / 10
            d.line([(x0, y), (x1, y)], fill=(54, 34, 24, 255), width=7)
        d.rectangle([x0, y0, x1, y1], outline=(40, 26, 18, 255), width=14)
        d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=(40, 26, 18, 255), width=12)
        return img

    def andon(self, img, oil):
        lx, ly = self.LAMP
        d = ImageDraw.Draw(img)
        for sg in (-1, 1):
            d.line([(lx + sg * 60, ly + 160), (lx + sg * 60, ly - 260)], fill=(40, 24, 16, 255), width=12)
        g = 0.35 + 0.65 * oil
        d.rectangle([lx - 54, ly - 240, lx + 54, ly + 60], fill=(int(255 * g), int(200 * g), int(120 * g), 255))
        for k in range(1, 4):
            d.line([(lx - 54, ly - 240 + k * 75), (lx + 54, ly - 240 + k * 75)], fill=(120, 80, 50, 200), width=3)
        d.line([(lx, ly - 240), (lx, ly + 60)], fill=(120, 80, 50, 200), width=3)
        d.rectangle([lx - 66, ly - 260, lx + 66, ly - 240], fill=(40, 24, 16, 255))
        d.rectangle([lx - 66, ly + 60, lx + 66, ly + 84], fill=(40, 24, 16, 255))
        d.ellipse([lx - 36, ly - 20, lx + 36, ly + 10], fill=(70, 40, 20, 160))   # the oil dish seen through the paper
        return img

    def frame(self, t, oil=1.0, back=0.0, shadows=None, mid=None, front=None, futon=True, amb=0.22):
        img = self.plate.copy()
        img = self.shoji(img, back, shadows, t)
        d = ImageDraw.Draw(img)
        if futon:
            d.polygon([(380, 1470), (1000, 1470), (1060, 1800), (330, 1800)], fill=(232, 226, 214, 255))
            d.polygon([(470, 1560), (1010, 1560), (1060, 1800), (420, 1800)], fill=(40, 56, 96, 255))
            for k in range(6):
                d.line([(480 + k * 100, 1560), (440 + k * 110, 1800)], fill=(70, 90, 140, 255), width=4)
            d.rounded_rectangle([400, 1480, 560, 1550], 20, fill=(244, 240, 232, 255))
        for fn in (mid or []):
            img = fn(img, t) or img
        img = self.andon(img, oil)
        lx, ly = self.LAMP
        fl = (0.88 + 0.12 * math.sin(t * 19) * math.sin(t * 6.3)) * (0.3 + 0.7 * oil)
        a = to_arr(img)
        light = light_map(W, H, lx, ly - 100, 900, amb=amb)
        a *= (0.25 + 0.95 * fl * light)[..., None]
        add_glow(a, gsp(220, (255, 160, 80), 2.0), lx, ly - 100, 0.55 * fl)
        if back > 0:
            x0, y0, x1, y1 = self.SHOJI
            add_glow(a, gsp(420, (255, 150, 80), 2.2), (x0 + x1) / 2, (y0 + y1) / 2, 0.35 * back)
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_RM = None


def room():
    global _RM
    if _RM is None:
        _RM = Room()
    return _RM


def shadow_woman(img, t, x, y, sc=1.0, neck_pts=None, head_ang=0.0):
    """A kneeling woman's silhouette for the shoji (lit from behind): body, and either a normal head or a neck path."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = (10, 4, 6, 235)
    d.ellipse([x - 90 * sc, y - 380 * sc, x + 90 * sc, y - 280 * sc], fill=c)
    d.polygon([(x - 92 * sc, y - 330 * sc), (x + 92 * sc, y - 330 * sc), (x + 120 * sc, y), (x - 140 * sc, y)], fill=c)
    d.ellipse([x - 160 * sc, y - 90 * sc, x + 200 * sc, y + 40 * sc], fill=c)
    if neck_pts is None:
        d.rectangle([x - 22 * sc, y - 430 * sc, x + 22 * sc, y - 360 * sc], fill=c)
        d.ellipse([x - 60 * sc, y - 560 * sc, x + 60 * sc, y - 410 * sc], fill=c)
        d.ellipse([x - 50 * sc, y - 620 * sc, x + 50 * sc, y - 530 * sc], fill=c)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
    if neck_pts is not None:
        draw_neck(img, neck_pts, 44 * sc, 40 * sc, shadow_only=True)
        hx, hy = neck_pts[-1]
        hd = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dh = ImageDraw.Draw(hd)
        r_ = 64 * sc
        a = math.radians(head_ang)
        cx, cy = hx + math.sin(a) * r_ * 1.1, hy - math.cos(a) * r_ * 1.1
        dh.ellipse([cx - r_, cy - r_ * 1.2, cx + r_, cy + r_ * 1.2], fill=c)
        bx, by = cx + math.sin(a) * r_ * 1.2, cy - math.cos(a) * r_ * 1.2
        dh.ellipse([bx - r_ * 0.8, by - r_ * 0.7, bx + r_ * 0.8, by + r_ * 0.7], fill=c)
        for k in range(5):                                                     # loose strands
            sx = cx + (k - 2) * r_ * 0.4
            dh.line([(sx, cy), (sx + 10 * math.sin(t * 2 + k), cy + r_ * (1.8 + 0.3 * k % 2))], fill=c, width=int(6 * sc))
        img.alpha_composite(hd.filter(ImageFilter.GaussianBlur(4)))
    return img


# ============================================================ 3. the upstairs corridor
class Corridor:
    """One-point perspective: polished boards, a shoji wall on the left (faintly lit), dark wood + fusuma on the right,
    ceiling beams, a small andon at the far end by the stairwell (a dark opening on the right at the end)."""
    def __init__(self):
        self.P = P = Persp(540, 880, 760)
        img = Image.new("RGBA", (W, H), (20, 14, 12, 255)); d = ImageDraw.Draw(img)
        zf = 12.0
        quad(d, P, (-1.2, -1.1, zf), (1.2, -1.1, zf), (1.2, 1.5, zf), (-1.2, 1.5, zf), (34, 24, 20, 255))   # end wall
        x0, y0 = P.p(0.35, -1.0, zf); x1, y1 = P.p(1.1, 1.5, zf)
        d.rectangle([x0, y0, x1, y1], fill=(4, 2, 3, 255))                      # stairwell opening
        self.stair = ((x0 + x1) / 2, (y0 + y1) / 2)
        r = np.random.default_rng(8)
        for k in range(14):                                                    # floor boards
            sx = -1.2 + k * 2.4 / 14
            c = jitter((86, 56, 36, 255), r, 0.12)
            quad(d, P, (sx, 1.5, 0.6), (sx + 2.4 / 14, 1.5, 0.6), (sx + 2.4 / 14, 1.5, zf), (sx, 1.5, zf), c)
            d.line([P.p(sx, 1.5, 0.6), P.p(sx, 1.5, zf)], fill=(40, 26, 18, 255), width=2)
        quad(d, P, (-1.2, -1.1, 0.6), (1.2, -1.1, 0.6), (1.2, -1.1, zf), (-1.2, -1.1, zf), (40, 28, 22, 255))   # ceiling
        quad(d, P, (1.2, 1.5, 0.6), (1.2, 1.5, zf), (1.2, -1.1, zf), (1.2, -1.1, 0.6), (50, 32, 24, 255))     # right wall
        z = 1.0
        while z < zf:                                                          # fusuma on the right
            quad(d, P, (1.2, 1.45, z + 0.1), (1.2, 1.45, z + 1.6), (1.2, -0.85, z + 1.6), (1.2, -0.85, z + 0.1), (120, 104, 80, 255))
            d.line([P.p(1.2, 0.2, z + 1.3), P.p(1.2, 0.3, z + 1.3)], fill=(40, 30, 24, 255), width=max(2, int(20 / z)))
            z += 1.8
        quad(d, P, (-1.2, 1.5, 0.6), (-1.2, 1.5, zf), (-1.2, -1.1, zf), (-1.2, -1.1, 0.6), (150, 120, 84, 255))   # shoji wall
        z = 0.6
        while z < zf:
            d.line([P.p(-1.2, 1.5, z), P.p(-1.2, -1.1, z)], fill=(50, 32, 22, 255), width=max(2, int(36 / z)))
            for hh in np.arange(-1.1, 1.5, 0.32):
                d.line([P.p(-1.2, hh, z), P.p(-1.2, hh, z + 0.9)], fill=(70, 46, 30, 255), width=max(1, int(12 / z)))
            z += 0.9
        z = 1.0
        while z < zf:                                                          # ceiling beams
            d.line([P.p(-1.2, -1.1, z), P.p(1.2, -1.1, z)], fill=(22, 14, 10, 255), width=max(3, int(90 / z)))
            z += 1.4
        self.lamp = P.p(-0.85, 1.1, 9.5)
        lx, ly = self.lamp
        d.rectangle([lx - 18, ly - 46, lx + 18, ly + 10], fill=(250, 190, 110, 255))
        self.plate = img

    def frame(self, t, mid=None, front=None, lamp=1.0, amb=0.2):
        img = self.plate.copy()
        for fn in (mid or []):
            img = fn(img, t) or img
        a = to_arr(img)
        lx, ly = self.lamp
        fl = lamp * (0.85 + 0.15 * math.sin(t * 17) * math.sin(t * 5))
        light = light_map(W, H, lx, ly - 20, 700, amb=amb)
        a *= (0.3 + 0.9 * fl * light)[..., None]
        add_glow(a, gsp(160, (255, 150, 80), 2.0), lx, ly - 20, 0.7 * fl)
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_CO = None


def corridor():
    global _CO
    if _CO is None:
        _CO = Corridor()
    return _CO


# ============================================================ 4. inside the futon closet
def closet_view(room_img, gap, t, x_mid=540):
    """POV from inside the oshiire: black, folded futons at the bottom, the shelf board, and a vertical gap in the
    fusuma (width = gap px) through which we see room_img (lamp-lit tatami)."""
    out = Image.new("RGBA", (W, H), (6, 4, 6, 255))
    g = max(0, int(gap))
    if g > 0:
        x0 = int(x_mid - g / 2)
        out.paste(room_img.crop((x0, 0, x0 + g, H)), (x0, 0))
        d = ImageDraw.Draw(out)
        for xx in (x0 - 10, x0 + g):
            d.rectangle([xx, 0, xx + 10, H], fill=(60, 40, 28, 255))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 1160, W, 1210], fill=(34, 24, 18, 255))                     # the middle shelf board
    d.rectangle([0, 1210, W, 1230], fill=(14, 10, 8, 255))
    for k, (c, h_) in enumerate((((60, 58, 70), 90), ((90, 40, 44), 70), ((70, 70, 84), 90), ((40, 48, 76), 80))):   # folded futons
        y = 1230 + sum(hh for _, hh in (((0, 0, 0), 90), ((0, 0, 0), 70), ((0, 0, 0), 90), ((0, 0, 0), 80))[:k])
        d.rounded_rectangle([-40, y, 380, y + h_ - 6], 30, fill=c + (255,))
        d.rounded_rectangle([700, y, W + 40, y + h_ - 6], 30, fill=c + (255,))
    a = to_arr(out)
    if g > 0:
        add_glow(a, gsp(260, (255, 150, 80), 2.0), x_mid, 1100, 0.18)
    return to_img(a)


# ============================================================ 5. the stairs (side view, a cut-away)
class Stairs:
    """A cut-away side view of the steep old wooden stairs: ten treads from the upper corridor (top left) down to the
    genkan (bottom right, warm red light from the lantern outside), a plaster wall behind with a dark wood rail."""
    N = 10

    def __init__(self):
        img = Image.new("RGBA", (W, H), (70, 58, 50, 255)); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 240], fill=(30, 22, 18, 255))
        for k in range(0, W, 180):
            d.rectangle([k, 240, k + 16, H], fill=(54, 40, 32, 255))            # wall posts
        self.steps = []
        x0, y0, dx, dy = 40, 640, 92, 108
        d.rectangle([0, y0, x0 + 20, H], fill=(40, 28, 22, 255))               # upper floor edge
        d.rectangle([0, y0 - 16, x0 + 40, y0 + 20], fill=(110, 76, 48, 255))
        pts = [(0, y0)]
        for i in range(self.N):
            x = x0 + i * dx; y = y0 + i * dy
            pts += [(x, y), (x, y + dy)]
            self.steps.append((x, y + dy))
        pts += [(x0 + self.N * dx, y0 + self.N * dy), (W, y0 + self.N * dy), (W, H), (0, H)]
        d.polygon(pts, fill=(30, 20, 16, 255))                                  # under-stairs dark
        for i, (x, y) in enumerate(self.steps):
            d.polygon([(x, y - dy), (x + dx, y), (x, y)], fill=(78, 52, 34, 255))     # the side of each step block
            d.rectangle([x - 4, y - dy, x + 6, y], fill=(96, 64, 40, 255))           # riser edge
            d.rectangle([x - 6, y - 22, x + dx + 8, y + 6], fill=(140, 96, 58, 255))   # treads
            d.line([(x - 6, y - 16), (x + dx + 8, y - 16)], fill=(170, 120, 76, 255), width=4)
        self.floor_y = y0 + self.N * dy
        d.rectangle([x0 + self.N * dx, self.floor_y - 10, W, self.floor_y + 10], fill=(120, 84, 52, 255))
        d.line([(0, y0 - 300), (x0 + self.N * dx + 60, self.floor_y - 300)], fill=(46, 30, 22, 255), width=22)   # hand rail
        self.bottom = (980, self.floor_y - 200)
        self.plate = img

    def tread(self, i, f=0.5):
        x, y = self.steps[max(0, min(self.N - 1, int(i)))]
        return (x + 92 * f, y - 16)

    def frame(self, t, mid=None, front=None, amb=0.3):
        img = self.plate.copy()
        for fn in (mid or []):
            img = fn(img, t) or img
        a = to_arr(img)
        bx, by = self.bottom
        fl = 0.85 + 0.15 * math.sin(t * 11)
        a *= (0.3 + 0.9 * light_map(W, H, bx, by, 800, amb=amb))[..., None]
        add_glow(a, gsp(320, (255, 70, 40), 2.0), bx + 80, by, 0.5 * fl)
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_SS = None


def stairs():
    global _SS
    if _SS is None:
        _SS = Stairs()
    return _SS


def stair_neck(S, t, k=1.0):
    """Her neck draped down every step: from the top corridor, sagging over each tread edge, to the genkan."""
    pts = [(-60, 560)]
    for i in range(S.N):
        x, y = S.steps[i]
        pts.append((x + 10, y - 40 - 6 * math.sin(t * 2 + i)))
        pts.append((x + 60, y - 32))
    pts.append((W + 80, S.floor_y - 34))
    return wobble(pts, t, amp=4 * k, freq=5, speed=1.5)


# ============================================================ 6. the genkan
class Genkan:
    """From inside the house: the earthen doma, a raised wooden floor, the glass-and-lattice sliding front door onto
    the rain (a red lantern outside), a furin wind chime, a getabako shoe cupboard."""
    DOOR = (300, 520, 900, 1360)

    def __init__(self):
        img = Image.new("RGBA", (W, H), (40, 30, 26, 255)); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 360], fill=(28, 20, 16, 255))
        d.rectangle([0, 340, W, 380], fill=(20, 12, 10, 255))
        d.rectangle([0, 380, W, 1360], fill=(150, 128, 100, 255))             # plaster wall
        d.rectangle([0, 1360, W, 1520], fill=(56, 50, 48, 255))               # doma (earthen floor)
        d.polygon([(0, 1520), (W, 1520), (W, H), (0, H)], fill=(100, 66, 40, 255))   # raised wooden floor
        for k in range(8):
            d.line([(k * 160 - 200, 1520), (k * 220 - 500, H)], fill=(60, 38, 24, 255), width=5)
        d.rectangle([0, 1508, W, 1540], fill=(130, 90, 56, 255))             # agarikamachi edge
        d.rectangle([40, 900, 250, 1360], fill=(80, 56, 36, 255))            # shoe cupboard
        for k in range(3):
            d.rectangle([56, 920 + k * 140, 234, 1040 + k * 140], outline=(50, 34, 22, 255), width=5)
        x0, y0, x1, y1 = self.DOOR
        d.rectangle([x0 - 30, y0 - 30, x1 + 30, y1], fill=(50, 32, 22, 255))
        self.plate = img

    def outside(self, t, k=1.0):
        """The rainy street through the door: dark blue-grey, a red lantern, rain."""
        x0, y0, x1, y1 = self.DOOR
        im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 255))
        a = vgrad((14, 14, 24), (30, 26, 40), (40, 30, 34), ym=0.6, w=x1 - x0, h=y1 - y0)
        im = to_img(a)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, x1 - x0, 200], fill=(18, 14, 18, 255))           # eaves across the street
        d.polygon([(0, 260), (x1 - x0, 230), (x1 - x0, 560), (0, 600)], fill=(36, 24, 20, 255))
        lx, ly = 420, 340
        d.ellipse([lx - 46, ly - 60, lx + 46, ly + 60], fill=(220, 50, 36, 255))
        a = to_arr(im); add_glow(a, gsp(200, (255, 70, 40), 1.6), lx, ly, 0.6)
        im = to_img(a)
        rain(im, t, 1.0, seed=9, n=80, length=60)
        return im

    def frame(self, t, open_=0.0, mid=None, front=None, chime=0.0, amb=0.25, glow=1.0):
        img = self.plate.copy()
        x0, y0, x1, y1 = self.DOOR
        img.alpha_composite(self.outside(t), (x0, y0))
        d = ImageDraw.Draw(img)
        half = (x1 - x0) / 2
        off = half * open_
        for k, xs in enumerate((x0, x0 + half)):                              # two sliding panels (right one slides open)
            xx = xs + (off if k == 1 else 0)
            if k == 1 and open_ > 0:
                xx = min(xx, x1 + half - 20)
            d.rectangle([xx, y0, xx + half, y1], outline=(60, 38, 26, 255), width=16)
            for j in range(1, 4):
                d.line([(xx + j * half / 4, y0), (xx + j * half / 4, y1)], fill=(60, 38, 26, 230), width=6)
            for j in range(1, 7):
                d.line([(xx, y0 + j * (y1 - y0) / 7), (xx + half, y0 + j * (y1 - y0) / 7)], fill=(60, 38, 26, 230), width=6)
        if open_ < 0.99:
            m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(m).rectangle([x0 + half + off, y0, x1, y1], fill=(170, 170, 190, 40))
            img.alpha_composite(m)
        d.rectangle([x1 + 30, 380, W, 1360], fill=(150, 128, 100, 255))     # wall covers the slid panel
        fx, fy = 620, 470                                                      # furin wind chime
        sw = chime * math.sin(t * 14) * 18
        d.line([(fx, y0 - 30), (fx, fy)], fill=(30, 20, 16, 255), width=3)
        d.pieslice([fx - 30, fy - 30, fx + 30, fy + 30], 180, 360, fill=(170, 210, 230, 230))
        d.rectangle([fx - 30, fy, fx + 30, fy + 6], fill=(170, 210, 230, 230))
        d.line([(fx, fy), (fx + sw, fy + 60)], fill=(30, 20, 16, 255), width=2)
        d.rectangle([fx + sw - 16, fy + 60, fx + sw + 16, fy + 130], fill=(220, 60, 50, 255))
        for fn in (mid or []):
            img = fn(img, t) or img
        a = to_arr(img)
        a *= (0.35 + 0.8 * glow * light_map(W, H, (x0 + x1) / 2, 900, 800, amb=amb))[..., None]
        img = to_img(a)
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_GK = None


def genkan():
    global _GK
    if _GK is None:
        _GK = Genkan()
    return _GK


# ============================================================ 7. the dawn bus
class Bus:
    """Inside a rural bus at dawn, side-on: a long window (grey-pink sky, cedar ridges sliding past, rain drops on the
    glass), the seat row in front, handrails, a stop-button."""
    def __init__(self):
        self.ridge1 = cedars(W * 3, 1200, 900, 300, 60, 160, (60, 50, 66, 255), 11)
        self.ridge2 = cedars(W * 3, 1200, 1000, 300, 80, 200, (30, 28, 40, 255), 12)

    def frame(self, t, mid=None, front=None, shake=1.0):
        img = to_img(vgrad((70, 60, 84), (180, 120, 120), (230, 170, 140), ym=0.6))
        sp = 260
        for rg, k in ((self.ridge1, 0.4), (self.ridge2, 1.0)):
            o = int((t * sp * k) % (W * 2))
            img.alpha_composite(rg.crop((o, 0, o + W, 1200)), (0, 0))
        d = ImageDraw.Draw(img)
        r = np.random.default_rng(int(t * 2))
        for _ in range(40):                                                    # drops on the glass
            x, y = r.uniform(0, W), r.uniform(320, 1050)
            d.ellipse([x - 4, y - 5, x + 4, y + 5], fill=(220, 220, 236, 120))
        d.rectangle([0, 0, W, 320], fill=(46, 48, 56, 255))                    # roof + luggage rack
        d.rectangle([0, 250, W, 290], fill=(80, 84, 90, 255))
        d.line([(0, 300), (W, 300)], fill=(180, 180, 186, 255), width=10)       # handrail
        d.rectangle([0, 1050, W, H], fill=(50, 52, 60, 255))                   # wall under the window
        for x in (0, 540):
            d.rectangle([x + 260, 320, x + 290, 1050], fill=(46, 48, 56, 255))  # window pillars
        d.rounded_rectangle([60, 1150, 1020, H + 40], 50, fill=(40, 70, 70, 255))   # seat back
        for k in range(30):
            d.line([(60 + k * 34, 1150), (60 + k * 34, H)], fill=(34, 60, 60, 255), width=3)
        for fn in (mid or []):
            img = fn(img, t) or img
        for fn in (front or []):
            img = fn(img, t) or img
        return img


_BS = None


def bus():
    global _BS
    if _BS is None:
        _BS = Bus()
    return _BS


def passengers(img, t, girl_head=True, scarf_slip=0.0, lean=1.0):
    """Ren (coat, left) and the sleeping schoolgirl (navy sailor uniform, plaid scarf) on the seat, seen from the front-
    side at chest height. Returns the girl's neck base point."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def ren_b(d, s):
        d.ellipse([140 * s, 1250 * s, 520 * s, 1500 * s], fill=255)
        d.rectangle([140 * s, 1380 * s, 520 * s, 1950 * s], fill=255)
    lay.alpha_composite(shade(ren_b, (W, H), COAT, 60, rim=RIM))
    hd = ren("stand", "coat", False)[0].crop((240, 40, 440, 280))
    lay.alpha_composite(sc_spr(hd, 1.7), (int(330 - 170), 900))

    def girl_b(d, s):
        d.ellipse([560 * s, 1300 * s, 940 * s, 1520 * s], fill=255)
        d.rectangle([560 * s, 1400 * s, 940 * s, 1950 * s], fill=255)
    gb = shade(girl_b, (W, H), (30, 34, 60), 60, rim=RIM)
    dg = ImageDraw.Draw(gb)
    dg.polygon([(600, 1340), (900, 1340), (850, 1560), (650, 1560)], fill=(24, 28, 52, 255))      # sailor collar
    for k in (0, 1):
        dg.line([(612 + k * 16, 1350), (662 + k * 14, 1548)], fill=(240, 240, 240, 255), width=5)
        dg.line([(888 - k * 16, 1350), (838 - k * 14, 1548)], fill=(240, 240, 240, 255), width=5)
    dg.polygon([(720, 1500), (780, 1500), (800, 1640), (750, 1600), (700, 1640)], fill=(200, 30, 40, 255))   # ribbon
    lay.alpha_composite(gb)
    nx, ny = 750, 1330
    sl = scarf_slip
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sc)
    ds.rounded_rectangle([660, 1260 + 120 * sl, 840, 1370 + 120 * sl], 40, fill=(120, 40, 40, 255))
    for k in range(6):
        ds.line([(670 + k * 30, 1260 + 120 * sl), (670 + k * 30, 1370 + 120 * sl)], fill=(70, 20, 24, 255), width=6)
        ds.line([(660, 1280 + k * 18 + 120 * sl), (840, 1280 + k * 18 + 120 * sl)], fill=(170, 150, 130, 160), width=3)
    img.alpha_composite(lay)
    return img, sc, (nx, ny)
