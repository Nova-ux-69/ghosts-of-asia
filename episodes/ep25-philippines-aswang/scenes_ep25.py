"""Ep25 Philippines / Aswang - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep25 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (5, 3, 3)


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, kind="aswang", scale=1.3, y=880, tilt=0.0, x=540, bg=DARK):
    img = bface_full(t, jt, kind=kind, scale=scale, y=y, bg=bg, tilt=tilt, x=x)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(255, 220, 200))


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def mins(m):
    return f"{max(0, int(m))} MIN"


def birds(img, t, t0, n=9, x0=820, y0=900):
    """A flock of small black birds bursting out of the cane tassels (the false scare)."""
    if t < t0 or t > t0 + 1.6:
        return img
    d = ImageDraw.Draw(img)
    u = t - t0
    for i in range(n):
        x = x0 + (i - n / 2) * 30 + u * (180 + 40 * math.sin(i * 3)) * (1 if i % 2 else -0.6)
        y = y0 - u * (500 + 60 * (i % 3)) + 20 * math.sin(i)
        f = math.sin(t * 40 + i) * 14
        d.line([(x - 22, y - f), (x, y), (x + 22, y - f)], fill=(8, 6, 6, 255), width=6)
    return img


def salt_burst(img, t, t0, x0=420, y0=1500, x1=640, y1=900):
    if t < t0 or t > t0 + 0.9:
        return img
    d = ImageDraw.Draw(img)
    u = (t - t0) / 0.9
    r = np.random.default_rng(5)
    for i in range(140):
        v = min(1.0, u * r.uniform(0.8, 1.6))
        x = x0 + (x1 - x0) * v + r.normal(0, 90) * v
        y = y0 + (y1 - y0) * v + r.normal(0, 70) * v - 120 * math.sin(v * math.pi)
        s = r.uniform(3, 8)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(250, 248, 240, int(255 * (1 - u * 0.6))))
    return img


# ============================================================ PART 1
def make_hook(D, caps):
    R = caneroad("store")
    hdr = series_header("PHILIPPINES", "PART 1")
    c2 = caps[1][1]
    jt = D - 0.7
    nb = warn("LOUD = FAR   ·   SOFT = NEAR", size=44)

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="dog", scale=1.3)
        u = t / jt
        near = ss(t, c2 + 0.6, jt - 0.3)

        def mg(img, t_):
            x, y, s_ = R.at(3.4 + 0.6 * u, 0.25)
            return put_migo(img, x, y, s_ * 1.3, "walk", phase=(t_ * 0.8) % 1)

        def dg(img, t_):                                                # the dog: right behind him, closer at every cut
            if t_ < c2 + 0.4:
                return img
            st_ = stop_motion(near, 3)
            z = 9.0 - 4.4 * st_
            x, y, s_ = R.at(z, -0.3 + 0.2 * st_)
            return put_dog(img, x, y, s_ * 1.0, phase=0.0, pose="stand", flip=True, eyes=1.0, aura=0.4)
        img = R.frame(t, mid=[dg, mg], fog_k=0.6)
        glit = abs(t - (c2 + 0.4)) < 0.06
        a = finish(img, t, VIG_H, push=1.25 + 0.2 * u + 0.45 * near, cx=540, cy=1000, shake=0.6 if glit else 0.0, flash=0.25 if glit else 0.0)
        out = to_img(a)
        if t < c2:                                                      # LOUD tik: big, far, echoing
            tiks(out, t, 0.4, n=3, per=0.32, x=540, y=1180, size=1.15, spread=260)
            tiks(out, t, 2.0, n=3, per=0.32, x=540, y=1180, size=1.0, spread=240)
        else:                                                           # then softer... and red
            tiks(out, t, c2 + 0.5, n=3, per=0.4, x=540, y=1180, size=0.6, red=True, spread=200)
            tiks(out, t, c2 + 1.9, n=3, per=0.45, x=540, y=1180, size=0.35, red=True, spread=180)
        k = ss(t, 0.8, 1.2) * (1 - ss(t, jt - 0.5, jt - 0.2))
        out.alpha_composite(with_alpha(nb, k), (int(W / 2 - nb.width / 2), 1010))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    Wk = wake()
    t2, t3 = caps[1][1], caps[2][1]
    lbl = pill("CAPIZ, PHILIPPINES  ·  MIDNIGHT", font(INTER_SB, 38), outline=(220, 200, 170, 255), fill=(20, 14, 14, 220), color=(250, 240, 226, 255), h=84)

    def f(t):
        u = t / D
        zk = ss(t, t2 - 0.3, t3 + 0.6)

        def eyes_(img, t_):                                             # the viewer sees it first: eyes in the dark
            k = ss(t_, t3 + 1.5, t3 + 2.0) * (0.6 + 0.4 * math.sin(t_ * 3))
            if k > 0:
                eye(img, 70, 1640, k, 0.6); eye(img, 104, 1642, k, 0.6)
            return img

        def mg(img, t_):
            return put_migo(img, 880 + 60 * ss(t_, t3 + 1.0, D), 1960, 1.05, "stand", candles=False)
        img = Wk.frame(t, mid=[eyes_], front=[mg], lights=0.85, candles=1, burn=0.75, flicker=0.4)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.03 * u + 0.55 * zk, cx=540 - 180 * zk, cy=1100 - 60 * zk))
        k = ss(t, 0.3, 0.7) * (1 - ss(t, t2 - 0.2, t2 + 0.2))
        out.alpha_composite(with_alpha(lbl, k), (int(W / 2 - lbl.width / 2), 1180))
        put_ui(out, mins(9 - 1 * u), "none", t, ss(t, t3 - 0.2, t3 + 0.3), y=UI_Y, burn=0.75)
        return to_arr(out)
    return f


def rule_eye_icon(sc=1.0):
    im = Image.new("RGBA", (360, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.chord([10, 10, 350, 210], 0, 360, fill=(236, 226, 210, 255))
    d.ellipse([110, 40, 250, 180], fill=(90, 54, 30, 255)); d.ellipse([145, 75, 215, 145], fill=(8, 6, 6, 255))
    m = migo("stand", back=False, scale=0.09, candles=False)[0].rotate(180)
    im.alpha_composite(m, (180 - m.width // 2, 110 - m.height // 2))
    d.arc([10, 10, 350, 210], 180, 360, fill=(20, 14, 12, 255), width=10)
    return sc_spr(im, sc)


def make_rule(D, caps):
    Wk = wake()
    c2, c3 = caps[1][1], caps[2][1]
    bg = {}
    s1 = warn("SALT", col=(60, 60, 70, 235), oc=(240, 240, 240, 255), size=48)
    s2 = warn("GARLIC", col=(90, 76, 50, 235), oc=(250, 230, 190, 255), size=48)
    lt = warn("LOUD tik = FAR", col=(40, 40, 50, 235), oc=(230, 220, 210, 255), size=42)
    st_ = warn("soft tik = NEAR", size=42)
    ic = rule_eye_icon(1.4)
    rl = warn("RUN BACK TO THE LIGHT", col=(140, 90, 20, 235), oc=(255, 210, 120, 255), size=44)

    def f(t):
        key = int(t * 10)
        if key not in bg:
            img = Wk.frame(t, lights=0.85, candles=1, burn=0.78)
            img = img.filter(ImageFilter.GaussianBlur(6))
            a = to_arr(img) * 0.55
            img = to_img(a)
            put_woman(img, 690, 1900, 1.25, "lola", pose="give", rim=WARM)
            put_migo(img, 200, 2240, 1.45, "stand", candles=False)
            bg.clear(); bg[key] = img
        img = bg[key].copy()
        a = finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=600, cy=980)
        out = to_img(a)
        if t < c2:
            out.alpha_composite(with_alpha(s1, ss(t, 1.2, 1.5)), (150, 1150))
            out.alpha_composite(with_alpha(s2, ss(t, 1.8, 2.1)), (560, 1150))
        elif t < c3:
            out.alpha_composite(with_alpha(lt, ss(t, c2 + 1.0, c2 + 1.3)), (int(W / 2 - lt.width / 2), 1060))
            out.alpha_composite(with_alpha(st_, ss(t, c2 + 2.6, c2 + 2.9)), (int(W / 2 - st_.width / 2), 1180))
            tiks(out, t, c2 + 1.0, n=3, per=0.3, x=540, y=820, size=1.1, spread=240)
            tiks(out, t, c2 + 2.6, n=3, per=0.4, x=540, y=880, size=0.45, red=True, spread=170)
        else:
            k = ss(t, c3 + 0.3, c3 + 0.7)
            out.alpha_composite(with_alpha(ic, k), (int(W / 2 - ic.width / 2), 820))
            out.alpha_composite(with_alpha(rl, ss(t, c3 + 2.6, c3 + 3.0)), (int(W / 2 - rl.width / 2), 1160))
        gl = abs(t - (c3 + 0.4)) < 0.06
        if gl:
            a = to_arr(out) * np.array([1.2, 0.7, 0.7], np.float32); out = to_img(a)
        put_ui(out, mins(8), "none", t, 1.0, y=UI_Y, burn=0.78)
        return to_arr(out)
    return f


def make_cane(D, caps):
    R = caneroad("store")
    c2, c3 = caps[1][1], caps[2][1]
    bt = 2.2                                                            # false scare: birds burst out of the cane

    def f(t):
        u = t / D
        z = 2.0 + 1.3 * u

        def mg(img, t_):
            x, y, s_ = R.at(z, 0.2)
            return put_migo(img, x, y, s_ * 1.3, "walk", phase=(t_ * 0.8) % 1)

        def eyes_(img, t_):                                             # eyes in the cane, before anyone notices
            if c2 - 2.5 < t_ < c3:
                x, y = R.x(6.0, -1.95), R.y(6.0, 0.5)
                eye(img, x, y, 0.9, 0.55); eye(img, x + 22, y + 1, 0.9, 0.55)
            return img

        def dg(img, t_):
            if t_ < c3 + 0.4:
                return img
            v = ss(t_, c3 + 0.4, D)
            zz = z - 0.8
            x, y, s_ = R.at(zz, -2.0 + 1.4 * min(1, v * 2))
            return put_dog(img, x, y, s_ * 0.9, phase=(t_ * 1.4) % 1, pose="walk" if v < 0.5 else "stand", flip=False, eyes=1.0, aura=0.25)
        img = R.frame(t, mid=[eyes_, mg, dg], front=[lambda im, t_: birds(im, t_, bt)], fog_k=0.6)
        hit = abs(t - bt - 0.15) < 0.12
        zk = ss(t, c3 + 0.3, D)
        out = to_img(finish(img, t, VIG_H, push=1.08 + 0.05 * u + 0.25 * zk, cx=540, cy=1150 + 100 * zk, shake=0.6 if hit else 0.0, flash=0.15 if hit else 0.0))
        if c2 < t < c3 + 0.2:
            tiks(out, t, c2 + 0.1, n=3, per=0.3, x=540, y=760, size=1.2, spread=260)
        tik = "none" if t < c2 else ("loud" if t < c3 else "none")
        put_ui(out, mins(7 - 1.5 * u), tik, t, 1.0, y=UI_Y, burn=0.8)
        return to_arr(out)
    return f


def make_store(D, caps):
    Sh, E = store(), eyecu()
    c2, c3 = caps[1][1], caps[2][1]
    cut = c3 + 1.2                                                      # "Then he looked into her eyes..."
    jt = D - 0.6

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="aswang", scale=1.35, tilt=4)
        if t < cut:
            fan = 1.0 if t < c2 + 2.0 else 0.0

            def cl(img, t_):
                return put_woman(img, 760, 1585, 0.92, "celia", pose="sit", eyes="kind" if t_ < c3 else "open", smile=1.0, rim=WARM)

            def mg(img, t_):
                return put_migo(img, 230, 2060, 1.3, "stand", candles=True)
            img = Sh.frame(t, mid=[cl], front=[mg], flicker=0.3 if t > c3 else 0.0)
            zk = ss(t, c2 - 0.3, c2 + 1.0)
            zk2 = ss(t, c3, cut)
            a = finish(img, t, VIG_H, push=1.05 + 0.03 * t / D + 0.6 * zk + 1.6 * zk2, cx=600 + 160 * zk, cy=1200 - 100 * zk - 160 * zk2)
            out = to_img(a)
            put_ui(out, mins(6), "none", t, 1.0 - zk2, y=UI_Y, burn=0.82)
            return to_arr(out)
        tt = t - cut
        red = ss(t, jt - 0.7, jt - 0.2)
        img = E.frame(t, red=red)
        pop = abs(t - (cut + 1.2)) < 0.07
        return finish(img, t, VIG_H, push=1.0 + 0.25 * ss(tt, 0, jt - cut), cx=560, cy=910, shake=0.4 if pop else 0.02 * red, flash=0.2 if pop else 0.0, flash_col=(255, 90, 60))
    return f


def make_cliff(D, caps):
    Hd = canehide()
    t2, t3 = caps[1][1], caps[2][1]
    jt = D - 1.1

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="dog", scale=1.4, tilt=-5)
        st_ = stop_motion(ss(t, t2, t3 + 0.6), 4)

        def gp(img, t_):                                                # the dog in the gap: closer at every cut
            if t_ < t2 - 0.4:
                return img
            sc = 0.45 + 0.5 * st_
            return put_dog(img, 720 - 40 * st_, 1180 + 120 * st_, sc, phase=0.0, pose="sniff", flip=True, eyes=1.0, aura=0.5)

        def mg(img, t_):
            k = ss(t_, 0.0, 0.5)
            return put_migo(img, 270, 1580 + 200 * (1 - k), 0.95, "crouch", back=False, gasp=0.8)
        img = Hd.frame(t, gap=[gp])
        img = mg(img, t)
        Hd.front(img, t)
        if t2 < t < t3 + 0.5:
            tiks(img, t, t2 + 0.15, n=1, x=640, y=700, size=0.7, red=True)
            tiks(img, t, t2 + 0.75, n=1, x=640, y=740, size=0.5, red=True)
            tiks(img, t, t2 + 1.35, n=1, x=640, y=770, size=0.32, red=True)
        dive = t < 0.5
        zk = ss(t, t3, jt)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.3 * zk, cx=560, cy=1200, shake=0.6 if dive else 0.04 * zk))
        tik = "soft" if t < t3 else "silent"
        put_ui(out, mins(5), tik if t > t2 else "mid", t, ss(t, 0.3, 0.6) * (1 - zk), y=UI_Y, danger=True, burn=0.85)
        return to_arr(out)
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    Hd = canehide()
    hdr = series_header("PHILIPPINES", "PART 2")

    def f(t):
        def gp(img, t_):
            return put_dog(img, 680, 1300, 0.95, phase=0.0, pose="sniff", flip=True, eyes=1.0, aura=0.5)
        img = Hd.frame(t, gap=[gp])
        put_migo(img, 270, 1580, 0.95, "crouch", back=False, gasp=0.8)
        Hd.front(img, t)
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=560, cy=1100))
        put_header(out, hdr, t)
        put_ui(out, mins(5), "silent", t, ss(t, 2.0, 2.4), y=1150, danger=True, burn=0.85)
        return to_arr(out)
    return f


def make_salt(D, caps):
    Hd, R = canehide(), caneroad("wake")
    c2, c3 = caps[1][1], caps[2][1]
    throw = c2 + 0.9
    jt = c2 + 1.9                                                       # "It screamed!" - jump scare
    cut = c3 - 0.15

    def f(t):
        if jt <= t < jt + 0.55:
            return jump(t, jt, kind="aswang", scale=1.4, tilt=-6)
        if t < cut:
            rise = ss(t, 1.6, c2 - 0.4)

            def gp(img, t_):
                if t_ < 1.6:
                    return put_dog(img, 680, 1300, 0.95, phase=0.0, pose="sniff", flip=True, eyes=1.0, aura=0.5)
                st_ = stop_motion(rise, 3)
                back = ss(t_, throw + 0.2, throw + 0.6)
                return put_aswang(img, 660 + 40 * back, 1650 + 1100 * (1 - st_) + 80 * back, 0.8, aura=0.7, tilt=-8 + 16 * back)
            img = Hd.frame(t, gap=[gp])
            put_migo(img, 270, 1580, 0.95, "crouch", back=False, gasp=1.0)
            salt_burst(img, t, throw, x0=330, y0=1300, x1=660, y1=700)
            Hd.front(img, t)
            hit = abs(t - throw) < 0.1
            return finish(img, t, VIG_H, push=1.04 + 0.12 * rise, cx=600, cy=1000, shake=0.8 if hit else 0.05 * rise, flash=0.3 if hit else 0.0, flash_col=(255, 255, 250))
        tt = t - cut
        u = tt / (D - cut)

        def mg(img, t_):
            x, y, s_ = R.at(2.0 + 2.2 * u, 0.1)
            return put_migo(img, x, y, s_ * 1.3, "run", phase=(t_ * 2.2) % 1)
        img = R.frame(t, mid=[mg], fog_k=0.6)
        return finish(img, t, VIG_H, push=1.05 + 0.1 * u, cx=540, cy=1100, shake=0.15)
    return f


def make_loud(D, caps):
    R = caneroad("wake")
    c2, c3 = caps[1][1], caps[2][1]

    def f(t):
        def mg(img, t_):
            x, y, s_ = R.at(3.2, 0.1)
            pose = "stand" if t_ < c3 else "run"
            return put_migo(img, x, y, s_ * 1.3, pose, phase=(t_ * 2.2) % 1)

        def far_dog(img, t_):                                           # a dark shape crossing the wake's lights
            if c2 + 0.6 < t_ < c2 + 3.0:
                v = (t_ - c2 - 0.6) / 2.4
                return put_dog(img, R.fx - 90 + 180 * v, R.fy + 10, 0.06, phase=(t_ * 1.5) % 1, eyes=1.0)
            return img
        img = R.frame(t, mid=[far_dog, mg], fog_k=0.5, far_k=1.0)
        if t < c2:
            tiks(img, t, 0.3, n=3, per=0.3, x=540, y=760, size=1.25, spread=270)
            tiks(img, t, 1.5, n=3, per=0.3, x=540, y=760, size=1.25, spread=270)
        zk = ss(t, c2 - 0.2, c3)
        zb = ss(t, c3, D)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 2.2 * zk * (1 - zb) + 0.1 * zb, cx=540 + (R.fx - 540) * zk * (1 - zb), cy=1000 + (R.fy - 1000) * zk * (1 - zb),
                            shake=0.3 if abs(t - c3) < 0.15 else 0.0))
        put_ui(out, mins(4), "loud", t, 1.0 - zk * (1 - zb), y=UI_Y, danger=True, burn=0.88)
        return to_arr(out)
    return f


def make_wake(D, caps):
    Wk, Ch = wake(), church()
    c2, c3 = caps[1][1], caps[2][1]
    cut = c3 - 0.2

    def f(t):
        if t < cut:
            lit = 1 + int(5 * ss(t, 0.6, 2.4))
            lights = 0.5 + 0.5 * ss(t, 2.2, 2.6)

            def lola(img, t_):
                return put_woman(img, 820, 1440, 0.55, "lola", pose="give", rim=WARM)

            def mg(img, t_):
                return put_migo(img, 560, 1500, 0.55, "stand", back=True, candles=False)

            def dg(img, t_):                                            # circling at the edge of the light
                if t_ < c2 - 0.2:
                    return img
                v = (t_ - c2 + 0.2) / (cut - c2 + 0.2)
                x = -200 + 1500 * v
                return put_dog(img, x, 1900, 0.75, phase=(t_ * 1.2) % 1, eyes=1.0, aura=0.25)
            img = Wk.frame(t, mid=[lola, mg], front=[dg], lights=lights, candles=lit, burn=0.1, outside_dark=ss(t, c2 - 0.5, c2), flicker=0.5 if t < 2.4 else 0.0)
            zk = ss(t, c2 - 0.4, cut)
            return finish(img, t, VIG_H, push=1.12 - 0.06 * zk, cx=540, cy=1150 + 200 * zk)
        tt = t - cut
        img = Ch.frame(t, swing=1.0)
        a = finish(img, t, VIG, push=1.04 + 0.04 * tt, cx=400, cy=900)
        return a
    return f


def make_twist(D, caps):
    Wm, E = wake(True), eyecu()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.9
    cut = c3 - 0.2

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="aswang", scale=1.35, tilt=3)
        if t < cut:
            def cl(img, t_):
                return put_woman(img, 600, 1820, 1.05, "celia", pose="cup", eyes="kind", smile=1.0, rim=(255, 160, 120))

            def mg(img, t_):
                return put_migo(img, 180, 2160, 1.35, "stand", candles=False)
            img = Wm.frame(t, mid=[cl], front=[mg], lights=0.0, candles=0)
            a = to_arr(img)                                             # steam from the cup
            img = to_img(a)
            zk = ss(t, c2 - 0.3, cut)
            return finish(img, t, VIG, push=1.05 + 2.0 * zk, cx=600, cy=1260 - 500 * zk)
        tt = t - cut
        red = ss(t, jt - 0.5, jt - 0.15)
        img = E.frame(t, red=red, look=0.2)
        pop = abs(tt - 0.15) < 0.07
        return finish(img, t, VIG_H, push=1.05 + 0.3 * ss(tt, 0, jt - cut), cx=560, cy=910, shake=0.5 if pop else 0.02, flash=0.25 if pop else 0.0, flash_col=(255, 90, 60))
    return f


def make_explain(D, caps):
    Ch = church()
    title = text_img("ASWANG", font(LORA, 130, "Bold"), fill=(250, 244, 232, 255), glow=(200, 40, 30, 230), pad=20)
    sub = text_img("The Philippines' shape-shifter", font(INTER_SB, 42), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 33)
    c1, c2_ = (34, 22, 30, 235), (110, 20, 24, 235)
    chips = [pill("Feared in the Philippines since at least the 1500s", pf, fill=c1, h=76),
             pill("By day: an ordinary person... often a neighbor", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("At night: a dog, a pig or a cat, often with no tail", pf, fill=c1, h=76),
             pill("Capiz, in the Western Visayas, is its \"hometown\"", pf, fill=c1, h=76),
             pill("The sign: your reflection in its eyes is UPSIDE DOWN", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Old protections: salt, garlic, a stingray's tail", pf, fill=c1, h=76),
             pill("Wakes were kept bright: it is said to fear light", pf, fill=c1, h=76),
             pill("Lola's rule: LOUD tik-tik = far... soft = near", pf, fill=c1, h=76)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a0 + 2.2, a1 + 0.4, a1 + 3.0, a2 + 0.3, a2 + 3.4, a2 + 5.4, a2 + 6.9, a2 + 8.2]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = Ch.frame(t, swing=0.3)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.04 * t / D, cx=500, cy=900) * 0.35
        out = to_img(bg[key])
        fw = flag_wave(t, 180)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 160))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 330))
        chips_at(out, chips, ts, t, 420, 104)
        return to_arr(out)
    return f


def make_outro(D, caps):
    R = caneroad("store")
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("told her the house?", font(LORA, 96, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Tell her", (110, 30, 30, 235)), ("Lie", (40, 40, 60, 235)), ("Throw the salt", (90, 90, 100, 235)), ("RUN to Lola", (120, 80, 20, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            def dg(img, t_):
                x, y, s_ = R.at(9.0, 0.3)
                return put_dog(img, x, y, s_ * 0.9, pose="stand", eyes=1.0, aura=0.4)
            img = R.frame(t, mid=[dg], fog_k=0.5)
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.2, cx=540, cy=900) * 0.45
        out = to_img(bg[key])
        fw = flag_wave(t, 180)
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
