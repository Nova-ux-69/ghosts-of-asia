"""MYANMAR SPECIAL: Thayé - cinematic movie-trailer style.
Look: letterbox bars, teal-and-orange grade with deep blacks, anamorphic lens flares, film grain, gate weave,
heat shimmer at noon, title cards between shots, slow pushes. make_<id>(D, caps) -> f(t) -> float RGB (H, W, 3)."""
import os, sys, math
os.environ["STYLE"] = "flat21"
_EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _EP)
sys.path.insert(0, os.path.join(_EP, "..", "ep07b-myanmar-2p1d")); sys.path.insert(0, os.path.join(_EP, "..", "..", "toolkit"))
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
from art_v import W, H, font, text_img, with_alpha, ease, glow_sprite, add_glow, fog_texture, INTER_SB, INTER_M, LORA
from depth import dof, bokeh_particles
import demo25_myanmar as D5
from scenes_v import pill
from scenes_ep7b import ss, shade, to_arr, hero, house_front, interior, door_layer, DOOR, fog, dog
import thaye as TH

BAR_T, BAR_B = 250, 1660          # letterbox: picture lives between these rows
GY = 1180
FOGT = fog_texture(W + 700, H, 91)

# ============================================================ cinematic layer
_GR = [np.random.default_rng(100 + i).normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32) for i in range(8)]
_VIG = None
def _vig():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - (BAR_T + BAR_B) / 2) / ((BAR_B - BAR_T) * 0.62)) ** 2)
        _VIG = np.clip(1.1 - 0.75 * d ** 2, 0.12, 1.0)[..., None].astype(np.float32)
    return _VIG


