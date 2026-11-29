"""Ep21 Japan / Yuki-onna - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep21 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
COLD = (4, 6, 12)


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, mode="scream", inv=False, scale=1.3, y=880, tilt=0.0, x=540, bg=COLD, breath=1.0):
    img = yface_full(t, jt, mode=mode, inv=inv, scale=scale, y=y, bg=bg, tilt=tilt, x=x, breath=breath)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(220, 240, 255))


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


def put_bag(img, frost=0.0, x=250, y=1272, sc=1.0):
    spr, fx, fy = daichi_bag(frost)
    return put_sprite(img, sc_spr(spr, sc), x, y, 0, spr.height * sc)


# ============================================================ PART 1
def make_hook(D, caps):
    C = clearing()
    hdr = series_header("JAPAN", "PART 1")
    c2 = caps[1][1]
    jt = D - 0.7
    steps = [(0.0, 0.5), (2.6, 0.62), (4.6, 0.72)]
    nofp = warn("NO FOOTPRINTS", size=56)

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.35, tilt=-6, x=560)
        u = [v for tt, v in steps if t >= tt][-1]
        glit = any(abs(t - tt) < 0.07 for tt, _ in steps[1:])
        turn = ss(t, c2 + 1.3, jt - 0.1)

        def her(img, t_):
            x, y, s = C.at(u, 0.15)
            return put_yuki(img, x, y + 10, s * 0.78, t_, pose="float", tilt=-8 * turn, aura=0.4 + 0.4 * turn, eyes=0.4 + 0.6 * turn,
                            hair_over=0.6 - 0.4 * turn, alpha=0.4 if glit else 1.0)
        img = C.frame(t, mid=[her])
        x, y, s = C.at(u, 0.15)
        down = ss(t, c2 - 0.2, c2 + 0.8) * (1 - ss(t, c2 + 1.4, jt))
        zk = ss(t, c2 + 1.5, jt)
        cy = 1000 + (y - 1000) * down * 0.8 + (y - 560 * s * 0.78 - 1000) * zk
        a = finish(img, t, VIG_H, push=1.08 + 0.06 * t / D + 0.7 * down + 1.3 * zk, cx=x, cy=cy,
                   shake=0.5 if glit else 0.0, flash=0.25 if glit else 0.0, flash_col=(200, 230, 255))
        out = to_img(a)
        k = ss(t, c2 + 0.2, c2 + 0.5) * (1 - ss(t, c2 + 1.6, c2 + 1.9))
        out.alpha_composite(with_alpha(nofp, k), (int(W / 2 - nofp.width / 2), 1120))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    M = mountains()
    t2, t3 = caps[1][1], caps[2][1]

    def f(t):
        u = t / D

        def hikers(img, t_):
            img = put_sora(img, 300 + 120 * u, 1420 + 120 * u, 0.36 + 0.14 * u, pose="walk", phase=(t_ * 1.6) % 1, jacket=DJACKET, lamp=1.0, dark=0.15)
            return put_sora(img, 420 + 140 * u, 1470 + 130 * u, 0.4 + 0.15 * u, pose="walk", phase=(t_ * 1.6 + .5) % 1, lamp=1.0, look=-0.3, dark=0.1)

        def watcher(img, t_):                          # the viewer sees her first: between the trees on the right
            k = ss(t_, t3 + 0.5, t3 + 1.2)
            if k <= 0:
                return img
            return put_yuki(img, 960, 1250, 0.2, t_, pose="float", alpha=k, aura=0.5, eyes=k)
        img = M.frame(t, mid=[watcher, hikers], storm=1.0, hut_light=ss(t, t3 - 0.5, t3))
        zk = ss(t, t3 + 1.0, D)
        out = to_img(finish(img, t, VIG_H, push=1.06 + 0.05 * u + 1.1 * zk, cx=420 + (960 - 420) * zk, cy=1300 + (1090 - 1300) * zk))
        put_ui(out, clock(16, 40, 16, 52, u), "1.2 KM" if t < t3 else "300 M", t, ss(t, t2 - 0.2, t2 + 0.3), y=UI_Y)
        return to_arr(out)
    return f


def make_rule(D, caps):
    R = room()
    f1 = font(INTER_SB, 40)
    oc, fc = (150, 200, 240, 255), (20, 36, 60, 230)
    chips = [pill("GRANDMA'S RULES", f1, outline=oc, fill=fc, color=(220, 236, 255, 255), h=84),
             pill("HER BREATH FREEZES YOU", f1, outline=oc, fill=fc, color=(255, 240, 220, 255), h=88),
             pill("1. NEVER LET HER IN", f1, outline=oc, fill=fc, color=(255, 240, 220, 255), h=88),
             pill("2. KEEP THE FIRE BURNING", f1, outline=oc, fill=fc, color=(255, 240, 220, 255), h=88),
             pill("3. IF SHE SPARES YOU... NEVER TELL", f1, outline=(255, 120, 90, 255), fill=(120, 20, 20, 235), color=(255, 240, 220, 255), h=88)]
    c2, c3 = caps[1][1], caps[2][1]
    ts = [0.4, c2 + 3.0, c3 + 0.3, c3 + 1.5, c3 + 2.7]
    tag = pill("WINTER, YEARS AGO", font(INTER_M, 32), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=64)
    bg = {}

    def f(t):
        key = int(t * 10)
        if key not in bg:
            def gm(img, t_):
                s_, fx, fy = grandma()
                return put_sprite(img, s_, 440, 1270, fx, fy)

            def win(img, t_):                           # a white figure in the snow outside the window
                k = ss(t, c2 + 0.6, c2 + 1.4) * (1 - ss(t, c3 + 0.5, c3 + 1.2))
                if k <= 0:
                    return img
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                lay = put_yuki(lay, 990, 900, 0.22, t_, pose="float", alpha=k, aura=0.4)
                x0, y0, x1, y1 = R.win
                m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)
                a = np.asarray(lay).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(m) / 255).astype(np.uint8)
                img.alpha_composite(Image.fromarray(a, "RGBA"))
                return img
            img = R.frame(t, behind=[win, gm])
            img = sepia(img, 0.5)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.05 * t / D, cx=560, cy=800)
        out = to_img(bg[key])
        out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.0, 2.4))), (int(W / 2 - tag.width / 2), 760))
        chips_at(out, chips, ts, t, 220, 102)
        return to_arr(out)
    return f


def make_hut(D, caps):
    Hh = hut()
    t2, t3 = caps[1][1], caps[2][1]

    def f(t):
        wood = int(round(10 - 8 * ss(t, t2, t3 + 0.5)))
        fire = 1.0 - 0.45 * ss(t, t2, D)

        def sleeper(img, t_):
            return put_bag(img)

        def him(img, t_):
            return put_sora(img, 640, 1730, 0.8, pose="sit", look=-0.4 if t_ < t3 + 1.6 else 0.0, gasp=0.0)

        def win(o, t_):
            k = ss(t_, t3 + 0.3, t3 + 1.1)
            if k <= 0:
                return o
            return put_yuki(o, 200, 300, 0.17, t_, pose="float", alpha=k, aura=0.6, eyes=k)
        img = Hh.frame(t, people=[sleeper], front=[him], fire=fire, wood=wood, window=[win], lamp=1.0)
        zk = ss(t, t3 + 0.8, D)
        x0, y0, x1, y1 = Hh.win
        out = to_img(finish(img, t, VIG_H, push=1.08 + 0.05 * t / D + 1.2 * zk, cx=600 + ((x0 + x1) / 2 - 600) * zk, cy=1150 + ((y0 + y1) / 2 - 1150) * zk))
        put_ui(out, clock(23, 40, 1, 50, ss(t, t2, D)), fire, t, 1.0, y=UI_Y)
        return to_arr(out)
    return f


def make_knock(D, caps):
    Hh = hut()
    t2, t3 = caps[1][1], caps[2][1]
    knocks = [0.35, 0.7, 1.05, 1.9, 2.15]
    fall = t3 - 0.5                                       # false scare: snow slides off the roof past the window
    nofp = warn("NO FOOTPRINTS", size=50)

    def f(t):
        hit = any(0 <= t - k < 0.1 for k in knocks)

        def him(img, t_):
            return put_sora(img, 740, 1700, 0.85, pose="stand", look=-0.5, gasp=0.3 + 0.5 * ss(t_, t3, t3 + 0.4))

        def win(o, t_):
            if t_ > fall:
                u = (t_ - fall) / 0.45
                if u < 1:
                    d = ImageDraw.Draw(o)
                    y = -80 + 460 * u
                    d.ellipse([40, y - 60, 280, y + 60], fill=(220, 228, 240, 255))
            k = ss(t_, t3 + 0.1, t3 + 0.6)
            if k > 0:
                o = put_yuki(o, 230, 420, 0.3, t_, pose="float", alpha=k, aura=0.6, eyes=k, hair_over=0.5)
            return o
        img = Hh.frame(t, people=[lambda im, t_: put_bag(im)], front=[him], fire=0.55, wood=2, window=[win], lamp=0.95 + 0.15 * math.sin(t * 23) * ss(t, t2, t2 + 0.3),
                       frost=0.4 * ss(t, t2, t3), leak=0.5 + 0.5 * ss(t, 0.3, t2) + (0.6 if hit else 0.0))
        win_k = ss(t, t3 - 0.3, t3 + 0.6)
        x0, y0, x1, y1 = Hh.win
        dx0, dy0, dx1, dy1 = Hh.door
        cx = (dx0 + dx1) / 2 + ((x0 + x1) / 2 - (dx0 + dx1) / 2) * win_k
        cy = 1000 + ((y0 + y1) / 2 + 60 - 1000) * win_k
        fhit = 0 <= t - fall < 0.12
        out = to_img(finish(img, t, VIG_H, push=1.45 + 0.08 * t / D + 0.8 * win_k, cx=cx, cy=cy, shake=0.5 if hit else (0.7 if fhit else 0.0)))
        k = ss(t, t3 + 1.6, t3 + 1.9)
        out.alpha_composite(with_alpha(nofp, k), (int(W / 2 - nofp.width / 2), 1120))
        put_ui(out, "02:00", 0.4, t, 1.0, y=UI_Y)
        return to_arr(out)
    return f


def make_mistake(D, caps):
    Hh = hut()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.6
    op = 2.7

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.4, tilt=8, x=520)
        door = ss(t, op, op + 0.5)
        fire = 0.4 * (1 - ss(t, c2 + 0.1, c2 + 0.8))
        if c2 < t < c2 + 0.8 and int(t * 20) % 3 == 0:
            fire = 0.4
        lamp = 0.9 * (1 - ss(t, c2 + 0.3, c2 + 1.0))
        bk = ss(t, c3 + 0.2, c3 + 2.0)

        def daichi(img, t_, dark=0.0):
            walk = ss(t_, 0.6, op)
            if t_ < 0.6:
                return img
            x = 260 + (440 - 260) * walk
            fr = ss(t_, c3 + 0.6, jt - 0.2)
            return put_sora(img, x, 1440, 0.62, pose="walk" if walk < 1 else "stand", phase=(t_ * 1.5) % 1, jacket=DJACKET, beanie=False,
                            gasp=0.6 * ss(t_, op + 0.4, op + 0.9), frost=fr, dark=dark)

        def her(img, t_):
            if door <= 0.05:
                return img
            return put_yuki(img, 600, 1300, 0.56, t_, pose="stand", tilt=-14 * bk, aura=0.7, eyes=1.0, hair_over=0.5, alpha=min(1, door * 1.3),
                            mode="breath" if bk > 0.3 else "still", breath=bk, flip=True)

        def bag(img, t_):
            return put_bag(img) if t_ < 0.6 else img

        def him(img, t_, dark=0.0):
            return put_sora(img, 860, 1760, 0.85, pose="stand", look=-0.6, gasp=0.4 + 0.5 * ss(t_, op, op + 0.4), dark=dark)

        def him_lit(img, t_):
            return him(img, t_) if door <= 0.05 else img
        def daichi_lit(img, t_):
            return daichi(img, t_) if door <= 0.05 else img

        def post(img, t_):
            if door <= 0.05:
                return img
            img = her(img, t_)
            img = daichi(img, t_, dark=0.5)
            return him(img, t_, dark=0.55)
        img = Hh.frame(t, people=[bag, daichi_lit], front=[him_lit], post=[post], fire=fire, door=door, wood=2, lamp=lamp, frost=0.6 * ss(t, c2, jt),
                       cold=max(1 - fire, 0.6 * door))
        zk = ss(t, c3, jt)
        out = to_img(finish(img, t, VIG_H, push=1.12 + 0.6 * zk, cx=560, cy=1050 - 100 * zk, shake=0.4 if abs(t - op) < 0.15 else 0.0))
        put_ui(out, "02:01", fire, t, 1.0, y=UI_Y, danger=fire < 0.2)
        return to_arr(out)
    return f


def make_cliff(D, caps):
    U = under()
    t2, t3 = caps[1][1], caps[2][1]
    jt = D - 1.1
    hold = warn("DON'T BREATHE", size=46)

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", inv=True, scale=1.35, y=900, breath=0.0)
        come = ss(t, t2 - 0.2, t2 + 2.2)
        u = 0.2 + 0.72 * stop_motion(come, 5)

        def feet(img, t_):
            if come <= 0:
                return img
            x, y, s = U.at(u, 0.05)
            return bare_feet(img, x, y, s * 1.05, t_, alpha=ss(t_, t2 - 0.2, t2 + 0.2))

        def mybreath(img, t_):
            k = 0.7 * (1 - ss(t_, 1.0, 1.6))
            return mist(img, 540, 1900, t_, k, dirx=0.0, diry=-1.0, length=500, seed=5) if k > 0 else img
        img = U.frame(t, floor=[feet], edge=[mybreath], frost=0.15 + 0.5 * ss(t, 0, jt), embers=0.2)
        zk = ss(t, t3, jt)
        hit = come > 0 and abs(t - (t2 + 2.2)) < 0.1
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.2 * zk, cx=540, cy=1250, shake=0.4 if hit else 0.0))
        out.alpha_composite(with_alpha(hold, ss(t, 1.4, 1.8) * (1 - ss(t, t2 + 1.0, t2 + 1.4))), (int(W / 2 - hold.width / 2), 380))
        put_ui(out, "02:02", 0.0, t, 1.0, y=UI_Y, danger=True)
        return to_arr(out)
    return f


# ============================================================ PART 2
def feet_front(img, t, U, alpha=1.0, u=0.92):
    x, y, s = U.at(u, 0.05)
    return bare_feet(img, x, y, s * 1.05, t, alpha=alpha)


def make_recap(D, caps):
    U = under()
    hdr = series_header("JAPAN", "PART 2")

    def f(t):
        img = U.frame(t, floor=[lambda im, t_: feet_front(im, t_, U)], frost=0.65, embers=0.2)
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=540, cy=1150))
        put_header(out, hdr, t)
        put_ui(out, "02:02", 0.0, t, ss(t, 2.0, 2.4), y=640, danger=True)
        return to_arr(out)
    return f


def glove(img, x, y, sc, frost=0.0):
    d = ImageDraw.Draw(img)
    col = tuple(int(c * (1 - frost) + 225 * frost) for c in (34, 34, 40))
    d.rounded_rectangle([x - 70 * sc, y - 40 * sc, x + 90 * sc, y + 200 * sc], int(40 * sc), fill=col + (255,), outline=(10, 10, 12, 255), width=4)
    for k in range(4):
        d.rounded_rectangle([x - 60 * sc + k * 38 * sc, y - 110 * sc, x - 30 * sc + k * 38 * sc, y], int(14 * sc), fill=col + (255,), outline=(10, 10, 12, 255), width=3)
    return img


def make_peek(D, caps):
    U = under()
    t2 = caps[1][1]
    jt = D - 0.8

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", tilt=90, scale=1.45, y=900)
        face = ss(t, t2 - 0.1, t2 + 1.4)
        fr = ss(t, 0.3, t2)

        def floor(img, t_):
            img = feet_front(img, t_, U, alpha=1 - face)
            if face > 0:
                img = put_yface(img, 560, 560 + 420 * face, 0.85, t_, mode="still", tilt=90, aura=0.5, alpha=min(1, face * 2))
            return img

        def edge(img, t_):
            img = glove(img, 300, 1780, 1.8, frost=0.8 * fr)
            if fr > 0:
                img = frost_edges(img, 0.3 + 0.5 * fr, seed=11, box=(0, 1500, W, H))
            return img
        img = U.frame(t, floor=[floor], edge=[edge], frost=0.65 + 0.35 * fr, embers=0.1)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.15 * face, cx=540, cy=1050, shake=0.3 if abs(t - t2) < 0.1 else 0.0))
        put_ui(out, "02:03", 0.0, t, 1.0 - face, y=UI_Y, danger=True)
        return to_arr(out)
    return f


def make_spare(D, caps):
    c2, c3 = caps[1][1], caps[2][1]
    never = warn("NEVER TELL", size=60)
    rr = np.random.default_rng(31)
    burst = [(rr.uniform(0, 6.28), rr.uniform(300, 1500), rr.uniform(4, 16)) for _ in range(160)]

    def f(t):
        gone = ss(t, c3 - 0.1, c3 + 0.6)
        img = Image.new("RGBA", (W, H), (6, 8, 16, 255))
        a = to_arr(img); add_glow(a, gsp(700, (90, 120, 180)), 540, 900, 0.5); img = to_img(a)
        if gone < 1:
            fx = put_yface(Image.new("RGBA", (W, H), (0, 0, 0, 0)), 540, 900 + 30 * math.sin(t * 0.8), 1.25 + 0.06 * t / D, t, mode="whisper" if t < c3 else "scream",
                           aura=0.6, eyes=0.6 + 0.4 * ss(t, c2, c2 + 0.5), breath=0.6)
            if gone > 0:
                fx = fx.filter(ImageFilter.GaussianBlur(30 * gone))
                fx = with_alpha(fx, 1 - gone)
            img.alpha_composite(fx)
        if gone > 0:                                     # she bursts into a gust of snow
            d = ImageDraw.Draw(img)
            tt = t - (c3 - 0.1)
            for ang, sp, r in burst:
                rad = sp * tt
                x, y = 540 + math.cos(ang) * rad + 300 * tt, 900 + math.sin(ang) * rad
                al = int(255 * max(0, 1 - tt / 2.2))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 242, 255, al))
            snowfall(img, t, 300, seed=33, wind=2.0, speed=1.8, k=gone * (1 - ss(t, c3 + 1.5, D)))
            gust(img, t, 0.6 * gone * (1 - ss(t, c3 + 1.0, D)), 0, H, speed=500, col=(220, 232, 250))
        hit = abs(t - c3) < 0.1
        out = to_img(finish(img, t, VIG_H, push=1.02 + 0.03 * t / D, cx=540, cy=900, shake=0.8 if hit else 0.0, flash=0.6 if hit else 0.0, flash_col=(230, 240, 255)))
        out.alpha_composite(with_alpha(never, ss(t, c2 + 0.3, c2 + 0.6) * (1 - ss(t, c3 - 0.2, c3))), (int(W / 2 - never.width / 2), 300))
        return to_arr(out)
    return f


def make_dawn(D, caps):
    Hh = hut()
    M = mountains()
    c2, c3 = caps[1][1], caps[2][1]

    def f(t):
        if t < c2 - 0.15:                                # Sora keeps the fire alive (feeding it the last of everything)
            def him(img, t_):
                return put_sora(img, 700, 1730, 0.8, pose="sit", look=0.0)
            img = Hh.frame(t, people=[lambda im, t_: put_bag(im, frost=0.8)], front=[him], fire=0.8 + 0.2 * math.sin(t * 3), wood=1, lamp=0.0, frost=0.4,
                           storm=0.6, dawn=0.3 * ss(t, 0, c2), cold=0.4)
            out = to_img(finish(img, t, VIG_H, push=1.15 + 0.05 * t / D, cx=760, cy=1300))
            put_ui(out, clock(3, 0, 6, 30, t / c2), 0.8, t, 1.0, y=UI_Y)
            return to_arr(out)
        if t < c3 - 0.15:                                # sunrise: the rescue team in orange on the slope
            u = (t - c2) / (c3 - c2)

            def team(img, t_):
                for i in range(3):
                    img = put_sora(img, 200 + i * 120 + 160 * u, 1500 - i * 40 + 30 * u, 0.42 - i * 0.04, pose="walk", phase=(t_ * 1.4 + i * .3) % 1,
                                   jacket=(230, 110, 30), lamp=0.6)
                return img
            img = M.frame(t, mid=[team], dawn=1.0, storm=0.1, hut_light=0.4, smoke=1.0)
            out = to_img(finish(img, t, VIG, push=1.05 + 0.08 * u, cx=600, cy=1250))
            put_ui(out, "06:41", 0.6, t, 1.0, y=UI_Y)
            return to_arr(out)
        # Daichi in his bag, frozen white - but a little breath of mist: alive
        tt = t - c3
        img = Hh.frame(t, fire=0.5, wood=0, lamp=0.0, frost=0.5, storm=0.2, dawn=1.0, cold=0.5,
                       post=[lambda im, t_: put_bag(im, frost=0.75, x=-100, y=1800, sc=1.7)])
        img = mist(img, 800, 1630, t, 0.5 + 0.4 * math.sin(tt * 2.2) ** 2, dirx=0.4, diry=-1.0, length=200, seed=8)
        out = to_img(finish(img, t, VIG, push=1.15 + 0.08 * tt / 3, cx=560, cy=1400))
        return to_arr(out)
    return f


def make_twist(D, caps):
    R = room()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 1.0
    tag = pill("YEARS LATER", font(INTER_M, 34), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=66)
    bg = {}

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.45, y=900, tilt=-6)
        if t < c3 - 0.1:
            key = int(t * 10)
            if key not in bg:
                def couple(img, t_):
                    img = put_yuki(img, 720, 1900, 0.72, t_, pose="stand", warm=True, hair_over=0.0, mode="closed" if t_ > c2 + 1.5 else "still")
                    return put_sora(img, 330, 1820, 0.95, pose="stand", beanie=False, jacket=(40, 52, 80), look=0.6)
                img = R.frame(t, behind=[couple], warm=1.0 - 0.3 * ss(t, c2 + 1.0, c3))
                bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.08 * t / c3, cx=560, cy=1000)
            out = to_img(bg[key])
            out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.4, 2.8))), (int(W / 2 - tag.width / 2), 330))
            return to_arr(out)
        tt = t - c3
        x = ss(t, c3 + 1.2, c3 + 2.2)                    # the warm smile turns cold
        img = R.frame(t, warm=1.0 - 0.7 * x)
        img = img.filter(ImageFilter.GaussianBlur(10))
        img = to_img(to_arr(img) * np.array([1 - 0.4 * x, 1 - 0.25 * x, 1 + 0.1 * x], np.float32))
        if x < 1:
            img = put_yface(img, 540, 900, 1.15 + 0.05 * tt, t, mode="soft", warm=True, aura=0.0, alpha=1 - x)
        if x > 0:
            img = put_yface(img, 540, 900, 1.15 + 0.05 * tt, t, mode="smile", warm=False, aura=0.6 * x, alpha=x, breath=0.5 * x)
            img = frost_edges(img, x, seed=21)
        out = to_img(finish(img, t, VIG_H, push=1.02, cx=540, cy=900, shake=0.2 if abs(t - c3 - 1.4) < 0.1 else 0.0))
        return to_arr(out)
    return f


def make_explain(D, caps):
    C = clearing()
    title = text_img("YUKI-ONNA", font(LORA, 120, "Bold"), fill=(225, 240, 255, 255), glow=(60, 120, 200, 230), pad=20)
    sub = text_img("Japan's snow woman", font(INTER_SB, 40), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 36)
    c1, c2 = (20, 36, 64, 235), (110, 20, 24, 235)
    chips = [pill("A yokai of Japanese folklore", pf, fill=c1, h=78),
             pill("Seen on snowy nights in the mountains", pf, fill=c1, h=78),
             pill("Tall, pale, long black hair, white kimono", pf, fill=c1, h=78),
             pill("Her icy breath freezes travelers", pf, fill=c2, outline=(255, 120, 90, 255), h=78),
             pill("She floats... and leaves no footprints", pf, fill=c1, h=78),
             pill("Lafcadio Hearn, Kwaidan (1904):", pf, fill=c1, h=78),
             pill("she spares a young man - if he never tells", pf, fill=c2, outline=(255, 120, 90, 255), h=78)]
    ts = [caps[0][1] + 0.6, caps[0][1] + 2.4, caps[0][1] + 4.2, caps[1][1] + 0.3, caps[1][1] + 3.4, caps[2][1] + 0.4, caps[2][1] + 3.6]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            def her(img, t_):
                x, y, s = C.at(0.6, 0.15)
                return put_yuki(img, x, y + 10, s * 0.78, t_, pose="float", aura=0.5)
            img = C.frame(t, mid=[her])
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.15 + 0.04 * t / D, cx=560, cy=1050) * 0.42
        out = to_img(bg[key])
        fw = flag_wave(t, 190)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 50))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 190))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 345))
        chips_at(out, chips, ts, t, 440, 92)
        return to_arr(out)
    return f


def make_outro(D, caps):
    Hh = hut()
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("kept the secret?", font(LORA, 100, "Bold"), fill=(180, 225, 255, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Keep the secret", (20, 40, 80, 235)), ("Open the door", (110, 30, 30, 235)), ("Feed the fire", (120, 70, 20, 235)), ("RUN!", (160, 40, 20, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            def win(o, t_):
                return put_yuki(o, 200, 330, 0.2, t_, pose="float", aura=0.6)
            img = Hh.frame(t, people=[lambda im, t_: put_bag(im)], fire=0.7, wood=3, window=[win], lamp=0.6)
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.4, cx=300, cy=700) * 0.5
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
