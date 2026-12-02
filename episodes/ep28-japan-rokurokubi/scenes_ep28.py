"""Ep28 Japan / Rokurokubi - scenes (2.1D survival). Each make_<id>(D, caps) returns f(t) -> float RGB (H, W, 3)."""
from art_ep28 import *

if os.environ.get("NO_UI"):                       # covers: no clock pill under the cover header
    def put_ui(*a, **k):
        pass

UI_Y = 200
DARK = (6, 3, 5)
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
_FC = {}


def stop_motion(u, steps):
    return math.floor(max(0.0, min(1.0, u)) * steps) / steps


def fc(state="awake", hair="loose"):
    k = (state, hair)
    if k not in _FC:
        _FC[k] = face_close(state, hair, 1000)
    return _FC[k]


def jump(t, jt, state="awake", hair="loose", tilt=0.0, scale=1.0, y=900):
    """Real jump scare: her face rushes in, a flash, shake. No gore - just the face, wrong eyes and a too-wide smile."""
    img = Image.new("RGBA", (W, H), DARK + (255,))
    rglow(img, 540, y, 620, (200, 40, 30), 0.6)
    k = ss(t, jt, jt + 0.12)
    f = fc(state, hair)
    s = scale * (0.55 + 0.6 * k)
    sp = sc_spr(f, s)
    if tilt:
        sp = sp.rotate(tilt, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(sp, (int(540 - sp.width / 2), int(y - sp.height * 0.45)))
    fl = 0.85 if t < jt + 0.08 else 0.0
    return finish(img, t, VIG_H, push=1.0 + 0.35 * ss(t, jt, jt + 0.2), cx=540, cy=y - 100, shake=1.0, flash=fl, flash_col=(255, 220, 190))


def warn(text, col=(120, 20, 20, 235), oc=(255, 120, 90, 255), size=50):
    return pill(text, font(INTER_SB, size), outline=oc, fill=col, color=(255, 240, 228, 255), h=int(size * 2.1))


def word(out, t, tt, s, x, y, red=False, sc=0.8, dur=1.0):
    k = ss(t, tt, tt + 0.08) * (1 - ss(t, tt + dur * 0.7, tt + dur))
    if k > 0:
        big_text(out, s, x, y - 30 * ss(t, tt, tt + dur), k, red=red, sc=sc)


def ren_pillow(img, t, state="shut", x=480, y=1500, sc=0.2):
    """Ren lying in the futon: only his face on the pillow, turned sideways."""
    f = sc_spr(ren_face(state), sc).rotate(80, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(f, (int(x - f.width / 2), int(y - f.height / 2)))
    return img


def slit(img, x0, x1, dark=(4, 2, 3)):
    """Everything outside a vertical slit goes black (looking through a door crack)."""
    a = to_arr(img)
    xs = np.arange(W)[None, :]
    m = np.clip(np.minimum(xs - x0, x1 - xs) / 18.0, 0, 1)
    a = a * m[..., None] + np.array(dark, np.float32) * (1 - m[..., None])
    return to_img(a)


def guestbook(t, shown, scrawl=0.0):
    """The old guest book on the tatami by lamplight: two yellowed pages; vertical Japanese entries on the right page;
    the warning in English handwriting on the left page, line by line."""
    img = Image.new("RGBA", (W, H), (60, 46, 30, 255))
    d = ImageDraw.Draw(img)
    for yy in range(0, H, 60):
        d.line([(0, yy), (W, yy)], fill=(80, 62, 40, 255), width=3)
    pg = Image.new("RGBA", (1000, 1300), (0, 0, 0, 0)); dp = ImageDraw.Draw(pg)
    dp.rounded_rectangle([0, 0, 999, 1299], 20, fill=(60, 30, 26, 255))
    dp.rectangle([24, 24, 492, 1276], fill=(226, 206, 160, 255)); dp.rectangle([508, 24, 976, 1276], fill=(222, 200, 150, 255))
    r = np.random.default_rng(3)
    stn = Image.new("RGBA", pg.size, (0, 0, 0, 0)); dsn = ImageDraw.Draw(stn)
    for _ in range(10):                                                       # age stains (blended, soft)
        x, y, rr = r.uniform(40, 960), r.uniform(40, 1260), r.uniform(30, 90)
        dsn.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=(170, 130, 80, 50))
    pg.alpha_composite(stn.filter(ImageFilter.GaussianBlur(10)))
    dp.line([(500, 24), (500, 1276)], fill=(120, 90, 60, 255), width=6)
    dp.text((742, 80), "宿帳", font=kfont(56), fill=(40, 26, 20, 255), anchor="mm")
    entries = ["昭和六十二年 十月", "山田 様 二名", "油が へる", "首に さわるな"]
    for i, e in enumerate(entries):
        x = 920 - i * 80
        for j, ch in enumerate(e):
            dp.text((x, 170 + j * 52), ch, font=kfont(40), fill=(50, 34, 28, 230), anchor="mm")
    lines = [("If the lamp oil", False), ("goes down by itself...", False), ("she is drinking it.", False),
             ("NEVER touch her neck.", True), ("Leave before", True), ("she wakes.", True)]
    fh = font(LORA_I, 44, "Bold")
    y = 120
    for i, (ln, red) in enumerate(lines):
        if i >= shown:
            break
        col = (130, 20, 20, 255) if red else (40, 26, 22, 255)
        dx = (r.uniform(-6, 6) * scrawl) if red else 0
        dp.text((50 + dx, y), ln, font=fh, fill=col)
        y += 130 if i in (2,) else 80
    if shown >= 6:
        dp.line([(60, y + 20), (440, y + 10)], fill=(130, 20, 20, 255), width=6)
    pg = sc_spr(pg.rotate(-3, resample=Image.BICUBIC, expand=True), 0.9)
    img.alpha_composite(pg, (int(W / 2 - pg.width / 2), 330))
    a = to_arr(img)
    fl = 0.88 + 0.12 * math.sin(t * 17) * math.sin(t * 5)
    a *= (0.35 + 0.85 * fl * light_map(W, H, 150, 1300, 1100, amb=0.1))[..., None]
    add_glow(a, gsp(300, (255, 160, 80), 2.0), 60, 1500, 0.5 * fl)
    return to_img(a)


def hall_neck(t, u=1.0, lift=0.0, wob=1.0):
    """The neck in the corridor: out of the stairwell at the far end, along the ceiling toward us like a rope, then
    hanging down so the head sleeps at head height just past the door."""
    C = corridor(); P = C.P
    pts = [P.p(0.75, 0.4, 11.5), P.p(0.6, -0.6, 11.2)]
    for k in range(14):
        z = 10.5 - k * 0.6
        pts.append(P.p((0.12 * math.sin(k * 0.9 + t * 0.7) * wob) - 0.03 * k, -0.95, z))
    pts += [P.p(-0.3, -0.75, 2.5), P.p(-0.35, 0.05 - 0.6 * lift, 2.4)]
    pts = bez(pts[0], pts[0], pts[1], pts[1], 4)[:-1] + pts[1:]
    return cut(pts, u)


# ============================================================ PART 1
def make_hook(D, caps):
    hdr = series_header("JAPAN", "PART 1")
    R = room()
    c2 = caps[1][1]
    jt = D - 0.7
    steps = [1.3, 2.2, 3.1, 3.8]

    def f(t):
        if t >= jt:
            return jump(t, jt)
        g = stop_motion(ss(t, 1.0, 4.2), 4)
        turn = ss(t, c2 + 0.2, c2 + 0.5)
        oil = 1.0 - 0.45 * ss(t, 1.4, 4.4)

        def sh(lay, t_):
            top = 1250 - 250 - 560 * g
            pts = bez((560, 900), (560, 760), (520 - 40 * g, top + 200), (620 + 60 * g, top), 50)
            pts = wobble(pts, t_, amp=10 * g, freq=2, speed=2.0)
            ang = -60 + 60 * g + 140 * turn
            return shadow_woman(lay, t_, 560, 1240, 1.0, neck_pts=pts, head_ang=ang)
        img = R.frame(t, oil=oil, back=0.85 + 0.1 * math.sin(t * 13), shadows=[sh], mid=[lambda i, t_: ren_pillow(i, t_, "shut")])
        hit = any(abs(t - s_) < 0.05 for s_ in steps)
        a = finish(img, t, VIG_H, push=1.06 + 0.05 * t / D + 0.1 * turn, cx=560, cy=900, shake=0.4 if hit else 0.0)
        out = to_img(a)
        for k, tt in enumerate((1.4, 2.6)):
            word(out, t, tt, "slurp...", 760 - 120 * k, 1000 + 60 * k, sc=0.6, dur=1.1)
        if t > c2:
            w_ = warn("DON'T FALL ASLEEP", size=48)
            out.alpha_composite(with_alpha(w_, ss(t, c2 + 0.1, c2 + 0.4)), (int(W / 2 - w_.width / 2), 1150))
        put_header(out, hdr, t)
        return to_arr(out)
    return f


def make_setup(D, caps):
    S = street(); G = genkan()
    t2, t3 = caps[1][1], caps[2][1]
    lbl = pill("KISO VALLEY  ·  NAGANO  ·  11:02 PM", font(INTER_SB, 36), outline=(220, 200, 170, 255), fill=(20, 14, 14, 220), color=(250, 240, 226, 255), h=82)
    bus_ = warn("LAST BUS: GONE", size=42)

    def f(t):
        if t < t3 - 0.1:
            u = ss(t, 0.0, t3)
            ix, iy = S.P.p(2.35, -0.45, 5.2)

            def hero(img, t_):
                v = ss(t_, 0.2, t3)
                x = 540 + 260 * v; y = 1900 - 520 * v
                put_ren(img, x, y, 1.05 - 0.55 * v, "walk", outfit="coat", back=True, phase=t_ * 1.5)
                return img
            img = S.frame(t, front=[hero])
            push = 1.04 + 0.18 * ss(t, t2 - 0.3, t3)
            out = to_img(finish(img, t, VIG_H, push=push, cx=540 + 300 * ss(t, t2 - 0.3, t3), cy=900))
            k = ss(t, 0.3, 0.7) * (1 - ss(t, t2 - 0.4, t2))
            out.alpha_composite(with_alpha(lbl, k), (int(W / 2 - lbl.width / 2), 1160))
            kb = ss(t, 3.2, 3.5) * (1 - ss(t, t2 - 0.4, t2))
            out.alpha_composite(with_alpha(bus_, kb), (int(W / 2 - bus_.width / 2), 1050))
            put_ui(out, 1.0, t, ss(t, t2 - 0.2, t2 + 0.3), y=UI_Y, clock="23:02")
            return to_arr(out)
        tt = t - t3
        glitch = 2.4 < tt < 2.48                                              # her neck stretches for two frames

        def okami(img, t_):
            o, fx, fy = okami_stand()
            if glitch:
                o2 = Image.new("RGBA", (o.width, o.height + 160), (0, 0, 0, 0))
                o2.alpha_composite(o.crop((0, 0, o.width, 380)), (0, 0))
                ImageDraw.Draw(o2).rectangle([o.width / 2 - 34, 380, o.width / 2 + 34, 540], fill=NECK + (255,))
                o2.alpha_composite(o.crop((0, 380, o.width, o.height)), (0, 540))
                o, fy = o2, fy + 160
            put_sprite(img, sc_spr(o, 0.78), 700, 1520, fx * 0.78, fy * 0.78)
            return img
        img = G.frame(t, open_=1.0, mid=[okami], front=[lambda i, t_: put_ren(i, 250, 1960, 1.0, "stand", outfit="coat", back=True)], glow=1.3, amb=0.45)
        a = finish(img, t, VIG_H, push=1.05 + 0.05 * tt / 3, cx=640, cy=900, flash=0.25 if glitch else 0.0, flash_col=(255, 60, 40))
        out = to_img(a)
        put_ui(out, 1.0, t, 1.0, y=UI_Y, clock="23:04")
        return to_arr(out)
    return f


def make_rule(D, caps):
    R = room()
    c2, c3 = caps[1][1], caps[2][1]
    cut_t = c3 + 1.6

    def f(t):
        if t < cut_t:
            shown = 0 if t < 0.4 else (3 if t >= c2 + 0.6 else (1 if t < 1.6 else 2) if t < c2 + 0.6 else 3)
            if t >= c3 - 0.2:
                shown = 4 if t < c3 + 0.9 else 6
            img = guestbook(t, shown, scrawl=ss(t, c3, c3 + 1.0))
            out = to_img(finish(img, t, VIG_H, push=1.02 + 0.05 * t / cut_t, cx=520, cy=900))
            put_ui(out, 1.0 - 0.1 * ss(t, c2 + 1.2, c2 + 1.6), t, 1.0, y=UI_Y, clock="23:40")
            return to_arr(out)
        u = ss(t, cut_t, D)

        def sh(lay, t_):                                                       # a figure glides past behind the shoji
            x = 380 + 520 * u
            return shadow_woman(lay, t_, x, 1240, 0.95)
        img = R.frame(t, oil=0.9, back=0.55, shadows=[sh], mid=[lambda i, t_: ren_pillow(i, t_, "wide")])
        out = to_img(finish(img, t, VIG_H, push=1.08, cx=560, cy=1000))
        put_ui(out, 0.9, t, 1.0, y=UI_Y, clock="00:12")
        return to_arr(out)
    return f


def make_lamp(D, caps):
    R = room()
    c2, c3 = caps[1][1], caps[2][1]
    fs = c2 + 1.1                                                             # false scare: the lamp gutters out

    def f(t):
        if t < c2:
            img = R.frame(t, oil=0.75, back=0.15, mid=[lambda i, t_: ren_pillow(i, t_, "shut" if t_ < 1.6 else "wide")], amb=0.16)
            out = to_img(finish(img, t, VIG_H, push=1.1 + 0.06 * t / c2, cx=520, cy=1300))
            for k, tt in enumerate((0.6, 1.5, 2.4)):
                word(out, t, tt, "slurp...", 640 + 80 * (k % 2), 1000 + 70 * k, sc=0.55, dur=1.0)
            put_ui(out, 0.75, t, 1.0, y=UI_Y, clock="02:00")
            return to_arr(out)
        if t < c3:
            gut = 0.08 if fs < t < fs + 0.3 else 1.0
            img = R.frame(t, oil=0.5 * gut, back=0.1, amb=0.1 if gut < 1 else 0.16)
            out = to_img(finish(img, t, VIG_H, push=1.7 + 0.15 * ss(t, c2, c3), cx=230, cy=1340, shake=0.8 if abs(t - fs) < 0.08 else 0.0))
            put_ui(out, 0.5, t, 1.0, y=UI_Y, danger=True, clock="02:01")
            return to_arr(out)
        u = stop_motion(ss(t, c3 + 0.4, D - 0.8), 6)
        turn = ss(t, D - 1.2, D - 0.7)

        def sh(lay, t_):
            pts = bez((300, 1000), (420, 780), (600, 980 - 200 * u), (330 + 420 * u, 760 - 120 * u), 60)
            pts = wobble(pts, t_, amp=12, freq=2.5, speed=2.2)
            draw_neck(lay, pts, 40, 38, shadow_only=True)
            hx, hy = pts[-1]
            dh = ImageDraw.Draw(lay)
            r_ = 66
            cx = hx + 40 * (1 - turn); cy = hy - 70
            dh.ellipse([cx - r_, cy - r_ * 1.2, cx + r_, cy + r_ * 1.2], fill=(10, 4, 6, 230))
            dh.ellipse([cx - 50, cy - 140, cx + 50, cy - 60], fill=(10, 4, 6, 230))
            if turn > 0.5:                                                    # two pin-points of light where eyes would be
                for sg in (-1, 1):
                    dh.ellipse([cx + sg * 22 - 5, cy - 5, cx + sg * 22 + 5, cy + 5], fill=(255, 200, 120, 255))
            return lay
        img = R.frame(t, oil=0.45, back=0.8, shadows=[sh], mid=[lambda i, t_: ren_pillow(i, t_, "wide")])
        out = to_img(finish(img, t, VIG_H, push=1.05 + 0.08 * ss(t, c3, D), cx=560, cy=850))
        put_ui(out, 0.45, t, 1.0, y=UI_Y, danger=True, clock="02:03")
        return to_arr(out)
    return f


def make_mistake(D, caps):
    R = room(); C = corridor()
    c2, c3 = caps[1][1], caps[2][1]
    eo = c3 + 2.4                                                             # her eyes open

    def f(t):
        if t < c2:
            v = ss(t, 0.6, c2)

            def door(img, t_):
                x0, y0, x1, y1 = R.SHOJI
                xm = (x0 + x1) / 2
                g = 26 * v
                ImageDraw.Draw(img).rectangle([xm - g, y0 + 10, xm + g, y1 - 10], fill=(250, 190, 120, 255))
                return img
            img = R.frame(t, oil=0.45, back=0.6, mid=[door], front=[lambda i, t_: put_ren(i, 560, 1700, 0.95, "stand", outfit="yukata", back=True)])
            out = to_img(finish(img, t, VIG_H, push=1.12 + 0.05 * v, cx=560, cy=1000))
            put_ui(out, 0.45, t, 1.0, y=UI_Y, danger=True, clock="02:04")
            return to_arr(out)
        u = ss(t, c2, c2 + 2.2)
        lift = ss(t, c3 + 0.6, eo)
        crk = c3 + 0.35

        def nk(img, t_):
            pts = hall_neck(t_, u=0.35 + 0.65 * u, lift=lift, wob=1.0 - 0.7 * lift)
            if u > 0.98:
                st_ = "awake" if t_ > eo else "sleep"
                ang = 180 - 175 * lift
                draw_neck(img, pts, 20, 62)
                put_head(img, pts[-1][0], pts[-1][1], 0.55, ang, st_, "loose", glow=0.6 if t_ > eo else 0.0)
            else:
                draw_neck(img, pts, 20, 62)
            return img
        img = C.frame(t, mid=[nk])
        img = slit(img, 300 - 30 * ss(t, c3, D), 760 + 30 * ss(t, c3, D))
        hit = abs(t - crk) < 0.08 or abs(t - eo) < 0.08
        push = 1.05 + 0.08 * ss(t, c2, c3) + 0.3 * ss(t, eo, D)
        out = to_img(finish(img, t, VIG_H, push=push, cx=480, cy=820 if t < eo else 900, shake=0.8 if hit else 0.0,
                            flash=0.3 if abs(t - eo) < 0.06 else 0.0, flash_col=(255, 80, 40)))
        word(out, t, crk, "CREAK", 540, 1500, red=True, sc=1.0, dur=1.2)
        put_ui(out, 0.4, t, 1.0, y=UI_Y, danger=True, clock="02:05")
        return to_arr(out)
    return f


def make_cliff(D, caps):
    R = room()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 1.1
    hb = warn("HOLD YOUR BREATH", size=46)

    def f(t):
        if t >= jt:
            return jump(t, jt, tilt=-90 * 0, state="awake")
        if t < 1.6:
            img = Image.new("RGBA", (W, H), DARK + (255,))
            fcx = sc_spr(ren_face("wide"), 1.25)
            img.alpha_composite(fcx, (int(540 - fcx.width / 2), 380))
            a = to_arr(img)
            band = np.clip(1 - np.abs(np.arange(W) - 560) / 120, 0, 1)[None, :, None]
            a = a * (0.12 + 0.88 * band) + np.array((40, 16, 6), np.float32) * band * 0.3
            out = to_img(finish(to_img(a), t, VIG_H, push=1.05))
            out.alpha_composite(with_alpha(hb, ss(t, 0.4, 0.7)), (int(W / 2 - hb.width / 2), 1150))
            return to_arr(out)
        if t < c3:
            gap = 200 - 110 * ss(t, 1.6, 2.6)
            sl = ss(t, c2 - 0.3, c3 - 0.2)

            def nk(img, t_):
                x = -300 + 1500 * sl
                pts = [(x - 900 + k * 60, 1700 + 40 * math.sin(k * 0.6 + t_ * 3)) for k in range(16)]
                draw_neck(img, pts, 70, 70)
                return img
            room_img = R.frame(t, oil=0.35, back=0.3, mid=[nk], futon=True)
            img = closet_view(room_img, gap, t)
            out = to_img(finish(img, t, VIG_H, push=1.05 + 0.04 * t / D, cx=540, cy=1100))
            out.alpha_composite(with_alpha(hb, ss(t, 1.6, 1.9) * (1 - ss(t, c2 - 0.6, c2 - 0.2))), (int(W / 2 - hb.width / 2), 1150))
            put_ui(out, 0.35, t, 1.0, y=UI_Y, danger=True, clock="02:06")
            return to_arr(out)
        gap = 90 + 110 * stop_motion(ss(t, c3 + 0.2, jt - 0.4), 3)

        def hd(img, t_):
            put_head(img, 850, 1050, 0.95, 90, "awake", "loose", glow=0.5)
            return img
        room_img = R.frame(t, oil=0.3, back=0.25, mid=[hd], futon=True)
        img = closet_view(room_img, gap, t)
        out = to_img(finish(img, t, VIG_H, push=1.1 + 0.25 * ss(t, c3, jt), cx=540, cy=1000))
        put_ui(out, 0.3, t, 1.0, y=UI_Y, danger=True, clock="02:07")
        return to_arr(out)
    return f


# ============================================================ PART 2
def make_recap(D, caps):
    hdr = series_header("JAPAN", "PART 2")
    R = room()

    def f(t):
        def hd(img, t_):
            put_head(img, 850, 1050, 0.95, 90, "awake", "loose", glow=0.5)
            return img
        room_img = R.frame(t, oil=0.3, back=0.25, mid=[hd], futon=True)
        img = closet_view(room_img, 160, t)
        out = to_img(finish(img, t, VIG_H, push=1.25 + 0.05 * t / D, cx=540, cy=1000))
        put_header(out, hdr, t)
        put_ui(out, 0.3, t, ss(t, 2.4, 2.8), y=1120, danger=True, clock="02:07")
        return to_arr(out)
    return f


def make_closet(D, caps):
    R = room()
    c2, c3 = caps[1][1], caps[2][1]
    jt = c2 - 0.25
    sl = c3 + 2.0

    def f(t):
        if t < jt:
            gap = 160 + 60 * ss(t, 0.2, 1.2)

            def hd(img, t_):
                put_head(img, 850 + 200 * ss(t_, 0.2, jt), 1080, 0.95 + 0.6 * ss(t_, 0.2, jt), 90, "awake", "loose", glow=0.6)
                return img
            room_img = R.frame(t, oil=0.3, back=0.25, mid=[hd])
            img = closet_view(room_img, gap, t)
            out = to_img(finish(img, t, VIG_H, push=1.25 + 0.2 * ss(t, 0, jt), cx=540, cy=1000))
            put_ui(out, 0.3, t, 1.0, y=UI_Y, danger=True, clock="02:07")
            return to_arr(out)
        if t < jt + 0.55:
            return jump(t, jt, tilt=90, state="awake")
        if t < sl:
            img = Image.new("RGBA", (W, H), DARK + (255,))
            fcx = sc_spr(ren_face("shut"), 1.25)
            tr = 4 * math.sin(t * 40) * (1 - ss(t, c2, c2 + 1.5) * 0.6)
            img.alpha_composite(fcx, (int(540 - fcx.width / 2 + tr), 380))
            d = ImageDraw.Draw(img)
            hk = ss(t, c3 + 0.3, c3 + 1.8)                                    # her hair sweeps across his face
            for k in range(14):
                x = 1150 - 900 * hk + k * 22
                d.line([(x, 300), (x - 120 + 20 * math.sin(t * 2 + k), 1300)], fill=(12, 8, 12, 230), width=7)
            a = to_arr(img)
            band = np.clip(1 - np.abs(np.arange(W) - 600) / 160, 0, 1)[None, :, None]
            a = a * (0.14 + 0.86 * band)
            out = to_img(finish(to_img(a), t, VIG_H, push=1.04 + 0.04 * ss(t, jt, sl)))
            word(out, t, c2 + 0.6, "breathe... slow...", 540, 1180, sc=0.5, dur=2.4)
            put_ui(out, 0.25, t, 1.0, y=UI_Y, danger=True, clock="02:09")
            return to_arr(out)
        u = ss(t, sl, D - 0.3)

        def nk(img, t_):
            x = 200 + 1400 * u
            pts = [(x - 900 + k * 60, 1700 + 40 * math.sin(k * 0.6 + t_ * 3)) for k in range(16)]
            draw_neck(img, pts, 70, 70)
            return img
        room_img = R.frame(t, oil=0.25, back=0.25, mid=[nk])
        img = closet_view(room_img, 160, t)
        out = to_img(finish(img, t, VIG_H, push=1.15, cx=540, cy=1100))
        put_ui(out, 0.25, t, 1.0, y=UI_Y, danger=True, clock="02:10")
        return to_arr(out)
    return f


def make_stairs(D, caps):
    S = stairs()
    c2, c3 = caps[1][1], caps[2][1]
    nt = warn("NEVER TOUCH HER NECK", size=46)
    counts = [c3 + 1.05, c3 + 1.75, c3 + 2.4]                               # One. Two. Three.
    tw = counts[2] + 0.1                                                      # near miss: the neck twitches

    def f(t):
        n = sum(1 for c in counts if t >= c)
        pos = 0 if t < c3 else n

        def nk(img, t_):
            k = 1.0 + 5 * ss(t_, tw, tw + 0.1) * (1 - ss(t_, tw + 0.3, tw + 0.9))
            draw_neck(img, stair_neck(S, t_, k), 36, 36)
            return img

        def hero(img, t_):
            x, y = S.tread(pos * 1.0 + 0.0, 0.5)
            put_ren(img, x + 8, y + 4, 0.62, "walk" if pos else "stand", outfit="yukata", phase=0.25 if pos % 2 else 0.75, fear=0.7)
            return img
        img = S.frame(t, mid=[nk], front=[hero])
        x, y = S.tread(pos, 0.5)
        push = 1.25 + 0.1 * ss(t, 0, D)
        out = to_img(finish(img, t, VIG_H, push=push, cx=min(760, max(320, x + 100 * ss(t, 0, c2))), cy=min(1200, max(800, y - 100)),
                            shake=0.9 if abs(t - tw) < 0.12 else 0.0))
        k = ss(t, c2 + 0.2, c2 + 0.5)
        out.alpha_composite(with_alpha(nt, k), (int(W / 2 - nt.width / 2), 1150))
        for i, c in enumerate(counts):
            word(out, t, c, str(i + 1), 540, 980, red=(i == 2), sc=1.2, dur=0.7)
        put_ui(out, 0.2, t, 1.0, y=UI_Y, danger=True, clock="05:31")
        return to_arr(out)
    return f


def make_door(D, caps):
    G = genkan(); S = street()
    c2, c3 = caps[1][1], caps[2][1]
    sc_t = c3 + 0.15                                                          # the scream upstairs
    run_t = c3 + 1.6

    def body(img, t_, whip=0.0):
        s, fx, fy, nx, ny = okami_seiza()
        sc = 0.9
        put_sprite(img, sc_spr(s, sc), 800, 1510, fx * sc, fy * sc)
        bx, by = 800 - (fx - nx) * sc, 1510 - fy * sc + 5
        pts = bez((bx, by), (bx - 20, 760), (560 - 200 * whip, 500), (160, -60), 60)
        pts = wobble(pts, t_, amp=6 + 40 * whip, freq=3, speed=6 if whip else 1.2)
        draw_neck(img, pts, 56, 48)
        return img

    def f(t):
        if t < run_t:
            if t < c2:
                v = stop_motion(ss(t, 0.6, c2), 5)
                rx = 120 + 330 * v
            else:
                rx = 450
            op = ss(t, c2 + 0.4, c2 + 1.6)
            whip = ss(t, sc_t, sc_t + 0.2) * (1 - ss(t, sc_t + 0.8, run_t))
            img = G.frame(t, open_=op * 0.85, mid=[lambda i, t_: body(i, t_, whip)], chime=ss(t, c2 + 0.9, c2 + 1.2),
                          front=[lambda i, t_: put_ren(i, rx, 1800, 0.95, "walk" if t_ < c2 else "stand", outfit="yukata", back=True, phase=t_ * 0.8)])
            hit = abs(t - sc_t) < 0.1
            out = to_img(finish(img, t, VIG_H, push=1.06 + 0.04 * t / run_t, cx=560, cy=1000, shake=1.0 if hit else 0.0,
                                flash=0.35 if abs(t - sc_t) < 0.07 else 0.0, flash_col=(255, 40, 30)))
            word(out, t, c2 + 1.0, "chiriin...", 640, 700, sc=0.55, dur=1.6)
            put_ui(out, 0.15, t, 1.0, y=UI_Y, danger=True, clock="05:44")
            return to_arr(out)
        u = ss(t, run_t, D)
        dawn = ss(t, run_t + 1.0, D)

        def hero(img, t_):
            put_ren(img, 540 + 60 * u, 1900 - 560 * u, 1.0 - 0.55 * u, "run", outfit="yukata", back=True, phase=t_ * 2.6)
            return img
        img = S.frame(t, front=[hero], rain_k=1.0 - 0.6 * dawn)
        a = finish(img, t, VIG_H, push=1.05, cx=540, cy=900)
        a = a * (1 - 0.3 * dawn) + np.array((150, 120, 150), np.float32) * 0.3 * dawn * np.clip(1.4 - np.arange(H)[:, None, None] / 1100, 0.2, 1)
        out = to_img(a)
        put_ui(out, 0.15, t, 1.0, y=UI_Y, clock="05:52", bus="ARRIVING" if dawn > 0.5 else "05:52")
        return to_arr(out)
    return f


def make_twist(D, caps):
    B = bus()
    c2, c3 = caps[1][1], caps[2][1]
    jt = D - 0.9

    def f(t):
        if t >= jt:
            return jump(t, jt, state="awake", hair="bob")
        slip = ss(t, c2 + 0.4, c2 + 1.4)
        rise = stop_motion(ss(t, c3 + 0.3, jt - 0.2), 5)
        eyes = "awake" if t > c3 + 1.5 else "sleep"

        def pas(img, t_):
            img, scf, (nx, ny) = passengers(img, t_, scarf_slip=slip)
            if slip > 0.4:                                                     # the thin line around her neck
                ImageDraw.Draw(img).arc([nx - 42, ny - 40, nx + 42, ny + 10], 10, 170, fill=(120, 70, 120, int(255 * ss(t_, c2 + 1.0, c2 + 1.6))), width=4)
            if rise > 0:
                top = ny - 60 - 520 * rise
                pts = bez((nx, ny + 20), (nx, ny - 100), (nx - 160 * rise, top + 160), (nx - 120 * rise, top), 40)
                pts = wobble(pts, t_, amp=6, freq=2, speed=2)
                draw_neck(img, pts, 70, 62)
                put_head(img, pts[-1][0], pts[-1][1], 0.72, 18 * (1 - rise), eyes, "bob", glow=0.4 if eyes == "awake" else 0)
            else:
                put_head(img, nx - 40, ny, 0.72, -26, "sleep", "bob")
            img.alpha_composite(scf)
            return img
        img = B.frame(t, mid=[pas])
        push = 1.0 + 0.25 * ss(t, c2, c3) - 0.1 * ss(t, c3, jt)
        out = to_img(finish(img, t, VIG_H, push=push, cx=720, cy=1250 - 300 * ss(t, c3, jt)))
        if t < c2:
            put_ui(out, 0.0, t, 1.0 - ss(t, 2.0, 2.4), y=UI_Y, clock="06:10", bus="ON BOARD")
        return to_arr(out)
    return f


def chips_at(out, chips, ts, t, y0, gap=104):
    y = y0
    for c, tt in zip(chips, ts):
        k = ss(t, tt, tt + 0.35)
        if k > 0:
            out.alpha_composite(with_alpha(c, k), (int(W / 2 - c.width / 2), int(y + 14 * (1 - k))))
        y += gap


def make_explain(D, caps):
    S = street()
    title = text_img("ROKUROKUBI", font(LORA, 116, "Bold"), fill=(250, 244, 232, 255), glow=(200, 40, 30, 230), pad=20)
    sub = text_img("ろくろ首  ·  Japan's long-necked woman", font(INTER_SB, 40), fill=(250, 240, 225, 255), pad=10)
    sub = text_img("Japan's long-necked woman", font(INTER_SB, 42), fill=(250, 240, 225, 255), pad=10)
    pf = font(INTER_SB, 33)
    c1, c2_ = (34, 22, 30, 235), (110, 20, 24, 235)
    chips = [pill("A yokai of Japanese folklore", pf, fill=c1, h=76),
             pill("By day: an ordinary woman", pf, fill=c1, h=76),
             pill("Edo tales: her neck stretches while she sleeps", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("In another type, the head flies off (nukekubi)", pf, fill=c1, h=76),
             pill("One old tale: she licked the oil of paper lanterns", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("1686 book: an innkeeper's wife with a neck line", pf, fill=c1, h=76),
             pill("In one tale, villagers hid that line with scarves", pf, fill=c2_, outline=(255, 120, 90, 255), h=76),
             pill("The guest-book rules in this story are fiction", pf, fill=c1, h=76)]
    a0, a1, a2 = caps[0][1], caps[1][1], caps[2][1]
    ts = [a0 + 0.8, a0 + 3.2, a1 + 0.4, a1 + 2.6, a2 + 0.3, a2 + 1.6, a2 + 2.8, a2 + 3.8]
    bg = {}

    def f(t):
        key = int(t * 6)
        if key not in bg:
            img = S.frame(t)
            bg.clear(); bg[key] = finish(img, t, VIG_H, push=1.1 + 0.04 * t / D, cx=540, cy=900) * 0.33
        out = to_img(bg[key])
        fw = flag_wave(t, 170)
        out.alpha_composite(fw, (int(W / 2 - fw.width / 2), 40))
        out.alpha_composite(with_alpha(title, ss(t, 0.1, 0.7)), (int(W / 2 - title.width / 2), 170))
        out.alpha_composite(with_alpha(sub, ss(t, 0.5, 1.1)), (int(W / 2 - sub.width / 2), 330))
        chips_at(out, chips, ts, t, 420, 104)
        return to_arr(out)
    return f


def make_outro(D, caps):
    R = room()
    q = text_img("Would YOU have", font(LORA, 96, "Bold"), fill=(250, 240, 225, 255), pad=20)
    q2 = text_img("stepped over the neck?", font(LORA, 84, "Bold"), fill=(255, 220, 190, 255), glow=(200, 30, 20, 220), pad=20)
    pf = font(INTER_SB, 42)
    opts = [("Step over it", (110, 30, 30, 235)), ("Stay hidden", (40, 40, 60, 235)), ("Wake her", (30, 70, 50, 235)), ("RUN", (130, 90, 20, 235))]
    chips = [pill(n, pf, fill=c, h=88) for n, c in opts]
    cm = text_img("Which country next? Comment below!", font(INTER_SB, 44), fill=(255, 214, 120, 255), pad=12)
    fol = text_img("Follow for more  GHOSTS OF ASIA", font(INTER_M, 36), fill=(230, 220, 215, 255), pad=10)
    bg = {}

    def f(t):
        key = int(t * 8)
        if key not in bg:
            def sh(lay, t_):
                pts = bez((560, 900), (560, 760), (480, 600), (620, 470), 50)
                return shadow_woman(lay, t_, 560, 1240, 1.0, neck_pts=wobble(pts, t_, 10), head_ang=20)
            img = R.frame(t, oil=0.3, back=0.8, shadows=[sh])
            bg.clear(); bg[key] = finish(img, t, vig=VIG_H, push=1.15, cx=560, cy=900) * 0.42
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