def cine(img, t, push=1.0, cx=W / 2, cy=(BAR_T + BAR_B) / 2, shake=0.0, flare=0.8, heat=0.0, flash=0.0, flash_col=(255, 255, 255), dark=1.0, bars=1.0, warm=0.0):
    """Teal/orange grade, anamorphic flares, grain, weave, letterbox. img: PIL RGBA/RGB."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    push = max(1.0, push)
    sx = shake * math.sin(t * 91) * 16 + 1.5 * math.sin(t * 7.3); sy = shake * math.cos(t * 77) * 16 + 1.2 * math.sin(t * 5.1)
    if push > 1.0 or shake or True:
        cw, ch = W / push, H / push
        x0 = min(max(cx - cw / 2 + sx, 0), W - cw); y0 = min(max(cy - ch / 2 + sy, 0), H - ch)
        M = np.float32([[push, 0, -x0 * push], [0, push, -y0 * push]])
        a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if heat > 0:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = cv2.remap(a, xx + heat * 4 * np.sin(yy / 23 + t * 9), yy, cv2.INTER_LINEAR)
    # anamorphic flare: bright parts smeared sideways in cold blue
    lum = a.mean(2)
    bright = np.clip(lum - 200, 0, 255)[..., None] * np.ones((1, 1, 3), np.float32)
    if flare > 0 and bright.max() > 0:
        sm = cv2.resize(bright, (W // 4, H // 4))
        st = cv2.blur(sm, (121, 1)); st = cv2.blur(st, (61, 1))
        st = cv2.resize(st, (W, H)) * np.array([0.35, 0.65, 1.0], np.float32) * 2.6 * flare
        a = a + st
        a = a + cv2.GaussianBlur(bright, (0, 0), 18) * 0.5 * flare
    # grade: teal shadows, warm highlights, deep blacks
    l = a.mean(2, keepdims=True) / 255
    teal = np.array([0.55, 0.92, 1.05], np.float32); orange = np.array([1.12, 0.92, 0.72], np.float32)
    k = np.clip(l * 1.6, 0, 1)
    tint = teal * (1 - k) + orange * k
    if warm:
        tint = tint * (1 - warm) + np.array([1.15, 0.95, 0.78], np.float32) * warm
    a = a * tint
    a = 255 * np.clip((a / 255 - 0.03) * 1.12, 0, 1) ** 1.15 * dark
    a = a * _vig()
    g = cv2.resize(_GR[int(t * 24) % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    a = a + g * 9
    if flash > 0:
        a = a * (1 - flash) + np.array(flash_col, np.float32) * flash
    if bars > 0:
        bt, bb = int(BAR_T * bars), int(H - (H - BAR_B) * bars)
        a[:bt] = 0; a[bb:] = 0
    return a


def card(t, lines, t0=0.0, dur=1.0, sub=None, flag=False, big=150):
    """A trailer title card: black, slow zoom, text fading in/out, light flicker."""
    a = np.zeros((H, W, 3), np.float32)
    u = (t - t0) / dur
    if not 0 <= u <= 1:
        return None
    img = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    al = min(1, u / 0.18) * min(1, (1 - u) / 0.2)
    zoom = 1.0 + 0.06 * u
    y = H / 2 - (len(lines) - 1) * big * 0.55
    for ln in lines:
        ti = text_img(ln, font(LORA, int(big * zoom), "Bold"), fill=(235, 226, 210, 255), glow=(60, 120, 140, 200), pad=24)
        img.alpha_composite(with_alpha(ti, al * (0.92 + 0.08 * math.sin(t * 40))), (int(W / 2 - ti.width / 2), int(y - ti.height / 2)))
        y += big * 1.1
    if sub:
        si = text_img(sub, font(INTER_SB, 44), fill=(200, 170, 120, 255), pad=10)
        img.alpha_composite(with_alpha(si, al), (int(W / 2 - si.width / 2), int(y + 10)))
    if flag:
        f = mm_flag(200)
        img.alpha_composite(with_alpha(f, al), (int(W / 2 - f.width / 2), int(H / 2 - (len(lines) - 1) * big * 0.55 - big - f.height)))
    return to_arr(img)


def mm_flag(w=200):
    h = int(w * 2 / 3); s = 3
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, c in enumerate(((254, 203, 0), (52, 178, 51), (234, 40, 57))):
        d.rectangle([0, i * h * s / 3, w * s, (i + 1) * h * s / 3], fill=c + (255,))
    cx, cy, R = w * s / 2, h * s / 2 + h * s * 0.03, h * s * 0.42
    pts = []
    for j in range(10):
        r = R if j % 2 == 0 else R * 0.382
        a = -math.pi / 2 + j * math.pi / 5
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=(255, 255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)


def bars_text(img_arr, top=None, bottom=None):
    img = Image.fromarray(np.clip(img_arr, 0, 255).astype(np.uint8)).convert("RGBA")
    if top:
        ti = text_img(top, font(INTER_SB, 34), fill=(190, 170, 140, 230), pad=6)
        img.alpha_composite(ti, (int(W / 2 - ti.width / 2), int(BAR_T / 2 - ti.height / 2)))
    if bottom:
        bi = text_img(bottom, font(INTER_SB, 32), fill=(170, 150, 120, 220), pad=6)
        img.alpha_composite(bi, (int(W / 2 - bi.width / 2), int((BAR_B + H) / 2 - bi.height / 2 + 60)))
    return to_arr(img)


# ============================================================ world pieces
_C = {}
def C():
    if not _C:
        _C["stupa"] = D5.stupa_layer()
        _C["palms"] = D5.treeline(21, 30, 1.2, (12, 10, 12), 600)
        _C["palms_far"] = dof(D5.treeline(22, 60, 0.8, (30, 24, 26), 500), 2.5)
        _C["house"] = house_front()
        _C["int"] = interior()
        _C["door"] = door_layer()
        _C["th"] = TH.thaye_body(0.0)
        _C["th_reach"] = TH.thaye_body(1.0)
        _C["face"] = TH.thaye_face(1100)
        _C["moon"] = glow_sprite(520, (220, 235, 255), 1.6)
        _C["candle"] = glow_sprite(360, (255, 190, 110), 1.6)
        _C["hl"] = glow_sprite(60, (255, 245, 220), 1.2)
        def gma(d, s):
            P = lambda *p: [(x * s, y * s) for x, y in p]
            d.polygon(P((480, 900), (640, 900), (740, 1270), (380, 1270)), fill=255)
        def gface(d, s): d.ellipse([505 * s, 770 * s, 615 * s, 900 * s], fill=255)
        def ghair(d, s):
            d.pieslice([500 * s, 760 * s, 620 * s, 860 * s], 180, 360, fill=255); d.ellipse([532 * s, 722 * s, 588 * s, 776 * s], fill=255)
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g.alpha_composite(shade(gma, (W, H), (150, 120, 105), 40, rim=(255, 190, 120)))     # pale htamein + shawl
        g.alpha_composite(shade(gface, (W, H), (190, 140, 110), 30, rim=(255, 190, 120)))
        g.alpha_composite(shade(ghair, (W, H), (205, 205, 205), 20, rim=(255, 190, 120)))
        gd = ImageDraw.Draw(g)
        for ex_ in (539, 581):     # open, frightened eyes under worried brows
            gd.ellipse([ex_ - 9, 822, ex_ + 9, 840], fill=(235, 230, 220, 255)); gd.ellipse([ex_ - 4, 826, ex_ + 4, 836], fill=(20, 12, 10, 255))
        gd.line([(526, 812), (550, 806)], fill=(90, 60, 50, 255), width=4); gd.line([(570, 806), (594, 812)], fill=(90, 60, 50, 255), width=4)
        gd.arc([545, 866, 575, 884], 200, 340, fill=(90, 40, 35, 255), width=4)
        for k in range(3):         # wrinkles
            gd.arc([520, 790 + k * 6, 600, 815 + k * 6], 200, 340, fill=(150, 110, 90, 200), width=2)
        _C["gma"] = g.crop((360, 700, 760, 1280))           # 400 x 580, feet at the bottom
        def sis(d, s):     # little sister asleep on a mat under a blanket
            d.ellipse([120 * s, 40 * s, 230 * s, 140 * s], fill=255)
            d.rounded_rectangle([200 * s, 50 * s, 640 * s, 160 * s], int(50 * s), fill=255)
        sm = Image.new("RGBA", (700, 200), (0, 0, 0, 0))
        sm.alpha_composite(shade(sis, (700, 200), (150, 70, 80), 30))
        sd = ImageDraw.Draw(sm)
        sd.ellipse([125, 45, 225, 135], fill=(190, 140, 110, 255)); sd.pieslice([118, 35, 232, 120], 180, 360, fill=(20, 15, 15, 255))
        sd.arc([150, 90, 172, 100], 0, 180, fill=(60, 30, 25, 255), width=3); sd.arc([180, 90, 202, 100], 0, 180, fill=(60, 30, 25, 255), width=3)
        _C["sis"] = sm
    return _C


def sky(top, mid, bot, stars=0.0):
    y = np.linspace(0, 1, H)[:, None]
    k1 = np.clip(y / 0.62, 0, 1)
    col = np.array(top) * (1 - k1) + np.array(mid) * k1
    k2 = np.clip((y - 0.5) / 0.14, 0, 1)
    col = col * (1 - k2) + np.array(bot) * k2
    a = np.broadcast_to(col[:, None, :], (H, W, 3)).astype(np.float32).copy()
    if stars:
        rng = np.random.default_rng(4)
        for _ in range(160):
            x, yy = int(rng.uniform(0, W)), int(rng.uniform(BAR_T, 900))
            a[yy:yy + 2, x:x + 2] += 160 * stars * rng.random()
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def plain(t, mood="dusk", cam=0.0, extra=None, fog_k=0.35):
    """Bagan plain: many pagodas on the horizon, toddy palms, dust."""
    c = C()
    if mood == "noon":
        img = sky((210, 205, 190), (245, 225, 190), (250, 215, 170))
    elif mood == "dawn":
        img = sky((40, 50, 80), (220, 140, 120), (255, 200, 150))
    else:
        img = sky((4, 6, 10), (20, 30, 40), (60, 50, 50), stars=1.0 if mood == "night" else 0.4)
    P = lambda k: int(-cam * k)
    a = to_arr(img)
    if mood in ("night", "dusk"):
        add_glow(a, c["moon"], 760 + P(0.05), 520, 0.9); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(img); d.ellipse([760 - 60 + P(0.05), 460, 760 + 60 + P(0.05), 580], fill=(235, 240, 245, 255))
    elif mood == "noon":
        add_glow(a, c["moon"], 540, 340, 1.4); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    st = c["stupa"]
    tone = {"noon": 0.55, "dawn": 0.5, "dusk": 0.35, "night": 0.22}[mood]
    for i, (x, sc) in enumerate(((-60, 0.32), (180, 0.22), (330, 0.4), (600, 0.26), (790, 0.35), (980, 0.2))):
        s = st.resize((int(st.width * sc), int(st.height * sc)), Image.LANCZOS)
        ar = np.asarray(s, np.float32).copy(); ar[..., :3] *= tone
        s = Image.fromarray(ar.astype(np.uint8), "RGBA")
        img.alpha_composite(dof(s, 1.5), (x + P(0.1), GY - s.height + 20))
    img.alpha_composite(c["palms_far"], (P(0.2) % 300 - 300, GY - 500 + 60))
    g = np.zeros((H, W, 4), np.float32); yy = np.arange(H)[:, None]
    gc = {"noon": (170, 130, 90), "dawn": (120, 80, 70), "dusk": (40, 30, 30), "night": (16, 14, 16)}[mood]
    for i in range(3): g[..., i] = gc[i]
    g[..., :3] *= (0.7 + 0.5 * fog_texture(W, H, 31))[..., None]
    g[..., 3] = 255 * (yy >= GY)
    img.alpha_composite(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGBA"))
    if extra:
        extra(img, t, P)
    fcol = {"noon": (240, 210, 170), "dawn": (255, 200, 170), "dusk": (90, 110, 120), "night": (70, 90, 100)}[mood]
    fog(img, t, fog_k, GY - 300, GY + 200, speed=10, col=fcol)
    return img


def put(img, spr, x, feet_y, scale, alpha=1.0, flip=False):
    s = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    if flip:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha < 1:
        s = with_alpha(s, alpha)
    img.alpha_composite(s, (int(x - s.width / 2), int(feet_y - s.height)))


def put_th(img, x, feet_y, scale, t, reach=False, alpha=1.0, eyes=True):
    c = C()
    spr = c["th_reach"] if reach else c["th"]
    sw = spr.rotate(1.2 * math.sin(t * 0.8), Image.BICUBIC, center=(spr.width / 2, spr.height))
    put(img, sw, x, feet_y, scale, alpha)


def thread_line(img, pts, t, burn=0.0, k=1.0):
    d = ImageDraw.Draw(img)
    d.line(pts, fill=(250, 248, 240, int(255 * k)), width=5)
    a = to_arr(img)
    for p in pts:
        add_glow(a, glow_sprite(60, (255, 250, 230), 1.4), p[0], p[1], 0.35 * k)
    if burn > 0:
        x, y = pts[len(pts) // 2]
        add_glow(a, glow_sprite(160, (255, 120, 40), 1.5), x, y, 1.2 * burn * (0.7 + 0.3 * math.sin(t * 31)))
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if burn > 0:
        bokeh_particles(out, int(30 * burn), 9, t, color=(255, 150, 60), size=(2, 8), blur=(0, 3), area=(x - 120, y - 300, x + 120, y + 20), drift=(6, -60))
    return out


# ============================================================ PART 1
def make_hook(D, caps):
    t2 = caps[2][1]
    def f(t):
        cd = card(t, ["A GHOSTS OF ASIA", "SPECIAL"], 0.0, 1.6, big=88)
        if cd is not None:
            return cd
        cd = card(t, ["THAYÉ"], t2 + 0.9, D - t2 - 0.9, sub="MYANMAR", flag=True, big=230)
        if cd is not None:
            return cd
        if t < caps[1][1] - 0.2:   # Bagan plain at dusk, slow push
            img = plain(t, "dusk", cam=20 * t)
            return bars_text(cine(img, t, push=1.0 + 0.05 * t / D), top="A GHOSTS OF ASIA SPECIAL")
        # the cemetery edge: a tall shape far away in the mist
        def ex(img, tt, P):
            put_th(img, 760 + P(0.4), GY + 40, 0.22, tt)
            for i in range(5):
                gr = D5.grave(i + 1, 0.4, (-1) ** i * 5)
                img.alpha_composite(gr, (90 + i * 170 + P(0.6), GY - gr.height + 60))
        img = plain(t, "night", cam=10 * t, extra=ex, fog_k=0.5)
        return bars_text(cine(img, t, push=1.05 + 0.12 * ss(t, caps[1][1], t2 + 0.9), cx=760, cy=GY - 200), top="A GHOSTS OF ASIA SPECIAL")
    return f


def make_village(D, caps):
    t2 = caps[1][1]
    def f(t):
        c = C()
        if t < t2 - 0.3:   # white-hot noon, empty street, heat shimmer, no birds
            def ex(img, tt, P):
                put(img, c["house"], 700 + P(0.6), GY + 200, 0.75)
                put(img, c["palms"], 0, GY + 60, 1.0)
            img = plain(t, "noon", cam=8 * t, extra=ex, fog_k=0.15)
            return cine(img, t, push=1.02 + 0.04 * t / D, heat=1.0, flare=0.3, warm=0.6)
        # inside: little sister burning with fever, Aung kneeling beside her
        img = c["int"].copy()
        a = to_arr(img)
        add_glow(a, glow_sprite(500, (255, 220, 170), 1.5), 820, 600, 0.8)          # noon light through a gap in the wall
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(img)
        d.polygon([(770, 520), (870, 520), (720, 1500), (420, 1500)], fill=(255, 230, 190, 40))
        d.rectangle([180, 1130, 900, 1190], fill=(120, 90, 50, 255))                  # the mat
        put(img, c["sis"], 560, 1170, 1.0)
        a = to_arr(img); add_glow(a, glow_sprite(140, (255, 80, 40), 1.4), 390, 1080, 0.5 * (0.7 + 0.3 * math.sin(t * 3)))   # her fever, glowing hot
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        h, fx, fy, _ = hero(0, 0, phone=0, scale=0.9)
        hc = h.resize((h.width, int(h.height * 0.72)))
        img.alpha_composite(hc, (int(180 - fx), int(1190 - fy * 0.72)))
        return cine(img, t, push=1.1 + 0.06 * (t - t2) / D, cx=520, cy=1000, heat=0.4, warm=0.4)
    return f


def make_grandma(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    def f(t):
        c = C()
        if t < t2 - 0.2:   # dusk: grandma ties the blessed thread from post to post
            k = ss(t, 0.3, t2 - 0.4)
            def ex(img, tt, P):
                put(img, c["house"], 560, GY + 300, 0.95)
                put(img, c["gma"], 180 + 520 * k, GY + 320, 0.9)
            img = plain(t, "dusk", extra=ex, fog_k=0.25)
            img = thread_line(img, [(120, GY + 150), (120 + 860 * k, GY + 150 - 10 * math.sin(k * 3))], t)
            return cine(img, t, push=1.03, cy=GY)
        if t < t3 - 0.2:   # close on her face, a candle under her chin
            img = c["int"].copy()
            put(img, c["gma"], 540, 1900, 2.0)
            a = to_arr(img) * 0.6; add_glow(a, c["candle"], 560, 1320, 1.1 * (0.85 + 0.15 * math.sin(t * 13)))
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
            return cine(img, t, push=1.05 + 0.08 * (t - t2) / D, cx=560, cy=1000, flare=1.0)
        cd = card(t, ["MIDNIGHT"], t3 - 0.2, D - t3 + 0.2, big=170)
        return cd if cd is not None else np.zeros((H, W, 3), np.float32)
    return f


def make_night(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    def f(t):
        c = C()
        stop = t > caps[0][1] + 2.6
        def ex(img, tt, P):
            for i, x in enumerate((140, 420, 700, 930)):
                dg = dog(0.0 if stop else 0.75 + 0.25 * math.sin(tt * 2.5 + i), eyes=1.0 if stop else 0.0, flip=i % 2 == 1)
                img.alpha_composite(dg, (x + P(0.7), GY + 40 - dg.height))
            if tt > t3 - 0.6:   # something tall between the palms, half hidden by the fog
                put_th(img, 520 + 20 * (tt - t3), GY + 10, 0.3, tt, alpha=ss(tt, t3 - 0.6, t3 + 1.0))
            put(img, c["palms"], P(1.2) % 300 - 150, GY + 120, 1.3)
        img = plain(t, "night", cam=6 * t, extra=ex, fog_k=0.55)
        push = 1.02 + 0.15 * ss(t, t3, D)
        return cine(img, t, push=push, cx=540, cy=GY - 250, flare=1.0)
    return f


def make_shape(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    def f(t):
        c = C()
        if t < t3 - 0.1:   # low angle: it towers over the roof, the moon behind its head
            def ex(img, tt, P):
                put(img, c["house"], 380, GY + 420, 1.0)
                put_th(img, 760, GY + 520, 0.82, tt)
            img = plain(t, "night", extra=ex, fog_k=0.45)
            a = to_arr(img); add_glow(a, c["moon"], 700, 330, 0.6); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
            cy = 900 - 300 * ss(t, 0, t2)                    # tilt up from its feet to its face
            return cine(img, t, push=1.25, cx=700, cy=cy, flare=1.2, dark=0.9)
        # through the window from inside: its grinning face fills the frame
        img = Image.new("RGBA", (W, H), (8, 10, 12, 255))
        face = c["face"]
        z = 1.0 + 0.25 * ss(t, t3, D)
        sc_ = 0.95 * z
        put(img, face, 540, 760 + 1144 * sc_ + 120 * (1 - ss(t, t3, t3 + 0.6)), sc_)
        d = ImageDraw.Draw(img)
        for x in (330, 540, 750):    # window bars
            d.rectangle([x - 14, BAR_T, x + 14, BAR_B], fill=(30, 20, 16, 255))
        d.rectangle([0, BAR_T, W, BAR_T + 120], fill=(30, 20, 16, 255)); d.rectangle([0, BAR_B - 140, W, BAR_B], fill=(30, 20, 16, 255))
        fl = 0.85 if t3 - 0.1 <= t < t3 - 0.02 else 0.0
        return cine(img, t, push=1.0, shake=0.4 if t < t3 + 0.5 else 0.1, flash=fl, flash_col=(255, 255, 255), flare=1.2)
    return f


def make_thread(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    def f(t):
        c = C()
        img = Image.new("RGBA", (W, H), (6, 8, 10, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 1100, W, BAR_B], fill=(26, 22, 20, 255))         # the doorstep
        d.rectangle([180, BAR_T, 900, 1100], fill=(48, 66, 80, 255))     # the open doorway, moonlit night outside
        burn = ss(t, t2 - 0.2, t2 + 1.0)
        img = thread_line(img, [(0, 1060), (540, 1068), (W, 1060)], t, burn=burn)
        # long black fingers coming down from the dark
        k = ss(t, 0.2, t2)
        hy = BAR_T - 40 + (1060 - BAR_T - 10) * k            # the hand comes down out of the dark
        def hand(d_, s_):
            d_.ellipse([(560) * s_, (hy - 330) * s_, (760) * s_, (hy - 160) * s_], fill=255)
            d_.line([(660 * s_, (BAR_T - 400) * s_), (660 * s_, (hy - 250) * s_)], fill=255, width=int(70 * s_))
            for i in range(5):
                bx = 585 + i * 38
                L = 200 + 40 * (i in (1, 2, 3))
                d_.line([(bx * s_, (hy - 190) * s_), ((bx - 10 + i * 6) * s_, (hy - 190 + L * 0.55) * s_), ((bx - 4 + i * 9) * s_, (hy - 190 + L) * s_)], fill=255, width=int(18 * s_), joint="curve")
        hd = shade(hand, (W, H), (40, 34, 34), 14, rim=(150, 215, 230))
        img.alpha_composite(hd)
        if t > t3:   # the little sister turns her head in her sleep
            put(img, c["sis"], 540, 1560, 0.9, alpha=0.9)
        return cine(img, t, push=1.08 + 0.08 * t / D, cx=560, cy=1000, flare=1.2, shake=0.15 * burn)
    return f


def make_cliff(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    def f(t):
        c = C()
        if t < 0.9:   # the candle, then a breath of wind... out
            img = c["int"].copy()
            a = to_arr(img)
            k = 1 - ss(t, 0.45, 0.6)
            add_glow(a, c["candle"], 540, 1000, 1.3 * k)
            img = Image.fromarray(np.clip(a * (0.25 + 0.75 * k), 0, 255).astype(np.uint8)).convert("RGBA")
            d = ImageDraw.Draw(img); d.rectangle([522, 1010, 558, 1160], fill=(200, 190, 170, 255))
            return cine(img, t, push=1.2, cx=540, cy=1050, flare=1.3)
        # dark room. Aung faces us. Behind him the door creaks open... and its face leans in
        img = c["int"].copy()
        open_k = ss(t, t2, t2 + 1.4)
        d = ImageDraw.Draw(img)
        x0, y0, x1, y1 = DOOR
        gap = (x1 - x0) * open_k
        d.rectangle([x0, y0, x0 + gap, y1], fill=(28, 40, 52, 255))
        if t > t3 - 0.3:
            fc = c["face"].crop((150, 0, 950, 1100))
            put(img, fc, x0 + gap / 2, y0 + 520, 0.42 * (1 + 0.1 * ss(t, t3, D)), alpha=ss(t, t3 - 0.3, t3 + 0.6))
        img.alpha_composite(c["door"], (int(x0 + gap), y0))
        h, fx, fy, _ = hero(0, 0, phone=0, scale=1.55)
        hd = np.asarray(h, np.float32).copy(); hd[..., :3] *= 0.55
        img.alpha_composite(Image.fromarray(hd.astype(np.uint8), "RGBA"), (int(W / 2 - fx + 160), int(2150 - fy)))
        a = to_arr(img) * 0.55
        add_glow(a, glow_sprite(400, (120, 170, 200), 1.6), x0 + gap / 2, (y0 + y1) / 2, 0.4 * open_k)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        jt = D - 1.0
        if t >= jt:   # it lunges
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            sc_ = 1.6 + 0.5 * ss(t, jt, D)
            put(img, c["face"], 540, 900 - 356 * sc_ + 1500 * sc_, sc_)
        fl = 0.9 if jt <= t < jt + 0.07 else 0.0
        a = cine(img, t, push=1.0 + 0.1 * ss(t, 0.9, jt), cx=600, cy=1000, shake=0.9 if t >= jt else 0.0, flash=fl, flare=1.0)
        if t > D - 0.35:
            a *= 0
        return a
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    def f(t):
        cd = card(t, ["PART 2"], 0.0, 1.5, sub="MYANMAR", flag=True, big=170)
        if cd is not None:
            return cd
        img = Image.new("RGBA", (W, H), (6, 8, 10, 255))
        d = ImageDraw.Draw(img); d.rectangle([0, 1100, W, BAR_B], fill=(26, 22, 20, 255)); d.rectangle([180, BAR_T, 900, 1100], fill=(14, 16, 20, 255))
        img = thread_line(img, [(0, 1060), (540, 1068), (W, 1060)], t, burn=1.0)
        put(img, C()["face"].crop((150, 0, 950, 1100)), 540, 900, 0.55, alpha=0.8)
        return bars_text(cine(img, t, push=1.1, cy=900, flare=1.2, shake=0.2), top="A GHOSTS OF ASIA SPECIAL")
    return f


def make_door(D, caps):
    t2 = caps[1][1]
    def f(t):
        c = C()
        if t < t2 - 0.2:   # Aung slams his shoulder into the door
            img = c["int"].copy()
            img.alpha_composite(c["door"], (DOOR[0], DOOR[1]))
            h, fx, fy, _ = hero(0.25, 0.6, phone=0, scale=1.25)
            img.alpha_composite(h, (int(DOOR[2] - 60 - fx), int(1760 - fy)))
            sh = math.exp(-((t - 1.2) ** 2) * 30)
            return cine(img, t, push=1.05, cx=600, cy=1100, shake=sh, flare=0.6, dark=0.85)
        # floor level: the tongue slides under the door toward his bare foot
        img = Image.new("RGBA", (W, H), (10, 10, 12, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([0, BAR_T, W, 1000], fill=(46, 30, 24, 255))     # the bottom of the door
        d.rectangle([0, 1000, W, 1030], fill=(150, 170, 190, 255))  # moonlight under the gap
        d.rectangle([0, 1030, W, BAR_B], fill=(30, 22, 18, 255))    # floor boards
        for y in range(1060, BAR_B, 70):
            d.line([(0, y), (W, y + 6)], fill=(20, 14, 12, 255), width=4)
        k = ss(t, t2 - 0.2, D)
        L = 80 + 700 * k
        pts_l, pts_r = [], []
        for i in range(16):
            u = i / 15
            x = 120 + u * L; y = 1018 + 60 * u * u + 12 * math.sin(u * 9 + t * 4)
            w = 34 * (1 - u * 0.7)
            pts_l.append((x, y - w)); pts_r.append((x, y + w))
        d.polygon(pts_l + pts_r[::-1], fill=(115, 92, 104, 255))
        d.line([((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(pts_l, pts_r)], fill=(80, 60, 70, 255), width=4)
        d.ellipse([880, 1300, 1080, 1420], fill=(170, 120, 95, 255))        # his foot
        return cine(img, t, push=1.1, cx=640, cy=1150, flare=0.8)
    return f


def make_chant(D, caps):
    t3 = caps[2][1]
    def f(t):
        c = C()
        if t < t3 - 0.2:   # grandma kneels and chants, the house shakes, dust falls
            img = c["int"].copy()
            put(img, c["gma"], 540, 1560, 1.6)
            a = to_arr(img); add_glow(a, c["candle"], 760, 1400, 1.0 * (0.8 + 0.2 * math.sin(t * 17))); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
            bokeh_particles(img, 60, 5, t, color=(200, 180, 150), size=(1, 5), blur=(0, 2), area=(0, BAR_T, W, BAR_B), drift=(0, 120))
            sh = 0.15 + 0.6 * ss(t, caps[1][1], t3)
            return cine(img, t, push=1.05 + 0.05 * t / D, cx=560, cy=1050, shake=sh, flare=1.0, warm=0.3)
        # she walks out past the thread, alone, toward the tall shape in the fog
        k = ss(t, t3 - 0.2, D)
        def ex(img, tt, P):
            put_th(img, 600, GY + 40, 0.45, tt, alpha=0.9)
            put(img, c["gma"], 470 + 60 * k, GY + 420 - 260 * k, 0.75 - 0.35 * k, flip=False)
        img = plain(t, "night", extra=ex, fog_k=0.6)
        img = thread_line(img, [(0, GY + 360), (W, GY + 350)], t, burn=0.3)
        return cine(img, t, push=1.05, cx=540, cy=GY - 100, flare=1.1, dark=0.9)
    return f


def make_gone(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    def f(t):
        c = C()
        if t < 1.0:     # a scream - white flash, then black silence
            a = np.zeros((H, W, 3), np.float32)
            if t < 0.12:
                a += 255
            return a
        if t < t3 - 0.2:   # dawn over Bagan; the little sister opens her eyes
            if t < t2 + 1.4:
                img = plain(t, "dawn", cam=10 * t, fog_k=0.5)
                return cine(img, t, push=1.02, flare=0.6, warm=0.7)
            img = c["int"].copy()
            a = to_arr(img); add_glow(a, glow_sprite(600, (255, 210, 170), 1.5), 820, 520, 0.9); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
            d = ImageDraw.Draw(img); d.rectangle([180, 1130, 900, 1190], fill=(120, 90, 50, 255))
            put(img, c["sis"], 560, 1170, 1.0)
            d = ImageDraw.Draw(img)
            d.ellipse([280, 1040, 302, 1056], fill=(240, 236, 230, 255)); d.ellipse([310, 1040, 332, 1056], fill=(240, 236, 230, 255))
            return cine(img, t, push=1.5, cx=420, cy=1060, warm=0.6, flare=0.5)
        # grandma's empty mat, her prayer beads left on it
        img = c["int"].copy()
        a = to_arr(img); add_glow(a, glow_sprite(600, (255, 210, 170), 1.5), 820, 520, 0.7); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(img)
        d.rectangle([160, 1050, 920, 1210], fill=(110, 84, 48, 255))
        for k in range(36):
            ang = k * 2 * math.pi / 36
            x, y = 540 + math.cos(ang) * 90, 1130 + math.sin(ang) * 40
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(70, 40, 30, 255))
        return cine(img, t, push=1.05 + 0.1 * (t - t3) / (D - t3 + 1e-3), cx=540, cy=1130, warm=0.4, flare=0.5, dark=0.85)
    return f


def make_twist(D, caps):
    t2, t3, t4 = caps[1][1], caps[2][1], caps[3][1]
    def f(t):
        c = C()
        if t < t3 - 0.2:   # footprints in the dust: huge clawed ones, and small bare ones beside them
            img = Image.new("RGBA", (W, H), (140, 110, 85, 255))
            a = to_arr(img) * (0.7 + 0.5 * fog_texture(W, H, 61))[..., None]
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
            d = ImageDraw.Draw(img)
            n = int(1 + 6 * ss(t, 0.2, t2 + 1.0))
            for i in range(6):
                y = BAR_B - 80 - i * 220
                if i < n:
                    d.ellipse([300, y - 120, 420, y + 40], fill=(90, 66, 50, 255))
                    for k in range(4):
                        d.line([(320 + k * 30, y - 115), (310 + k * 38, y - 175)], fill=(90, 66, 50, 255), width=10)
                if i < n - 1 and t > t2 - 0.3:
                    d.ellipse([620, y - 30, 670, y + 40], fill=(100, 74, 56, 255))
                    for k in range(5):
                        d.ellipse([618 + k * 11, y - 50, 628 + k * 11, y - 38], fill=(100, 74, 56, 255))
            return cine(img, t, push=1.1, cy=1000, warm=0.5, flare=0.3, dark=0.9)
        # far away at the cemetery, in the morning fog: the tall shape and grandma, walking away together.
        k = ss(t, t3 - 0.2, D)
        def ex(img, tt, P):
            for i in range(6):
                gr = D5.grave(i + 3, 0.35, (-1) ** i * 6)
                img.alpha_composite(gr, (120 + i * 150, GY - gr.height + 40))
            put_th(img, 580 + 20 * k, GY + 30 - 10 * k, 0.33, tt, alpha=0.85)
            put(img, c["gma"], 470 + 20 * k, GY + 30 - 10 * k, 0.32, alpha=0.9)
        img = plain(t, "dawn", extra=ex, fog_k=0.75)
        a = cine(img, t, push=1.25 + 0.15 * k, cx=530, cy=GY - 150, warm=0.3, flare=0.5, dark=0.8)
        if t > t4 - 0.1:
            a = a * (1 - 0.6 * ss(t, t4, D))
        return a
    return f


def make_explain(D, caps):
    title = text_img("THAYÉ", font(LORA, 150, "Bold"), fill=(235, 226, 210, 255), glow=(60, 120, 140, 200), pad=24)
    sub = text_img("the hungry ghosts of Myanmar", font(INTER_SB, 46), fill=(220, 190, 130, 255), pad=10)
    pf = font(INTER_SB, 40)
    chips = [pill("The ghost of a bad person", pf, fill=(30, 60, 70, 235), h=80),
             pill("Tall, huge ears, long tongue, tusks", pf, fill=(30, 60, 70, 235), h=80),
             pill("Comes at noon or at night", pf, fill=(120, 60, 20, 235), h=80),
             pill("Brings sickness", pf, fill=(120, 30, 30, 235), h=80)]
    ts = [caps[0][1] + 1.5, caps[1][1] + 0.5, caps[2][1] + 0.5, caps[2][1] + 3.5]
    def f(t):
        def ex(img, tt, P):
            put_th(img, 760, GY + 380, 0.62, tt)
        img = plain(t, "night", extra=ex, fog_k=0.5)
        a = cine(img, t, push=1.0 + 0.04 * t / D, flare=1.0, dark=0.75)
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        f_ = mm_flag(150)
        out.alpha_composite(with_alpha(f_, ss(t, 0, 0.5)), (int(W / 2 - f_.width / 2), 60))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.8)), (int(W / 2 - title.width / 2), 280))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 450))
        for i, (c_, tt) in enumerate(zip(chips, ts)):
            k = ss(t, tt - 0.2, tt + 0.3)
            if k > 0:
                out.alpha_composite(with_alpha(c_, k), (int(70), int(560 + i * 96 + 14 * (1 - k))))
        return to_arr(out)
    return f


def make_outro(D, caps):
    q = text_img("Would YOU step", font(LORA, 92, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("outside the thread?", font(LORA, 92, "Bold"), fill=(220, 190, 130, 255), glow=(60, 120, 140, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Stay inside", (30, 60, 70, 235)), ("Close the door", (60, 60, 60, 235)), ("Pray with Grandma", (120, 80, 20, 235)), ("Step outside", (130, 30, 30, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    def f(t):
        img = plain(t, "night", fog_k=0.6)
        a = cine(img, t, flare=0.8) * 0.5
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        f_ = mm_flag(150)
        out.alpha_composite(f_, (int(W / 2 - f_.width / 2), 300))
        out.alpha_composite(with_alpha(q, ss(t, 0, 0.6)), (int(W / 2 - q.width / 2), 440))
        out.alpha_composite(with_alpha(q2, ss(t, 0.2, 0.8)), (int(W / 2 - q2.width / 2), 550))
        yy, k = 720, 0
        for row in (chips[:2], chips[2:]):
            tot = sum(c.width for c in row) + 24
            x = W / 2 - tot / 2
            for c in row:
                tt = 0.5 + 0.2 * k
                out.alpha_composite(with_alpha(c, ss(t, tt, tt + 0.4)), (int(x), int(yy + 12 * (1 - ss(t, tt, tt + 0.4)))))
                x += c.width + 24; k += 1
            yy += 116
        out.alpha_composite(with_alpha(cm, ss(t, caps[1][1], caps[1][1] + 0.4) * (0.85 + 0.15 * math.sin(t * 6))), (int(W / 2 - cm.width / 2), 1010))
        out.alpha_composite(with_alpha(fol, ss(t, caps[1][1] + 0.4, caps[1][1] + 0.9)), (int(W / 2 - fol.width / 2), 1100))
        return to_arr(out) * (1 - ease((t - (D - 0.6)) / 0.6))
    return f
