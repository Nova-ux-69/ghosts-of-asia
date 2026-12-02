"""World + people for the Tiyanak special (Infanta, Quezon, 2009). All drawn at 1080x1920 (picture between the
letterbox bars 250..1660). Returns PIL RGBA layers; scenes_ep91 composes them and runs cine()."""
import os, sys, math
os.environ.setdefault("STYLE", "flat21")
_EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _EP)
sys.path.insert(0, os.path.join(_EP, "..", "ep90-myanmar-thaye-special")); sys.path.insert(0, os.path.join(_EP, "..", "ep07b-myanmar-2p1d"))
sys.path.insert(0, os.path.join(_EP, "..", "..", "toolkit"))
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from art_v import W, H, font, text_img, with_alpha, glow_sprite, add_glow, fog_texture, INTER_SB, INTER_M, LORA
from scenes_ep7b import shade, to_arr
import thaye as TH

RIM = (140, 200, 225)      # cold moon rim
SKIN = (150, 106, 80)
HAIR = (14, 12, 12)
JACKET = (52, 58, 66)      # faded navy windbreaker
TEE = (200, 196, 186)      # white bakery tee


def toimg(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def tex(img, seed, k=0.25):
    return TH._texture(img, seed, k)


def vgrad(top, bot, h=H, w=W, y0=0.0, y1=1.0):
    y = np.linspace(0, 1, h)[:, None]
    k = np.clip((y - y0) / (y1 - y0), 0, 1)
    col = np.array(top) * (1 - k) + np.array(bot) * k
    return np.broadcast_to(col[:, None, :], (h, w, 3)).astype(np.float32).copy()


# ============================================================ the balete tree
_CACHE = {}


def balete():
    """A huge strangler fig: braided root-strands for a trunk, buttress roots, a black hollow at the base, hanging roots.
    1400 x 1900, the ground line at y=1780, the hollow centred at (700, 1640)."""
    if "balete" in _CACHE:
        return _CACHE["balete"]
    w, h = 1400, 1900
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = np.random.default_rng(21)
    # canopy: big dark masses at the top
    def canopy(d, s):
        for k in range(16):
            x, y, r = rng.uniform(-100, 1500), rng.uniform(-150, 380), rng.uniform(180, 330)
            d.ellipse([(x - r) * s, (y - r * 0.7) * s, (x + r) * s, (y + r * 0.7) * s], fill=255)
    img.alpha_composite(tex(shade(canopy, (w, h), (16, 22, 18), 80, rim=(60, 90, 90)), 71, 0.5))
    # aerial roots behind the trunk
    ar = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ad = ImageDraw.Draw(ar)
    for k in range(70):
        x = rng.uniform(0, w); y0 = rng.uniform(250, 520); L = rng.uniform(400, 1500)
        pts = [(x + 14 * math.sin(i * 0.9 + k) * i / 8, y0 + L * i / 8) for i in range(9)]
        ad.line(pts, fill=(36, 28, 24, int(rng.uniform(140, 230))), width=int(rng.uniform(2, 7)), joint="curve")
    img.alpha_composite(ar)
    # braided trunk: many strands, each shaded alone so they read as separate twisted roots
    strands = []
    for k in range(17):
        u = k / 16
        xb = 230 + 940 * u + rng.uniform(-30, 30)            # spread wide at the ground
        xt = 520 + 360 * u + rng.uniform(-20, 20)             # converge into the trunk
        ph = rng.uniform(0, 6.28)
        strands.append((xb, xt, ph, rng.uniform(26, 58)))
    for i, (xb, xt, ph, wd) in enumerate(sorted(strands, key=lambda s: -abs(s[0] - 700))):
        def strand(d, s, xb=xb, xt=xt, ph=ph, wd=wd):
            pts = []
            for j in range(31):
                v = j / 30
                y = 1790 - v * 1500
                x = xb + (xt - xb) * min(1, v * 1.8) ** 0.7 + 40 * math.sin(v * 7 + ph) * (0.3 + v)
                pts.append((x * s, y * s))
            for j in range(30):
                ww = wd * (1.6 - 0.9 * j / 30) * s
                d.line([pts[j], pts[j + 1]], fill=255, width=int(ww))
                d.ellipse([pts[j][0] - ww / 2, pts[j][1] - ww / 2, pts[j][0] + ww / 2, pts[j][1] + ww / 2], fill=255)
        c = 46 + 14 * (i % 3)
        img.alpha_composite(tex(shade(strand, (w, h), (c, c - 8, c - 14), 22, rim=RIM), 80 + i, 0.35))
    # the hollow at the base: a black opening between the roots
    hol = Image.new("RGBA", (w, h), (0, 0, 0, 0)); hd = ImageDraw.Draw(hol)
    hd.polygon([(560, 1790), (600, 1560), (650, 1450), (700, 1420), (760, 1460), (810, 1570), (850, 1790)], fill=(3, 3, 4, 255))
    img.alpha_composite(hol.filter(ImageFilter.GaussianBlur(5)))
    for xb in (420, 980):   # two big buttress roots in front of the hollow
        def butt(d, s, xb=xb):
            sg = -1 if xb < 700 else 1
            d.polygon([((700 + sg * 90) * s, 1500 * s), ((700 + sg * 150) * s, 1480 * s), ((xb + sg * 260) * s, 1800 * s), ((xb - sg * 40) * s, 1800 * s)], fill=255)
        img.alpha_composite(tex(shade(butt, (w, h), (54, 44, 36), 30, rim=RIM), 99 + xb, 0.35))
    d = ImageDraw.Draw(img)
    for k in range(40):   # bark grooves
        x = rng.uniform(450, 950); y = rng.uniform(500, 1700)
        d.line([(x, y), (x + rng.uniform(-10, 10), y + rng.uniform(40, 140))], fill=(20, 16, 14, 170), width=3)
    _CACHE["balete"] = img
    return img


def forest_wall(seed, h=1100, col=(14, 20, 18), rim=(60, 100, 105), dense=1.0):
    """A wall of jungle: trunks, vines, palm and fern silhouettes. W x h, bottom at the ground."""
    key = ("wall", seed, h, col, dense)
    if key in _CACHE:
        return _CACHE[key]
    rng = np.random.default_rng(seed)
    def f(d, s):
        for k in range(int(26 * dense)):
            x = rng.uniform(-40, W + 40); wd = rng.uniform(16, 60)
            d.rectangle([(x - wd / 2) * s, rng.uniform(0, h * 0.4) * s, (x + wd / 2) * s, h * s], fill=255)
        for k in range(int(60 * dense)):     # leaf masses
            x, y, r = rng.uniform(-80, W + 80), rng.uniform(0, h * 0.75), rng.uniform(60, 180)
            d.ellipse([(x - r) * s, (y - r * 0.6) * s, (x + r) * s, (y + r * 0.6) * s], fill=255)
        for k in range(int(10 * dense)):     # palm fronds
            x, y = rng.uniform(0, W), rng.uniform(h * 0.05, h * 0.5)
            for j in range(9):
                a = -math.pi + j * math.pi / 8
                d.line([(x * s, y * s), ((x + math.cos(a) * 240) * s, (y + math.sin(a) * 120 + 90) * s)], fill=255, width=int(14 * s))
        for k in range(int(30 * dense)):     # ferns + undergrowth at the bottom
            x = rng.uniform(0, W); r = rng.uniform(70, 160)
            d.ellipse([(x - r) * s, (h - r * 0.9) * s, (x + r) * s, (h + r * 0.4) * s], fill=255)
    im = tex(shade(f, (W, h), col, 30, rim=rim), seed, 0.5)
    _CACHE[key] = im
    return im


def night_sky(moon=(760, 470), mood="night"):
    if mood == "dawn":
        a = vgrad((60, 70, 90), (210, 170, 150), y0=0.1, y1=0.55)
    else:
        a = vgrad((4, 7, 10), (22, 34, 40), y0=0.1, y1=0.55)
    f = fog_texture(W, H, 12)[..., None]
    a = a * (0.8 + 0.4 * f)
    if mood != "dawn" and moon:
        add_glow(a, glow_sprite(420, (180, 210, 230), 1.7), moon[0], moon[1], 0.7)
        cv2.circle(a, moon, 46, (215, 225, 230), -1, lineType=cv2.LINE_AA)
        # clouds across the moon
        cl = fog_texture(W, H, 33)[..., None]
        band = np.exp(-((np.arange(H)[:, None, None] - moon[1]) / 120.0) ** 2)
        a = a * (1 - 0.6 * band * np.clip(cl * 1.6 - 0.4, 0, 1))
    return toimg(a)


def road(t=0.0, mood="night", speed=0.0, lights=0.0, vy=880):
    """One-point view down the old forest road: cracked asphalt, a faded centre line, jungle walls, a bend far ahead."""
    img = night_sky(mood=mood)
    vx = W / 2
    bot = 1700
    a = to_arr(img)
    # far forest band at the horizon
    img = toimg(a)
    fw = forest_wall(5, 520, (10, 16, 14) if mood != "dawn" else (60, 66, 60), dense=1.2)
    img.alpha_composite(fw, (0, vy - 470))
    d = ImageDraw.Draw(img)
    ground = (16, 16, 18) if mood != "dawn" else (70, 66, 62)
    d.polygon([(0, vy + 10), (W, vy + 10), (W, H), (0, H)], fill=(10, 14, 10, 255) if mood != "dawn" else (50, 58, 44, 255))
    d.polygon([(vx - 30, vy), (vx + 30, vy), (W + 500, bot), (-500, bot)], fill=ground + (255,))
    # centre dashes rushing toward camera
    z0 = (t * speed) % 1.0
    for i in range(14):
        z = (i + z0) / 14
        y = vy + (bot - vy) * z ** 2.2; y2 = vy + (bot - vy) * min(1, (z + 0.035)) ** 2.2
        wd = 2 + 26 * z ** 2.2
        d.polygon([(vx - wd, y), (vx + wd, y), (vx + wd * 1.1, y2), (vx - wd * 1.1, y2)], fill=(150, 140, 100, 255) if mood != "dawn" else (190, 180, 140, 255))
    # side walls of jungle, drifting past
    wall = forest_wall(8, 1300, (8, 12, 10) if mood != "dawn" else (44, 52, 44), dense=0.9)
    off = int(t * speed * 300) % W
    big = wall.resize((W, 1500))
    for side in (-1, 1):
        cr = Image.new("RGBA", (W, 1500), (0, 0, 0, 0))
        cr.alpha_composite(big, (-off, 0)); cr.alpha_composite(big, (W - off, 0))
        m = Image.new("L", (W, 1500), 0); md = ImageDraw.Draw(m)
        if side < 0:
            md.polygon([(0, 0), (vx - 60, 0), (vx - 60, vy - 520 + 470), (0, 1500)], fill=255)
        else:
            md.polygon([(vx + 60, 0), (W, 0), (W, 1500), (vx + 60, vy - 520 + 470)], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(6))
        cr.putalpha(Image.fromarray(np.minimum(np.asarray(cr.split()[3]), np.asarray(m))))
        img.alpha_composite(cr, (0, vy - 1000 + 300))
    if lights > 0:   # the motorbike headlight on the road ahead
        a = to_arr(img)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cone = np.clip(1 - np.abs(xx - vx) / (40 + (yy - vy) * 0.9 + 1), 0, 1) * (yy > vy) * np.clip((yy - vy) / 300, 0, 1)
        a = a * (1 + 2.6 * lights * cone[..., None]) + 30 * lights * cone[..., None] * np.array([1.0, 0.95, 0.8])
        add_glow(a, glow_sprite(160, (255, 240, 210), 1.4), vx, vy + 40, 0.2 * lights)
        img = toimg(a)
    return img


# ============================================================ people
def _P(pts, s):
    return [(x * s, y * s) for x, y in pts]


def paolo_face(size=600, look="smile", blood=0.0):
    """Head-and-shoulders of Paolo (19): short messy black hair, a thin moustache shadow. look: smile / scared / blank."""
    w = h = 800
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def shoulders(d, s):
        d.polygon(_P([(60, 800), (140, 640), (300, 590), (500, 590), (660, 640), (740, 800)], s), fill=255)
    img.alpha_composite(tex(shade(shoulders, (w, h), TEE, 50, rim=RIM), 3, 0.15))
    def neck(d, s): d.rectangle([340 * s, 470 * s, 460 * s, 620 * s], fill=255)
    img.alpha_composite(shade(neck, (w, h), (130, 90, 68), 20, rim=RIM))
    def head(d, s): d.ellipse([255 * s, 170 * s, 545 * s, 540 * s], fill=255); d.ellipse([235 * s, 330 * s, 275 * s, 410 * s], fill=255); d.ellipse([525 * s, 330 * s, 565 * s, 410 * s], fill=255)
    img.alpha_composite(tex(shade(head, (w, h), SKIN, 60, rim=RIM), 4, 0.12))
    def hair(d, s):
        d.pieslice([250 * s, 150 * s, 550 * s, 420 * s], 180, 360, fill=255)
        for k in range(9):
            x = 270 + k * 32
            d.polygon(_P([(x, 220), (x + 40, 220), (x + 18 + (k % 3 - 1) * 14, 300)], s), fill=255)
    img.alpha_composite(shade(hair, (w, h), HAIR, 20, rim=(90, 110, 120)))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):
        ex = 400 + sg * 62
        if look == "smile":
            d.arc([ex - 26, 345, ex + 26, 375], 200, 340, fill=(20, 12, 10, 255), width=7)
        else:
            d.ellipse([ex - 24, 340, ex + 24, 376], fill=(236, 230, 220, 255))
            pr = 9 if look == "scared" else 6
            d.ellipse([ex - pr, 352 - pr, ex + pr, 352 + pr], fill=(16, 10, 8, 255))
        d.line([(ex - 34, 318 - (10 if look == "scared" else 0) * (sg < 0)), (ex + 30, 318 - (10 if look == "scared" else 0) * (sg > 0))], fill=(20, 14, 12, 255), width=8)
    d.line([(398, 380), (390, 430), (408, 432)], fill=(110, 72, 54, 255), width=5)
    if look == "smile":
        d.chord([350, 440, 450, 490], 0, 180, fill=(240, 236, 228, 255)); d.arc([350, 440, 450, 490], 0, 180, fill=(90, 40, 34, 255), width=4)
    elif look == "scared":
        d.ellipse([382, 458, 418, 492], fill=(40, 16, 14, 255))
    else:
        d.line([(370, 470), (430, 470)], fill=(90, 50, 40, 255), width=5)
    if blood > 0:   # small bite wounds bleeding through the tee
        rng = np.random.default_rng(8)
        bl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
        for k in range(int(26 * blood)):
            x, y, r = rng.uniform(250, 560), rng.uniform(650, 790), rng.uniform(5, 14)
            bd.ellipse([x - r, y - r, x + r, y + r], fill=(120, 10, 14, 230))
            bd.line([(x, y), (x + rng.uniform(-3, 3), y + rng.uniform(15, 45))], fill=(110, 8, 12, 200), width=int(r * 0.7))
        img.alpha_composite(bl.filter(ImageFilter.GaussianBlur(1.5)))
    if size != w:
        img = img.resize((size, size), Image.LANCZOS)
    return img


