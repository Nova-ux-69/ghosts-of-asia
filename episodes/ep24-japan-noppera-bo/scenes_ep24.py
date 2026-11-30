"""Ep24 Japan / Noppera-bo - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep24 import *

if os.environ.get("NO_UI"):                       # covers: no timer pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (5, 4, 4)


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, kind="girl", scale=1.3, y=880, tilt=0.0, x=540, bg=DARK):
    img = bface_full(t, jt, kind=kind, scale=scale, y=y, bg=bg, tilt=tilt, x=x)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(255, 236, 210))


def timer(sec):
    sec = max(0, int(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def girl_on_slope(z, side=-3.6, alpha=1.0, pose="stand", sleeve=1.0, face="hidden", flip=False, aura=0.3):
    def g(img, t_):
        S = slope()
        x, y, _ = S.at(z, side)
        if flip:
            x = W - x
        return put_girl(img, x, y, 0.43 / z * 1.6, pose, alpha=alpha, aura=aura, sleeve=sleeve, face=face)
    return g


# ============================================================ PART 1
def make_hook(D, caps):
    Mo = moat()
    hdr = series_header("JAPAN", "PART 1")
    c2 = caps[1][1]
    jt = D - 0.7
    nb = warn("NEVER ASK TO SEE HER FACE", size=46)
    tp = c2 + 1.0                                                       # the glitch: suddenly standing, closer

    def f(t):
        if t >= jt:
            return jump(t, jt, scale=1.3, tilt=-4)
        if t < tp:
            shake_ = 6 * math.sin(t * 18) * (0.5 + 0.5 * math.sin(t * 2.3))      # sobbing shoulders

            def gl(img, t_):
                return put_girl(img, 470 + shake_ * 0.3, 1440, 0.5, "crouch", aura=0.25)
            img = Mo.frame(t, mid=[gl], fog_k=0.6, flicker=0.3 if abs(t - 2.2) < 0.3 else 0.0)
            a = finish(img, t, VIG_H, push=1.08 + 0.12 * t / tp, cx=480, cy=1150)
        else:
            sl = 1.0 - ss(t, tp + 0.5, jt - 0.3)

            def gl(img, t_):
                return put_girl(img, 520, 1840, 0.8, "stand", aura=0.5, sleeve=sl, face="blank")
            glit = t < tp + 0.08
            img = Mo.frame(t, mid=[gl], fog_k=0.6, flicker=1.0)
            a = finish(img, t, VIG_H, push=1.2 + 0.45 * ss(t, tp + 0.2, jt), cx=520, cy=1000 - 40 * ss(t, tp, jt),
                       shake=0.5 if glit else 0.05, flash=0.35 if glit else 0.0)
        out = to_img(a)
        k = ss(t, c2 + 0.1, c2 + 0.4)
        out.alpha_composite(with_alpha(nb, k), (int(W / 2 - nb.width / 2), 1160))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    S = slope()
    t2, t3 = caps[1][1], caps[2][1]
    lbl = pill("紀伊国坂  KII-NO-KUNI-ZAKA", jfont(40), outline=(220, 200, 170, 255), fill=(20, 14, 14, 220), color=(250, 240, 226, 255), h=84)

    def f(t):
        u = t / D
        z = 1.6 + 1.0 * u
        seen = ss(t, t3 - 0.3, t3 + 0.6)

        def hr(img, t_):
            x, y, s_ = S.at(z, 0.6)
            return put_haruto(img, x, y, s_, "walk", phase=(t_ * 0.8) % 1, bike=True)
        flick = seen if (seen >= 1 or int(t * 20) % 2) else seen * 0.3
        img = S.frame(t, mid=[girl_on_slope(13.0, -3.7, alpha=flick, sleeve=1.0), hr], fog_k=0.5)
        zk = ss(t, t3 + 0.6, D)
        gx, gy, _ = S.at(13.0, -3.7)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.04 * u + 1.2 * zk, cx=540 + (gx - 540) * zk, cy=1100 + (gy - 60 - 1100) * zk))
        put_ui(out, "ORDER #0444 - DELIVER IN", timer(238 - 6 * u), "DROP-OFF", "400 M", t, ss(t, 0.2, 0.6) * (1 - zk), y=UI_Y)
        k = ss(t, t2 + 0.3, t2 + 0.7) * (1 - ss(t, t3 - 0.2, t3 + 0.2))
        out.alpha_composite(with_alpha(lbl, k), (int(W / 2 - lbl.width / 2), 1180))
        return to_arr(out)
    return f


def make_rule(D, caps):
    Pc = phonechat()
    c2, c3 = caps[1][1], caps[2][1]
    B = [(Pc.bubble("Haruto, don't take Kii-no-kuni-zaka at night."), False),
         (Pc.bubble("If a girl is crying there, DON'T stop."), False),
         (Pc.bubble("Never ask to see her face."), False),
         (Pc.bubble("If you see one... run to the bright lights. Where the people are."), False),
         (Pc.bubble("ok grandma lol"), True)]
    ts = [c2 + 0.2, c2 + 2.4, c3 + 0.2, c3 + 2.0, D - 1.0]
    bg = {}

    def f(t):
        key = int(t * 10)
        if key not in bg:
            img = Pc.frame(t, B, ts)
            bg.clear(); bg[key] = img
        img = bg[key]
        gl = abs(t - (c3 + 0.3)) < 0.06
        a = finish(img, t, VIG_H, push=1.03 + 0.06 * t / D, cx=540, cy=820, shake=0.4 if gl else 0.0, flash=0.15 if gl else 0.0)
        if gl:
            a = a * np.array([1.2, 0.7, 0.7], np.float32)
        return a
    return f


def make_moat(D, caps):
    S, Mo = slope(), moat()
    c2, c3 = caps[1][1], caps[2][1]
    cut = c2 - 0.2
    ct = 2.4                                                            # false scare: a black cat darts across

    def f(t):
        if t < cut:
            u = t / cut
            z = 2.6 + 1.6 * u

            def hr(img, t_):
                x, y, s_ = S.at(z, 0.5)
                return put_haruto(img, x, y, s_, "walk", phase=(t_ * 0.8) % 1, bike=True)

            def ca(img, t_):
                if ct < t_ < ct + 0.7:
                    k = (t_ - ct) / 0.7
                    return cat(img, -200 + 1500 * k, 1500 - 120 * math.sin(k * math.pi), 1.6, t_)
                return img
            img = S.frame(t, mid=[girl_on_slope(9.0, -3.7, alpha=0.9, pose="crouch"), hr], front=[ca], fog_k=0.6, flicker=1.0)
            hit = abs(t - ct - 0.2) < 0.15
            out = to_img(finish(img, t, VIG_H, push=1.08 + 0.06 * u, cx=520, cy=1050, shake=0.6 if hit else 0.0, flash=0.15 if hit else 0.0))
            put_ui(out, "ORDER #0444 - DELIVER IN", timer(226 - 20 * u), "DROP-OFF", "250 M", t, 1.0, y=UI_Y)
            return to_arr(out)
        tt = t - cut
        wk = ss(tt, 0, 3.0)

        def gl(img, t_):
            return put_girl(img, 470 + 2 * math.sin(t_ * 18), 1440, 0.5, "crouch", aura=0.25)

        def hr(img, t_):
            return put_haruto(img, 1150 - 260 * wk, 2060, 1.25, "walk" if wk < 1 else "stand", phase=(t_ * 0.8) % 1, bike=True)
        img = Mo.frame(t, mid=[gl, hr], fog_k=0.6, flicker=0.4)
        zk = ss(t, c3, D)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.35 * zk, cx=480, cy=1150 - 60 * zk))
        put_ui(out, "ORDER #0444 - DELIVER IN", timer(205 - 6 * tt / (D - cut)), "DROP-OFF", "200 M", t, 1.0 - zk, y=UI_Y)
        return to_arr(out)
    return f


def make_mistake(D, caps):
    Mo = moat()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.6
    rise = c3 - 0.4
    low0, low1 = c3 + 0.5, c3 + 1.6

    def f(t):
        if t >= jt:
            return jump(t, jt, scale=1.35, tilt=5)
        if t < rise:
            def gl(img, t_):
                return put_girl(img, 470 + 2 * math.sin(t_ * 18) * (1 - ss(t_, c2 + 1.6, c2 + 2.2)), 1440, 0.5, "crouch", aura=0.3)
            hx = 890
        else:
            sl = 1.0 - ss(t, low0, low1)

            def gl(img, t_):
                return put_girl(img, 480, 1460, 0.6, "stand", aura=0.45 + 0.3 * (1 - sl), sleeve=sl, face="blank")
            hx = 890

        def hr(img, t_):
            return put_haruto(img, hx, 2060, 1.25, "stand", bike=True)
        img = Mo.frame(t, mid=[gl, hr], fog_k=0.6, flicker=1.0 if t > low1 else 0.3)
        pop = abs(t - rise) < 0.08
        zk = ss(t, low1, jt)
        a = finish(img, t, VIG_H, push=1.08 + 0.05 * t / D + 1.2 * zk, cx=480, cy=1150 - (1150 - 760) * zk,
                   shake=0.5 if pop else 0.04 * zk, flash=0.25 if pop else 0.0)
        out = to_img(a)
        put_ui(out, "ORDER #0444 - DELIVER IN", timer(198 - 4 * t / D), "DROP-OFF", "200 M", t, 1.0 - ss(t, low0 - 0.3, low0), y=UI_Y, danger=True)
        return to_arr(out)
    return f


def make_cliff(D, caps):
    Bo = booth()
    t2, t3 = caps[1][1], caps[2][1]
    jt = D - 1.1
    off = t2 + 0.5                                                      # the light dies
    near0, near1 = t2 + 1.6, t2 + 3.4                                   # the face comes to the glass

    def f(t):
        if t >= jt:
            return jump(t, jt, scale=1.4)
        # outside: she is closer at every flicker (stop-motion)
        st_ = stop_motion(ss(t, 0.6, near0), 4)

        def outside(img, t_):
            if t_ > near0:
                return img
            sc = 0.16 + 0.3 * st_
            return put_girl(img, 600 - 60 * st_, 1180 + 300 * st_, sc, "stand", alpha=0.85, sleeve=0.0, face="blank", aura=0.4)

        def onglass(img, t_):
            if t_ < near0:
                return img
            k = ss(t_, near0, near1)
            put_bface(img, 620, 820, 0.45 + 0.42 * k, t_, kind="girl", aura=0.45, alpha=min(1.0, k * 1.6))
            if k > 0.7:
                pk = ss(t_, near1 - 0.4, near1 + 0.3)
                palm(img, 340, 930, 0.9, alpha=pk)
                palm(img, 900, 900, 0.9, flip=True, alpha=pk)
            return img
        light = 1.0 - ss(t, off, off + 0.15)
        img = Bo.frame(t, outside=[outside], on_glass=[onglass], light=light, flicker=1.0 if off - 0.8 < t < off else 0.0)
        hit = abs(t - near1) < 0.12
        zk = ss(t, t3, jt)
        out = to_img(finish(img, t, VIG_H, push=1.03 + 0.25 * zk, cx=620, cy=860, shake=0.6 if hit else (0.3 if t < 0.8 else 0.0), flash=0.2 if hit else 0.0))
        put_ui(out, "ORDER #0444", "LATE", "DROP-OFF", "150 M", t, ss(t, 0.3, 0.6) * (1 - zk), y=UI_Y, danger=True)
        return to_arr(out)
    return f


# ============================================================ PART 2
def booth_face(x=620, y=820, sc=0.87, palms=1.0):
    def g(img, t_):
        put_bface(img, x, y, sc, t_, kind="girl", aura=0.45)
        if palms > 0:
            palm(img, x - 280, 930, 0.9, alpha=palms)
            palm(img, x + 280, 900, 0.9, flip=True, alpha=palms)
        return img
    return g


def make_recap(D, caps):
    Bo = booth()
    hdr = series_header("JAPAN", "PART 2")

    def f(t):
        img = Bo.frame(t, on_glass=[booth_face()], light=0.0)
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=600, cy=900))
        put_header(out, hdr, t)
        put_ui(out, "ORDER #0444", "LATE", "DROP-OFF", "150 M", t, ss(t, 2.0, 2.4), y=1150, danger=True)
        return to_arr(out)
    return f


def make_glass(D, caps):
    Bo, S = booth(), slope()
    c2, c3 = caps[1][1], caps[2][1]
    taps = [c2 + 0.75, c2 + 1.25, c2 + 1.75]
    cut = c3 - 0.1

    def f(t):
        if t < cut:
            sx = 620 - 200 * ss(t, 0.3, c2 - 0.2)
            smear = ss(t, 0.3, c2 - 0.2)

            def sm(img, t_):
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(ov).rounded_rectangle([sx + 120, 640, 640 + 120, 1000], 120, fill=(230, 236, 230, int(40 * smear)))
                img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
                return img

            def tap(img, t_):
                for tp in taps:
                    if tp - 0.15 < t_ < tp + 0.25:
                        k = 1 - abs(t_ - tp) / 0.25
                        palm(img, 640, 1000 - 30 * k, 1.1)
                return img
            img = Bo.frame(t, on_glass=[booth_face(sx, 820, 0.87, palms=1 - ss(t, c2 - 0.6, c2)), sm, tap], light=0.0)
            hit = any(abs(t - tp) < 0.07 for tp in taps)
            return finish(img, t, VIG_H, push=1.06 + 0.1 * ss(t, c2, cut), cx=560, cy=900, shake=0.7 if hit else 0.0, flash=0.12 if hit else 0.0)
        tt = t - cut
        u = tt / (D - cut)

        def hr(img, t_):
            x, y, s_ = S.at(1.3 + 1.8 * u, 0.4)
            return put_haruto(img, x, y, s_, "run", phase=(t_ * 2.2) % 1)
        img = S.frame(t, mid=[girl_on_slope(5.0 - 2.0 * stop_motion(u, 3), -3.6, sleeve=0.0, face="blank", aura=0.5), hr], fog_k=0.6, flicker=0.6, stall=1.0)
        sx_, sy_ = S.stall
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.5 * ss(tt, 1.5, D - cut), cx=540 + (sx_ - 540) * ss(tt, 1.5, D - cut), cy=1000 + (sy_ - 1000) * ss(tt, 1.5, D - cut)))
        return to_arr(out)
    return f


def man_front(wipe=0.0, feat=1.0):
    """The soba man turned to us: body + head; feat = his normal face (eyes, brows, nose, a kind smile) which the
    hand wipes away from the top down (wipe 0..1)."""
    def g(img, t_):
        img.alpha_composite(oldman(1), (240, 780))
        hx, hy, sc = 540, 990, 0.4
        put_bface(img, hx, hy, sc, t_, kind="old", aura=0.25)
        if feat > 0:
            cut_y = hy - 140 + 320 * wipe
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            col = (40, 28, 24, 255)
            for sg in (-1, 1):
                d.line([(hx + sg * 22, hy - 54), (hx + sg * 62, hy - 60)], fill=(110, 104, 98, 255), width=8)
                d.ellipse([hx + sg * 42 - 11, hy - 38, hx + sg * 42 + 11, hy - 24], fill=col)
            d.line([(hx, hy - 20), (hx - 8, hy + 30), (hx + 6, hy + 34)], fill=(150, 120, 100, 255), width=5)
            d.arc([hx - 40, hy + 30, hx + 40, hy + 80], 20, 160, fill=col, width=6)
            a = np.asarray(ov).copy(); a[:int(max(0, cut_y))] = 0
            img.alpha_composite(Image.fromarray(a, "RGBA"))
        if 0 < wipe < 1:
            palm(img, hx, hy - 120 + 320 * wipe, 0.6, skin=(206, 186, 160))
        return img
    return g


def make_soba(D, caps):
    Y = yatai()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.8
    turn = c3 + 1.5                                                     # "Was it..."
    w0, w1 = turn + 0.9, turn + 1.7                                     # "...like THIS?" - the wipe

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="old", scale=1.35, tilt=-4)
        if t < turn:
            man = [lambda img, t_: (img.alpha_composite(oldman(0), (240, 780)) or img)]
        else:
            man = [man_front(ss(t, w0, w1), feat=1.0 if t < w1 else 0.0)]
        hk = ss(t, 0, 1.2)

        def hr(img, t_):
            return put_haruto(img, 40 + 60 * hk, 2120, 1.25, "stand", gasp=0.6)
        img = Y.frame(t, man=man, front=[hr], lantern=1.0, sway=1.0 if t > c2 else 0.0)
        zk = ss(t, turn - 0.2, jt)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.03 * t / D + 1.1 * zk, cx=560 - 20 * zk, cy=1100 - 120 * zk,
                            shake=0.3 if c2 < t < c2 + 0.4 else 0.0))
        put_ui(out, "ORDER #0444", "LATE", "DROP-OFF", "40 M", t, (1 - ss(t, turn - 0.6, turn)), y=UI_Y, danger=True)
        return to_arr(out)
    return f


def make_run(D, caps):
    Y, S, Pc = yatai(), slope(), phonechat()
    c2, c3 = caps[1][1], caps[2][1]
    b = Pc.bubble("If you see one... run to the bright lights. Where the people are.")
    b = sc_spr(b, 1.5)

    def f(t):
        if t < c2 - 0.2:                                                # the lantern goes out
            k = 1 - ss(t, 0.5, 0.7)
            img = Y.frame(t, man=[man_front(0.0, feat=0.0)], lantern=k, steam=k)
            a = finish(img, t, VIG_H, push=1.4, cx=540, cy=980, flash=0.0)
            return a * (0.25 + 0.75 * k)
        u = ss(t, c2 - 0.2, D)
        z = 1.3 + 2.4 * u
        steps = stop_motion(u, 4)

        def hr(img, t_):
            x, y, s_ = S.at(z, -0.4)
            return put_haruto(img, W - x, y, s_, "run", phase=(t_ * 2.4) % 1)
        gs = [girl_on_slope(zz, -3.7, sleeve=0.0, face="blank", flip=True, aura=0.5, alpha=1.0 if steps >= i / 4 else 0.0)
              for i, zz in enumerate((14.0, 8.0, 5.0, 3.2), start=1)]
        img = S.frame(t, mid=gs + [hr], fog_k=0.6, flicker=0.8, stall=0.0, flip=True, station=ss(t, c2, c2 + 1.0))
        hit = any(abs(t - (c2 - 0.2 + (D - c2 + 0.2) * i / 4)) < 0.06 for i in range(1, 4))
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.08 * u, cx=540, cy=1000, shake=0.4 if hit else 0.1, flash=0.12 if hit else 0.0))
        k = ss(t, c2 + 0.1, c2 + 0.4) * (1 - ss(t, c3 - 0.3, c3))
        out.alpha_composite(with_alpha(b, k), (int(W / 2 - b.width / 2), 1060))
        put_ui(out, "LAST TRAIN", timer(80 - 40 * u), "STATION", f"{int(600 - 550 * u)} M", t, ss(t, c3 - 0.2, c3 + 0.2), y=UI_Y, danger=True, icon="train")
        return to_arr(out)
    return f


def make_twist(D, caps):
    Tr = train()
    c2, c3 = caps[1][1], caps[2][1]
    up = c3 + 1.1
    jt = D - 0.9
    tag = pill("THE LAST TRAIN", font(INTER_M, 34), outline=(220, 200, 160, 255), fill=(40, 30, 20, 200), h=66)

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="man", scale=1.35, tilt=3)
        u = 1 if t >= up else 0

        def ppl(img, t_):
            for i in range(5):
                img.alpha_composite(passenger(i, u), (40 + i * 200, Tr.seat_y - 600))
            return img
        img = Tr.frame(t, people=[ppl], light=1.0, flicker=1.0 if up - 0.5 < t < up else 0.0)
        zk = ss(t, up + 0.3, jt)
        hit = abs(t - up) < 0.1
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.03 * t / D + 1.3 * zk, cx=540, cy=900 - 280 * zk, shake=0.6 if hit else 0.05, flash=0.2 if hit else 0.0))
        out.alpha_composite(with_alpha(tag, ss(t, 0, 0.4) * (1 - ss(t, 2.4, 2.8))), (int(W / 2 - tag.width / 2), 1180))
        return to_arr(out)
    return f


def make_explain(D, caps):
    S = slope()
    title = text_img("NOPPERA-BŌ", font(LORA, 116, "Bold"), fill=(250, 244, 232, 255), glow=(200, 60, 30, 230), pad=20)
    jp = text_img("のっぺらぼう", jfont(48), fill=(250, 226, 200, 255), pad=10)
    sub = text_img("Japan's faceless ghost", font(INTER_SB, 40), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 34)
    c1, c2_ = (34, 22, 30, 235), (110, 20, 24, 235)
    chips = [pill("A yokai that looks like a normal person...", pf, fill=c1, h=76),
             pill("...until it shows you: no eyes, no nose, no mouth", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Lafcadio Hearn, \"Kwaidan\" (1904): the tale \"Mujina\"", pf, fill=c1, h=76),
             pill("Set on Kii-no-kuni-zaka, Akasaka, by the old moat", pf, fill=c1, h=76),
             pill("A crying girl... then a soba seller: \"Like THIS?\"", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("His face went smooth \"like an egg\"... the light went out", pf, fill=c1, h=76),
             pill("Old tales: often a mujina (badger) or fox in disguise", pf, fill=c1, h=76),
             pill("It loves to scare people, but rarely hurts them", pf, fill=c1, h=76)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a1 + 0.3, a1 + 2.6, a2 + 0.2, a2 + 1.8, a2 + 3.6, a2 + 5.4, a2 + 7.0, a2 + 8.2]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = S.frame(t, mid=[girl_on_slope(6.0, -3.6, sleeve=0.0, face="blank", aura=0.4)], fog_k=0.5)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.04 * t / D, cx=500, cy=900) * 0.4
        out = to_img(bg[key])
        fw = flag_wave(t, 170)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 150))
        out.alpha_composite(with_alpha(jp, ss(t, 0.4, 1.0)), (int(W / 2 - jp.width / 2), 300))
        out.alpha_composite(with_alpha(sub, ss(t, 0.6, 1.2)), (int(W / 2 - sub.width / 2), 372))
        chips_at(out, chips, ts, t, 450, 104)
        return to_arr(out)
    return f


def make_outro(D, caps):
    S = slope()
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("stopped for her?", font(LORA, 104, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Stop", (110, 30, 30, 235)), ("Keep walking", (40, 40, 60, 235)), ("Run to the light", (120, 80, 20, 235)), ("Call Grandma", (30, 60, 50, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            img = S.frame(t, fog_k=0.5)
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.2, cx=600, cy=700) * 0.45
        out = to_img(bg[key])
        fw = flag_wave(t, 170)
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
