"""Ep27 Indonesia / Genderuwo - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep27 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (5, 3, 3)
MSGS1 = ["Le, are you near the old pabrik gula?", "Something lives in the big gayam tree there.",
         "It throws stones to play. NEVER throw them back.", "If someone you love calls from the dark, DON'T answer."]
MSGS2 = MSGS1 + ["If it uses Ibu's voice... ask it something ONLY she would know."]


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, scale=1.3, y=880, tilt=0.0, x=540, bg=DARK):
    img = gface_full(t, jt, scale=scale, y=y, bg=bg, tilt=tilt, x=x)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(255, 210, 170))


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def tok_word(out, t, tt, x, y, red=False):
    k = ss(t, tt, tt + 0.08) * (1 - ss(t, tt + 0.7, tt + 1.0))
    if k > 0:
        big_text(out, "TOK", x, y - 30 * ss(t, tt, tt + 1.0), k, red=red, sc=0.9)


def bima_on_rails(u):
    """Plate position + scale for a point u (0 = near, bottom left; 1 = at the factory door) along the rails."""
    x = 300 + u * 1200 + 180 * math.sin(u * 2.2)
    y = H + 20 - u * (H + 20 - (Yard.GY + 240))
    return x, y, 1.15 * (1 - u) + 0.32 * u


def tree_eyes(img, t, cam, k, dx=0):
    """Two red eyes deep in the gayam crown (the giant sitting in the branches) + a faint hulking shape."""
    if k <= 0:
        return img
    Y = yard()
    x, y = Y.crown[0] + 60 + dx - cam, Y.crown[1] + 120
    sil = sc_spr(tint(genderuwo("stand", eyes=0), (0.35, 0.3, 0.3)), 0.42)
    img.alpha_composite(with_alpha(sil, 0.55 * k), (int(x - sil.width / 2), int(y - 150)))
    red_eye(img, x - 18, y, k, 1.0); red_eye(img, x + 18, y, k, 1.0)
    return img


# ============================================================ PART 1
def make_hook(D, caps):
    hdr = series_header("INDONESIA", "PART 1")
    Y = yard()
    c2 = caps[1][1]
    jt = D - 0.7
    toks = [(0.9, 380, 1600), (1.8, 760, 1540), (2.6, 560, 1700), (3.3, 880, 1660)]
    bigstep = [c2 - 0.1, c2 + 0.5]

    def f(t):
        if t >= jt:
            return jump(t, jt, scale=1.3)
        cam = 120 + 40 * t / D

        def giant(img, t_, cam_):
            k = ss(t_, bigstep[0] - 0.05, bigstep[0])
            if k <= 0:
                return tree_eyes(img, t_, cam_, ss(t_, 3.6, 4.2))
            st = stop_motion(ss(t_, bigstep[0], bigstep[1] + 0.2), 2)
            put_gend(img, 560 + 60 * st, 1420 + 120 * st, 0.4 + 0.16 * st, "stand", eyes=1.0, aura=0.6)
            return img
        img = Y.frame(cam, t, mid=[giant], front=[lambda i, t_, c_: pebbles_fall(i, t_, toks, 0)], fog_k=0.6)
        hit = any(abs(t - s_) < 0.06 for s_ in bigstep)
        a = finish(img, t, VIG_H, push=1.08 + 0.05 * t / D + 0.12 * ss(t, c2, jt), cx=540, cy=1000, shake=0.6 if hit else 0.0, flash=0.25 if hit else 0.0, flash_col=(255, 90, 40))
        out = to_img(a)
        for tt, x, y in toks:
            tok_word(out, t, tt, x, y - 700)
        if t > c2:
            w_ = warn("NEVER THROW THEM BACK", size=46)
            out.alpha_composite(with_alpha(w_, ss(t, c2 + 0.2, c2 + 0.5)), (int(W / 2 - w_.width / 2), 1150))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    Y = yard()
    t2, t3 = caps[1][1], caps[2][1]
    lbl = pill("CENTRAL JAVA  ·  3:02 AM", font(INTER_SB, 38), outline=(220, 200, 170, 255), fill=(20, 14, 14, 220), color=(250, 240, 226, 255), h=84)
    note = Image.new("RGBA", (640, 150), (0, 0, 0, 0)); nd = ImageDraw.Draw(note)
    nd.rounded_rectangle([0, 0, 639, 149], 40, fill=(20, 24, 22, 235), outline=(60, 200, 150, 255), width=4)
    nd.ellipse([24, 30, 114, 120], fill=(60, 200, 150, 255))
    nd.text((69, 75), "M", font=font(INTER_SB, 48), fill=(20, 40, 30, 255), anchor="mm")
    nd.text((140, 52), "Mbah Kung", font=font(INTER_SB, 42), fill=(250, 246, 240, 255), anchor="lm")
    nd.text((140, 106), "3 new messages", font=font(INTER_M, 30), fill=(190, 200, 196, 255), anchor="lm")
    bk = {k: bike(k) for k in (0.0, 1.0)}

    def f(t):
        u = t / D
        cam = 60 + 380 * ss(t, t2 - 0.5, t2 + 2.5)

        def eyes_(img, t_, c_):                                        # the viewer sees it first
            return tree_eyes(img, t_, c_, ss(t_, t3 + 0.8, t3 + 1.4) * (0.7 + 0.3 * math.sin(t_ * 3)))

        def hero(img, t_, c_):
            bx = 640 - c_ + 30 * ss(t_, 0.5, t2)
            if t_ < t2 + 0.5:
                sm = 1.0 if (t_ < 2.6 and math.sin(t_ * 9) > 0) else 0.0
                b = bk[sm]
                img.alpha_composite(sc_spr(b, 0.8), (int(bx - 250), int(1400 - 320)))
                put_bima(img, bx + 40, 1420, 0.7, "stand", back=False, gasp=0.2)
            else:
                v = ss(t_, t2 + 0.5, D)
                put_bima(img, 900 - c_ + 300 * v, 1440 - 40 * v, 0.7 - 0.12 * v, "walk", back=True, phase=t_ * 1.6, phone=t_ > t3)
            return img
        img = Y.frame(cam, t, mid=[eyes_], front=[hero, lambda i, t_, c_: grass_front(i, t_, 0.8)], fog_k=0.5)
        out = to_img(finish(img, t, VIG_H, push=1.06 + 0.04 * u, cx=540, cy=1050))
        k = ss(t, 0.3, 0.7) * (1 - ss(t, t2 - 0.2, t2 + 0.2))
        out.alpha_composite(with_alpha(lbl, k), (int(W / 2 - lbl.width / 2), 1160))
        kc = ss(t, t3 - 0.3, t3) * (1 - ss(t, D - 0.4, D))
        if kc > 0:
            out.alpha_composite(with_alpha(note, kc), (int(W / 2 - note.width / 2), int(1080 + 8 * math.sin(t * 20) * (t < t3 + 0.8))))
        put_ui(out, 2.0, 0, t, ss(t, t2 - 0.2, t2 + 0.3), y=UI_Y, clock="03:02")
        return to_arr(out)
    return f


def make_rule(D, caps):
    Y = yard()
    c2, c3 = caps[1][1], caps[2][1]
    bg = {}
    s1 = warn("NEVER THROW THEM BACK", size=44)
    s2 = warn("DON'T ANSWER", size=44)

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = Y.frame(300, t, fog_k=0.5)
            img = img.filter(ImageFilter.GaussianBlur(10))
            bg.clear(); bg[key] = to_img(to_arr(img) * 0.45)
        img = bg[key].copy()
        shown = 2 + (t >= c2 - 0.2) + (t >= c3 - 0.2)
        ch = chat_screen(MSGS1, shown, t, battery=6, typing=(t < 1.0))
        sc = 1.12
        chs = sc_spr(ch, sc)
        pop = ss(t, 0, 0.4)
        img.alpha_composite(with_alpha(chs, pop), (int(W / 2 - chs.width / 2), int(300 + 60 * (1 - pop))))
        out = to_img(finish(img, t, VIG_H, push=1.02 + 0.03 * t / D, cx=540, cy=900))
        if c2 + 1.2 < t < c3:
            out.alpha_composite(with_alpha(s1, ss(t, c2 + 1.2, c2 + 1.5)), (int(W / 2 - s1.width / 2), 170))
        if t > c3 + 1.6:
            out.alpha_composite(with_alpha(s2, ss(t, c3 + 1.6, c3 + 1.9)), (int(W / 2 - s2.width / 2), 170))
        gl = abs(t - (c3 + 0.3)) < 0.06
        if gl:
            out = to_img(to_arr(out) * np.array([1.25, 0.7, 0.7], np.float32))
        return to_arr(out)
    return f


def make_yard(D, caps):
    Y = yard()
    c2, c3 = caps[1][1], caps[2][1]
    t1, t2_ = c2 + 0.05, c2 + 1.85
    bat_t = 1.4

    def f(t):
        if t < c3 - 0.1:
            v = ss(t, 0, c3)
            cam = 380 + 260 * v
            bx, by, bs = cam + 420 + 140 * v, 1470 - 40 * v, 0.62 - 0.1 * v
            toks = [(t1, bx - 130, by + 20), (t2_, bx + 120, by - 60)]

            def hero(img, t_, c_):
                stopk = 1.0 if t_ > t1 else 0.0
                put_bima(img, bx - c_, by, bs, "walk" if t_ < t1 - 0.2 else "stand", back=True, phase=t_ * 1.6)
                return img
            img = Y.frame(cam, t, bats=bat_t, front=[hero, lambda i, t_, c_: pebbles_fall(i, t_, toks, c_), lambda i, t_, c_: grass_front(i, t_, 0.7, seed=5)], fog_k=0.5)
            bat_hit = abs(t - bat_t - 0.1) < 0.07
            a = finish(img, t, VIG_H, push=1.2 + 0.06 * v + 0.05 * ss(t, t1, t1 + 0.3), cx=540, cy=1250, shake=0.6 if bat_hit else 0.0)
            out = to_img(a)
            tok_word(out, t, t1, 300, 700)
            tok_word(out, t, t2_, 780, 620)
            n = (t >= t1) + (t >= t2_)
            put_ui(out, 1.6 - 0.2 * v, n, t, 1.0, y=UI_Y, clock="03:09")
            return to_arr(out)
        # the eyes open in the gayam crown - close shot
        u = ss(t, c3, D)
        cam = 60
        img = Y.frame(cam, t, fog_k=0.4)
        k = ss(t, c3 + 1.6, c3 + 1.9)
        tree_eyes(img, t, cam, k)
        out = to_img(finish(img, t, VIG_H, push=1.9 + 0.35 * u, cx=Y.crown[0] + 60 - cam, cy=Y.crown[1] + 120, shake=0.5 if abs(t - c3 - 1.65) < 0.08 else 0.0))
        put_ui(out, 1.4, 2, t, 1.0, y=UI_Y, clock="03:10")
        return to_arr(out)
    return f


def make_mistake(D, caps):
    Y = yard()
    c2 = caps[1][1]
    voice_t = c2 + 2.2                                                  # "...his mother called"

    def f(t):
        if t < c2 - 0.2:                                                # he throws a stone into the dark (front view)
            cam = 640
            th = ss(t, 0.9, 1.3)
            bx, by = 1080 + 80, 1440

            def hero(img, t_, c_):
                pose = "throw" if 0.7 < t_ < 1.5 else "stand"
                put_bima(img, bx - c_, by, 0.78, pose, back=False, gasp=0.2 if t_ < 0.7 else 0.0)
                if t_ > 1.3:                                            # the stone flies into the dark
                    u = ss(t_, 1.3, 2.3)
                    x = bx - c_ + 160 - 600 * u; y = by - 900 - 200 * math.sin(math.pi * u) + 100 * u
                    pebble_icon(ImageDraw.Draw(img), x, y, 14 * (1 - 0.7 * u), (150, 130, 110, 255))
                return img
            img = Y.frame(cam, t, front=[hero, lambda i, t_, c_: grass_front(i, t_, 0.7, seed=9)], fog_k=0.6)
            out = to_img(finish(img, t, VIG_H, push=1.1 + 0.03 * t, cx=560, cy=1000))
            put_ui(out, 1.3, 3, t, 1.0, y=UI_Y, clock="03:11", danger=True)
            return to_arr(out)
        # silence... then a huge shape passes behind the factory windows and "Ibu" calls
        u = ss(t, c2 - 0.2, D)
        cam = 980 + 120 * u
        wk = [0.0] * 6
        px = ss(t, c2 + 0.8, voice_t + 1.5) * 5.5                       # the shape moves window to window
        for i in range(6):
            wk[i] = max(0.0, 1 - abs(i - px)) if t > c2 + 0.8 else 0.0

        def shape(img, t_, c_):
            if t_ > c2 + 0.8 and px < 5.6:
                i = int(px); fr = px - i
                wx, wy = Y.windows[min(5, i)]
                x = wx + fr * 160 - c_
                sil = sc_spr(tint(genderuwo("stride", phase=t_ * 1.3, eyes=0), (0.15, 0.1, 0.1)), 0.28)
                img.alpha_composite(sil, (int(x - sil.width / 2), int(wy - 170)))
                red_eye(img, x - 8, wy - 70, 1.0, 0.6); red_eye(img, x + 8, wy - 70, 1.0, 0.6)
            return img
        img = Y.frame(cam, t, wins=wk, mid=[shape], fog_k=0.6, lamp=0.7)
        out = to_img(finish(img, t, VIG_H, push=1.6 + 0.12 * u, cx=640, cy=1020))
        if t > voice_t:
            big_text(out, "“Bima... come here.”", 540, 1180, ss(t, voice_t, voice_t + 0.3) * (1 - ss(t, D - 0.4, D)), red=True, sc=0.6)
        put_ui(out, 1.3, 3, t, 1.0, y=UI_Y, clock="03:11", danger=True)
        return to_arr(out)
    return f


def furnace_legs(img, t, k, x):
    """Huge hairy legs walking past outside the furnace mouth (only the lower body shows through the arch)."""
    if k <= 0:
        return img
    put_gend(img, x, 1560, 1.05, "stride", phase=t * 1.2, eyes=0)
    return img


def make_cliff(D, caps):
    Fu = furnace()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 1.1
    leg_a, leg_b = c2 + 0.2, c2 + 1.6
    hand_t = c2 + 2.0

    def f(t):
        if t >= jt:
            return jump(t, jt, scale=1.4, tilt=180 if False else 0)

        def legs(img, t_):
            if leg_a < t_:
                st = stop_motion(ss(t_, leg_a, leg_b), 4)
                x = 1250 - 700 * st if t_ < leg_b + 0.2 else 560
                furnace_legs(img, t_, 1.0, x)
            return img

        def hand_(img, t_):
            if t_ > hand_t:
                cl = ss(t_, hand_t, hand_t + 0.6)
                hd = sc_spr(hairy_hand(cl), 0.8)
                rglow(img, Fu.ax0 + 420, Fu.ay0 + 120, 260, (255, 60, 30), 0.35 * cl)
                img.alpha_composite(hd, (int(Fu.ax0 + 60), int(Fu.ay0 - 260 + 40 * (1 - cl))))
            return img
        img = Fu.frame(t, outside=[legs], mid=[hand_], breath=1.0 if t < c3 else 0.0)
        hit = abs(t - hand_t) < 0.08
        out = to_img(finish(img, t, VIG_H, push=1.03 + 0.08 * t / D, cx=540, cy=1050, shake=0.7 if hit else 0.0))
        if t < c2:
            w_ = warn("HOLD YOUR BREATH", col=(40, 40, 60, 235), oc=(200, 200, 230, 255), size=44)
            out.alpha_composite(with_alpha(w_, ss(t, 1.2, 1.5)), (int(W / 2 - w_.width / 2), 1180))
        if t > c3 + 0.5:
            big_text(out, "“Bima, it's me.”", 540, 1180, ss(t, c3 + 0.5, c3 + 0.8) * (1 - ss(t, c3 + 3.0, c3 + 3.3)), red=True, sc=0.6)
        if t > c3 + 3.2:
            w_ = warn("ANSWER... OR STAY SILENT?", size=44)
            out.alpha_composite(with_alpha(w_, ss(t, c3 + 3.2, c3 + 3.5)), (int(W / 2 - w_.width / 2), 1180))
        put_ui(out, 1.2, 4, t, 1.0, y=UI_Y, clock="03:14", danger=True)
        return to_arr(out)
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    hdr = series_header("INDONESIA", "PART 2")
    Fu = furnace()

    def f(t):
        def hand_(img, t_):
            hd = sc_spr(hairy_hand(1.0), 0.8)
            rglow(img, Fu.ax0 + 420, Fu.ay0 + 120, 260, (255, 60, 30), 0.35)
            img.alpha_composite(hd, (int(Fu.ax0 + 60), int(Fu.ay0 - 260)))
            return img
        img = Fu.frame(t, outside=[lambda i, t_: furnace_legs(i, t_, 1.0, 560)], mid=[hand_], breath=1.0)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.05 * t / D, cx=540, cy=1050))
        put_header(out, hdr, t)
        put_ui(out, 1.2, 4, t, ss(t, 2.0, 2.4), y=1120, danger=True, clock="03:14")
        return to_arr(out)
    return f


def make_voice(D, caps):
    Fu = furnace()
    c2, c3 = caps[1][1], caps[2][1]
    laugh = c3 + 0.9
    jt = c3 + 1.5
    bgc = {}

    def f(t):
        if jt <= t < jt + 0.7:
            return jump(t, jt, scale=1.45, tilt=-8)
        if t < c2 - 0.1:                                                # Mbah's last text
            if "bg" not in bgc:
                b = Fu.frame(0.0).filter(ImageFilter.GaussianBlur(14))
                bgc["bg"] = to_img(to_arr(b) * 0.45)
            img = bgc["bg"].copy()
            ch = chat_screen(MSGS2, 5, t, battery=2, typing=False)
            chs = sc_spr(ch, 1.12)
            img.alpha_composite(chs, (int(W / 2 - chs.width / 2), 260))
            out = to_img(finish(img, t, VIG_H, push=1.03 + 0.05 * t, cx=540, cy=1100))
            return to_arr(out)
        if t < c3 - 0.1:                                                # Bima whispers his question (phone light on his face)
            img = Fu.frame(t, breath=0.0)
            img = to_img(to_arr(img) * 0.55)
            put_bima(img, 540, 1960, 1.45, "crouch", back=False, phone=True, gasp=0.3)
            out = to_img(finish(img, t, VIG_H, push=1.05 + 0.04 * (t - c2), cx=540, cy=1150))
            big_text(out, "“What's my sister's name?”", 540, 1180, ss(t, c2 + 0.2, c2 + 0.5), sc=0.55)
            return to_arr(out)
        u = ss(t, c3, jt)                                               # silence; the hand slides away... a face lowers

        def face_(img, t_):
            k = ss(t_, laugh, jt)
            if k > 0:
                put_gface(img, 540, 700 + 500 * k, 0.9, tilt=180, aura=0.6, alpha=min(1, k * 1.5))
            return img
        img = Fu.frame(t, outside=[lambda i, t_: furnace_legs(i, t_, 1.0, 560)], mid=[face_])
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.15 * u, cx=540, cy=1050, shake=0.3 if t > laugh else 0.0))
        if t >= jt + 0.7:
            w_ = warn("IT DIDN'T KNOW", size=46)
            out.alpha_composite(with_alpha(w_, ss(t, jt + 0.7, jt + 1.0)), (int(W / 2 - w_.width / 2), 1180))
        return to_arr(out)
    return f


def make_run(D, caps):
    Y = yard()
    c2 = caps[1][1]

    def f(t):
        u = t / D
        cam = 1080 - 900 * u
        r = np.random.default_rng(int(t * 7))

        def chase(img, t_, c_):
            hx = 900 - c_ + 120                                         # Bima stays near the middle of the frame
            hx = W * 0.42
            gx = W * 0.42 + 640 - 380 * stop_motion(ss(t_, c2 - 0.8, D), 4)
            put_gend(img, gx, 1880, 0.95, "stride", phase=t_ * 1.6, eyes=1.0, aura=0.4)
            put_bima(img, hx, 1800, 0.95, "run", back=False, phase=t_ * 3.0, flip=True, gasp=0.6)
            return img
        stones = [(c2 + 0.2 + 0.45 * k, 160 + 170 * ((k * 37) % 5), 1780 + 30 * (k % 3)) for k in range(8)] + [(0.8, 300, 1760), (2.0, 700, 1800)]
        img = Y.frame(cam, t, front=[chase, lambda i, t_, c_: pebbles_fall(i, t_, stones, 0), lambda i, t_, c_: grass_front(i, t_, 0.9, seed=int(t_ * 3))], fog_k=0.5)
        hit = any(abs(t - s_[0]) < 0.05 for s_ in stones)
        out = to_img(finish(img, t, VIG_H, push=1.12, cx=540, cy=1150, shake=0.5 if hit else 0.25))
        put_ui(out, 0.9 - 0.6 * u, 5, t, 1.0, y=UI_Y, clock="03:2" + str(int(2 + 5 * u)), danger=True)
        return to_arr(out)
    return f


def make_gate(D, caps):
    G = gate()
    c2, c3 = caps[1][1], caps[2][1]
    boom = c3 + 1.5

    def f(t):
        dawn = 0.0 if t < boom else ss(t, boom, D) * 0.9
        u = t / D

        def people(img, t_):
            put_mbah(img, 700, 1540, 0.7)
            v = ss(t_, 0.3, c2)
            put_bima(img, 420 + 40 * v, 1620 + 260 * v, 0.6 + 0.35 * v, "run" if v < 1 else "stand", back=False, phase=t_ * 3, gasp=0.5)
            return img

        def dark_eyes(img, t_):                                          # voices from the dark behind him
            k = (1 - ss(t_, boom, boom + 0.5))
            if t_ > c2 and k > 0:
                for i, (x, y) in enumerate(((140, 1240), (980, 1200), (300, 1080))):
                    kk = ss(t_, c2 + i * 1.0, c2 + i * 1.0 + 0.3) * k
                    red_eye(img, x - 16, y, kk, 0.9); red_eye(img, x + 16, y, kk, 0.9)
            return img
        img = G.frame(t, dawn=dawn, mid=[dark_eyes, people])
        if t > boom - 0.05:
            bx, by = G.bedug
            img = rglow(img, bx, by, 260, (255, 220, 160), 0.5 * (1 - ss(t, boom, boom + 1.2)))
        hit = abs(t - boom) < 0.1
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.05 * u, cx=540, cy=1150, shake=0.8 if hit else 0.0, flash=0.3 if hit else 0.0, flash_col=(255, 230, 200)))
        if 0.8 < t < c2:
            w_ = warn("DON'T LOOK BACK", size=46)
            out.alpha_composite(with_alpha(w_, ss(t, 0.8, 1.1)), (int(W / 2 - w_.width / 2), 1180))
        if c2 < t < c3:
            names = ["“Bima...”", "“Le...”", "“Bima!”"]
            for i, nm in enumerate(names):
                tt = c2 + 0.3 + i * 1.0
                big_text(out, nm, [260, 820, 420][i], [520, 600, 700][i], ss(t, tt, tt + 0.2) * (1 - ss(t, tt + 0.9, tt + 1.1)), red=True, sc=0.55)
        if t > boom:
            big_text(out, "DUM!", 540, 640, ss(t, boom, boom + 0.1) * (1 - ss(t, boom + 0.8, boom + 1.1)), sc=1.2)
            w_ = warn("SUBUH  04:21", col=(30, 60, 40, 235), oc=(180, 240, 200, 255), size=44)
            out.alpha_composite(with_alpha(w_, ss(t, boom + 0.6, boom + 0.9)), (int(W / 2 - w_.width / 2), 1180))
        return to_arr(out)
    return f


def make_twist(D, caps):
    Rm = room()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.9
    tok_t = 1.15

    def f(t):
        if t >= jt:
            return jump(t, jt, scale=1.35)
        x0, y0, x1, y1 = Rm.win

        def outside(img, t_):
            if t_ > c2 + 0.6:                                           # a small shape at the window, then the giant behind
                k = ss(t_, c2 + 0.6, c2 + 1.2)
                d = ImageDraw.Draw(img)
                d.ellipse([760 - 70, 640 - 70, 760 + 70, 640 + 80], fill=(30, 20, 20, int(255 * k)))
                d.rectangle([760 - 90, 700, 760 + 90, 900], fill=(30, 20, 20, int(255 * k)))
                if t_ > c3 + 1.0:
                    kk = ss(t_, c3 + 1.0, c3 + 1.6)
                    sil = sc_spr(tint(genderuwo("stand", eyes=0), (0.25, 0.2, 0.2)), 0.55)
                    img.alpha_composite(with_alpha(sil, kk), (int(760 - sil.width / 2), int(380)))
                    red_eye(img, 742, 570, kk, 1.0); red_eye(img, 778, 570, kk, 1.0)
            return img

        def people(img, t_):
            sari(img, 330, 1290, 0.95)
            put_bima(img, 700, 1330, 0.7, "crouch", back=False, gasp=0.4 if t_ > tok_t else 0.0)
            return img

        def dust(img, t_):
            if tok_t < t_ < tok_t + 1.5:
                d = ImageDraw.Draw(img)
                for k in range(30):
                    x = 200 + (k * 97) % 700; y = 60 + (t_ - tok_t) * (300 + (k % 5) * 80)
                    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 170, 130, 150))
            return img
        if c3 - 0.1 < t < c3 + 1.0:                                     # cut: Sari IS asleep beside him
            img = Rm.frame(t, mid=[people])
            out = to_img(finish(img, t, VIG_H, push=1.6 + 0.1 * ss(t, c3, c3 + 1.0), cx=420, cy=1150))
            return to_arr(out)
        img = Rm.frame(t, outside=[outside], mid=[people, dust])
        hit = abs(t - tok_t) < 0.07
        zk = ss(t, c2, c2 + 1.0) if t < c3 else 1.0
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.5 * zk, cx=540 + 220 * zk, cy=1050 - 300 * zk, shake=0.5 if hit else 0.0))
        tok_word(out, t, tok_t, 540, 380)
        if c2 + 1.0 < t < c3:
            big_text(out, "“Mas Bima, let me in.”", 540, 1180, ss(t, c2 + 1.0, c2 + 1.3), red=True, sc=0.55)
        return to_arr(out)
    return f


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def make_explain(D, caps):
    Y = yard()
    title = text_img("GENDERUWO", font(LORA, 118, "Bold"), fill=(250, 244, 232, 255), glow=(200, 40, 30, 230), pad=20)
    sub = text_img("Java's hairy giant of old trees", font(INTER_SB, 42), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 33)
    c1, c2_ = (34, 22, 30, 235), (110, 20, 24, 235)
    chips = [pill("A spirit of Javanese folklore (also 'gendruwo')", pf, fill=c1, h=76),
             pill("Told as huge and hairy, with glowing red eyes", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Said to make its home in big shady trees", pf, fill=c1, h=76),
             pill("Like the gayam tree, often near water", pf, fill=c1, h=76),
             pill("A prankster: it throws stones at roofs at night", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Geertz: a 'memedi', scary but rarely harmful", pf, fill=c1, h=76),
             pill("Some say it copies the voice of someone you love", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Mbah's rules in this story are fiction", pf, fill=c1, h=76)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a0 + 1.0, a0 + 3.4, a1 + 0.3, a1 + 2.0, a1 + 3.4, a1 + 5.0, a2 + 0.6, a2 + 2.6]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = Y.frame(200 + 10 * t, t, mid=[lambda i, t_, c_: tree_eyes(i, t_, c_, 0.8)], fog_k=0.5)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.04 * t / D, cx=500, cy=900) * 0.33
        out = to_img(bg[key])
        fw = flag_wave(t, 170)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 170))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 330))
        chips_at(out, chips, ts, t, 420, 104)
        return to_arr(out)
    return f


def make_outro(D, caps):
    Y = yard()
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("answered the voice?", font(LORA, 92, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Answer", (110, 30, 30, 235)), ("Stay silent", (40, 40, 60, 235)), ("Ask a question", (30, 70, 50, 235)), ("RUN", (130, 90, 20, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            img = Y.frame(700, t, wins=[0, 0, 1, 1, 0, 0], fog_k=0.6)
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.2, cx=540, cy=1150) * 0.45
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