def polaroid(t=0.0):
    """An old photo of Paolo, smiling, 2009: makes it feel like a real family story."""
    w, h = 640, 760
    img = Image.new("RGBA", (w, h), (232, 226, 210, 255))
    ph = to_arr(Image.new("RGBA", (560, 560), (0, 0, 0, 255)))
    ph = vgrad((120, 150, 150), (60, 70, 60), h=560, w=560)
    p = toimg(ph)
    p.alpha_composite(paolo_face(560, "smile"), (0, 30))
    a = to_arr(p)
    a = a * np.array([1.08, 0.98, 0.82]) * 0.92 + 18                   # faded, warm, old print
    a += np.random.default_rng(1).normal(0, 7, a.shape[:2])[..., None]
    img.paste(toimg(a).convert("RGB"), (40, 40))
    d = ImageDraw.Draw(img)
    hf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", 48) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf") else font(INTER_SB, 44)
    d.text((70, 640), "Paolo  -  2009", font=hf, fill=(40, 40, 90, 255))
    return img.rotate(-4, Image.BICUBIC, expand=True)


def rider(phase=0.0, bundle=0.0, light=1.0):
    """Side view: Paolo on a small underbone motorbike, riding left-to-right. 900 x 700, wheels touch y=690.
    bundle: the lump zipped inside his jacket."""
    w, h = 900, 700
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def wheels(d, s):
        for cx in (200, 700):
            d.ellipse([(cx - 110) * s, 470 * s, (cx + 110) * s, 690 * s], fill=255)
    img.alpha_composite(shade(wheels, (w, h), (20, 20, 22), 30, rim=RIM))
    d = ImageDraw.Draw(img)
    for cx in (200, 700):
        d.ellipse([cx - 64, 516, cx + 64, 644], fill=(60, 62, 66, 255)); d.ellipse([cx - 20, 560, cx + 20, 600], fill=(130, 130, 134, 255))
        for k in range(6):
            a = phase * 6 + k * math.pi / 3
            d.line([(cx, 580), (cx + math.cos(a) * 60, 580 + math.sin(a) * 60)], fill=(100, 100, 104, 255), width=4)
    def frame(d, s):
        d.polygon(_P([(200, 560), (330, 420), (560, 400), (700, 330), (740, 360), (690, 560), (560, 520), (360, 540)], s), fill=255)
        d.line(_P([(700, 580), (660, 300)], s), fill=255, width=int(22 * s))
    img.alpha_composite(tex(shade(frame, (w, h), (120, 24, 26), 26, rim=RIM), 5, 0.2))     # red XRM-style bike
    def seat(d, s): d.rounded_rectangle([300 * s, 380 * s, 560 * s, 420 * s], int(16 * s), fill=255)
    img.alpha_composite(shade(seat, (w, h), (20, 18, 18), 14, rim=RIM))
    def body(d, s):
        bob = 4 * math.sin(phase * 9)
        d.polygon(_P([(380, 400 + bob), (470, 160 + bob), (560, 150 + bob), (610, 260 + bob), (600 + 70 * bundle, 330 + bob), (520, 400 + bob)], s), fill=255)   # torso + jacket
        d.line(_P([(560, 210 + bob), (640, 300 + bob), (680, 300)], s), fill=255, width=int(34 * s), joint="curve")   # arm to the handlebar
        d.line(_P([(430, 390 + bob), (560, 430), (560, 560)], s), fill=255, width=int(44 * s), joint="curve")       # leg
    img.alpha_composite(tex(shade(body, (w, h), JACKET, 30, rim=RIM), 6, 0.2))
    def head(d, s):
        bob = 4 * math.sin(phase * 9)
        d.ellipse([480 * s, (40 + bob) * s, 600 * s, (170 + bob) * s], fill=255)
    img.alpha_composite(shade(head, (w, h), SKIN, 30, rim=RIM))
    d = ImageDraw.Draw(img)
    bob = 4 * math.sin(phase * 9)
    d.pieslice([474, 30 + bob, 604, 150 + bob], 160, 360, fill=HAIR + (255,))
    d.rectangle([540, 560, 600, 586], fill=(30, 30, 30, 255))              # slipper on the peg
    if light > 0:
        d.ellipse([720, 320, 770, 370], fill=(255, 250, 230, 255))
    return img


