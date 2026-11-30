"""Ep23 Malaysia / Hantu Tinggi - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep23 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (5, 4, 4)
GW = 0.36                                          # the giant's scale in the wide hills shots


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, mode="scream", inv=False, scale=1.3, y=880, tilt=0.0, x=540, bg=DARK):
    img = tface_full(t, jt, mode=mode, inv=inv, scale=scale, y=y, bg=bg, tilt=tilt, x=x)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(255, 236, 210))


def sepia(img, k=1.0):
    a = to_arr(img)
    lum = a.mean(2, keepdims=True)
    s = lum * np.array([1.15, 0.92, 0.7], np.float32)
    return to_img(a * (1 - k) + s * k)


def clock(h0, m0, h1, m1, u):
    a = h0 * 60 + m0; b = h1 * 60 + m1
    m = int(a + (b - a) * max(0.0, min(1.0, u))) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def head_y(legs=1.0, sc=1.15):
    """Canvas y of the giant's eyes in the forest (feet at FEET_Y)."""
    F = 1080 + 1500 * legs
    return ForestTall.FEET_Y - (F + 10 - 214) * sc


def forest_giant(t, legs=1.0, eyes=1.0, alpha=1.0, aura=0.25, shift=0):
    def g(img, t_, cy):
        if alpha <= 0:
            return img
        return put_tinggi(img, 540 + shift, ForestTall.FEET_Y - cy, 1.15, t_, legs=legs, eyes=eyes, alpha=alpha, aura=aura)
    return g


def hill_giant(x=700, y=1150, sc=GW, eyes=1.0, alpha=1.0, wave=0.0, pose="stand", phase=0.0, aura=0.35):
    def g(img, t_):
        if alpha <= 0:
            return img
        return put_tinggi(img, x, y, sc, t_, eyes=eyes, alpha=alpha, wave=wave, pose=pose, phase=phase, aura=aura)
    return g


def bird(img, x, y, sc, t):
    """A nightjar bursting out of the moss: dark wings, two red eye-glints."""
    d = ImageDraw.Draw(img)
    fl = math.sin(t * 24)
    for sg in (-1, 1):
        d.polygon([(x, y), (x + sg * 110 * sc, y - 70 * sc * fl), (x + sg * 190 * sc, y - 20 * sc - 40 * sc * fl), (x + sg * 120 * sc, y + 26 * sc), (x + sg * 50 * sc, y + 30 * sc)], fill=(22, 18, 16, 255))
    d.ellipse([x - 30 * sc, y - 22 * sc, x + 30 * sc, y + 40 * sc], fill=(14, 12, 10, 255))
    d.ellipse([x - 22 * sc, y - 50 * sc, x + 22 * sc, y - 10 * sc], fill=(14, 12, 10, 255))
    for sg in (-1, 1):
        d.ellipse([x + sg * 9 * sc - 4, y - 34 * sc - 4, x + sg * 9 * sc + 4, y - 34 * sc + 4], fill=(255, 90, 40, 255))
    return img


