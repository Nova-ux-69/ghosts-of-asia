"""Ep22 Sri Lanka / Mohini - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep22 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (6, 4, 4)


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, mode="scream", inv=False, scale=1.3, y=880, tilt=0.0, x=540, bg=DARK):
    img = mface_full(t, jt, mode=mode, inv=inv, scale=scale, y=y, bg=bg, tilt=tilt, x=x)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(255, 236, 210))


def sepia(img, k=1.0):
    a = to_arr(img)
    lum = a.mean(2, keepdims=True)
    s = lum * np.array([1.15, 0.92, 0.7], np.float32)
    return to_img(a * (1 - k) + s * k)


def clock(h0, m0, h1, m1, u):
    a = h0 * 60 + m0; b = h1 * 60 + m1
    if b < a:
        b += 24 * 60
    m = int(a + (b - a) * max(0.0, min(1.0, u))) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def back_inset(t, cry=1.0, bundle=True, her=0.0):
    """The back seat as the mirror sees it (a 240x240 crop)."""
    B = backseat()

    def it(img, t_):
        if bundle:
            x, y = B.seat_xy
            img = put_bundle(img, x, y, 1.3, t_, cry=cry)
        return img
    im = B.frame(t, items=[it])
    return im.resize((360, 640)).crop((60, 230, 300, 470))


def bridge_ghost(R, ug, t, k=1.0, side=0.05, **kw):
    def g(img, t_):
        if k <= 0:
            return img
        x, y, s = R.at(ug, side)
        return put_mohini(img, x, y, s * 0.62, t_, alpha=k, **kw)
    return g


# ============================================================ PART 1
def make_hook(D, caps):
    R, C = road(), cab()
    hdr = series_header("SRI LANKA", "PART 1")
    c2 = caps[1][1]
    jt = D - 0.7
    steps = [(0.0, 0.62), (2.6, 0.74), (4.6, 0.84)]
    nb = warn("NEVER TAKE THE BABY", size=54)

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.35, tilt=-6, x=560)
        u = [v for tt, v in steps if t >= tt][-1]
        glit = any(abs(t - tt) < 0.07 for tt, _ in steps[1:])
        turn = ss(t, c2 + 0.8, jt - 0.1)
        ahead = R.frame(t, bridge=0.72, head=1.0, amb=0.42, rain=0.6, post=False,
                        mid=[bridge_ghost(R, u, t, 0.5 if glit else 1.0, pose="stand", tilt=-8 * turn, aura=0.3 + 0.4 * turn, eyes=0.3 + 0.7 * turn, hair_over=0.6 - 0.4 * turn)])
        img = C.frame(t, ahead, mirror_on=False, meter="12.4")
        x, y, s = R.at(u, 0.05)
        zk = ss(t, c2 + 0.6, jt)
        hy = y - 1180 * s * 0.62
        a = finish(img, t, VIG_H, push=1.05 + 0.04 * t / D + 0.8 * zk, cx=x, cy=1100 + (hy - 1100) * zk,
                   shake=0.5 if glit else 0.0, flash=0.25 if glit else 0.0, flash_col=(255, 236, 210))
        out = to_img(a)
        k = ss(t, c2 + 0.1, c2 + 0.4) * (1 - ss(t, jt - 0.4, jt - 0.2))
        out.alpha_composite(with_alpha(nb, k), (int(W / 2 - nb.width / 2), 1130))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    R = road()
    t2, t3 = caps[1][1], caps[2][1]

    def f(t):
        u = t / D

        def tuk(img, t_):
            uu = 0.5 + 0.36 * u
            x, y, s = R.at(uu, -0.3)
            return put_tuktuk(img, x, y, s * 1.05, t_, light=1.0, beam=0.9,
                              inside=[lambda l, tt: put_kasun(l, 320, 660, 0.55, "sit", look=0.0)])

        def watcher(img, t_):                              # the viewer sees her first: between the rubber trees
            k = ss(t_, t3 + 0.4, t3 + 1.1)
            if k <= 0:
                return img
            x, y, s = R.at(0.62, 1.15)
            return put_mohini(img, x, y, s * 0.62, t_, pose="float", alpha=k, aura=0.6, eyes=k)
        img = R.frame(t, mid=[watcher, tuk], rain=0.6, amb=0.9)
        x, y, s = R.at(0.62, 1.15)
        zk = ss(t, t3 + 1.0, D)
        out = to_img(finish(img, t, VIG_H, push=1.06 + 0.05 * u + 1.6 * zk, cx=540 + (x - 540) * zk, cy=1150 + (y - 600 * s - 1150) * zk))
        put_ui(out, clock(23, 40, 23, 44, u), "6 KM" if t < t3 else "5 KM", t, ss(t, t2 - 0.2, t2 + 0.3), y=UI_Y)
        return to_arr(out)
    return f


def make_rule(D, caps):
    Hs = house()
    f1 = font(INTER_SB, 40)
    oc, fc = (240, 200, 120, 255), (40, 30, 20, 230)
    chips = [pill("AACHCHI'S RULES", f1, outline=oc, fill=fc, color=(255, 236, 200, 255), h=84),
             pill("SHE WAITS BY THE OLD BRIDGE", f1, outline=oc, fill=fc, color=(255, 240, 220, 255), h=88),
             pill("1. NEVER STOP FOR HER", f1, outline=oc, fill=fc, color=(255, 240, 220, 255), h=88),
             pill("2. NEVER TAKE THE BABY", f1, outline=(255, 120, 90, 255), fill=(120, 20, 20, 235), color=(255, 240, 220, 255), h=88),
             pill("3. IF SHE FOLLOWS... RUN TO THE TEMPLE", f1, outline=oc, fill=fc, color=(255, 240, 220, 255), h=88)]
    c2, c3 = caps[1][1], caps[2][1]
    ts = [0.4, c2 + 2.6, c3 + 0.3, c3 + 1.8, c3 + 3.2]
    tag = pill("YEARS AGO", font(INTER_M, 32), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=64)
    bg = {}

    def f(t):
        key = int(t * 10)
        if key not in bg:
            def gm(img, t_):
                s_, fx, fy = aachchi()
                return put_sprite(img, s_, 560, 1580, fx, fy)

            def win(o, t_):                                 # a white figure out on the dark road
                k = ss(t, c2 + 0.6, c2 + 1.4) * (1 - ss(t, c3 + 0.5, c3 + 1.2))
                if k <= 0:
                    return o
                return put_mohini(o, 170, 400, 0.2, t_, pose="float", alpha=k, aura=0.6)
            img = Hs.frame(t, behind=[gm], front=[table], outside_win=[win], warm=0.9)
            img = sepia(img, 0.45)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.05 * t / D, cx=560, cy=900)
        out = to_img(bg[key])
        out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.0, 2.4))), (int(W / 2 - tag.width / 2), 780))
        chips_at(out, chips, ts, t, 220, 102)
        return to_arr(out)
    return f


def table(img, t):
    """A low wooden table in front of Aachchi with a brass betel tray."""
    d = ImageDraw.Draw(img)
    d.rectangle([250, 1440, 870, 1490], fill=(92, 58, 34, 255)); d.rectangle([250, 1488, 870, 1500], fill=(50, 30, 18, 255))
    for x in (280, 830):
        d.rectangle([x - 14, 1490, x + 14, 1640], fill=(70, 44, 26, 255))
    d.ellipse([560, 1404, 760, 1452], fill=(190, 150, 60, 255)); d.ellipse([580, 1410, 740, 1444], fill=(150, 110, 40, 255))
    for k in range(5):
        d.ellipse([600 + k * 26, 1404, 640 + k * 26, 1426], fill=(60, 120, 50, 255))                        # betel leaves
    return img


def make_bridge(D, caps):
    R, C = road(), cab()
    c2, c3 = caps[1][1], caps[2][1]
    pas = c2 + 1.6                                         # he drives past her
    die = c3 + 0.2                                         # the engine dies

    def f(t):
        u = 0.55 + 0.4 * ss(t, 0, pas + 0.6)
        moving = t < die
        light = 1.0 if t < die else (0.0 if t > die + 0.7 else (1.0 if int(t * 22) % 2 else 0.1))
        ug = 0.74 + (u - 0.55) * 0.55
        passk = ss(t, pas - 0.4, pas + 0.5)

        def her(img, t_):
            if passk >= 1:
                return img
            x, y, s = R.at(min(0.985, ug + 0.24 * passk), 0.05 - 0.9 * passk)
            return put_mohini(img, x, y, s * 0.62, t_, pose="stand", aura=0.35, eyes=0.8, hair_over=0.5, alpha=1 - ss(t_, pas + 0.2, pas + 0.5))
        shake = 0.15 if moving else 0.0
        ahead = R.frame(t if moving else die, bridge=min(0.95, 0.70 + (u - 0.55) * 0.6), head=light, amb=0.42 if light > 0 else 0.18, rain=0.6, post=False, mid=[her])
        cry_back = t > c3 + 1.6
        mir = back_inset(t, cry=1.0, bundle=cry_back)
        img = C.frame(t, ahead, mirror=mir, meter="12.4" if t < die else "", light=light)
        zk = ss(t, c3 + 1.6, D)
        cx, cy, rr = C.mirror
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.04 * t / D + 2.2 * zk, cx=540 + (cx - 540) * zk, cy=1000 + (cy - 1000) * zk, shake=shake + (0.6 if abs(t - die) < 0.15 else 0.0)))
        put_ui(out, clock(23, 52, 23, 53, t / D), "3 KM", t, 1.0 - zk, y=UI_Y, danger=t > die)
        return to_arr(out)
    return f


def make_mistake(D, caps):
    B = backseat()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.6

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.4, tilt=8, x=520)
        reach = ss(t, c3 - 0.4, c3 + 0.7)
        lift = ss(t, c3 + 0.6, c3 + 1.2)
        cry = 1.0 if lift < 0.3 else 0.0
        sx, sy = B.seat_xy

        def bund(img, t_):
            return put_bundle(img, sx, sy - 260 * lift, 1.3 + 0.3 * lift, t_, cry=cry)

        def arms(img, t_):
            if reach <= 0:
                return img
            return reaching_arms(img, t_, reach, y_hand=sy - 120 - 260 * lift)

        def outside(img, t_):                               # viewer sees her first: in the right opening
            k = ss(t_, c2 + 0.2, c2 + 1.0)
            if k <= 0:
                return img
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            lay = put_mohini(lay, 1000, 1560, 0.85, t_, pose="stand", baby=False, aura=0.5, eyes=k, alpha=k, hair_over=0.2)
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([950, 340, W, 1440], fill=255)
            a = np.asarray(lay).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(m) / 255).astype(np.uint8)
            img.alpha_composite(Image.fromarray(a, "RGBA"))
            return img
        led = 1.0 if not (c3 < t < c3 + 0.8 and int(t * 18) % 3 == 0) else 0.1
        img = B.frame(t, items=[bund], outside=[outside], front=[arms], led=led)
        zk = ss(t, c3 + 0.9, jt)
        out = to_img(finish(img, t, VIG_H, push=1.06 + 0.04 * t / D + 0.35 * zk, cx=540 + 300 * ss(t, c2, c2 + 1.5) * (1 - zk), cy=1100 - 150 * zk))
        put_ui(out, "23:54", "3 KM", t, 1.0, y=UI_Y, danger=True)
        return to_arr(out)
    return f


def make_cliff(D, caps):
    Cu = curtain()
    t2, t3 = caps[1][1], caps[2][1]
    jt = D - 1.1
    flashes = [2.4, 6.3]

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", inv=True, scale=1.35, y=900)
        lift = 1 - ss(t, 0.2, 1.8)
        fl = max([0.0] + [max(0, 1 - abs(t - ft) / 0.12) for ft in flashes])
        sh_k = ss(t, t2 - 0.8, t2 + 0.2)
        fx = 120 + 420 * ss(t, t2, t3 + 0.6)

        def shadow(lay, t_):
            if sh_k <= 0:
                return lay
            return put_mohini(lay, 300 + 0.4 * fx, 1520, 0.98, t_, pose="stand", baby=False, eyes=0, alpha=sh_k, reach=0.6 * ss(t_, t2 - 0.3, t2 + 0.3))
        fingers = [(fx, 760)] if t > t2 else []
        img = Cu.frame(t, back_light=0.22 + 0.15 * sh_k, shadow=shadow, fingers=fingers, lift=lift * 0.5, flash=fl,
                       front=[lambda im, t_: holding(im, t_, cry=0.0)])
        zk = ss(t, t3, jt)
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.25 * zk, cx=420, cy=900, shake=0.3 if fl > 0.5 else 0.0))
        put_ui(out, "23:55", "3 KM", t, 1.0 - zk, y=UI_Y, danger=True)
        return to_arr(out)
    return f


# ============================================================ PART 2
def curtain_state(Cu, t, fx=540, lift=0.0, behind_gap=None, back=0.37, flash=0.0):
    def shadow(lay, t_):
        return put_mohini(lay, 300 + 0.4 * fx, 1520, 0.98, t_, pose="stand", baby=False, eyes=0, reach=0.6)
    return Cu.frame(t, back_light=back, shadow=shadow, fingers=[(fx, 760)] if lift < 0.1 else [], lift=lift, behind_gap=behind_gap, flash=flash,
                    front=[lambda im, t_: holding(im, t_, cry=0.0)])


def make_recap(D, caps):
    Cu = curtain()
    hdr = series_header("SRI LANKA", "PART 2")

    def f(t):
        img = curtain_state(Cu, t, fx=540 + 40 * math.sin(t * 1.3))
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=420, cy=950))
        put_header(out, hdr, t)
        put_ui(out, "23:55", "3 KM", t, ss(t, 2.0, 2.4), y=640, danger=True)
        return to_arr(out)
    return f


def make_peek(D, caps):
    Cu = curtain()
    t2 = caps[1][1]
    jt = D - 0.8

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", inv=True, scale=1.45, y=900)
        lift = ss(t, 0.4, 2.6)
        face = ss(t, 1.4, 3.8)

        def gp(g, t_):
            if face <= 0:
                return g
            return put_mface(g, 420, -260 + 560 * face, 0.62, t_, mode="whisper" if t_ > t2 - 0.2 else "still", inv=True, aura=0.6)
        img = curtain_state(Cu, t, fx=540, lift=lift, behind_gap=[gp], back=0.3)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.25 * ss(t, t2, jt), cx=420, cy=1200, shake=0.3 if abs(t - t2) < 0.1 else 0.0))
        return to_arr(out)
    return f


def bat(img, x, y, sc, t):
    """A flying fox (fruit bat) silhouette, wings flapping."""
    d = ImageDraw.Draw(img)
    fl = math.sin(t * 22)
    img = glow_on(img, gsp(int(220 * sc), (255, 160, 90)), x, y, 0.35)
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):
        d.polygon([(x, y), (x + sg * 120 * sc, y - 60 * sc * fl), (x + sg * 200 * sc, y + 10 * sc - 40 * sc * fl), (x + sg * 150 * sc, y + 30 * sc), (x + sg * 100 * sc, y + 20 * sc),
                   (x + sg * 60 * sc, y + 40 * sc)], fill=(26, 20, 20, 255))
    d.ellipse([x - 26 * sc, y - 20 * sc, x + 26 * sc, y + 50 * sc], fill=(10, 8, 8, 255))
    d.ellipse([x - 18 * sc, y - 46 * sc, x + 18 * sc, y - 10 * sc], fill=(10, 8, 8, 255))
    for sg in (-1, 1):
        d.ellipse([x + sg * 8 * sc - 3, y - 32 * sc - 3, x + sg * 8 * sc + 3, y - 32 * sc + 3], fill=(255, 90, 40, 255))
    return img


def make_run(D, caps):
    R = road()
    c2, c3 = caps[1][1], caps[2][1]
    heavy = warn("HEAVIER...", size=56)
    batt = 3.2

    def f(t):
        u = 0.74 + 0.18 * (t / D)
        slow = ss(t, c3, D)
        phase = (t * (2.6 - 1.0 * slow)) % 1

        def her(img, t_):
            ug = 0.45 + 0.42 * stop_motion(ss(t_, c2 - 0.5, D - 0.3), 6) + 0.08 * ss(t_, 0, c2)
            ug = min(ug, u - 0.06)
            side = (-0.75 + 0.15 * math.sin(t_ * 0.9)) * (1 - 0.8 * ss(t_, c3, D))
            x, y, s = R.at(ug, side)
            return put_mohini(img, x, y - 140 * s, s * 0.62, t_, pose="fly", baby=False, aura=0.7, eyes=1.0, hair_over=0.3)

        def him(img, t_):
            x, y, s = R.at(u, 0.15)
            return put_kasun(img, x, y + (6 * math.sin(t_ * 30) if slow > 0.3 else 0), s * 1.0, "run", phase=phase, bundle=True, gasp=0.6, wet=1.0)

        def front(img, t_):
            if batt < t_ < batt + 0.7:                     # false scare: a flying fox swoops across
                k = (t_ - batt) / 0.7
                return bat(img, -250 + 1600 * k, 640 - 260 * k + 300 * k * k, 2.3, t_)
            return img
        img = R.frame(t, mid=[her, him], front=[front], rain=0.5, amb=0.95, dawn=0.12 * t / D)
        x, y, s = R.at(u, 0.15)
        bf = 0.15 if abs(t - batt - 0.3) < 0.05 else 0.0
        out = to_img(finish(img, t, VIG_H, push=1.25 + 0.1 * t / D, cx=x - 60, cy=y - 560 * s, shake=0.5 if abs(t - batt - 0.3) < 0.18 else 0.15 * slow, flash=bf))
        k = ss(t, c3 + 0.3, c3 + 0.6)
        out.alpha_composite(with_alpha(heavy, k), (int(W / 2 - heavy.width / 2), 1130))
        put_ui(out, clock(4, 26, 4, 29, t / D), "900 M" if t < c2 else ("400 M" if t < c3 else "100 M"), t, 1.0, y=UI_Y, danger=True, label="TEMPLE")
        return to_arr(out)
    return f


def make_temple(D, caps):
    Tp = temple()
    c2, c3 = caps[1][1], caps[2][1]
    pull = c2 + 1.8
    melt = c3 - 0.1

    def f(t):
        def her(img, t_):
            arr_ = ss(t_, 0.6, c2)
            gone = ss(t_, melt, melt + 1.6)
            if gone >= 1:
                return img
            x, y = 540, 1080 + 40 * arr_
            s = 0.3 + 0.12 * arr_
            hb = ss(t_, pull + 0.4, pull + 0.6) > 0
            img = put_mohini(img, x, y, s, t_, pose="float" if arr_ < 1 else "stand", baby=hb, aura=0.6 * (1 - gone), eyes=1 - gone,
                             alpha=(1 - gone), blur=int(18 * gone), hair_over=0.3)
            if gone > 0:
                img = mist(img, x, y - 300 * s, t_, gone * (1 - gone) * 2, dirx=0.2, diry=-1, length=300, seed=4, col=(250, 236, 236))
            return img

        def him(img, t_):
            a_ = ss(t_, 0, c2 - 0.3)
            hold = t_ < pull
            x, y = 540 - 270 * a_, 1150 + 480 * a_
            img = put_kasun(img, x, y, 0.36 + 0.5 * a_, "run" if a_ < 1 else "stand", phase=(t_ * 2.4) % 1, bundle=hold, gasp=0.8 if not hold else 0.5, wet=1.0)
            if pull <= t_ < pull + 0.5:                    # the bundle is pulled from his arms back to her
                k = (t_ - pull) / 0.5
                bx0, by0 = x + 10, y - 640 * (0.36 + 0.5 * a_) * 0.95
                bx1, by1 = 560, 1080 - 380 * 0.42
                img = put_bundle(img, bx0 + (bx1 - bx0) * k, by0 + (by1 - by0) * k, 0.6 - 0.3 * k, t_)
            return img
        light = 0.75 + 0.25 * ss(t, c3, D)
        img = Tp.frame(t, mid=[her], front=[him], light=light, mist_k=0.4 + 0.4 * ss(t, melt, D), chant=ss(t, 0.2, 1.0))
        hit = abs(t - pull) < 0.12
        zk = ss(t, c2 - 0.5, c2 + 0.5) * (1 - ss(t, c3 + 1.0, D))
        out = to_img(finish(img, t, VIG, push=1.04 + 0.4 * zk, cx=540, cy=1000, shake=0.8 if hit else 0.0, flash=0.4 if hit else 0.0, flash_col=(255, 240, 220)))
        put_ui(out, "04:30", "0 M", t, 1.0 - ss(t, c3, c3 + 0.5), y=UI_Y, label="TEMPLE")
        return to_arr(out)
    return f


def make_twist(D, caps):
    Hs = house()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.9
    tag = pill("THAT MORNING", font(INTER_M, 34), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=66)
    fever = warn("FEVER 40°C", size=48)
    bg = {}

    def yard(o, t_):
        d = ImageDraw.Draw(o)
        d.rectangle([0, 600, o.width, o.height], fill=(170, 150, 110, 255))
        d.rectangle([250, 40, 290, 620], fill=(90, 70, 50, 255))
        k = ss(t_, c3 - 0.6, c3 + 0.3)
        inside = [lambda l, tt: put_mohini(l, 330, 860, 0.5, tt, pose="stand", aura=0.6 * k, eyes=k, hair_over=0.3, alpha=0.3 + 0.7 * k)] if t_ > c2 + 0.5 else []
        return put_tuktuk(o, 150, 720, 0.44, t_, light=0, inside=inside)

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="smile", scale=1.45, y=900, tilt=-6)
        key = int(t * 12)
        if key not in bg:
            def people(img, t_):
                s_, fx, fy = aachchi()
                return put_sprite(img, s_, 600, 1580, fx, fy)

            def kas(img, t_):
                return put_kasun(img, 330, 1840, 0.95, "stand", look=0.0, gasp=0.2, dark=0.15)
            img = Hs.frame(t, behind=[people], front=[table, kas], outside_door=[yard], warm=0.6, morning=1.0, open_=1.0, lamp=0.0)
            bg.clear(); bg[key] = img
        img = bg[key]
        dx0, dy0, dx1, dy1 = Hs.door
        pan = ss(t, c2 - 0.2, c2 + 1.2)
        zk = ss(t, c3 - 0.2, jt)
        cx = 480 + ((dx0 + dx1) / 2 - 480) * pan
        cy = 1050 + ((dy0 + dy1) / 2 + 60 - 1050) * pan
        out = to_img(finish(img, t, VIG_H, push=1.08 + 0.3 * pan + 1.4 * zk, cx=cx - 60 * zk, cy=cy + 40 * zk))
        out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.4, 2.8))), (int(W / 2 - tag.width / 2), 330))
        out.alpha_composite(with_alpha(fever, ss(t, 2.6, 3.0) * (1 - ss(t, c2, c2 + 0.3))), (int(W / 2 - fever.width / 2), 1130))
        return to_arr(out)
    return f


def make_explain(D, caps):
    R = road()
    title = text_img("MOHINI", font(LORA, 130, "Bold"), fill=(250, 244, 232, 255), glow=(200, 60, 30, 230), pad=20)
    sub = text_img("Sri Lanka's woman in white", font(INTER_SB, 40), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 36)
    c1, c2 = (40, 30, 20, 235), (110, 20, 24, 235)
    chips = [pill("A spirit of Sri Lankan folklore", pf, fill=c1, h=78),
             pill("A white sari, long loose hair", pf, fill=c1, h=78),
             pill("A baby in her arms, at night", pf, fill=c1, h=78),
             pill("\"Hold my baby while I fix my sari...\"", pf, fill=c2, outline=(255, 120, 90, 255), h=78),
             pill("Then she vanishes with the baby", pf, fill=c1, h=78),
             pill("...and the man falls sick with fever", pf, fill=c2, outline=(255, 120, 90, 255), h=78),
             pill("1925 account: her victims were cartmen", pf, fill=c1, h=78),
             pill("Her name: Mohini, the enchantress of Hindu myth", pf, fill=c1, h=78)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a0 + 0.6, a0 + 2.4, a0 + 4.0, a1 + 0.3, a1 + 3.4, a1 + 4.8, a2 + 0.4, a2 + 3.4]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            def her(img, t_):
                x, y, s = R.at(0.7, 0.05)
                return put_mohini(img, x, y, s * 0.62, t_, pose="float", aura=0.5)
            img = R.frame(t, mid=[her], rain=0.4)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.15 + 0.04 * t / D, cx=560, cy=1050) * 0.42
        out = to_img(bg[key])
        fw = flag_wave(t, 190)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 50))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 175))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 340))
        chips_at(out, chips, ts, t, 430, 90)
        return to_arr(out)
    return f


def make_outro(D, caps):
    R, C = road(), cab()
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("held the baby?", font(LORA, 104, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Hold the baby", (110, 30, 30, 235)), ("Drive past", (40, 40, 60, 235)), ("Run to the temple", (120, 80, 20, 235)), ("HIDE", (30, 60, 50, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            ahead = R.frame(t, bridge=0.8, head=1.0, amb=0.42, post=False, mid=[bridge_ghost(R, 0.8, t, pose="stand", aura=0.4)])
            img = C.frame(t, ahead, mirror_on=False)
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.2, cx=540, cy=1000) * 0.45
        out = to_img(bg[key])
        fw = flag_wave(t, 190)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 120))
        out.alpha_composite(with_alpha(q, ss(t, 0, 0.6)), (int(W / 2 - q.width / 2), 300))
        out.alpha_composite(with_alpha(q2, ss(t, 0.2, 0.8)), (int(W / 2 - q2.width / 2), 420))
        yy, k = 620, 0
        for row in (chips[:2], chips[2:]):
            tot = sum(c.width for c in row) + 24
            x = W / 2 - tot / 2
            for c in row:
                tt = 0.5 + 0.2 * k
                out.alpha_composite(with_alpha(c, ss(t, tt, tt + 0.4)), (int(x), int(yy + 12 * (1 - ss(t, tt, tt + 0.4)))))
                x += c.width + 24; k += 1
            yy += 120
        out.alpha_composite(with_alpha(cm, ss(t, caps[1][1], caps[1][1] + 0.4) * (0.85 + 0.15 * math.sin(t * 6))), (int(W / 2 - cm.width / 2), 1000))
        out.alpha_composite(with_alpha(fol, ss(t, caps[1][1] + 0.4, caps[1][1] + 0.9)), (int(W / 2 - fol.width / 2), 1100))
        return to_arr(out) * (1 - ease((t - (D - 0.6)) / 0.6))
    return f