def kneel_back(reach=0.0):
    """Paolo seen from behind, kneeling at the roots, reaching forward. 600 x 700, knees at y=690."""
    w, h = 600, 700
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def body(d, s):
        d.polygon(_P([(140, 690), (160, 520), (180, 300), (300, 250), (420, 300), (440, 520), (460, 690)], s), fill=255)
        for sg in (-1, 1):
            d.line(_P([(300 + sg * 110, 310), (300 + sg * (140 - 60 * reach), 460 - 160 * reach), (300 + sg * (70 - 40 * reach), 560 - 330 * reach)], s), fill=255, width=int(56 * s), joint="curve")
    img.alpha_composite(tex(shade(body, (w, h), JACKET, 40, rim=RIM), 7, 0.25))
    def head(d, s): d.ellipse([235 * s, 120 * s, 365 * s, 270 * s], fill=255)
    img.alpha_composite(shade(head, (w, h), HAIR, 40, rim=(100, 130, 140)))
    return img


def jomar_bed(t=0.0, phone=1.0):
    """Jomar (now 30s) sitting up in bed in the dark, phone glowing in his hand. 900 x 800."""
    w, h = 900, 800
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def bed(d, s):
        d.rounded_rectangle([0, 560 * s, 900 * s, 800 * s], int(30 * s), fill=255)
    img.alpha_composite(tex(shade(bed, (w, h), (60, 64, 76), 40, rim=(120, 140, 170)), 9, 0.2))
    def body(d, s):
        d.polygon(_P([(330, 600), (350, 380), (440, 330), (560, 340), (620, 400), (640, 600)], s), fill=255)
        d.line(_P([(400, 400), (380, 500), (470, 480)], s), fill=255, width=int(44 * s), joint="curve")
        d.line(_P([(590, 410), (600, 500), (500, 480)], s), fill=255, width=int(44 * s), joint="curve")
    img.alpha_composite(tex(shade(body, (w, h), (40, 44, 52), 30, rim=(120, 150, 200)), 10, 0.2))
    def head(d, s): d.ellipse([420 * s, 190 * s, 540 * s, 340 * s], fill=255)
    img.alpha_composite(shade(head, (w, h), (110, 80, 64), 34, rim=(140, 170, 230)))
    d = ImageDraw.Draw(img)
    d.pieslice([414, 176, 546, 290], 180, 360, fill=HAIR + (255,))
    if phone > 0:
        d.rounded_rectangle([455, 445, 515, 520], 8, fill=(200, 230, 255, int(255 * phone)))
    return img