# ============================================================ PART 1
def make_hook(D, caps):
    Fo = forest()
    hdr = series_header("MALAYSIA", "PART 1")
    c2 = caps[1][1]
    jt = D - 0.7
    nb = warn("NEVER LOOK UP", size=56)
    top = head_y() - 760

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.3, tilt=-5)
        u = ss(t, c2 + 0.1, jt - 0.35)
        cy = (HT_C - H) + (top - (HT_C - H)) * u
        eyes = ss(t, jt - 1.2, jt - 0.6)
        glit = abs(t - 2.2) < 0.06 or abs(t - 3.4) < 0.05
        img = Fo.frame(t, cy, mid=[forest_giant(t, eyes=eyes, alpha=0.5 if glit else 1.0, shift=8 if glit else 0)], fog_k=0.7)
        a = finish(img, t, VIG_H, push=1.06 + 0.04 * t / D + 0.25 * ss(t, jt - 0.8, jt), cx=540, cy=960 - 200 * ss(t, jt - 0.8, jt),
                   shake=0.4 if glit else 0.0, flash=0.2 if glit else 0.0)
        out = to_img(a)
        k = ss(t, c2 + 0.2, c2 + 0.5) * (1 - ss(t, jt - 0.6, jt - 0.4))
        out.alpha_composite(with_alpha(nb, k), (int(W / 2 - nb.width / 2), 1130))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    Hl = hills()
    t2, t3 = caps[1][1], caps[2][1]
    bg = {}

    def f(t):
        u = t / D
        wk = ss(t, t3 + 0.3, t3 + 1.4)

        def dn(img, t_):
            x, y, s = Hl.at(0.62 - 0.26 * u)
            return put_danial(img, x, y, s, "walk", phase=(t_ * 0.9) % 1, back=True)
        img = Hl.frame(t, back=[hill_giant(alpha=wk, eyes=wk)] if wk > 0 else [], mid=[dn], fog_k=0.45 + 0.25 * u)
        zk = ss(t, t3 + 1.2, D)
        hx, hy = 700, 1150 - (2590 - 214) * GW
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.05 * u + 1.3 * zk, cx=540 + (hx - 540) * zk, cy=1150 + (hy + 120 - 1150) * zk))
        put_ui(out, clock(19, 40, 19, 44, u), "200 M" if t < t3 else "120 M", "3 KM", t, ss(t, t2 - 0.2, t2 + 0.3) * (1 - zk), y=UI_Y)
        return to_arr(out)
    return f


def window_hills(t, giant_k=1.0, morning=0.0, wave=0.0, sc=GW):
    Hl = hills()
    g = [hill_giant(alpha=giant_k, eyes=giant_k, wave=wave, phase=t * 0.6, sc=sc)] if giant_k > 0 else []
    h = Hl.frame(t, back=g, fog_k=0.6 - 0.2 * morning, cloud_k=0.8, amb=1.0 + 0.5 * morning, dawn=0.5 * morning, lights=1 - morning)
    return h.resize((540, 960), Image.LANCZOS)


def make_rule(D, caps):
    Hs = house()
    f1 = font(INTER_SB, 40)
    oc, fc = (200, 220, 190, 255), (24, 34, 26, 230)
    chips = [pill("ATUK'S RULES", f1, outline=oc, fill=fc, color=(236, 246, 226, 255), h=84),
             pill("ITS HEAD IS IN THE CLOUDS", f1, outline=oc, fill=fc, color=(240, 246, 232, 255), h=88),
             pill("1. NEVER WALK BETWEEN ITS LEGS", f1, outline=oc, fill=fc, color=(240, 246, 232, 255), h=88),
             pill("2. NEVER LOOK UP", f1, outline=(255, 120, 90, 255), fill=(120, 20, 20, 235), color=(255, 240, 220, 255), h=88),
             pill("3. THE MORE YOU LOOK, THE TALLER IT GROWS", f1, outline=oc, fill=fc, color=(240, 246, 232, 255), h=88)]
    c2, c3 = caps[1][1], caps[2][1]
    ts = [0.4, c2 + 2.8, c3 + 0.3, c3 + 2.2, c3 + 3.4]
    tag = pill("YEARS AGO", font(INTER_M, 32), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=64)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            def at(img, t_):
                s_, fx, fy = atuk()
                return put_sprite(img, s_, 760, 1760, fx, fy)

            def win(o, t_):
                k = ss(t, c2 + 0.5, c2 + 1.6)
                o.alpha_composite(window_hills(t_, giant_k=k), (40, 300))
                return o
            img = Hs.frame(t, behind=[at], outside_win=[win])
            img = sepia(img, 0.45)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.03 + 0.04 * t / D + 0.25 * ss(t, c2 + 1.2, c2 + 3.0) * (1 - ss(t, c3, c3 + 1)), cx=430, cy=760)
        out = to_img(bg[key])
        out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.0, 2.4))), (int(W / 2 - tag.width / 2), 1180))
        chips_at(out, chips, ts, t, 220, 102)
        return to_arr(out)
    return f


