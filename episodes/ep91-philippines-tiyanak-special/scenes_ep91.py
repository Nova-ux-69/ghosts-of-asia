"""PHILIPPINES SPECIAL: Tiyanak - cinematic R-rated trailer style, told like a real family story.
Uses the trailer layer from ep90 (cine/card/bars_text: letterbox, teal-orange grade, flares, grain, weave).
make_<id>(D, caps) -> f(t) -> float RGB (H, W, 3)."""
import os, sys, math
os.environ["STYLE"] = "flat21"
_EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _EP)
for p in ("ep90-myanmar-thaye-special", "ep07b-myanmar-2p1d", "ep18-philippines-white-lady"):
    sys.path.insert(0, os.path.join(_EP, "..", p))
sys.path.insert(0, os.path.join(_EP, "..", "..", "toolkit"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art_v import W, H, font, text_img, with_alpha, ease, glow_sprite, add_glow, fog_texture, INTER_SB, INTER_M, LORA
from depth import bokeh_particles
from scenes_v import pill
from scenes_ep90 import cine as _cine, bars_text, put, BAR_T, BAR_B
import cv2

_YY, _XX = None, None
def cine(img, t, sick=0.0, **kw):
    """ep90's trailer look + a darker, sickly grade: desaturated, yellow-green midtones; sick > 0 adds a slow
    queasy wobble (the picture breathes and warps) so the viewer feels unwell."""
    global _YY, _XX
    if sick > 0:
        if _YY is None:
            _YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
        a = np.asarray(img.convert("RGB")).astype(np.float32)
        dx = sick * 14 * np.sin(_YY / 160 + t * 1.7); dy = sick * 10 * np.sin(_XX / 210 + t * 1.3)
        a = cv2.remap(a, _XX + dx, _YY + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    a = _cine(img, t, **kw)
    l = a.mean(2, keepdims=True)
    a = a * 0.72 + l * 0.28
    a = a * np.array([0.94, 1.0, 0.82], np.float32) * 0.9
    return a
from scenes_ep7b import ss, to_arr, fog, dog
from scenes_ep18 import ph_flag
import art91 as A
import tiyanak as TY

CY = (BAR_T + BAR_B) / 2
TOP = "A GHOSTS OF ASIA SPECIAL"


def img_of(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def black():
    return np.zeros((H, W, 3), np.float32)


def card(t, lines, t0, dur, sub=None, flag=False, big=150, col=(235, 226, 210, 255), glow=(120, 20, 20, 200)):
    u = (t - t0) / dur
    if not 0 <= u <= 1:
        return None
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    al = min(1, u / 0.15) * min(1, (1 - u) / 0.15)
    zoom = 1.0 + 0.06 * u
    y = H / 2 - (len(lines) - 1) * big * 0.55
    for ln in lines:
        ti = text_img(ln, font(LORA, int(big * zoom), "Bold"), fill=col, glow=glow, pad=24)
        img.alpha_composite(with_alpha(ti, al * (0.9 + 0.1 * math.sin(t * 43))), (int(W / 2 - ti.width / 2), int(y - ti.height / 2)))
        y += big * 1.1
    if sub:
        si = text_img(sub, font(INTER_SB, 44), fill=(210, 170, 120, 255), pad=10)
        img.alpha_composite(with_alpha(si, al), (int(W / 2 - si.width / 2), int(y + 10)))
    if flag:
        f = ph_flag(220)
        img.alpha_composite(with_alpha(f, al), (int(W / 2 - f.width / 2), int(H / 2 - (len(lines) - 1) * big * 0.55 - big - f.height)))
    a = to_arr(img)
    g = np.random.default_rng(int(t * 24)).normal(0, 8, (H // 4, W // 4)).astype(np.float32)
    import cv2
    return a + cv2.resize(g, (W, H))[..., None]


def warning(t, D):
    """Red 18+ card: makes it feel restricted."""
    u = t / D
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    al = min(1, u / 0.1) * min(1, (1 - u) / 0.1)
    d.rectangle([90, 640, 990, 1280], fill=(120, 8, 12, int(255 * al)))
    d.rectangle([110, 660, 970, 1260], outline=(255, 210, 200, int(220 * al)), width=4)
    for i, (txt, sz, y) in enumerate((("WARNING", 110, 760), ("This story contains", 48, 920), ("disturbing scenes.", 48, 985), ("18+  VIEWER DISCRETION ADVISED", 40, 1130))):
        ti = text_img(txt, font(INTER_SB if i else LORA, sz, None if i else "Bold"), fill=(255, 240, 235, 255), pad=8)
        img.alpha_composite(with_alpha(ti, al), (int(W / 2 - ti.width / 2), int(y - ti.height / 2)))
    return to_arr(img)


def jump(t, t0, D_, open_=1.0, scale=1.6):
    """Full-screen tiyanak face rushing at the camera, white-flash frame first."""
    k = ss(t, t0, t0 + 0.25)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    hd = HEADS["scream"] if open_ > 0.5 else HEADS["grin"]
    sc = scale * (0.75 + 0.35 * k + 0.08 * (t - t0))
    s = hd.resize((int(hd.width * sc), int(hd.height * sc)), Image.LANCZOS)
    img.alpha_composite(s, (int(W / 2 - s.width / 2), int(CY - s.height / 2)))
    fl = 0.9 if t0 <= t < t0 + 0.07 else 0.0
    return cine(img, t, shake=1.0, flash=fl, flash_col=(255, 240, 240), flare=1.2, dark=1.1)


HEADS = {}
def heads():
    if "scream" not in HEADS:
        HEADS["scream"] = TY.head(900, 1.0, 1.0, 1.0)
        HEADS["grin"] = TY.head(900, 1.0, 1.0, 0.0)
        for k, (f, e, g) in {"b0": (0, 0, 0), "b1": (0.25, 1, 0), "b2": (1, 1, 0), "b3": (1, 1, 1)}.items():
            HEADS[k] = TY.bundle(f, e, g)
    return HEADS


def side_ride(t, bundle=0.0, sink=0.0, light=1.0, speed=1.0, red=0.0):
    """Side view riding through the jungle at night: far forest slow, near trunks fast, the road strip below."""
    img = A.night_sky(moon=(300, 520))
    far = A.forest_wall(31, 900, (10, 16, 14), dense=1.2)
    o = int(t * 120 * speed) % W
    img.alpha_composite(far, (-o, 640)); img.alpha_composite(far, (W - o, 640))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1380, W, H], fill=(22, 22, 24, 255))
    d.rectangle([0, 1372, W, 1386], fill=(40, 40, 42, 255))
    r = A.rider(t * 3 * speed, bundle, light)
    if sink > 0:   # the bike sags under the weight: squash the frame down
        r = r.resize((r.width, int(r.height * (1 - 0.12 * sink))))
    put(img, r, 470, 1392, 1.05)
    a = to_arr(img)
    if light > 0:   # headlight beam ahead on the road
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        beam = np.clip(1 - np.abs(yy - 1300) / (20 + np.maximum(xx - 830, 0) * 0.35 + 1), 0, 1) * (xx > 830)
        a = a + 90 * light * beam[..., None] * np.array([1.0, 0.95, 0.8])
    near = A.forest_wall(32, 1500, (4, 6, 5), dense=0.35)
    o2 = int(t * 900 * speed) % (W * 2)
    out = img_of(a)
    out.alpha_composite(near, (W - o2, 200))
    if red:
        a = to_arr(out); a[..., 0] *= 1 + 0.4 * red; a[..., 1:] *= 1 - 0.3 * red; out = img_of(a)
    return out


def balete_shot(t, mood="night", headlight=0.0, bundle_k=0.0, cy=None, push=1.0, tapes=0.0, eyes=0.0, sheet=0.0, blood=0.0):
    img = A.night_sky(moon=(820, 430), mood="dawn" if mood == "dawn" else "night")
    img.alpha_composite(A.forest_wall(3, 1000, (10, 14, 12) if mood != "dawn" else (70, 78, 70)), (0, 640))
    if "bal_s" not in HEADS:
        HEADS["bal_s"] = A.balete().resize((1180, 1600), Image.LANCZOS)
        HEADS["wall3"] = {}
    img.alpha_composite(HEADS["bal_s"], (-50, 1640 - 1484))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1640, W, H], fill=(16, 18, 14, 255) if mood != "dawn" else (60, 62, 50, 255))
    hx, hy = 540, 1640 - 1484 + 1640 * 1600 / 1900 - 60       # hollow position on screen
    if bundle_k > 0:
        b = heads()["b0"]
        put(img, b, hx, hy + 70, 0.32, alpha=bundle_k)
    if sheet > 0:   # a white sheet over a small curled shape in the roots
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.ellipse([hx - 230, hy - 60, hx + 230, hy + 120], fill=(214, 214, 206, int(255 * sheet)))
        sd.ellipse([hx - 250, hy - 10, hx - 90, hy + 110], fill=(214, 214, 206, int(255 * sheet)))
        rng = np.random.default_rng(5)
        for k in range(int(30 * blood)):
            x, y, r = hx + rng.uniform(-200, 200), hy + rng.uniform(-40, 100), rng.uniform(4, 12)
            sd.ellipse([x - r, y - r, x + r, y + r], fill=(130, 14, 18, int(220 * sheet)))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
    a = to_arr(img)
    if mood == "dawn":
        a *= 0.85
    if headlight > 0:
        add_glow(a, glow_sprite(520, (255, 240, 210), 1.3), hx, hy, 0.9 * headlight)
    if eyes > 0:
        for sg in (-1, 1):
            add_glow(a, glow_sprite(24, (230, 235, 240), 1.2), hx + sg * 34, hy - 20, 0.9 * eyes)
    img = img_of(a)
    if tapes > 0:
        A.tape(img, 1500, tapes); A.tape(img, 1160, tapes * 0.9)
    fog(img, t, 0.45 if mood != "dawn" else 0.8, 1200, 1700, speed=12, col=(80, 100, 110) if mood != "dawn" else (200, 200, 190))
    return img, hx, hy


# ============================================================ PART 1
def make_hook(D, caps):
    t1, t2, e2 = caps[1][1], caps[2][1], caps[2][2]
    tc = e2 - 0.4
    pol = A.polaroid()
    def f(t):
        if t < 2.5:
            return warning(t, 2.5)
        cd = card(t, ["TIYANAK"], tc, D - tc, sub="PHILIPPINES", flag=True, big=220)
        if cd is not None:
            return cd
        if t < t1 - 0.2:   # the old forest road at night, nobody on it
            img = A.road(t, speed=0.0)
            return bars_text(cine(img, t, push=1.05 + 0.12 * ss(t, 2.5, t1), cy=900, flare=0.8), top=TOP, bottom="INFANTA, QUEZON  -  2009")
        if t < t2 - 0.2:   # an old photo of Paolo on a dark table under a bulb
            img = Image.new("RGBA", (W, H), (26, 20, 16, 255))
            img.alpha_composite(pol, (int(W / 2 - pol.width / 2), int(CY - pol.height / 2)))
            a = to_arr(img) * 0.8; add_glow(a, glow_sprite(600, (255, 200, 140), 1.4), 540, 700, 0.5)
            return bars_text(cine(img_of(a), t, push=1.02 + 0.1 * ss(t, t1, t2), cy=CY, warm=0.5, flare=0.4), top=TOP)
        img, hx, hy = balete_shot(t)
        return bars_text(cine(img, t, push=1.05 + 0.3 * ss(t, t2, tc), cx=hx, cy=hy - 200, flare=1.0), top=TOP)
    return f


def make_road(D, caps):
    t1 = caps[1][1]
    def f(t):
        if t < t1 - 0.2:
            img = side_ride(t)
            return cine(img, t, push=1.08, cy=1100, cx=560, flare=1.1)
        img = A.road(t, speed=0.6, lights=1.0)
        # the balete appears at the bend, growing
        k = ss(t, t1, D)
        bt = A.balete(); sc = 0.25 + 0.35 * k
        put(img, bt, 640 + 120 * k, 960 + 300 * k, sc, alpha=0.9)
        return cine(img, t, push=1.1 + 0.15 * k, cy=900, flare=1.2)
    return f


def make_crying(D, caps):
    def f(t):
        img, hx, hy = balete_shot(t, headlight=1.0, bundle_k=ss(t, caps[1][1], caps[1][1] + 1.2))
        return cine(img, t, push=1.1 + 0.5 * ss(t, 0, D), cx=hx, cy=hy - 120, flare=1.2)
    return f


def make_found(D, caps):
    t1, t2 = caps[1][1], caps[2][1]
    def f(t):
        H_ = heads()
        if t < t1 - 0.2:   # close on the bundle in the roots
            img, hx, hy = balete_shot(t, headlight=0.8)
            put(img, H_["b0"], 540, 1500, 1.25)
            return cine(img, t, push=1.05 + 0.05 * t / D, cx=540, cy=1150, flare=0.8, dark=0.95)
        if t < t2 - 0.2:   # Paolo kneels behind it, looking down
            img, hx, hy = balete_shot(t, headlight=0.8, bundle_k=1.0)
            put(img, A.kneel_back(0.0), hx - 10, 1740, 1.3)
            return cine(img, t, push=1.25, cx=hx, cy=hy - 150, flare=0.9)
        k = ss(t, t2, t2 + 1.4)
        img, hx, hy = balete_shot(t, headlight=0.8)
        put(img, A.kneel_back(k), hx - 10, 1740, 1.3)
        put(img, H_["b0"], hx + 40 * k, hy + 70 - 180 * k, 0.32 + 0.08 * k)
        a = cine(img, t, push=1.25, cx=hx, cy=hy - 150, flare=0.9)
        if t > caps[2][2] - 0.3:     # it stops crying: everything goes very still and dark
            a *= 1 - 0.6 * ss(t, caps[2][2] - 0.3, D)
        return a
    return f


def make_heavy(D, caps):
    t1, t2 = caps[1][1], caps[2][1]
    def f(t):
        sink = ss(t, t1, D)
        img = side_ride(t, bundle=0.6 + 0.4 * sink, sink=sink, speed=1.0 - 0.4 * sink)
        if t > t2:   # sparks where the frame scrapes the road
            bokeh_particles(img, 40, 11, t, color=(255, 180, 80), size=(2, 6), blur=(0, 2), area=(220, 1330, 420, 1400), drift=(-400, -60))
        cx = 560 if t < t2 else 360
        push = 1.08 if t < t2 else 1.08 + 0.5 * ss(t, t2, t2 + 1.0)
        return cine(img, t, push=push, cx=cx, cy=1150 if t < t2 else 1300, flare=1.0, shake=0.15 * sink)
    return f


def pov_jacket(t, key, k=1.0, pulse=0.0):
    """Looking down into his own open jacket: the bundle's face looking up."""
    img = Image.new("RGBA", (W, H), (10, 10, 12, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(0, BAR_T), (380, BAR_T), (300, BAR_B), (0, BAR_B)], fill=A.JACKET + (255,))
    d.polygon([(W, BAR_T), (700, BAR_T), (780, BAR_B), (W, BAR_B)], fill=A.JACKET + (255,))
    for y in range(BAR_T, BAR_B, 24):    # zipper teeth
        d.rectangle([370 - (y - BAR_T) * 0.06, y, 384 - (y - BAR_T) * 0.06, y + 10], fill=(150, 150, 150, 255))
        d.rectangle([696 + (y - BAR_T) * 0.06, y + 12, 710 + (y - BAR_T) * 0.06, y + 22], fill=(150, 150, 150, 255))
    b = heads()[key]
    b = Image.fromarray((np.asarray(b).astype(np.float32) * np.array([0.55, 0.55, 0.5, 1.0])).astype(np.uint8), "RGBA")
    put(img, b, 540, 1900 + 40 * pulse, 2.1 * (1 + 0.04 * pulse))
    return img


def make_mirror(D, caps):
    t1, t2 = caps[1][1], caps[2][1]
    def f(t):
        if t < t1 - 0.1:
            img = pov_jacket(t, "b0"); return cine(img, t, push=1.05, cy=1000, flare=0.6, dark=0.8, shake=0.08, sick=0.3)
        if t < t2 - 0.1:
            img = pov_jacket(t, "b1"); return cine(img, t, push=1.1 + 0.1 * ss(t, t1, t2), cy=950, flare=0.6, dark=0.8, shake=0.08, sick=0.6)
        img = pov_jacket(t, "b2")
        fl = 0.7 if t2 - 0.1 <= t < t2 - 0.03 else 0.0
        return cine(img, t, push=1.25 + 0.15 * ss(t, t2, D), cy=900, flare=0.8, dark=0.85, shake=0.25, flash=fl, sick=1.0)
    return f


def make_cliff(D, caps):
    t1, t2 = caps[1][1], caps[2][1]
    jt = D - 1.3
    def f(t):
        if t >= jt:
            if t > D - 0.25:
                return black()
            return jump(t, jt, D, open_=1.0)
        if t < t1 - 0.1:   # it smiles: rows of tiny teeth
            img = pov_jacket(t, "b3", pulse=math.sin(t * 3))
            return cine(img, t, push=1.5 + 0.2 * ss(t, 0, t1), cy=760, flare=0.8, dark=0.85, shake=0.2, sick=1.0)
        if t < t2 - 0.1:   # the bite: red flash, shaking, then black
            u = t - t1
            a = to_arr(pov_jacket(t, "b3"))
            a = cine(img_of(a), t, push=2.0, cy=760, shake=1.0, flash=0.85 if u < 0.12 else 0.0, flash_col=(200, 0, 10))
            a[..., 1:] *= 0.4
            return a * (1 - 0.8 * ss(t, t1 + 0.8, t2))
        # darkness; only the black eyes catch a glint, and the whisper
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        hd = heads()["grin"]; put(img, hd, 540, 1300, 0.9, alpha=0.18 + 0.1 * math.sin(t * 5))
        return cine(img, t, push=1.0 + 0.1 * ss(t, t2, jt), cy=CY, dark=0.7, flare=0.4)
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    def f(t):
        cd = card(t, ["PART 2"], 0.0, 1.6, sub="PHILIPPINES", flag=True, big=170)
        if cd is not None:
            return cd
        img = side_ride(t, bundle=1.0, sink=0.7, speed=1.3, red=0.5)
        return bars_text(cine(img, t, push=1.12, cx=560, cy=1150, shake=0.3, flare=1.0), top=TOP)
    return f


def make_crash(D, caps):
    t1, t2 = caps[1][1], caps[2][1]
    def f(t):
        if t < t1 - 0.1:   # he tears it out and throws it: the bundle spins away into the dark
            k = ss(t, 1.2, t1 - 0.1)
            img = side_ride(t, bundle=1.0 - k, sink=0.6 * (1 - k), speed=1.3)
            if k > 0:
                b = heads()["b2"].rotate(-700 * k, Image.BICUBIC, expand=True)
                put(img, b, 560 - 600 * k, 1100 + 200 * k - 500 * math.sin(math.pi * k), 0.3)
            return cine(img, t, push=1.08, cx=540, cy=1100, shake=0.3, flare=1.0)
        if t < t1 + 0.9:   # the crash: white flash, tilt, black
            u = t - t1
            if u > 0.35:
                return black()
            img = side_ride(t, speed=1.3)
            img = img.rotate(25 * u / 0.35, Image.BICUBIC)
            return cine(img, t, push=1.3, shake=1.5, flash=0.9 if u < 0.1 else 0.0)
        # the road, red tail light glow; the empty white cloth lying on the asphalt
        img = A.road(t, speed=0.0)
        a = to_arr(img) * 0.7
        add_glow(a, glow_sprite(500, (255, 40, 30), 1.5), 150, 1500, 0.8)
        img = img_of(a)
        d = ImageDraw.Draw(img)
        d.polygon([(470, 1250), (640, 1235), (700, 1290), (600, 1330), (430, 1310)], fill=(200, 192, 172, 255))
        d.line([(500, 1270), (640, 1300)], fill=(150, 140, 120, 255), width=4)
        return cine(img, t, push=1.1 + 0.3 * ss(t, t2, D), cx=560, cy=1200, flare=0.8)
    return f


def make_home(D, caps):
    t1, t2 = caps[1][1], caps[2][1]
    def f(t):
        if t < 2.2:
            img = A.house_ext(t)
            return bars_text(cine(img, t, push=1.05, cy=1000, flare=0.8), bottom="3:07 AM")
        if t < t1 - 0.1:   # Paolo in the doorway light, shaking
            img = A.room(t, light="bulb")
            pf = A.paolo_face(900, "scared", 0.0)
            pf = pf.rotate(1.5 * math.sin(t * 40), Image.BICUBIC)
            put(img, pf, 540, 1700, 1.0)
            return cine(img, t, push=1.15, cy=1150, flare=0.7, shake=0.12)
        if t < t2 - 0.1:   # the bite wounds bleeding through his shirt
            img = A.room(t, light="bulb")
            put(img, A.paolo_face(900, "scared", 1.0), 540, 1700, 1.0)
            return cine(img, t, push=1.6 + 0.2 * ss(t, t1, t2), cy=1500, flare=0.6, shake=0.1, sick=0.5)
        # he slams the bolt shut
        img = A.room(t, light="bulb")
        k = ss(t, t2 + 0.5, t2 + 1.0)
        d = ImageDraw.Draw(img)
        d.rectangle([770, 1040, 900 - 80 * k + 80, 1080], fill=(170, 170, 170, 255))
        return cine(img, t, push=1.9, cx=860, cy=1060, flare=0.6, shake=0.6 * math.exp(-((t - t2 - 1.0) ** 2) * 40))
    return f


def make_nights(D, caps):
    t1, t2, t3 = caps[1][1], caps[2][1], caps[3][1]
    def f(t):
        if t < t1 - 0.1:   # under the window, in the grass: a pale bundle with glinting black eyes
            img = A.house_ext(t, lit=0.4)
            put(img, heads()["b2"], 300, 1420, 0.3, alpha=0.75)
            return bars_text(cine(img, t, push=1.15 + 0.2 * ss(t, 0, t1), cx=330, cy=1150, flare=0.7, sick=0.3), bottom="NIGHT 2")
        if t < t2 - 0.1:   # on the tin roof, against the moon
            img = A.house_ext(t, lit=0.2)
            sil = heads()["b2"].copy(); a = np.asarray(sil).copy(); a[..., :3] = (a[..., :3] * 0.15).astype(np.uint8); sil = Image.fromarray(a, "RGBA")
            put(img, sil, 600, 700, 0.3)
            return bars_text(cine(img, t, push=1.25, cx=620, cy=760, flare=1.2), bottom="NIGHT 3")
        if t < t3 - 0.1:   # under the floor: the grin in the dark
            img = A.underfloor(t)
            put(img, heads()["grin"], 540, 1500, 0.55, alpha=0.6 + 0.2 * math.sin(t * 2))
            return bars_text(cine(img, t, push=1.05 + 0.2 * ss(t, t2, t3), cy=1150, flare=0.6, dark=0.9, sick=0.7), bottom="NIGHT 4")
        # the dog goes under the house... and never comes out
        img = A.house_ext(t, lit=0.2)
        k = ss(t, t3 + 0.3, t3 + 2.8)
        dg = dog(0.0, eyes=0.0, flip=True)
        x = 980 - 500 * k
        if k < 1:
            put(img, dg, x, 1330, 0.6, alpha=1.0 if x > 560 else max(0, (x - 480) / 80))
        return cine(img, t, push=1.3, cx=600, cy=1250, flare=0.6, dark=0.9)
    return f


def make_seventh(D, caps):
    t1, t2, t3 = caps[1][1], caps[2][1], caps[3][1]
    def f(t):
        if t < t1 - 0.1:   # the dark room, Paolo sitting against the door
            img = A.room(t, light="dark")
            pf = A.paolo_face(700, "blank", 1.0)
            put(img, pf, 820, 1660, 1.0, alpha=0.8)
            return bars_text(cine(img, t, push=1.1, cx=760, cy=1200, flare=0.8, dark=0.9), bottom="NIGHT 7")
        if t < t2 - 0.1:   # close: whispering in the red votive light
            img = Image.new("RGBA", (W, H), (6, 4, 4, 255))
            put(img, A.paolo_face(1100, "scared", 1.0), 540, 1900, 1.0)
            a = to_arr(img) * 0.5; a[..., 0] *= 1.5; a[..., 1:] *= 0.6
            return cine(img_of(a), t, push=1.2 + 0.1 * ss(t, t1, t2), cy=1000, shake=0.06, flare=0.6, sick=0.8)
        if t < t3 - 0.1:   # morning: the bed is empty, the window open
            img = A.room(t, light="morning", window_open=1.0, morning=True)
            return cine(img, t, push=1.05 + 0.1 * ss(t, t2, t3), cx=300, cy=950, flare=0.8, warm=0.4)
        img = A.footprints_sill()
        return cine(img, t, push=1.1 + 0.2 * ss(t, t3, D), cy=1150, flare=0.6, warm=0.3, dark=0.9)
    return f


def make_balete(D, caps):
    t1, t2, t3 = caps[1][1], caps[2][1], caps[3][1]
    def f(t):
        if t < t1 - 0.1:   # the search team at dawn: police tape, fog, the balete
            img, hx, hy = balete_shot(t, mood="dawn", tapes=1.0)
            return bars_text(cine(img, t, push=1.05, cy=1000, flare=0.5, warm=0.2), bottom="3 DAYS LATER")
        if t < t3 - 0.1:   # the white sheet over a small curled shape; blood seeps through
            img, hx, hy = balete_shot(t, mood="dawn", tapes=0.6, sheet=1.0, blood=ss(t, t2, t2 + 2.0))
            return cine(img, t, push=1.4 + 0.2 * ss(t, t1, t3), cx=hx, cy=hy, flare=0.4, warm=0.1, dark=0.9, sick=0.5)
        # push into the hollow... two black glossy eyes blink inside
        img, hx, hy = balete_shot(t, mood="dawn", sheet=1.0, blood=1.0, eyes=ss(t, t3 + 0.6, t3 + 1.0) * (1 if (t * 3) % 1 > 0.08 else 0))
        return cine(img, t, push=1.6 + 0.6 * ss(t, t3, D), cx=hx, cy=hy - 40, flare=0.5, dark=0.85, sick=0.8)
    return f


def phone_ui(t, k=1.0):
    img = Image.new("RGBA", (W, H), (4, 4, 6, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([250, 330, 830, 1580], 60, fill=(14, 16, 22, 255), outline=(60, 64, 70, 255), width=8)
    pulse = 0.5 + 0.5 * math.sin(t * 6)
    for i, (txt, sz, y, col) in enumerate((("Incoming call", 40, 520, (170, 175, 185)), ("UNKNOWN", 70, 640, (240, 240, 245)), ("No caller ID", 36, 740, (150, 150, 160)), ("2:00 AM", 44, 430, (170, 175, 185)))):
        ti = text_img(txt, font(INTER_SB, sz), fill=col + (255,), pad=6)
        img.alpha_composite(ti, (int(W / 2 - ti.width / 2), y))
    d.ellipse([340, 1340, 460, 1460], fill=(200, 40, 40, 255)); d.ellipse([620, 1340, 740, 1460], fill=(40, 170, 70, int(255 * (0.6 + 0.4 * pulse))))
    return img


def make_call(D, caps):
    t1, t2, t3, t4 = caps[1][1], caps[2][1], caps[3][1], caps[4][1]
    jt = caps[4][2] + 0.25
    def f(t):
        if t >= jt:
            if t > D - 0.35:
                return black()
            return jump(t, jt, D, open_=1.0, scale=1.8)
        if t < t1 - 0.1:   # Manila, 2 a.m.
            img = A.manila(t)
            put(img, A.jomar_bed(t, phone=0.0), 540, 1700, 1.0)
            return bars_text(cine(img, t, push=1.03 + 0.05 * t / t1, cy=1000, flare=1.0), bottom="MANILA  -  15 YEARS LATER")
        if t < t2 - 0.1:   # the phone rings: UNKNOWN
            img = phone_ui(t)
            return cine(img, t, push=1.05, cy=900, flare=1.0, shake=0.04 * (math.sin(t * 50) > 0))
        if t < t4 - 0.1:   # he listens; in the window behind him, on the ledge, a small pale shape
            img = A.manila(t)
            k = ss(t, t3, t4)
            sh = heads()["b2"]; put(img, sh, 820, 990, 0.2, alpha=0.3 + 0.6 * k)
            put(img, A.jomar_bed(t, phone=1.0), 540, 1700, 1.0)
            return cine(img, t, push=1.1 + 0.5 * k, cx=540 + 200 * k, cy=1100 - 60 * k, flare=1.0)
        img = A.manila(t)
        put(img, heads()["b3"], 820, 990, 0.2)
        put(img, A.jomar_bed(t, phone=1.0), 540, 1700, 1.0)
        return cine(img, t, push=1.6 + 0.8 * ss(t, t4, jt), cx=800, cy=930, flare=1.0, dark=0.9, sick=0.9)
    return f


def make_outro(D, caps):
    q = text_img("Have you ever heard", font(LORA, 84, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("a baby crying", font(LORA, 84, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q3 = text_img("where no baby should be?", font(LORA, 76, "Bold"), fill=(230, 120, 110, 255), glow=(120, 20, 20, 220), pad=20)
    cm = text_img("Tell your story in the comments", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    def f(t):
        img, hx, hy = balete_shot(t)
        a = cine(img, t, flare=0.8) * 0.45
        out = img_of(a)
        fl = ph_flag(170)
        out.alpha_composite(fl, (int(W / 2 - fl.width / 2), 330))
        for i, (im, y) in enumerate(((q, 470), (q2, 570), (q3, 680))):
            out.alpha_composite(with_alpha(im, ss(t, 0.2 * i, 0.2 * i + 0.6)), (int(W / 2 - im.width / 2), y))
        out.alpha_composite(with_alpha(cm, ss(t, caps[1][1], caps[1][1] + 0.4) * (0.85 + 0.15 * math.sin(t * 6))), (int(W / 2 - cm.width / 2), 900))
        out.alpha_composite(with_alpha(fol, ss(t, caps[1][1] + 0.4, caps[1][1] + 0.9)), (int(W / 2 - fol.width / 2), 1000))
        return to_arr(out) * (1 - ease((t - (D - 0.6)) / 0.6))
    return f