# ============================================================ places
def house_ext(t=0.0, lit=1.0):
    """A small wooden house on short posts, tin roof, jalousie windows; a gap of darkness under the floor."""
    img = night_sky(moon=(830, 420))
    img.alpha_composite(forest_wall(14, 800, (10, 14, 12)), (0, 620))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1300, W, H], fill=(12, 14, 12, 255))
    def house(d, s):
        d.rectangle([180 * s, 860 * s, 900 * s, 1240 * s], fill=255)
    img.alpha_composite(tex(shade(house, (W, H), (78, 62, 46), 40, rim=RIM), 15, 0.35))
    def roof(d, s): d.polygon(_P([(130, 880), (540, 650), (950, 880)], s), fill=255)
    img.alpha_composite(tex(shade(roof, (W, H), (70, 64, 60), 40, rim=RIM), 16, 0.4))
    d = ImageDraw.Draw(img)
    for k in range(18):   # tin ridges + rust
        x = 160 + k * 46
        d.line([(x, 880 - (1 - abs(x - 540) / 410) * 230), (x, 882)], fill=(40, 36, 34, 200), width=3)
    for x in range(190, 900, 22):   # vertical planks
        d.line([(x, 862), (x, 1238)], fill=(50, 38, 28, 255), width=2)
    for wx in (260, 640):   # jalousie windows, faint warm light
        d.rectangle([wx, 960, wx + 180, 1140], fill=(40, 30, 20, 255))
        for k in range(8):
            y = 968 + k * 21
            d.rectangle([wx + 6, y, wx + 174, y + 12], fill=(int(60 + 120 * lit), int(46 + 90 * lit), int(30 + 40 * lit), 255))
    d.rectangle([470, 1000, 560, 1240], fill=(40, 28, 20, 255))        # door
    d.rectangle([180, 1240, 900, 1330], fill=(4, 4, 5, 255))           # dark gap under the floor
    for x in (200, 420, 660, 880):
        d.rectangle([x - 14, 1240, x + 14, 1330], fill=(60, 56, 52, 255))
    return img