def make_forest(D, caps):
    Fo = forest()
    c2, c3 = caps[1][1], caps[2][1]
    bt = 2.5                                         # false scare: a nightjar bursts out of the moss

    def f(t):
        app = ss(t, c2 - 0.1, c2 + 0.5)
        flick = app if (app >= 1 or int(t * 20) % 2) else app * 0.3
        walk = ss(t, 0, c2 + 1.2)

        def dn(img, t_, cy):
            y = 1900 - 230 * walk; s = 0.66 - 0.18 * walk
            ph = (t_ * 0.85) % 1 if walk < 1 else 0.0
            return put_danial(img, 560 - 20 * walk, y, s, "walk" if walk < 1 else "stand", phase=ph, back=True)

        def fr(img, t_, cy):
            if bt < t_ < bt + 0.6:
                k = (t_ - bt) / 0.6
                return bird(img, 900 - 1100 * k, 1300 - 500 * k + 300 * k * k, 2.2, t_)
            return img
        img = Fo.frame(t, HT_C - H, mid=[forest_giant(t, eyes=0, alpha=flick, aura=0.15), dn], front=[fr], fog_k=0.75 + 0.15 * t / D)
        zk = ss(t, c3 - 0.2, D)
        bf = 0.18 if abs(t - bt - 0.2) < 0.05 else 0.0
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.04 * t / D + 0.45 * zk, cx=540, cy=1000 - 260 * zk,
                            shake=0.5 if abs(t - bt - 0.2) < 0.18 else (0.3 if abs(t - c2) < 0.12 else 0.0), flash=bf))
        put_ui(out, clock(19, 52, 19, 54, t / D), "40 M" if t < c2 else "15 M", "2 KM", t, 1.0 - zk, y=UI_Y, danger=t > c2)
        return to_arr(out)
    return f


def make_mistake(D, caps):
    Fo = forest()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.6
    look = c2 + 1.6                                  # "...and he looked up"
    tilt0, tilt1 = look + 0.7, c3 - 0.1
    steps = 5

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", scale=1.4, tilt=6)
        if t < look:
            w_ = ss(t, 0, look - 0.3)

            def dn(img, t_, cy):
                x = 560 - 300 * w_; y = 1860 - 260 * w_; s = 0.6 - 0.16 * w_
                return put_danial(img, x, y, s, "walk" if w_ < 1 else "stand", phase=(t_ * 0.8) % 1, back=True)
            img = Fo.frame(t, HT_C - H, mid=[forest_giant(t, eyes=0), dn], fog_k=0.85)
            out = to_img(finish(img, t, VIG_H, push=1.08 + 0.05 * t / D, cx=480, cy=1000))
            put_ui(out, "19:55", "15 M", "2 KM", t, 1.0, y=UI_Y, danger=True)
            return to_arr(out)
        if t < tilt0:                                # his face, eyes rolling up
            k = ss(t, look, look + 0.3)
            img = Fo.frame(t, HT_C - H - 900, mid=[], fog_k=0.9, plants=False)
            img = to_img(to_arr(img) * 0.6)
            put_danial(img, 540, 2300, 1.9, "stand", look=k, gasp=0.4 + 0.5 * k)
            return finish(img, t, VIG_H, push=1.05 + 0.08 * k, cx=540, cy=900)
        grow = stop_motion(ss(t, tilt1 + 0.3, jt - 0.3), steps)
        legs = 1.0 + 0.25 * grow
        hy = head_y(legs)
        u = ss(t, tilt0, tilt1)
        cy = (HT_C - H) + (hy - 760 - (HT_C - H)) * u
        if u >= 1:
            cy = hy - 760
        step_hit = any(abs(t - (tilt1 + 0.3 + (jt - 0.3 - tilt1 - 0.3) * (i + 1) / steps)) < 0.06 for i in range(steps))
        img = Fo.frame(t, cy, mid=[forest_giant(t, legs=legs, eyes=ss(t, tilt1 - 0.4, tilt1 + 0.2), aura=0.4)], fog_k=0.6)
        a = finish(img, t, VIG_H, push=1.05 + 0.15 * ss(t, tilt1, jt), cx=540, cy=900, shake=0.6 if step_hit else 0.08, flash=0.15 if step_hit else 0.0)
        return a
    return f


