"""Ep26 South Korea / Gumiho - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep26 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (5, 3, 3)
SF = 0.28                                         # her scale under the bus shelter
FEET = (540, 1250)


def chips_at(out, chips, ts, t, y0, gap=110):
    for i, (c, tt) in enumerate(zip(chips, ts)):
        k = ss(t, tt - 0.15, tt + 0.3)
        if k > 0:
            cc = c if c.width <= W - 40 else c.resize((W - 40, int(c.height * (W - 40) / c.width)), Image.LANCZOS)
            out.alpha_composite(with_alpha(cc, k), (int(W / 2 - cc.width / 2), int(y0 + i * gap + 20 * (1 - k))))


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def jump(t, jt, kind="woman", scale=1.3, y=880, tilt=0.0, x=540, bg=DARK):
    img = bface_full(t, jt, kind=kind, scale=scale, y=y, bg=bg, tilt=tilt, x=x)
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.4 * ss(t, jt, jt + 0.18), cx=540, cy=900, shake=1.0, flash=fl, flash_col=(255, 230, 190))


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def birds(img, t, t0, n=9, x0=820, y0=700):
    """Magpies bursting out of the maples (the false scare)."""
    if t < t0 or t > t0 + 1.6:
        return img
    d = ImageDraw.Draw(img)
    u = t - t0
    for i in range(n):
        x = x0 + (i - n / 2) * 34 + u * (220 + 40 * math.sin(i * 3)) * (1 if i % 2 else -0.7)
        y = y0 - u * (520 + 60 * (i % 3)) + 20 * math.sin(i)
        f = math.sin(t * 40 + i) * 16
        d.line([(x - 26, y - f), (x, y), (x + 26, y - f)], fill=(8, 6, 6, 255), width=7)
        d.ellipse([x - 4, y - 2, x + 10, y + 8], fill=(230, 230, 236, 255))
    return img


def tails_at(t, marks):
    """How many tails show, stepping 1 -> 3 -> 9 at the given times."""
    n = 0
    for tt, k in marks:
        if t >= tt:
            n = k
    return n


def stop_scene(t, tails=0, eyes="kind", hero=True, tube=1.0, flicker=0.0, shadow_k=1.0, ears=False, extra=None):
    Bs = busstop()

    def her(img, t_):
        a = to_arr(img); add_glow(a, gsp(320, (255, 200, 160), 2.0), 640, 1050, 0.45); img = to_img(a)
        put_wall_shadow(img, FEET[0], FEET[1], SF, Bs.panel, tails=tails, phase=int(t_ * 2) % 4, alpha=0.85 * shadow_k)
        put_gumiho(img, FEET[0], FEET[1], SF, eyes=eyes, tails=0, ears=ears, aura=0.25)
        return img

    def mj(img, t_):
        return put_minjun(img, 170, 2080, 1.35, "stand") if hero else img
    return Bs.frame(t, mid=[her] + (extra or []), front=[mj], tube=tube, flicker=flicker)


# ============================================================ PART 1
def make_hook(D, caps):
    hdr = series_header("SOUTH KOREA", "PART 1")
    c2 = caps[1][1]
    jt = D - 0.7
    marks = [(c2 + 0.9, 1), (c2 + 1.5, 3), (c2 + 2.1, 9)]

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="woman", scale=1.3)
        n = tails_at(t, marks)
        img = stop_scene(t, tails=n, hero=False, flicker=0.3 if n else 0.0)
        hit = any(abs(t - tt) < 0.06 for tt, _ in marks)
        zk = ss(t, c2 - 0.2, c2 + 0.8)
        a = finish(img, t, VIG_H, push=1.12 + 0.02 * t / D + 0.25 * zk, cx=540 + 80 * zk, cy=860 + 135 * zk, shake=0.5 if hit else 0.0, flash=0.2 if hit else 0.0, flash_col=(255, 170, 60))
        out = to_img(a)
        if n:
            lab = warn(f"{n} TAIL" + ("S" if n > 1 else ""), col=(110, 60, 10, 235), oc=(255, 190, 80, 255), size=46)
            out.alpha_composite(lab, (int(W / 2 - lab.width / 2), 1120))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    R = road("pass")
    t2, t3 = caps[1][1], caps[2][1]
    lbl = pill("GANGWON PROVINCE  ·  MIDNIGHT", font(INTER_SB, 38), outline=(220, 200, 170, 255), fill=(20, 14, 14, 220), color=(250, 240, 226, 255), h=84)
    call = Image.new("RGBA", (620, 150), (0, 0, 0, 0)); cd = ImageDraw.Draw(call)
    cd.rounded_rectangle([0, 0, 619, 149], 40, fill=(20, 20, 26, 235), outline=(120, 220, 140, 255), width=4)
    cd.ellipse([24, 30, 114, 120], fill=(120, 220, 140, 255))
    cd.text((69, 75), "☎", font=kfont(54), fill=(20, 40, 24, 255), anchor="mm")
    cd.text((140, 52), "할머니  Halmeoni", font=kfont(44), fill=(250, 246, 240, 255), anchor="lm")
    cd.text((140, 106), "incoming call...", font=font(INTER_M, 30), fill=(190, 190, 190, 255), anchor="lm")

    def f(t):
        u = t / D

        def eyes_(img, t_):                                             # the viewer sees it first: amber eyes in the maples
            k = ss(t_, t3 + 1.2, t3 + 1.7) * (0.6 + 0.4 * math.sin(t_ * 3))
            if k > 0:
                x, y = R.x(9.0, 4.2), R.y(9.0, 2.6)
                fox_eye(img, x, y, k, 0.5); fox_eye(img, x + 20, y + 1, k, 0.5)
            return img

        def mj(img, t_):
            pose = "phone" if t_ > t3 - 0.2 else "stand"
            return put_minjun(img, 540 + 40 * math.sin(t_ * 0.3), 2000, 1.15, pose, back=True)
        tl = 6 + 40 * ss(t, 0.0, t2) if t < t2 + 1.0 else None
        img = R.frame(t, mid=[eyes_], front=[mj], taillights=tl, fog_k=0.6)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.04 * u, cx=540, cy=1000))
        k = ss(t, 0.3, 0.7) * (1 - ss(t, t2 - 0.2, t2 + 0.2))
        out.alpha_composite(with_alpha(lbl, k), (int(W / 2 - lbl.width / 2), 1160))
        kc = ss(t, t3 - 0.3, t3) * (1 - ss(t, D - 0.4, D))
        if kc > 0:
            out.alpha_composite(with_alpha(call, kc), (int(W / 2 - call.width / 2), int(1080 + 8 * math.sin(t * 20) * (t < t3 + 0.8))))
        put_ui(out, 4.0, 0, t, ss(t, t2 - 0.2, t2 + 0.3), y=UI_Y)
        return to_arr(out)
    return f


def make_rule(D, caps):
    R = road("pass")
    c2, c3 = caps[1][1], caps[2][1]
    bg = {}
    s1 = warn("FOXES WALK THIS PASS", col=(110, 60, 10, 235), oc=(255, 190, 80, 255), size=46)
    s2 = warn("LOOK AT HER SHADOW", size=46)
    s3 = warn("COUNT THE TAILS", size=46)
    s4 = warn("GET TO THE YELLOW DOG", col=(130, 90, 20, 235), oc=(255, 214, 120, 255), size=46)

    def f(t):
        key = int(t * 10)
        if key not in bg:
            img = R.frame(t, fog_k=0.6, leaves=0.5)
            img = img.filter(ImageFilter.GaussianBlur(6))
            img = to_img(to_arr(img) * 0.5)
            put_halmeoni(img, 760, 1950, 1.05, pose="phone", eyes="open", rim=WARM)
            bg.clear(); bg[key] = img
        img = bg[key].copy()
        if c2 <= t < c3:                                                # a little demo: a figure and a shadow with tails
            n = tails_at(t, [(c2 + 1.6, 1), (c2 + 2.1, 3), (c2 + 2.6, 9)])
            box = (70, 860, 520, 1300)
            ImageDraw.Draw(img).rounded_rectangle(box, 20, fill=(120, 100, 92, 255))
            put_wall_shadow(img, 280, 1290, 0.24, box, tails=n, alpha=0.9, dx=110, dy=60)
            put_gumiho(img, 280, 1292, 0.24, eyes="kind")
        if t >= c3:
            put_dog(img, 300, 1300, 0.55, pose="bark", bark=0.5 + 0.5 * (math.sin(t * 14) > 0))
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.04 * t / D, cx=600, cy=980))
        if t < c2:
            out.alpha_composite(with_alpha(s1, ss(t, 1.4, 1.8)), (int(W / 2 - s1.width / 2), 1120))
        elif t < c3:
            out.alpha_composite(with_alpha(s2, ss(t, c2 + 0.4, c2 + 0.8)), (int(W / 2 - s2.width / 2), 520))
            out.alpha_composite(with_alpha(s3, ss(t, c2 + 1.5, c2 + 1.9)), (int(W / 2 - s3.width / 2), 640))
        else:
            out.alpha_composite(with_alpha(s4, ss(t, c3 + 0.3, c3 + 0.7)), (int(W / 2 - s4.width / 2), 560))
        gl = abs(t - (c2 + 0.3)) < 0.06
        if gl:
            out = to_img(to_arr(out) * np.array([1.2, 0.7, 0.7], np.float32))
        put_ui(out, 4.0, 0, t, 1.0, y=UI_Y)
        return to_arr(out)
    return f


def make_pass(D, caps):
    R = road("pass")
    c2, c3 = caps[1][1], caps[2][1]
    bt = 1.9                                                            # false scare: magpies burst out of the maples
    shr = {}

    def f(t):
        u = t / D
        z = 2.0 + 1.4 * u

        def shrine_(img, t_):                                           # the shrine by the road, cloths moving
            zz = 7.5 - 4.0 * ss(t_, c2 - 1.0, D)
            x, y, s_ = R.x(zz, -3.6), R.y(zz), R.F / zz
            key = int(t_ * 6)
            if key not in shr:
                shr.clear(); shr[key] = shrine_spr(600, t_)
            sp = sc_spr(shr[key], (6.0 * s_) / 600)
            img.alpha_composite(sp, (int(x - sp.width * 0.6), int(y - sp.height)))
            return img

        def stalker(img, t_):                                           # a white figure pacing him in the trees
            if t_ < c3 - 0.6:
                return img
            st_ = stop_motion(ss(t_, c3 - 0.6, D - 0.3), 3)
            zz = 9.0 - 4.5 * st_
            x, y, s_ = R.x(zz, 4.4), R.y(zz), R.F / zz
            put_gumiho(img, x, y, s_ * 2.2 / 1500, eyes="gold", alpha=0.9, aura=0.6)
            return img

        def mj(img, t_):
            x, y, s_ = R.at(z, 0.4)
            return put_minjun(img, x, y, s_ * 1.4, "walk", phase=(t_ * 0.8) % 1)
        img = R.frame(t, mid=[shrine_, stalker, mj], front=[lambda im, t_: birds(im, t_, bt)], fog_k=0.6, leaves=1.3, flicker=0.6 if t > c3 else 0.0)
        hit = abs(t - bt - 0.15) < 0.12
        gl = abs(t - (c2 + 1.6)) < 0.06
        zk = ss(t, c3, D)
        out = to_img(finish(img, t, VIG_H, push=1.08 + 0.05 * u + 0.3 * zk, cx=540 + 200 * zk, cy=1150 - 100 * zk, shake=0.6 if hit else (0.4 if gl else 0.0), flash=0.15 if (hit or gl) else 0.0))
        put_ui(out, 3.4 - 0.6 * u, 0, t, 1.0, y=UI_Y)
        return to_arr(out)
    return f


def make_woman(D, caps):
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.6
    marks = [(c3 + 1.35, 1), (c3 + 1.95, 3), (c3 + 2.55, 9)]

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="woman", scale=1.4, tilt=4)
        n = tails_at(t, marks)
        img = stop_scene(t, tails=n, flicker=0.25 if t > c3 else 0.0, eyes="kind")
        zk = ss(t, c2 - 0.3, c2 + 0.8) * (1 - ss(t, c3 - 0.2, c3 + 0.4))
        zs = ss(t, c3 + 0.3, c3 + 1.2)
        hit = any(abs(t - tt) < 0.06 for tt, _ in marks)
        push = 1.06 + 0.03 * t / D + 1.6 * zk + 0.5 * zs
        cy = 1150 - 300 * zk - 150 * zs
        a = finish(img, t, VIG_H, push=push, cx=540 + 80 * zs, cy=cy, shake=0.6 if hit else 0.0, flash=0.25 if hit else 0.0, flash_col=(255, 170, 60))
        out = to_img(a)
        if n:
            lab = warn(f"{n} TAIL" + ("S" if n > 1 else ""), col=(110, 60, 10, 235), oc=(255, 190, 80, 255), size=50)
            out.alpha_composite(lab, (int(W / 2 - lab.width / 2), 1160))
        put_ui(out, 3.0, n, t, 1.0 - zk, y=UI_Y, danger=n >= 3)
        return to_arr(out)
    return f


def hide_scene(t, step=0.0, bead=None, gasp=0.8, tails=0, wind=1.0, eyes="gold"):
    """step 0..1: she walks in from the right and stops just behind the cairn, right beside him; bead = (x, y, k)."""
    Hd = shrinehide()

    def her(img, t_):
        if step <= 0:
            return img
        x = 1450 - 600 * step
        put_gumiho(img, x, 1660, 0.72, eyes=eyes, tails=tails, aura=0.35)
        return img
    img = Hd.frame(t, mid=[her], wind=wind)
    Hd.front(img, t)
    put_minjun(img, 250, 1730, 1.1, "crouch", back=False, gasp=gasp)
    if bead is not None:
        bx, by, bk = bead
        img = bead_glow(img, bx, by, bk, 16)
    return img


def make_cliff(D, caps):
    t2, t3 = caps[1][1], caps[2][1]
    jt = D - 1.1

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="fox", scale=1.25, tilt=-5)
        st_ = stop_motion(ss(t, t2 - 0.6, t2 + 1.4), 3)
        roll = ss(t, t3 + 0.5, t3 + 2.6)
        bead = (940 - 520 * roll, 1720 - 40 * math.sin(roll * math.pi * 3) * (1 - roll), ss(t, t3 + 0.3, t3 + 0.6)) if t > t3 + 0.3 else None
        img = hide_scene(t, step=st_, bead=bead, wind=1.0 + 1.5 * ss(t, t2, t3))
        dive = t < 0.5
        zk = ss(t, t3 + 2.4, jt)
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.5 * zk, cx=440, cy=1500 - 200 * (1 - zk), shake=0.6 if dive else 0.04 * zk))
        put_ui(out, 2.6, 9, t, ss(t, 0.3, 0.6) * (1 - zk), y=UI_Y, danger=True)
        return to_arr(out)
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    hdr = series_header("SOUTH KOREA", "PART 2")

    def f(t):
        img = hide_scene(t, step=1.0, bead=(420, 1720, 1.0))
        out = to_img(finish(img, t, VIG_H, push=1.04 + 0.05 * t / D, cx=500, cy=1150))
        put_header(out, hdr, t)
        put_ui(out, 2.6, 9, t, ss(t, 2.0, 2.4), y=1120, danger=True)
        return to_arr(out)
    return f


def make_bead(D, caps):
    R = road("pass")
    c2, c3 = caps[1][1], caps[2][1]
    jt = c2 + 0.25                                                      # "Give it back, she screamed!" - jump scare
    cut = c3 - 0.15
    Hd = shrinehide()
    bgc = {}

    def f(t):
        if jt <= t < jt + 0.6:
            return jump(t, jt, kind="woman", scale=1.45, tilt=-6)
        if t < 1.8:                                                     # the hand closes on the bead
            if "bg" not in bgc:
                b = hide_scene(0.0, step=1.0).filter(ImageFilter.GaussianBlur(14))
                bgc["bg"] = to_img(to_arr(b) * 0.6)
            img = bgc["bg"].copy()
            cl = ss(t, 0.5, 1.2)
            hd = hand(cl)
            img.alpha_composite(hd, (0, 420))
            img = bead_glow(img, 560, 420 + 700, 1.0 - 0.6 * cl, 40)
            return finish(img, t, VIG_H, push=1.05 + 0.08 * t, cx=540, cy=1100, shake=0.4 if abs(t - 1.2) < 0.1 else 0.0)
        if t < jt:                                                      # her tails flicker like a dying light
            fl = (math.sin(t * 31) > 0.1) * (math.sin(t * 7) > -0.4)

            def her(img, t_):
                put_gumiho(img, 680, 1880, 0.9, eyes="gold", tails=9 if fl else 3, ears=True, aura=0.6 if fl else 0.1, alpha=0.9 if fl else 0.75)
                return img
            img = Hd.frame(t, mid=[her], wind=2.0)
            Hd.front(img, t)
            return finish(img, t, VIG_H, push=1.1 + 0.15 * ss(t, 1.8, jt), cx=640, cy=1000, shake=0.15)
        u = (t - jt - 0.6) / max(0.1, D - jt - 0.6)

        def mj(img, t_):
            x, y, s_ = R.at(2.0 + 0.5 * u, 0.2)
            return put_minjun(img, x, y, s_ * 1.4, "run", back=False, phase=(t_ * 2.2) % 1, fist=True, gasp=0.6)
        img = R.frame(t, mid=[mj], fog_k=0.6, leaves=1.5)
        out = to_img(finish(img, t, VIG_H, push=1.08 + 0.1 * u, cx=540, cy=1150, shake=0.15))
        put_ui(out, 2.2 - 1.2 * max(0, u), 9, t, 1.0, y=UI_Y, danger=True)
        return to_arr(out)
    return f


def make_field(D, caps):
    Fd = field()
    c2, c3 = caps[1][1], caps[2][1]
    gate_t = c3 + 0.4

    def f(t):
        cam = t * 1.0 if t < c3 else c3 * 1.0 + (t - c3) * 0.3

        def foxes(img, t_):                                             # nine shadow-foxes racing behind him
            if t_ > gate_t + 1.6:
                return img
            stop = ss(t_, gate_t + 0.5, gate_t + 1.6)
            catch = ss(t_, 0, c3)
            for i in range(9):
                x = -300 + 520 * catch + 40 * i * math.sin(i * 1.7) - 600 * stop + (i % 3) * 60
                y = Fd.GY + 60 + (i % 3) * 50
                put_fox(img, x, y, 0.32 + 0.03 * (i % 3), phase=(t_ * 2.5 + i * 0.3) % 1, tails=9, dark=True, alpha=0.95 * (1 - stop))
            return img

        def mj(img, t_):
            return put_minjun(img, 560, Fd.GY + 230, 0.95, "run", back=False, phase=(t_ * 2.4) % 1, fist=True, gasp=0.6)

        def dg(img, t_):
            if t_ < gate_t:
                return img
            v = ss(t_, gate_t, gate_t + 1.2)
            return put_dog(img, 860 - 260 * v, Fd.GY + 210, 0.62, pose="bark" if v > 0.9 else "run", flip=True, phase=(t_ * 3) % 1, bark=1.0 if math.sin(t_ * 14) > 0 else 0.3)
        hx = 1200 - 700 * ss(t, c2, c3)
        img = Fd.frame(t, cam, mid=[foxes, mj, dg], house_x=hx, gate=ss(t, c3 + 0.1, gate_t))
        hit = abs(t - gate_t) < 0.08
        out = to_img(finish(img, t, VIG_H, push=1.1, cx=540, cy=1000, shake=0.5 if hit else 0.12, flash=0.2 if hit else 0.0, flash_col=(255, 200, 120)))
        put_ui(out, 0.8 - 0.8 * ss(t, 0, c3 + 0.5), 9, t, 1.0, y=UI_Y, danger=t < gate_t)
        return to_arr(out)
    return f


def make_gate(D, caps):
    Y, Yd = yard(), yard(True)
    c2, c3 = caps[1][1], caps[2][1]
    cut = c3 - 0.1

    def f(t):
        if t < cut:
            gate = 0.6 * (1 - ss(t, 0.3, 0.9))
            slam = abs(t - 0.9) < 0.1

            def ppl(img, t_):
                put_halmeoni(img, 700, 1700, 0.62, pose="gate" if t_ < 1.4 else "stand", eyes="open", rim=WARM, smile=0.0)
                put_minjun(img, 300, 1820, 0.7, "stand", back=False, gasp=0.7, fist=True)
                put_dog(img, 640, 1760, 0.5, pose="bark", flip=False, bark=1.0 if math.sin(t_ * 13) > 0 else 0.2)
                return img

            def under(img, t_):                                         # a shadow pacing under the gate + claw marks
                if t_ < c2 - 0.3:
                    return img
                d = ImageDraw.Draw(img)
                gx0, gx1, gy = Y.gate
                x = gx0 + (gx1 - gx0) * (0.5 + 0.45 * math.sin(t_ * 1.6))
                d.rectangle([x - 60, Y.GY - 12, x + 60, Y.GY], fill=(6, 2, 2, 255))
                k = ss(t_, c2 + 0.5, c2 + 2.0)
                for j in range(4):
                    yy = gy + 180 + j * 26
                    d.line([(gx0 + 120, yy), (gx0 + 120 + 100 * k, yy + 30 * k)], fill=(220, 200, 170, 255), width=4)
                return img
            img = Y.frame(t, mid=[under, ppl], gate=gate, light_under=ss(t, c2 - 0.3, c2))
            return finish(img, t, VIG_H, push=1.3 + 0.1 * ss(t, c2, cut), cx=540, cy=1250 - 60 * ss(t, c2, cut), shake=0.8 if slam else 0.0, flash=0.15 if slam else 0.0)
        img = Yd.frame(t, mid=[lambda im, t_: put_dog(im, 540, 1700, 0.45, pose="stand")], bulb=0.0)
        return finish(img, t, VIG, push=1.04 + 0.03 * (t - cut), cx=540, cy=1100)
    return f


def make_twist(D, caps):
    Rm = room()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.9

    def f(t):
        if t >= jt:
            return jump(t, jt, kind="fox", scale=1.35, tilt=3)
        nt = 9 if t > c3 + 0.6 else 0

        def shadow(img, t_):                                            # her shadow on the paper door
            spr, fx, fy = halmeoni("stand")
            if nt:
                ts = tails_spr(9, int(t_ * 2) % 4, size=0.7)
                big = Image.new("RGBA", (1000, spr.height + 300), (0, 0, 0, 0))
                big.alpha_composite(ts, (0, int(fy - 400 - 700 + 300)))
                big.alpha_composite(spr, (int(500 - fx), 300)); spr = big; fx = 500; fy = fy + 300
            al = sc_spr(spr, 0.95).split()[3].filter(ImageFilter.GaussianBlur(5))
            lay = Image.new("RGBA", al.size, (60, 30, 20, 0)); lay.putalpha(al.point(lambda v: int(v * 0.75)))
            img.alpha_composite(lay, (int(470 - fx * 0.95), int(1330 - fy * 0.95)))
            return img

        def ppl(img, t_):
            put_halmeoni(img, 520, 1700, 0.85, pose="bowl", eyes="kind", smile=1.0, rim=(255, 200, 140))
            if t_ > c2 - 0.4:
                put_dog(img, 960, 1500, 0.55, pose="bark", flip=True, bark=1.0 if math.sin(t_ * 13) > 0 else 0.2)
            return img

        def mj(img, t_):
            return put_minjun(img, 140, 2240, 1.3, "stand", back=True)
        img = Rm.frame(t, mid=[ppl], front=[mj], shadow=shadow)
        zk = ss(t, c3 - 0.2, c3 + 0.8)
        hit = abs(t - (c3 + 0.6)) < 0.07
        return finish(img, t, VIG, push=1.05 + 0.6 * zk, cx=470 , cy=1250 - 350 * zk, shake=0.6 if hit else 0.02, flash=0.25 if hit else 0.0, flash_col=(255, 170, 60))
    return f


def make_explain(D, caps):
    Hd = shrinehide()
    title = text_img("GUMIHO  구미호", kfont(118), fill=(250, 244, 232, 255), glow=(200, 40, 30, 230), pad=20)
    sub = text_img("Korea's nine-tailed fox", font(INTER_SB, 42), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 33)
    c1, c2_ = (34, 22, 30, 235), (110, 20, 24, 235)
    chips = [pill("A fox spirit of Korean folklore with nine tails", pf, fill=c1, h=76),
             pill("It often takes the shape of a beautiful woman", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Its power lives in a glowing fox bead", pf, fill=c1, h=76),
             pill("In old tales, she slips the bead into a victim's mouth", pf, fill=c1, h=76),
             pill("Swallow it, some tales say, and you gain great knowledge", pf, fill=c1, h=76),
             pill("Foxes appear in Korea's oldest histories", pf, fill=c1, h=76),
             pill("A Goryeo tale: a 'fox spirit' was afraid of yellow dogs", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("Grandma's rule in this story: count the tails", pf, fill=c1, h=76)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a0 + 2.0, a1 + 0.3, a1 + 3.0, a1 + 4.4, a2 - 0.2, a2 + 1.0, a2 + 2.2, a2 + 4.0]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = Hd.frame(t, wind=0.5)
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
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("picked up the bead?", font(LORA, 92, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Pick it up", (40, 70, 120, 235)), ("Stay still", (40, 40, 60, 235)), ("Run for the dog", (130, 90, 20, 235)), ("Call Halmeoni", (110, 30, 30, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            img = stop_scene(t, tails=9, hero=False, eyes="gold")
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