def room(t=0.0, light="bulb", door_open=0.0, window_open=0.0, bed_empty=False, morning=False):
    """Their bedroom: pale green concrete wall, jalousie window, a plank door with a bolt, a 2009 calendar,
    a Santo Nino on a shelf with a red votive candle, a bed with a woven banig mat."""
    base = (126, 150, 132) if not morning else (170, 186, 166)
    a = vgrad(base, tuple(int(c * 0.6) for c in base), y0=0.1, y1=0.9)
    a *= (0.9 + 0.14 * fog_texture(W, H, 77))[..., None]
    img = toimg(a)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1380, W, H], fill=(70, 52, 40, 255))      # floor
    for y in range(1400, H, 60):
        d.line([(0, y), (W, y + 8)], fill=(50, 36, 28, 255), width=3)
    # window (left): jalousie glass slats in a wooden frame
    d.rectangle([60, 520, 400, 960], fill=(40, 30, 22, 255))
    sky_c = (40, 60, 80) if not morning else (220, 210, 190)
    d.rectangle([80, 540, 380, 940], fill=sky_c + (255,))
    for k in range(9):
        y = 550 + k * 44
        ang = 40 * window_open
        d.polygon([(84, y), (376, y), (376, y + 26 - ang * 0.3), (84, y + 26 - ang * 0.3)], fill=(150, 170, 180, 140) if not morning else (240, 236, 220, 160))
    d.rectangle([60, 960, 400, 990], fill=(60, 44, 30, 255))             # sill
    # calendar 2009
    d.rectangle([470, 560, 650, 790], fill=(236, 232, 220, 255)); d.rectangle([470, 560, 650, 620], fill=(170, 30, 30, 255))
    cf = font(INTER_SB, 34)
    d.text((500, 572), "MAYO 2009", font=font(INTER_SB, 26), fill=(255, 255, 255, 255))
    for r_ in range(4):
        for c_ in range(6):
            d.rectangle([482 + c_ * 27, 640 + r_ * 36, 500 + c_ * 27, 662 + r_ * 36], outline=(150, 150, 150, 255))
    # shelf + Santo Nino + red votive
    d.rectangle([700, 640, 900, 660], fill=(70, 50, 36, 255))
    d.polygon([(780, 640), (800, 560), (820, 640)], fill=(190, 40, 40, 255)); d.ellipse([788, 530, 812, 562], fill=(220, 190, 150, 255))
    d.polygon([(790, 530), (800, 505), (810, 530)], fill=(230, 200, 80, 255))
    d.rectangle([850, 610, 880, 640], fill=(170, 20, 20, 255))
    # the door (right) with a sliding bolt
    dx0, dy0, dx1, dy1 = 760, 740, 1040, 1390
    gap = (dx1 - dx0) * door_open
    d.rectangle([dx0 - 20, dy0 - 20, dx1 + 20, dy1], fill=(56, 40, 28, 255))
    d.rectangle([dx0, dy0, dx0 + gap, dy1], fill=(6, 8, 10, 255))
    d.rectangle([dx0 + gap, dy0, dx1, dy1], fill=(92, 66, 44, 255))
    for x in range(int(dx0 + gap) + 10, dx1, 46):
        d.line([(x, dy0), (x, dy1)], fill=(70, 50, 34, 255), width=3)
    d.rectangle([dx0 + gap + 10, 1050, dx0 + gap + 90, 1070], fill=(150, 150, 150, 255))
    # bed with banig
    d.rectangle([40, 1180, 640, 1260], fill=(80, 60, 40, 255)); d.rectangle([40, 1260, 70, 1400], fill=(60, 44, 30, 255)); d.rectangle([610, 1260, 640, 1400], fill=(60, 44, 30, 255))
    for x in range(40, 640, 24):
        for y in range(1150, 1180, 12):
            d.rectangle([x, y, x + 12, y + 6], fill=(190, 150, 100, 255) if (x // 24 + y // 12) % 2 else (150, 90, 70, 255))
    d.rounded_rectangle([60, 1120, 200, 1160], 18, fill=(220, 214, 200, 255))  # pillow
    if not bed_empty:
        pass
    a = to_arr(img)
    if light == "bulb":
        add_glow(a, glow_sprite(700, (255, 210, 150), 1.4), 540, 380, 0.7)
        a *= 0.75
    elif light == "dark":
        a *= 0.22
        add_glow(a, glow_sprite(140, (255, 80, 60), 1.4), 865, 600, 0.6)   # the votive is the only light
        add_glow(a, glow_sprite(400, (90, 120, 160), 1.6), 230, 740, 0.35)   # moonlight at the window
    elif light == "morning":
        add_glow(a, glow_sprite(600, (255, 240, 210), 1.4), 230, 740, 0.9)
    return toimg(a)


def footprints_sill(n=6, morning=True):
    """Close on the windowsill: tiny muddy footprints walking out of the open window."""
    a = vgrad((210, 200, 180) if morning else (40, 50, 60), (150, 140, 120) if morning else (20, 24, 30))
    img = toimg(a)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 900, W, 1300], fill=(120, 90, 60, 255))
    for k in range(40):
        x = k * 27; d.line([(x, 900), (x + 8, 1300)], fill=(100, 74, 50, 255), width=2)
    for i in range(n):
        x = 220 + i * 120; y = 1150 - i * 40 + (30 if i % 2 else 0)
        d.ellipse([x - 22, y - 34, x + 22, y + 34], fill=(56, 40, 26, 255))
        for k in range(5):
            d.ellipse([x - 22 + k * 10, y - 52 - (k == 0) * 4, x - 14 + k * 10, y - 42], fill=(56, 40, 26, 255))
        d.line([(x + 18, y - 40), (x + 30, y - 58)], fill=(30, 20, 14, 255), width=3)   # claw scratch
    d.rectangle([0, 250, W, 900], fill=(230, 226, 214, 255) if morning else (30, 40, 50, 255))
    return img