def make_cliff(D, caps):
    Sh = shed()
    t2, t3 = caps[1][1], caps[2][1]
    jt = D - 1.1
    xs_all = [330, 420, 510, 600]

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", inv=True, scale=1.35, y=900)
        stride = ss(t, 0.2, t2)

        def legs(img, t_):
            x = -200 + 760 * stop_motion(stride, 6)
            return put_tinggi(img, x, 1300, 0.5, t_, pose="walk" if stride < 1 else "stand", phase=stop_motion(stride, 6) * 3, eyes=0, top_fade=(560, 760), aura=0.2)
        n = sum(1 for i in range(4) if t > t2 + 1.4 + i * 0.7)
        curl = ss(t, t2 + 1.4, t2 + 2.2)

        def fing(img, t_):
            return fingers(img, t_, xs_all[:n], curl, wiggle=0.6)
        creak = 1.0 if t2 - 0.1 < t < t2 + 1.0 else 0.0
        img = Sh.frame(t, outside=[legs], front=[fing, lambda im, t_: danial_hands(im, t_, y=1960)], creak=creak)
        zk = ss(t, t3, jt)
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.35 * zk, cx=480, cy=760, shake=0.35 * creak))
        put_ui(out, "19:58", "10 M", "1.5 KM", t, 1.0 - zk, y=1210, danger=True)
        return to_arr(out)
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    Sh = shed()
    hdr = series_header("MALAYSIA", "PART 2")

    def f(t):
        def legs(img, t_):
            return put_tinggi(img, 560, 1300, 0.5, t_, eyes=0, top_fade=(560, 760), aura=0.2)
        img = Sh.frame(t, outside=[legs], front=[lambda im, t_: fingers(im, t_, [330, 420, 510, 600], 1.0, wiggle=0.6),
                                                  lambda im, t_: danial_hands(im, t_, y=1960)])
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=500, cy=900))
        put_header(out, hdr, t)
        put_ui(out, "19:58", "10 M", "1.5 KM", t, ss(t, 2.0, 2.4), y=1210, danger=True)
        return to_arr(out)
    return f


def make_peek(D, caps):
    Sh = shed()
    t2 = caps[1][1]
    jt = D - 0.8

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="scream", inv=True, scale=1.45, y=900)
        back = ss(t, 0.4, 1.2)
        face = ss(t, 1.5, 4.2)

        def fc(img, t_):
            if face <= 0:
                return img
            return put_tface(img, 540, -300 + 1300 * face, 0.95, t_, mode="whisper" if t_ > t2 - 0.1 else "still", inv=True, aura=0.6)

        def legs(img, t_):
            return put_tinggi(img, 560, 1300, 0.5, t_, eyes=0, top_fade=(560, 760), aura=0.2)
        img = Sh.frame(t, outside=[legs], under=[fc], front=[lambda im, t_: fingers(im, t_, [330, 420, 510, 600], 1 - back),
                                                              lambda im, t_: danial_hands(im, t_, y=1960)], holes=1.0)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.25 * ss(t, t2, jt), cx=540, cy=820, shake=0.3 if abs(t - t2) < 0.1 else 0.0))
        return to_arr(out)
    return f