def underfloor(t=0.0, eyes=1.0):
    """Under the house: darkness, posts, light leaking between the floor planks above."""
    a = np.zeros((H, W, 3), np.float32) + 6
    img = toimg(a)
    d = ImageDraw.Draw(img)
    for k in range(12):
        y = 300 + k * 26
        d.line([(0, y), (W, y + 3)], fill=(120, 100, 70, 255) if k % 3 == 0 else (30, 24, 18, 255), width=3)
    for x in (120, 960):
        d.rectangle([x - 30, 300, x + 30, 1700], fill=(30, 28, 26, 255))
    d.rectangle([0, 1450, W, H], fill=(18, 14, 10, 255))
    return img


def manila(t=0.0):
    """Jomar's small Manila room at 2 a.m.: a window full of city lights, the bed, a phone ringing."""
    a = vgrad((10, 12, 22), (30, 26, 40), y0=0.2, y1=0.9)
    img = toimg(a)
    d = ImageDraw.Draw(img)
    d.rectangle([140, 380, 940, 1060], fill=(20, 26, 44, 255))
    rng = np.random.default_rng(4)
    for k in range(26):   # towers with lit windows
        x0 = 150 + rng.uniform(0, 760); wd = rng.uniform(40, 110); top = rng.uniform(520, 940)
        d.rectangle([x0, top, x0 + wd, 1060], fill=(26, 30, 46, 255))
        for k2 in range(60):
            if rng.random() < 0.35:
                xx = x0 + 6 + rng.integers(0, max(1, int(wd / 14))) * 14; yy = top + 10 + rng.integers(0, max(1, int((1060 - top) / 20))) * 20
                d.rectangle([xx, yy, xx + 6, yy + 9], fill=(255, 210, 140, 255) if rng.random() < 0.8 else (180, 220, 255, 255))
    d.rectangle([140, 380, 940, 1060], outline=(70, 74, 90, 255), width=18); d.line([(540, 380), (540, 1060)], fill=(70, 74, 90, 255), width=12)
    a = to_arr(img)
    add_glow(a, glow_sprite(500, (255, 150, 90), 1.6), 540, 1100, 0.3)
    return toimg(a)


def tape(img, y, k=1.0):
    """Yellow police tape across the frame."""
    d = ImageDraw.Draw(img)
    d.polygon([(0, y), (W, y - 60), (W, y + 4), (0, y + 64)], fill=(232, 196, 30, int(255 * k)))
    f = font(INTER_SB, 34)
    for i in range(4):
        x = 30 + i * 280
        d.text((x, y + 10 - 60 * x / W), "POLICE LINE", font=f, fill=(20, 20, 20, int(255 * k)))


# ============================================================ caches (frames redraw these every frame otherwise)
import functools
from collections import OrderedDict


def _memo(fn, drop_t=True, maxsize=48, quant=None):
    cache = OrderedDict()
    @functools.wraps(fn)
    def w(*args, **kw):
        a = list(args)
        if drop_t and a:
            a[0] = 0.0
        if "t" in kw and drop_t:
            kw = dict(kw); kw["t"] = 0.0
        if quant:
            a, kw = quant(a, kw)
        key = (tuple(a), tuple(sorted(kw.items())))
        if key not in cache:
            cache[key] = fn(*a, **kw)
            if len(cache) > maxsize:
                cache.popitem(last=False)
        return cache[key].copy()
    return w


def _q_rider(a, kw):
    per = 2 * math.pi / 9
    if a:
        a[0] = round((a[0] % per) / per * 12) % 12 * per / 12
    if len(a) > 1:
        a[1] = round(a[1], 1)
    return a, kw