def make_eyes(D, caps):
    Hs, Fe = house(), feet_pov()
    c2, c3 = caps[1][1], caps[2][1]
    cut = c3 - 0.15
    f1 = font(INTER_SB, 42)
    oc, fc = (200, 220, 190, 255), (24, 34, 26, 230)
    chips = [pill("ATUK'S LAST RULE", f1, outline=oc, fill=fc, color=(236, 246, 226, 255), h=86),
             pill("LOOK ONLY AT YOUR FEET", f1, outline=oc, fill=fc, color=(240, 246, 232, 255), h=90),
             pill("BREAK SOMETHING, LOUD", f1, outline=(255, 120, 90, 255), fill=(120, 20, 20, 235), color=(255, 240, 220, 255), h=90)]
    ts = [0.3, c2 + 0.2, c2 + 1.6]
    bg = {}

    def f(t):
        if t < cut:
            key = int(t * 8)
            if key not in bg:
                def at(img, t_):
                    s_, fx, fy = atuk()
                    return put_sprite(img, s_, 790, 1560, fx, fy)
                img = sepia(Hs.frame(t, behind=[at], outside_win=[lambda o, t_: (o.alpha_composite(window_hills(t_, giant_k=0.0), (40, 300)) or o)]), 0.5)
                bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.2 * t / cut, cx=760, cy=1000)
            out = to_img(bg[key])
            chips_at(out, chips, ts, t, 260, 110)
            return to_arr(out)
        tt_ = t - cut
        img = Fe.frame(t, 120 * tt_, over=[lambda im, t_: own_feet(im, t_, (tt_ * 0.7) % 1)], fog_k=0.8)
        out = to_img(finish(img, t, VIG_H, push=1.05, cx=540, cy=1100))
        put_ui(out, "20:01", "5 M", "1.4 KM", t, ss(tt_, 0.2, 0.5), y=UI_Y, danger=True)
        return to_arr(out)
    return f


def make_snap(D, caps):
    Fe = feet_pov()
    c2, c3 = caps[1][1], caps[2][1]
    land1, land2 = 0.7, 2.2
    snap = D - 0.55

    def f(t):
        sc0 = 120 * (3.4 + t)

        def gf(img, t_):
            l1 = 1 - ss(t_, land1 - 0.5, land1)
            img = put_gfoot(img, 900, 1080 + 60 * l1, 0.95, lift=l1)
            if t_ > land2 - 0.6:
                l2 = 1 - ss(t_, land2 - 0.5, land2)
                img = put_gfoot(img, 170, 760 + 60 * l2, 0.9, lift=l2, flip=True)
            return img

        def hands(img, t_):
            if t_ < c3 + 0.6:
                return img
            return danial_hands(img, t_, y=1900, branch="snapped" if t_ > snap else "whole")
        walking = t < c3 + 0.6
        img = Fe.frame(t, sc0 if walking else 120 * (3.4 + c3 + 0.6), under=[gf], over=[lambda im, t_: own_feet(im, t_, (t_ * 0.7) % 1 if walking else 0.25), hands], fog_k=0.8)
        hit = any(abs(t - x) < 0.14 for x in (land1, land2))
        pull = ss(t, c2, c2 + 0.6) * (1 - ss(t, c2 + 1.4, c2 + 1.8))      # the urge to look up: the view drifts upward
        sn = t > snap
        a = finish(img, t, VIG_H, push=1.05 + 0.12 * pull, cx=540, cy=960 - 500 * pull, shake=1.0 if (hit or abs(t - snap) < 0.15) else 0.1 * pull,
                   flash=0.6 if (sn and t < snap + 0.1) else (0.12 if hit else 0.0), flash_col=(255, 244, 230))
        if pull > 0:
            a = a * (1 - 0.25 * pull) + np.array([60, 0, 0], np.float32) * 0.25 * pull
        out = to_img(a)
        put_ui(out, "20:02", "3 M", "1.2 KM", t, 1.0, y=UI_Y, danger=True)
        if sn:
            out = big_text(out, "SNAP!", 540, 1150, ss(t, snap, snap + 0.12), red=False, sc=1.6)
        return to_arr(out)
    return f


def make_home(D, caps):
    Hl = hills()
    c2 = caps[1][1]

    def f(t):
        u = t / D
        rise = ss(t, 0.2, 3.0)

        def g(img, t_):
            return put_tinggi(img, 700, 1150 - 700 * rise, GW, t_, eyes=1 - rise, alpha=1 - 0.9 * rise, aura=0.3)

        def dn(img, t_):
            x, y, s = Hl.at(0.75 - 0.35 * u)
            return put_danial(img, x - 40, y, s, "run", phase=(t_ * 2.2) % 1, back=True)
        lights = ss(t, c2 - 0.3, c2 + 0.4)
        img = Hl.frame(t, back=[g], mid=[dn], fog_k=0.8 - 0.55 * ss(t, 1.0, 4.0), cloud_k=0.8, home=lights)
        hx, hy = Hl.house_xy
        zk = ss(t, c2, D)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.4 * zk, cx=540 + (hx + 120 - 540) * zk, cy=1200 + (hy + 100 - 1200) * zk))
        put_ui(out, clock(20, 3, 20, 9, u), "60 M" if t < 1.5 else ("150 M" if t < 3 else "300 M"), "0.3 KM" if t < c2 else "HOME", t, 1.0 - zk, y=UI_Y)
        return to_arr(out)
    return f