def _q_reach(a, kw):
    if a:
        a[0] = round(a[0] * 20) / 20
    return a, kw


night_sky = _memo(night_sky, drop_t=False)
room = _memo(room)
house_ext = _memo(house_ext)
underfloor = _memo(underfloor)
manila = _memo(manila)
jomar_bed = _memo(jomar_bed)
footprints_sill = _memo(footprints_sill, drop_t=False)
paolo_face = _memo(paolo_face, drop_t=False)
rider = _memo(rider, drop_t=False, maxsize=160, quant=_q_rider)
kneel_back = _memo(kneel_back, drop_t=False, quant=_q_reach)
_big_wall = {}
_road_raw = road


def road(t=0.0, mood="night", speed=0.0, lights=0.0, vy=880):
    # the jungle walls scroll with speed; quantize their offset so frames can be cached
    if speed == 0.0:
        key = ("road", mood, lights, vy)
        if key not in _big_wall:
            _big_wall[key] = _road_raw(0.0, mood, 0.0, lights, vy)
        return _big_wall[key].copy()
    tq = round(t * speed * 300 / 6) * 6 / (speed * 300)
    key = ("road", mood, round((tq * speed) % 1.0 * 200), lights, vy)
    if key not in _big_wall:
        if len(_big_wall) > 120:
            _big_wall.pop(next(iter(_big_wall)))
        _big_wall[key] = _road_raw(tq, mood, speed, lights, vy)
    return _big_wall[key].copy()