def make_twist(D, caps):
    Hs = house()
    c2 = caps[1][1]
    jt = D - 0.9
    tag = pill("NEXT MORNING", font(INTER_M, 34), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=66)
    bg = {}

    def f(t):
        if t >= jt:
            return jump(t, jt, mode="smile", scale=1.45, y=900, tilt=-6)
        key = int(t * 10)
        if key not in bg:
            def win(o, t_):
                k = ss(t_, c2 - 1.2, c2 + 0.2)
                o.alpha_composite(window_hills(t_, giant_k=0.35 + 0.65 * k, morning=1.0, wave=k, sc=0.42), (40, 300))
                return o

            def ai(img, t_):
                s_, fx, fy = aina()
                return put_sprite(img, s_, 330, 1500, fx, fy)
            img = Hs.frame(t, behind=[ai], outside_win=[win], morning=1.0, lamp=0.0)
            bg.clear(); bg[key] = img
        img = bg[key]
        zk = ss(t, c2 - 0.2, jt)
        out = to_img(finish(img, t, VIG_H, push=1.08 + 1.3 * zk, cx=360 - 40 * zk, cy=900 - 300 * zk))
        out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.6, 3.0))), (int(W / 2 - tag.width / 2), 1180))
        return to_arr(out)
    return f


def make_explain(D, caps):
    Hl = hills()
    title = text_img("HANTU TINGGI", font(LORA, 116, "Bold"), fill=(250, 244, 232, 255), glow=(200, 60, 30, 230), pad=20)
    sub = text_img("Malaysia's tall ghost", font(INTER_SB, 42), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 36)
    c1, c2_ = (24, 34, 26, 235), (110, 20, 24, 235)
    chips = [pill("A giant spirit of Malaysian folklore", pf, fill=c1, h=78),
             pill("So tall, its body vanishes into the clouds", pf, fill=c1, h=78),
             pill("Look it in the eye... and you are cursed", pf, fill=c2_, outline=(255, 120, 90, 255), h=78),
             pill("Often mixed up with the Hantu Galah (\"pole ghost\")", pf, fill=c1, h=78),
             pill("Long legs that look like tree trunks", pf, fill=c1, h=78),
             pill("Look up at it... your neck may stay stuck", pf, fill=c2_, outline=(255, 120, 90, 255), h=78),
             pill("Walk around its legs. Never between them.", pf, fill=c1, h=78),
             pill("1900: Skeat's \"Malay Magic\": Hantu Tinggi = \"Tall Demons\"", pf, fill=c1, h=78)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a0 + 0.8, a1 + 0.3, a1 + 3.6, a2 + 0.3, a2 + 2.2, a2 + 4.2, a2 + 5.6, a2 + 6.2]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = Hl.frame(t, back=[hill_giant()], fog_k=0.5)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.04 * t / D, cx=600, cy=700) * 0.42
        out = to_img(bg[key])
        fw = flag_wave(t, 190)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 50))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 175))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 330))
        chips_at(out, chips, ts, t, 420, 92)
        return to_arr(out)
    return f


def make_outro(D, caps):
    Hl = hills()
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("looked up?", font(LORA, 112, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Look up", (110, 30, 30, 235)), ("Eyes down", (40, 40, 60, 235)), ("Snap a branch", (120, 80, 20, 235)), ("RUN", (30, 60, 50, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            img = Hl.frame(t, back=[hill_giant()], fog_k=0.5)
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.2, cx=640, cy=600) * 0.45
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
