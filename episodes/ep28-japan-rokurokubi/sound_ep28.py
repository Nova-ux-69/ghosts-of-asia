"""Ep28 Japan / Rokurokubi (2.1D survival) sound - sfx2 kit with a new Noh-theatre colour: a breathy nohkan flute
with scooping pitch and the piercing hishigi shriek, kotsuzumi / otsuzumi drums (the round 'pon' and the dry 'ta'),
one far kakegoe call; the inn at night: cold rain on the eaves + gutter drips, the corridor andon's hiss, a soft wet
slurp (she drinks the lamp oil), the long neck sliding over tatami and wood (a soft skin drag), the old floor's
creak ("nightingale floor" chirp), shoji and fusuma sliding, a furin glass wind chime, a deep bonsho temple bell at
dawn, a rural bus (diesel + door hiss); her whisper "Are you awake... guest?", her slow sleep-hum. Part 1 scares:
sfx2 braam/taiko/metal + tape-stops; Part 2: violin/choir/boom kit. Utility functions are shared with ep16-ep27."""
import json, sys, numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, sosfilt
PART = sys.argv[1]; SR = 24000
T = json.load(open(f"{PART}/timing.json"))
st = {}; acc = 0
for s in T: st[s["id"]] = acc; acc += s["dur"]
TOT = acc; N = int(TOT * SR) + SR
rng = np.random.default_rng(281 if PART == "p1" else 282)
L = np.zeros(N); R = np.zeros(N); tt = np.arange(N) / SR
C = {s["id"]: s["caps"] for s in T}; DUR = {s["id"]: s["dur"] for s in T}
def cap(sid, i, j=1): return st[sid] + C[sid][i][j]
def add(sig, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * g * np.sqrt((1 - pan) / 2); R[i:i + len(sig)] += sig * g * np.sqrt((1 + pan) / 2)
def lp(x, a): return lfilter([a], [1, -(1 - a)], x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)
def env(n, a, r):
    e = np.ones(n); ai, ri = int(a * SR), int(r * SR)
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e
def verb(s, wet=.4):
    o = np.zeros(len(s) + int(1.6 * SR)); o[:len(s)] += s
    for dl, a in ((.07,.5),(.13,.42),(.21,.34),(.33,.27),(.5,.2),(.74,.13),(1.05,.08)):
        i = int(dl * SR); o[i:i+len(s)] += lp(s, .25) * a * wet
    return o
def pluck(f, dur=2.2, g=1.0):
    """Karplus-Strong string, guzheng-ish with a little pitch bend."""
    n = int(dur * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .996
    return verb(out * .12 * g, .5)
PENTA = [293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3]
_pl = {}
def plk(f, g=1.0):
    if f not in _pl: _pl[f] = pluck(f)
    return _pl[f] * g
def melody(t0, t1, g=1.0, per=.55, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1:
        k = int(np.clip(k + r.choice([-2, -1, 1, 1, 2]), 0, len(PENTA) - 1))
        add(plk(PENTA[k], g), t, r.uniform(-.5, .5)); t += per * r.choice([1, 1, 2, .5])
def bell(g=1.0):
    """Small Taoist hand bell: inharmonic partials + clapper tick, rung twice."""
    n = int(1.8 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*x) * np.exp(-x * d) for f, a, d in ((1870, 1, 3), (2810, .6, 4.5), (4460, .35, 7), (5980, .2, 9)))
    s += bp(rng.standard_normal(n), 3000, 8000) * np.exp(-x * 120) * .5
    o = np.zeros(n + int(.28 * SR)); o[:n] += s; o[int(.28 * SR):] += s * .7
    return verb(o * .06 * g, .35)
def gong(g=1.0, dur=5.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 82 * (1 + .04 * np.exp(-x * 2))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + .5 * np.sin(2.76 * ph) + .3 * np.sin(5.4 * ph) + .2 * np.sin(8.9 * ph)) * np.exp(-x * .8)
    s *= np.minimum(1, x / .01)
    s += lp(rng.standard_normal(n), .05) * np.exp(-x * 9) * .6
    return s * .2 * g
def boom(g=1.0, dur=3.0):
    n = int(dur * SR); x = np.arange(n) / SR
    return (np.sin(2*np.pi*(38 + 80*np.exp(-x*7))*x) * np.exp(-x*2.4) * .6 + lp(rng.standard_normal(n), .06) * np.exp(-x*8) * .35) * g
def hop(g=1.0):
    """Two stiff feet landing together on wooden boards: low thud + wood knock + robe swish."""
    n = int(.45 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(70 - 30*x/.45)*x) * np.exp(-x*16) * .6
    s += bp(rng.standard_normal(n), 400, 1600) * np.exp(-x*45) * .35
    s += np.sin(2*np.pi*220*x) * np.exp(-x*30) * .12
    s += bp(rng.standard_normal(n), 1500, 5000) * np.exp(-((x - .03) / .04) ** 2) * .05
    return s * g
def hops(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(hop(g), t, pan); t += per
def heart(a, b, g=1.0):
    t0, per = a, .9
    while t0 < b - .2:
        for dt, k in ((0, 1), (.22, .7)):
            n = int(.25 * SR); x = np.arange(n) / SR
            add(np.sin(2*np.pi*(55 - 20*x/.25)*x) * np.exp(-x*18) * .35 * k * g, t0 + dt)
        t0 += per; per = max(.45, per * .94)
def flutter(dur=1.4, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    am = (np.abs(np.sin(2*np.pi*13*x + 3*np.sin(2*np.pi*2*x))) ** 3)
    return bp(rng.standard_normal(n), 1200, 6000) * am * env(n, .05, .6) * .14 * g
def whoosh(dur=1.6, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    return bp(rng.standard_normal(n), 200, 1800) * np.sin(np.pi * x / dur) ** 2 * .25 * g
def knock(g=1.0):
    o = np.zeros(int(1.2 * SR))
    for k in range(3):
        n = int(.12 * SR); x = np.arange(n) / SR
        s = (np.sin(2*np.pi*140*x) * .6 + bp(rng.standard_normal(n), 300, 2000) * .5) * np.exp(-x*40)
        i = int(k * .32 * SR); o[i:i+n] += s
    return o * .5 * g
def creak(dur=1.3, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 180 + 120 * np.sin(np.pi * x / dur)
    s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * (.5 + .5*np.sin(2*np.pi*31*x))
    return bp(s, 300, 2500) * env(n, .1, .3) * .05 * g
def slap(g=1.0):
    n = int(.2 * SR); x = np.arange(n) / SR
    return bp(rng.standard_normal(n), 500, 6000) * np.exp(-x*40) * .6 * g
def birds(t0, t1, g=1.0):
    t = t0
    while t < t1:
        n = int(.16 * SR); x = np.arange(n) / SR
        f = rng.uniform(2600, 4400) * (1 + .25 * np.sin(2*np.pi*16*x))
        add(np.sin(2*np.pi*np.cumsum(f)/SR) * np.sin(np.pi*x/.16) ** 2 * .025 * g, t, rng.uniform(-.8, .8)); t += rng.uniform(.3, 1.2)
def pad(dur, freqs, g):
    n = int(dur * SR); t = np.arange(n) / SR
    p = sum(np.sin(2*np.pi*f*t) * (.6 + .4*np.sin(2*np.pi*.11*t + i)) for i, f in enumerate(freqs))
    return lp(p, .15) * env(n, 1.0, 1.0) * g


import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit"))
import sfx2 as sfx   # NEW sound kit (Nova 2026-11-27)
def footsteps(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        n = int(.18 * SR); x = np.arange(n) / SR
        s = (np.sin(2*np.pi*(90 - 40*x/.18)*x) * np.exp(-x*28) * .5 + bp(rng.standard_normal(n), 600, 3000) * np.exp(-x*50) * .25)
        add(s * g, t, pan + rng.uniform(-.05, .05)); t += per * rng.uniform(.93, 1.07)
def thud(g=1.0):
    n = int(1.2 * SR); x = np.arange(n) / SR
    return (np.sin(2*np.pi*(48 + 30*np.exp(-x*12))*x) * np.exp(-x*5) * .8 + bp(rng.standard_normal(n), 150, 900) * np.exp(-x*25) * .4) * g
def slam(g=1.0):
    return verb(thud(1.0) + np.pad(slap(.8), (0, int(1.0 * SR))), .3)[:int(2.0 * SR)] * g
def beep(g=1.0):
    o = np.zeros(int(.8 * SR))
    for k in range(2):
        n = int(.12 * SR); x = np.arange(n) / SR
        o[int(k * .25 * SR):int(k * .25 * SR) + n] += np.sin(2*np.pi*1320*x) * env(n, .005, .03) * .12
    return o * g
def engine(dur, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    s = lp(rng.standard_normal(n), .01) * 3 + np.sin(2*np.pi*(42 + 6*x/dur)*x) * .4
    return s * np.exp(-x * 1.3 / dur * 2) * env(n, .05, .8) * .35 * g
def crickets(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*4300*x) * (np.sin(2*np.pi*22*x) > .6) * (np.sin(2*np.pi*.7*x) > -.2) * .012
    s2 = np.sin(2*np.pi*3700*x) * (np.sin(2*np.pi*19*x + 1) > .7) * (np.sin(2*np.pi*.53*x + 2) > 0) * .01
    add(s * g, t0, -.5); add(s2 * g, t0, .5)
def big_bell(g=1.0):
    n = int(6 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*x) * np.exp(-x*d) for f, a, d in ((196, 1, .5), (392.4, .5, .8), (466, .35, 1.1), (588, .25, 1.4), (980, .12, 2.2)))
    return verb(s * np.minimum(1, x / .005) * .12 * g, .5)
def match(g=1.0):
    n = int(1.2 * SR); x = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 1500, 7000) * np.exp(-x*12) * .4 + bp(rng.standard_normal(n), 200, 900) * np.exp(-x*2) * .08) * g
def breath(t0, t1, g=1.0, per=1.1):
    t = t0
    while t < t1:
        n = int(.5 * SR); x = np.arange(n) / SR
        add(bp(rng.standard_normal(n), 400, 2500) * np.sin(np.pi*x/.5) ** 2 * .06 * g, t); t += per
def scare(t, g=1.0):
    add(sfx.braam(3.0, g), t); add(sfx.sub_drop(2.0, g), t); add(sfx.glitch(.5, g * .9), t, .2); add(sfx.dissonant_strings(4.0, g * .7), t + .05)
def howls(t0, t1, every=16, dist=.75, g=1.0, seed=0):
    r = np.random.default_rng(seed); t = t0
    while t < t1 - 3:
        add(sfx.dog_howl(r.uniform(3.2, 4.4), r.uniform(450, 620), dist, seed=int(r.integers(99)), g=g), t, r.uniform(-.7, .7)); t += every * r.uniform(.85, 1.15)
SAUNG = [293.7, 329.6, 370.0, 440.0, 493.9, 587.3, 659.3]
def melody2(t0, t1, g=1.0, per=.6, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1:
        k = int(np.clip(k + r.choice([-2, -1, 1, 1, 2]), 0, len(SAUNG) - 1))
        add(plk(SAUNG[k], g), t, r.uniform(-.5, .5)); t += per * r.choice([1, 1, 2, .5])

def bark(g=1.0, pitch=1.0):
    """A dog bark: short noisy formant burst with a falling pitch."""
    n = int(.22 * SR); x = np.arange(n) / SR
    f = (520 - 380 * x / .22) * pitch
    v = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * .5 + rng.standard_normal(n) * .5
    return bp(v, 350, 2600) * np.exp(-x * 14) * np.minimum(1, x / .01) * .35 * g
def barking(t0, t1, g=1.0, n=3):
    for k in range(n):
        r = np.random.default_rng(40 + k); t = t0 + r.uniform(0, .4); pan = r.uniform(-.8, .8); p = r.uniform(.8, 1.25)
        while t < t1:
            for j in range(int(r.integers(1, 4))):
                add(bark(g * r.uniform(.6, 1.0), p), t + j * .19, pan)
            t += r.uniform(.7, 1.5)
def frogs(t0, t1, g=1.0):
    r = np.random.default_rng(5); t = t0
    while t < t1:
        n = int(.09 * SR); x = np.arange(n) / SR
        f = r.uniform(380, 640)
        s = np.sign(np.sin(2*np.pi*f*x)) * (np.sin(2*np.pi*55*x) > 0) * np.sin(np.pi * x / .09)
        add(bp(s, 300, 1800) * .02 * g, t, r.uniform(-.9, .9)); t += r.uniform(.15, .6)
def shriek(dur=1.2, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 1250 + 500 * np.sin(np.pi * x / dur) + 60 * np.sin(2*np.pi*9*x)
    s = sum(np.sin(2*np.pi*np.cumsum(f * k)/SR) / k for k in (1, 1.013, 1.5, 2.02))
    s += bp(rng.standard_normal(n), 2000, 7000) * .6
    return verb(s * env(n, .03, .5) * .12 * g, .5)
def rustle(dur=1.5, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    am = np.abs(np.sin(2*np.pi*6*x + 2*np.sin(2*np.pi*1.3*x))) ** 2
    return bp(rng.standard_normal(n), 2500, 9000) * am * env(n, .2, .4) * .08 * g


# ---------------------------------------------------------------- ep10 sounds
BHAIRAV = [293.7, 311.1, 370.0, 392.0, 440.0, 466.2, 554.4, 587.3, 622.3]     # D Bhairav: Sa re(b) Ga ma Pa dha(b) Ni Sa'
def santoor(t0, t1, g=1.0, per=.5, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(BHAIRAV) - 1))
        for rep in range(int(r.choice([1, 1, 2]))):
            add(plk(BHAIRAV[k], g * (1 - .3 * rep)), t + rep * .09, r.uniform(-.5, .5))
        t += per * r.choice([1, 1, 2, .5])
def tanpura(t0, dur, g=1.0):
    """Pa - Sa' - Sa' - Sa (low), plucked in a loop, buzzy (jawari) and long."""
    n = int(dur * SR); out = np.zeros(n + SR * 3); t = 0.0; seq = [110.0, 146.8, 146.8, 73.4]; i = 0
    while t < dur:
        f = seq[i % 4]; m = int(2.8 * SR); x = np.arange(m) / SR
        s = sum(np.sin(2 * np.pi * f * h * x + h) / h ** .7 for h in range(1, 12)) * np.exp(-x * .9)
        s *= 1 + .3 * np.sin(2 * np.pi * 3.1 * x)
        a = int(t * SR); out[a:a + m] += s * .02
        t += .72; i += 1
    add(lp(out, .3)[:n] * env(n, .6, 1.0) * g, t0)
def payal(g=1.0, n=7):
    """Silver anklet: a cluster of tiny bells jingling."""
    m = int(.5 * SR); x = np.arange(m) / SR; o = np.zeros(m)
    for k in range(n):
        f = rng.uniform(4200, 7600); d0 = rng.uniform(0, .06); i = int(d0 * SR)
        o[i:] += np.sin(2 * np.pi * f * x[:m - i]) * np.exp(-x[:m - i] * rng.uniform(25, 45)) * rng.uniform(.4, 1)
    o += bp(rng.standard_normal(m), 5000, 10000) * np.exp(-x * 60) * .3
    return verb(o * .05 * g, .3)
def sand_step(g=1.0):
    n = int(.25 * SR); x = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 300, 2500) * np.exp(-x * 22) * .35 + np.sin(2 * np.pi * 70 * x) * np.exp(-x * 30) * .25) * g
def stone_step(g=1.0):
    n = int(.3 * SR); x = np.arange(n) / SR
    return verb((np.sin(2 * np.pi * (110 - 40 * x / .3) * x) * np.exp(-x * 30) * .5 + bp(rng.standard_normal(n), 800, 4000) * np.exp(-x * 60) * .3) * g, .6)
def walking(t0, t1, per, g=1.0, stone=False, jingle=True, pan=0.0):
    t = t0
    while t < t1:
        add((stone_step if stone else sand_step)(g * .8), t, pan)
        if jingle:
            add(payal(g), t + .01, pan + rng.uniform(-.1, .1))
        t += per
def scooter(t0, t1, g=1.0, cough_at=None):
    """Two-stroke putter: pulses at ~28 Hz on a noisy low hum; optional cough-and-die at cough_at."""
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    f = 28 + 3 * np.sin(2 * np.pi * .4 * x)
    pulse = (np.sin(2 * np.pi * np.cumsum(f) / SR) > .6).astype(float)
    s = lp(pulse, .2) * .5 + lp(rng.standard_normal(n), .05) * .5
    s = bp(s, 60, 1800)
    if cough_at is not None:
        c = cough_at - t0
        gate = np.ones(n)
        for k, (a, b) in enumerate(((c - 1.6, c - 1.35), (c - 1.0, c - .7), (c - .45, c - .3))):
            gate[int(max(0, a) * SR):int(max(0, b) * SR)] = 0
        gate[int(c * SR):] = 0
        gate = lp(gate, .02)
        s *= gate
    add(s * .35 * g * env(n, .3, .2), t0)
def peacock_scream(g=1.0):
    """'may-AWW' - two loud nasal cries."""
    o = np.zeros(int(1.6 * SR))
    for k, (st_, d) in enumerate(((0.0, .45), (.55, .6))):
        n = int(d * SR); x = np.arange(n) / SR
        f = 700 + 500 * np.sin(np.pi * x / d) ** .5 * (1 if k else .8)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = sum(np.sin(h * ph) / h for h in range(1, 9)) * env(n, .02, .15)
        s = bp(s, 500, 5000)
        i = int(st_ * SR); o[i:i + n] += s
    return verb(o * .22 * g, .5)
def brass_bell(g=1.0):
    n = int(5 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, a, d in ((523, 1, .7), (1043, .6, 1.0), (1312, .45, 1.4), (1790, .3, 2.0), (2650, .2, 3.0), (3400, .12, 4)))
    s += bp(rng.standard_normal(n), 2000, 7000) * np.exp(-x * 80) * .5
    return verb(s * np.minimum(1, x / .003) * .09 * g, .5)
def glass_clink(g=1.0):
    n = int(.4 * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * x) * np.exp(-x * 30) for f in (3100, 4700, 6200)) * .04 * g
WH = {}
def whisper(text="Arjun...", voice="af_nicole", g=1.0):
    if text not in WH:
        try:
            from kokoro_onnx import Kokoro
            tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit", "models")
            k = Kokoro(os.path.join(tk, "kokoro.onnx"), os.path.join(tk, "voices.bin"))
            try:
                a, sr = k.create(text, voice=voice, speed=0.7, lang="en-us")
            except Exception:
                a, sr = k.create(text, voice="bf_emma", speed=0.7, lang="en-gb")
            a = np.asarray(a, float)
            breathy = bp(rng.standard_normal(len(a)), 1500, 7000) * np.abs(a) * 3.0      # airy whisper texture
            v = bp(a, 250, 6000) * .5 + breathy
            v = v / (np.abs(v).max() + 1e-9)
            WH[text] = verb(v * .25, .6)
        except Exception as e:
            print("whisper failed", e); WH[text] = np.zeros(SR)
    return WH[text] * g

# ---- NEW (Nova 2026-11-25): a signature sound for the Chudail + a different scare kit for Part 2
from scipy.signal import resample
LAUGH = {}
def ghost_laugh(g=1.0):
    """Her laugh: a soft female 'hee hee hee', slowed and pitched down, doubled an octave lower, drowned in reverb,
    with a reversed swell leading into it."""
    if "x" not in LAUGH:
        try:
            from kokoro_onnx import Kokoro
            tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit", "models")
            k = Kokoro(os.path.join(tk, "kokoro.onnx"), os.path.join(tk, "voices.bin"))
            a, sr = k.create("Hee hee hee... hee hee...", voice="af_nicole", speed=0.8, lang="en-us")
            a = np.asarray(a, float)
            if sr != SR:
                a = resample(a, int(len(a) * SR / sr))
            slow = resample(a, int(len(a) * 1.25))                    # lower + slower
            low = resample(a, int(len(a) * 2.0))[:len(slow)] * .45    # an octave under it
            v = slow + np.pad(low, (0, max(0, len(slow) - len(low))))
            v = bp(v, 120, 6000)
            v = v / (np.abs(v).max() + 1e-9)
            wet = verb(v * .3, .85)
            pre = verb(v[::-1] * .15, .85)[::-1][-int(1.2 * SR):]
            LAUGH["x"] = np.concatenate([pre * np.linspace(0, 1, len(pre)), wet])
        except Exception as e:
            print("laugh failed", e); LAUGH["x"] = np.zeros(SR)
    return LAUGH["x"] * g
def bone_crack(g=1.0, n=6):
    """Joints twisting (her backward feet): a burst of dry cracks over a low knock."""
    o = np.zeros(int(1.2 * SR)); t = 0.0
    for k in range(n):
        m = int(.04 * SR); x = np.arange(m) / SR
        c = bp(rng.standard_normal(m), 1200, 7000) * np.exp(-x * 260) * rng.uniform(.5, 1)
        c += np.sin(2 * np.pi * rng.uniform(140, 260) * x) * np.exp(-x * 120) * .5
        i = int(t * SR); o[i:i + m] += c; t += rng.uniform(.03, .13)
    return verb(o * .45 * g, .35)
def moan(dur=2.6, g=1.0):
    """A low, hollow female moan ('ooooh') that sinks in pitch, with an octave-down shadow under it."""
    n = int(dur * SR); x = np.arange(n) / SR
    f = (230 - 70 * x / dur) * (1 + .02 * np.sin(2 * np.pi * 4.6 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(h * ph) / h ** 1.2 for h in range(1, 16)) + .5 * sum(np.sin(h * ph / 2) / h ** 1.2 for h in range(1, 10))
    v = bp(src, 260, 380) + bp(src, 700, 950) * .6 + bp(rng.standard_normal(n), 300, 2000) * .15
    v *= env(n, .5, .9)
    return verb(v / (np.abs(v).max() + 1e-9) * .12 * g, .85)
def violin_screech(dur=1.2, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 1500 + 1100 * (x / dur) ** .5
    ph = 2 * np.pi * np.cumsum(f * (1 + .01 * np.sin(2 * np.pi * 9 * x))) / SR
    saw = sum(np.sin(h * ph) / h for h in range(1, 12)) + .7 * sum(np.sin(h * ph * 1.059) / h for h in range(1, 8))
    s = bp(saw + bp(rng.standard_normal(n), 2000, 9000) * .4, 900, 9000)
    return verb(s * env(n, .01, .5) * .09 * g, .5)
def metal_scrape(dur=3.0, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1800, 6500) * (.5 + .5 * np.abs(np.sin(2 * np.pi * (3 + 4 * x / dur) * x)))
    s += sum(np.sin(2 * np.pi * f * x) * .15 for f in (2213, 3371, 4789)) * (.6 + .4 * np.sin(2 * np.pi * .7 * x))
    return verb(s * env(n, .4, .8) * .08 * g, .6)
def boom(g=1.0):
    n = int(3 * SR); x = np.arange(n) / SR
    s = np.sin(2 * np.pi * (55 - 20 * x / 3) * x) * np.exp(-x * 1.6) + lp(rng.standard_normal(n), .02) * np.exp(-x * 6) * 2
    return verb(s * .5 * g, .7)
def choir_stab(g=1.0):
    """A dissonant 'aah' cluster hit (minor second + tritone), short and loud."""
    n = int(2.2 * SR); x = np.arange(n) / SR; o = np.zeros(n)
    for f in (220, 233.1, 311.1, 329.6, 466.2):
        ph = 2 * np.pi * f * x * (1 + .006 * np.sin(2 * np.pi * 5 * x + f))
        src = sum(np.sin(h * ph) / h ** 1.3 for h in range(1, 10))
        o += bp(src, 600, 1300) + bp(src, 1000, 2600) * .5
    return verb(o * np.exp(-x * 1.5) * np.minimum(1, x / .01) * .05 * g, .8)
def reverse_scream(g=1.0, dur=1.4):
    s = shriek(dur, 1.0)[::-1]
    return s * np.linspace(0, 1, len(s)) ** 2 * g


# ---------------------------------------------------------------- ep11 sounds
VN = [293.7, 349.2, 392.0, 440.0, 523.3, 587.3, 698.5]       # D F G A C D' F' (Vietnamese-style pentatonic)
def danbau(f0, dur=2.4, bend=0.0, g=1.0):
    """Dan bau-like single string: soft harmonic tone with a slow pitch bend (bend in semitones) and vibrato."""
    n = int(dur * SR); x = np.arange(n) / SR
    b = 2 ** (bend * np.clip((x - .35) / .8, 0, 1) / 12)
    f = f0 * b * (1 + .012 * np.sin(2 * np.pi * 5.2 * x) * np.clip((x - .5), 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)
    s *= np.minimum(1, x / .015) * np.exp(-x * .9)
    return verb(s * .07 * g, .6)
def danbau_line(t0, t1, g=1.0, per=1.3, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .5:
        k = int(np.clip(k + r.choice([-2, -1, 1, 1, 2]), 0, len(VN) - 1))
        add(danbau(VN[k], 2.4, r.choice([0, 0, 2, -2, 3]), g), t, r.uniform(-.4, .4)); t += per * r.choice([1, 1, 1.5, .75])
def lapping(t0, t1, g=1.0):
    """Gentle water against bamboo legs and hulls: soft lowpassed noise with slow irregular swells."""
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    am = np.clip(np.sin(2 * np.pi * .45 * x + 2 * np.sin(2 * np.pi * .13 * x)), 0, 1) ** 2
    s = bp(rng.standard_normal(n), 150, 1200) * am * .12
    s += bp(rng.standard_normal(n), 1500, 4000) * am ** 3 * .03
    add(s * g, t0, -.2); add(np.roll(s, SR // 3) * g * .8, t0, .3)
def drip(g=1.0, f=None):
    n = int(.35 * SR); x = np.arange(n) / SR
    f = f or rng.uniform(900, 1500)
    s = np.sin(2 * np.pi * (f + 900 * np.exp(-x * 40)) * x) * np.exp(-x * 28)
    return verb(s * .12 * g, .45)
def drips(t0, t1, per=.7, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(drip(g), t, pan + rng.uniform(-.3, .3)); t += per * rng.uniform(.7, 1.3)
def splash(g=1.0, dur=1.2):
    n = int(dur * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 300, 6000) * np.exp(-x * 5) * np.minimum(1, x / .01)
    s += np.sin(2 * np.pi * (90 - 40 * x) * x) * np.exp(-x * 9) * .5
    return verb(s * .35 * g, .4)
def bubbles(t0, t1, g=1.0):
    t = t0
    while t < t1:
        n = int(.08 * SR); x = np.arange(n) / SR
        f = rng.uniform(300, 900) * (1 + 2 * x / .08)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / .08) * .05 * g, t, rng.uniform(-.5, .5)); t += rng.uniform(.04, .25)
def bamboo_creak(g=1.0):
    return creak(rng.uniform(.6, 1.2), 1.6 * g)
def heron_squawk(g=1.0):
    """'KWOK!' - a harsh nasal bark, twice."""
    o = np.zeros(int(1.0 * SR))
    for k, st_ in enumerate((0.0, .32)):
        n = int(.22 * SR); x = np.arange(n) / SR
        f = 520 - 200 * x / .22
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = bp(sum(np.sin(h * ph) / h for h in range(1, 12)) + rng.standard_normal(n) * .4, 400, 4000) * env(n, .01, .08)
        i = int(st_ * SR); o[i:i + n] += s
    return verb(o * .3 * g, .45)
def rooster(g=1.0):
    n = int(1.6 * SR); x = np.arange(n) / SR
    f = np.interp(x, [0, .2, .4, .9, 1.6], [500, 760, 700, 820, 560])
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = bp(sum(np.sin(h * ph) / h for h in range(1, 8)), 400, 4000) * env(n, .03, .4)
    return verb(s * .03 * g, .5)
def flick(g=1.0):
    n = int(.5 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 2000, 8000) * np.exp(-x * 60) * .5 + bp(rng.standard_normal(n), 300, 1500) * np.exp(-x * 4) * .08
    return s * g
def muffle(a, b):
    """Underwater: lowpass everything between a and b (plus a little before/after)."""
    global L, R
    i, j = int(a * SR), int(b * SR)
    for ch in (L, R):
        seg = ch[i:j].copy()
        ch[i:j] = lfilter([.06], [1, -.94], seg) * 2.2
GIG = {}
def giggle(g=1.0):
    """A wet little-girl giggle, slowed, with an octave-down shadow and long reverb."""
    if "x" not in GIG:
        try:
            from kokoro_onnx import Kokoro
            tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit", "models")
            k = Kokoro(os.path.join(tk, "kokoro.onnx"), os.path.join(tk, "voices.bin"))
            a, sr = k.create("Hee hee hee hee...", voice="af_sky", speed=0.9, lang="en-us")
            a = np.asarray(a, float)
            if sr != SR: a = resample(a, int(len(a) * SR / sr))
            slow = resample(a, int(len(a) * 1.15)); low = resample(a, int(len(a) * 1.9))[:len(slow)] * .35
            v = slow + np.pad(low, (0, max(0, len(slow) - len(low))))
            v = bp(v, 150, 6500); v = v / (np.abs(v).max() + 1e-9)
            pre = verb(v[::-1] * .15, .85)[::-1][-int(1.0 * SR):]
            GIG["x"] = np.concatenate([pre * np.linspace(0, 1, len(pre)), verb(v * .3, .85)])
        except Exception as e:
            print("giggle failed", e); GIG["x"] = np.zeros(SR)
    return GIG["x"] * g


# ---------------------------------------------------------------- ep13 sounds
MIYAKO = [293.7, 311.1, 392.0, 440.0, 466.2, 587.3, 622.3, 784.0]      # D Eb G A Bb D' Eb' G' (miyako-bushi)
def koto_line(t0, t1, g=1.0, per=1.1, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 2]), 0, len(MIYAKO) - 1))
        add(plk(MIYAKO[k], g), t, r.uniform(-.5, .5)); t += per * r.choice([1, 1, 1.5, .5])
def tine(f, g=1.0, dur=2.4):
    n = int(dur * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*f*x) * np.exp(-x*2.2) + .35*np.sin(2*np.pi*f*3.98*x) * np.exp(-x*6) + .15*np.sin(2*np.pi*f*7.1*x)*np.exp(-x*12)
    s *= np.minimum(1, x / .002)
    return verb(s * .05 * g, .55)
def music_box(t0, t1, g=1.0, seed=0, slow=1.0):
    """A slightly detuned music box playing a little lullaby in miyako-bushi, slowing down like it's running out."""
    tune = [5, 4, 3, 4, 5, 5, 5, -1, 4, 3, 2, 3, 4, -1, 2, 3, 4, 5, 3, 2, 1, -1]
    t = t0; i = 0; per = .42
    while t < t1:
        k = tune[i % len(tune)]
        if k >= 0:
            add(tine(MIYAKO[k] * 2 * (1 + .004 * np.sin(i)), g), t, .2 * np.sin(i))
        t += per; per *= 1.0 + .012 * slow; i += 1
def higurashi(t0, t1, g=1.0, seed=0):
    """Evening cicadas: bursts of fast 'kana-kana-kana' trills that fall in pitch, from several trees."""
    r = np.random.default_rng(seed)
    for v in range(3):
        t = t0 + r.uniform(0, 1.5)
        while t < t1 - .5:
            dur = min(r.uniform(2.0, 3.2), t1 - t)
            n = int(dur * SR); x = np.arange(n) / SR
            f0 = r.uniform(4200, 5200)
            f = f0 * (1 - .12 * x / dur)
            car = np.sin(2*np.pi*np.cumsum(f)/SR) + .3*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)
            am = np.clip(np.sin(2*np.pi*(14 - 4*x/dur)*x), 0, 1) ** 2
            e = np.exp(-x * 1.1) * np.minimum(1, x / .05)
            add(car * am * e * .022 * g, t, r.uniform(-.8, .8)); t += dur + r.uniform(1.0, 2.5)
def crow(g=1.0, n_=2):
    o = np.zeros(int(1.6 * SR))
    for k in range(n_):
        n = int(.32 * SR); x = np.arange(n) / SR
        f = 560 - 160 * x / .32
        src = sum(np.sign(np.sin(h * 2*np.pi*np.cumsum(f)/SR)) / h for h in (1, 2, 3))
        s = (bp(src, 700, 2400) + bp(rng.standard_normal(n), 900, 3000) * .6) * np.sin(np.pi * x / .32) ** .6
        i = int(k * .45 * SR); o[i:i + n] += s
    return verb(o * .07 * g, .5)
def wood_knock(g=1.0):
    n = int(.35 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(170 - 40*x)*x) * np.exp(-x*30) * .8 + bp(rng.standard_normal(n), 400, 2500) * np.exp(-x*70) * .6
    s += np.sin(2*np.pi*95*x) * np.exp(-x*18) * .4
    return verb(s * .7 * g, .35)
def tap(g=1.0):
    n = int(.2 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1800, 6000) * np.exp(-x*90) * .6 + np.sin(2*np.pi*(320 - 80*x)*x) * np.exp(-x*45) * .4
    return verb(s * .4 * g, .45)
def door_creak(dur=1.8, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 110 + 90 * np.sin(np.pi * x / dur) + 25 * np.sin(2*np.pi*3*x)
    s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * (.5 + .5*np.sin(2*np.pi*23*x)) ** 2
    return verb(bp(s, 250, 3000) * env(n, .08, .3) * .09 * g, .4)
def bulb_buzz(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*100*x) + .5*np.sin(2*np.pi*200*x) + .25*np.sign(np.sin(2*np.pi*100*x))) * .012
    cr = (rng.random(n) > .9996).astype(float); cr = lfilter([1], [1, -.97], cr) * bp(rng.standard_normal(n), 2000, 8000) * .3
    add((s * (.7 + .3 * (np.sin(2*np.pi*.9*x) > -.6)) + cr) * g, t0, .1)
def chalk(dur=1.5, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    strokes = np.clip(np.sin(2*np.pi*3.2*x + 2*np.sin(2*np.pi*.7*x)), 0, 1) ** .5
    s = bp(rng.standard_normal(n), 2500, 7000) * strokes * .25
    sq = np.sin(2*np.pi*np.cumsum(2900 + 300*np.sin(2*np.pi*5*x))/SR) * (np.sin(2*np.pi*1.1*x) > .85) * .08
    return (s + sq) * env(n, .02, .1) * g
def clunk(g=1.0):
    n = int(.8 * SR); x = np.arange(n) / SR
    return verb((np.sin(2*np.pi*(80 - 20*x)*x) * np.exp(-x*14) + bp(rng.standard_normal(n), 300, 3000) * np.exp(-x*60) * .5) * .6 * g, .5)
def hum(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    add((np.sin(2*np.pi*50*x) * .02 + np.sin(2*np.pi*150*x) * .006) * g, t0)


# ============================================================ ep14: new sounds
def sunshower(t0, t1, g=1.0):
    """Rain from a clear sky: soft hiss on leaves + random drips/ticks on bamboo leaves."""
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    e = np.minimum(1, x / 1.5) * np.minimum(1, (x[-1] - x) / 1.0 + 1e-3)
    hiss = bp(rng.standard_normal(n), 1500, 9000) * .05 + bp(rng.standard_normal(n), 300, 1500) * .025
    ticks = (rng.random(n) > .9985).astype(float)
    ticks = lfilter([1], [1, -.9], ticks) * bp(rng.standard_normal(n), 2500, 8000) * .25
    add((hiss + ticks) * e * g, t0, -.2); add((bp(rng.standard_normal(n), 1500, 9000) * .045) * e * g, t0, .3)
def bamboo_tok(g=1.0, f=None):
    """Two bamboo culms knocking together in the wind: a hollow woody resonance."""
    f = f or rng.uniform(380, 720); n = int(.5 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*x) + .4*np.sin(2*np.pi*f*2.7*x)) * np.exp(-x*22) + bp(rng.standard_normal(n), 800, 3000) * np.exp(-x*90) * .3
    return verb(s * .18 * g, .45)
def bamboo_knocks(t0, t1, every=1.4, g=1.0):
    t = t0
    while t < t1:
        k = rng.integers(1, 3)
        for j in range(k): add(bamboo_tok(g * rng.uniform(.5, 1.0)), t + j * .12, rng.uniform(-.8, .8))
        t += every * rng.uniform(.6, 1.5)
def bamboo_groan(g=1.0, dur=1.6):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 70 + 30 * np.sin(np.pi * x / dur)
    s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * (.5 + .5*np.sin(2*np.pi*17*x)) ** 3
    return verb(bp(s, 200, 1800) * env(n, .2, .4) * .08 * g, .5)
def tuko(g=1.0, n_=5):
    """Tokay gecko: a rising croak, then 'to-KO' repeated, slowing down."""
    out = []
    for k in range(n_):
        for f0, d in ((260, .16), (180, .22)):
            m = int(d * SR); x = np.arange(m) / SR
            s = np.sign(np.sin(2*np.pi*(f0 - 40*x/d)*x)) * (.5 + .5*np.sin(2*np.pi*90*x))
            out.append(bp(s, 150, 1600) * np.sin(np.pi*x/d) ** .5 * .12)
            out.append(np.zeros(int(.06 * SR)))
        out.append(np.zeros(int((.5 + .12 * k) * SR)))
    return verb(np.concatenate(out) * g, .35)
def jeepney(dur=6.0, g=1.0):
    """A diesel jeepney pulling away: knocking diesel idle rising then fading into the distance + a short horn."""
    n = int(dur * SR); x = np.arange(n) / SR
    rpm = 14 + 10 * np.minimum(1, x / 2.0)
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    knock_ = (np.sin(ph) > .7).astype(float)
    s = lp(knock_, .05) * .5 + lp(rng.standard_normal(n), .02) * .4 + np.sin(ph * 3) * .15
    s *= np.exp(-x * .45) * env(n, .05, 1.0)
    hn = int(.5 * SR); hx = np.arange(hn) / SR
    horn = (np.sign(np.sin(2*np.pi*420*hx)) + np.sign(np.sin(2*np.pi*530*hx))) * .05 * env(hn, .01, .05)
    s[int(.9 * SR):int(.9 * SR) + hn] += bp(horn, 300, 3000)
    return s * g
def hoof(g=1.0, wood=False):
    n = int(.35 * SR); x = np.arange(n) / SR
    if wood:
        s = (np.sin(2*np.pi*(180 - 60*x)*x) * np.exp(-x*28) + bp(rng.standard_normal(n), 500, 2500) * np.exp(-x*70) * .6) * .8
        return verb(s * g, .35)
    s = np.sin(2*np.pi*(90 - 40*x)*x) * np.exp(-x*30) * .7 + bp(rng.standard_normal(n), 200, 1200) * np.exp(-x*50) * .4
    return s * g
def hooves(t0, t1, per=.55, g=1.0, wood=False, pan=0.0, gallop=False):
    t = t0
    while t < t1:
        if gallop:
            for j, dt in enumerate((0, .09, .2)):
                add(hoof(g * (.7 + .15 * j), wood), t + dt, pan)
        else:
            add(hoof(g, wood), t, pan)
        t += per
def snort(g=1.0):
    n = int(.7 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 250, 2200) * (np.exp(-x*6) * (1 + .6*np.sin(2*np.pi*28*x))) * .4
    return verb(s * g, .3)
TL = {}
def tik_laugh(g=1.0):
    """The Tikbalang laugh: a slowed, pitched-down whinny (FM, falling, fast tremolo) under a deep 'heh heh heh'."""
    if "x" not in TL:
        n = int(1.8 * SR); x = np.arange(n) / SR
        f = 820 - 420 * (x / 1.8) ** .7
        vib = 1 + .08 * np.sin(2*np.pi*22*x)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        whin = (np.sin(ph) + .5*np.sin(2*ph) + .3*np.sin(3*ph)) * (.6 + .4*np.sin(2*np.pi*11*x)) * env(n, .03, .6)
        whin = bp(whin, 250, 4000) * .25
        try:
            from kokoro_onnx import Kokoro
            tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit", "models")
            k = Kokoro(os.path.join(tk, "kokoro.onnx"), os.path.join(tk, "voices.bin"))
            a, sr = k.create("Heh heh heh... heh heh heh.", voice="am_adam", speed=0.85, lang="en-us")
            a = np.asarray(a, float)
            if sr != SR: a = resample(a, int(len(a) * SR / sr))
            low = resample(a, int(len(a) * 1.6))
            low = bp(low, 80, 4000); low /= np.abs(low).max() + 1e-9
            v = np.zeros(max(len(low), n)); v[:len(low)] += low * .5; v[:n] += whin
        except Exception as e:
            print("laugh voice failed", e); v = whin
        TL["x"] = verb(v * .45, .8)
    return TL["x"] * g
KUL = [392.0, 440.0, 523.3, 587.3, 659.3, 784.0]
def gongchime(f, g=1.0, dur=1.6):
    n = int(dur * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*m*x) * np.exp(-x*dd) for m, a, dd in ((1, 1, 3.2), (2.02, .35, 5), (2.98, .2, 7), (4.1, .1, 9)))
    s += bp(rng.standard_normal(n), 2000, 6000) * np.exp(-x*150) * .2
    return verb(s * .06 * g, .45)
_gc = {}
def kulintang(t0, t1, g=1.0, per=.42, seed=0):
    """A slow, minor-ish kulintang gong-chime line (interlocking repeated notes)."""
    r = np.random.default_rng(seed); t = t0; k = 2
    while t < t1:
        k = int(np.clip(k + r.choice([-1, -1, 0, 1, 2, -2]), 0, len(KUL) - 1))
        f = KUL[k]
        if f not in _gc: _gc[f] = gongchime(f)
        reps = r.choice([1, 2, 3])
        for j in range(reps):
            add(_gc[f] * g * (1 - .2 * j), t, r.uniform(-.4, .4)); t += per * .5
        t += per * r.choice([1, 1, 2])
def agung(g=1.0):
    """The big hanging gong of the kulintang ensemble: a deep, slowly beating boom."""
    n = int(4.0 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*73*x) + .6*np.sin(2*np.pi*74.2*x) + .3*np.sin(2*np.pi*146*x)) * np.exp(-x*.9)
    s += lp(rng.standard_normal(n), .05) * np.exp(-x*12) * .4
    return s * .22 * g
def chapel_bell(g=1.0):
    n = int(4.0 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*x) * np.exp(-x*d) for f, a, d in ((523, 1, .9), (1046, .5, 1.4), (1256, .4, 1.8), (1690, .25, 2.5), (262, .5, .7)))
    return verb(s * .07 * g, .5)


# ---------------------------------------------------------------- ep15 sounds
KHENE = [146.8, 164.8, 196.0, 220.0, 246.9, 293.7, 329.6]     # D E G A B d e (Lao lai yai-like pentatonic)
def reed(f, dur, g=1.0, breath_=1.0):
    """A free-reed pipe: odd-heavy harmonics, a breathy attack, slight vibrato from the player's breath."""
    n = int(dur * SR); x = np.arange(n) / SR
    ph = 2 * np.pi * f * x * (1 + .003 * np.sin(2 * np.pi * 4.5 * x))
    s = np.sin(ph) + .55 * np.sin(3 * ph) + .3 * np.sin(5 * ph) + .2 * np.sin(2 * ph) + .12 * np.sin(7 * ph)
    s += bp(rng.standard_normal(n), 800, 4000) * .08 * breath_
    return lp(s, .3) * env(n, .08, .25) * .03 * g
def khene_drone(t0, t1, g=1.0):
    """The khene's constant drone pair (the low D and A) breathing in and out."""
    d = t1 - t0
    n = int(d * SR); x = np.arange(n) / SR
    pulse = .65 + .35 * np.sin(2 * np.pi * x / 2.4) ** 2
    s = (reed(73.4 * 2, d, 1.0) + reed(110.0 * 2, d, .7))[:n] * pulse
    add(s * g, t0, -.1)
def khene_line(t0, t1, g=1.0, per=.5, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .3:
        k = int(np.clip(k + r.choice([-2, -1, 1, 1, 2]), 0, len(KHENE) - 1))
        dur = per * r.choice([1, 1, 2, .5])
        add(reed(KHENE[k] * 2, dur + .1, g * 1.3) + reed(KHENE[k] * 3, dur + .1, g * .5), t, r.uniform(-.3, .3)); t += dur
def temple_drum(g=1.0):
    """A big temple drum: a deep skin boom with a slap and a long low tail."""
    n = int(3.5 * SR); x = np.arange(n) / SR
    s = np.sin(2 * np.pi * (52 + 40 * np.exp(-x * 9)) * x) * np.exp(-x * 1.6) * .9
    s += bp(rng.standard_normal(n), 120, 900) * np.exp(-x * 18) * .5
    return verb(s * .5 * g, .6)
def string_snap(g=1.0):
    """A cotton string snapping: a dry pluck that bends down, plus a tiny crack."""
    n = int(.6 * SR); x = np.arange(n) / SR
    f = 900 * np.exp(-x * 6) + 200
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14) * .5
    s += bp(rng.standard_normal(n), 2000, 8000) * np.exp(-x * 120) * .8
    return verb(s * .4 * g, .25)
def sniff(g=1.0, n_=3):
    """Short, hungry sniffs (filtered noise inhales)."""
    o = np.zeros(int(1.4 * SR)); t = 0
    for k in range(n_):
        m = int(.16 * SR); x = np.arange(m) / SR
        s = bp(rng.standard_normal(m), 600, 3500) * np.sin(np.pi * x / .16) ** 2 * .3
        i = int(t * SR); o[i:i + m] += s; t += rng.uniform(.2, .3)
    return o * g
def sniffs(t0, t1, every=1.4, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(sniff(g, int(rng.integers(2, 4))), t, pan + rng.uniform(-.2, .2)); t += every * rng.uniform(.8, 1.2)
def scratch(dur=1.4, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    am = np.abs(np.sin(2 * np.pi * 7 * x)) ** 4
    return bp(rng.standard_normal(n), 1500, 6000) * am * env(n, .1, .3) * .2 * g
def chant(t0, dur, g=1.0):
    """Far-off low voices holding a note (the temple at night): a soft vowel drone with slow swells."""
    n = int(dur * SR); x = np.arange(n) / SR
    f = 98 * (1 + .004 * np.sin(2 * np.pi * .3 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(h * ph) / h for h in range(1, 14))
    v = bp(src, 300, 700) + bp(src, 900, 1300) * .4
    v *= (.6 + .4 * np.sin(2 * np.pi * .12 * x) ** 2) * env(n, 1.5, 1.5)
    add(lp(v, .2) * .02 * g, t0, -.4)



# ---------------------------------------------------------------- ep16 sounds
SLENDRO = [293.7, 337.0, 386.6, 443.5, 509.0, 586.0, 674.0]       # ~5-tone equal slendro (+ upper notes)
def saron(f, g=1.0, dur=1.8):
    """A bronze metallophone key: an inharmonic bell tone with a mallet tick."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*m*x) * np.exp(-x*d) for m, a, d in ((1, 1, 2.2), (2.76, .35, 5), (5.4, .12, 9), (1.003, .6, 2.0)))
    s += bp(rng.standard_normal(n), 2500, 7000) * np.exp(-x * 200) * .25
    return verb(s * .05 * g, .55)
_sr = {}
def gamelan(t0, t1, g=1.0, per=.55, seed=0, low=False):
    """A slow, sad slendro line, each note sometimes echoed an octave down (the gender's soft answer)."""
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .2:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 2]), 0, len(SLENDRO) - 1))
        f = SLENDRO[k] / (2 if low else 1)
        if f not in _sr: _sr[f] = saron(f)
        add(_sr[f] * g, t, r.uniform(-.4, .4))
        if r.random() < .35:
            f2 = f / 2
            if f2 not in _sr: _sr[f2] = saron(f2, 1.3, 2.6)
            add(_sr[f2] * g * .6, t + per * .5, r.uniform(-.3, .3))
        t += per * r.choice([1, 1, 2, 1.5])
def gong_ageng(g=1.0):
    """The big gamelan gong: a deep shimmering boom with slow beating."""
    n = int(6.0 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*55*x) + .7*np.sin(2*np.pi*55.9*x) + .35*np.sin(2*np.pi*110.6*x) + .15*np.sin(2*np.pi*167*x)) * np.exp(-x*.55)
    s += lp(rng.standard_normal(n), .04) * np.exp(-x*14) * .5
    return s * .26 * g
LAUGHS = {}
def _kokoro(text, voice, speed):
    from kokoro_onnx import Kokoro
    tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit", "models")
    k = Kokoro(os.path.join(tk, "kokoro.onnx"), os.path.join(tk, "voices.bin"))
    a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    a = np.asarray(a, float)
    if sr != SR: a = resample(a, int(len(a) * SR / sr))
    return a
def kunti_laugh(near=False, g=1.0):
    """HER LAUGH. far: a high, shrill 'hihihi-hiii' pitched up, filtered thin and drowned in a long distant echo
    (loud but far away). near: the same laugh whispered - breathy, dry, very close (put it hard in one ear)."""
    key = near
    if key not in LAUGHS:
        try:
            a = _kokoro("Hi hi hi hi hi... hiiii hi hi hi...", "af_bella", 1.05)
            up = resample(a, int(len(a) / 1.18))                          # pitched up: shrill
            up = up / (np.abs(up).max() + 1e-9)
            if near:
                breathy = bp(rng.standard_normal(len(up)), 1500, 8000) * np.abs(lp(up, .05)) * 6.0
                v = bp(up, 300, 6000) * .35 + breathy
                v = v / (np.abs(v).max() + 1e-9)
                LAUGHS[key] = np.concatenate([v * .55, np.zeros(int(.4 * SR))])
            else:
                v = bp(up, 600, 4500)
                o = np.zeros(len(v) + int(2.6 * SR))
                for dl, a_ in ((0, .55), (.23, .4), (.47, .3), (.8, .22), (1.2, .15), (1.7, .1)):
                    i = int(dl * SR); o[i:i + len(v)] += lp(v, .35) * a_
                LAUGHS[key] = verb(o * .7, .9)
        except Exception as e:
            print("laugh failed", e); LAUGHS[key] = np.zeros(SR)
    return LAUGHS[key] * g
def baby_cry(dur=4.0, g=1.0):
    """A baby crying far off: wah-wah cries (falling pitch, nasal formants) with small gasps between, in reverb."""
    o = np.zeros(int(dur * SR)); t = 0.1; r = np.random.default_rng(66)
    while t < dur - .9:
        cd = r.uniform(.55, .9); n = int(cd * SR); x = np.arange(n) / SR
        f0 = r.uniform(430, 520) * (1 + .12 * np.sin(np.pi * x / cd) - .18 * x / cd) * (1 + .02 * np.sin(2*np.pi*7*x))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        src = sum(np.sin(h * ph) / h ** .9 for h in range(1, 12))
        v = bp(src, 900, 1700) + bp(src, 2400, 3600) * .6
        v *= env(n, .05, .2) * (.7 + .3 * np.sin(2*np.pi*3*x))
        i = int(t * SR); o[i:i + n] += v[:len(o) - i]
        t += cd + r.uniform(.25, .45)
    return verb(lp(o, .5) * .05 * g, .8)
def plank_step(g=1.0):
    """A step on a hollow plank walk over water: a woody knock with a low boom under it."""
    n = int(.3 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(110 - 40*x/.3)*x) * np.exp(-x*20) * .6 + np.sin(2*np.pi*240*x) * np.exp(-x*35) * .25
    s += bp(rng.standard_normal(n), 500, 2500) * np.exp(-x*60) * .3
    return s * g
def planks(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(plank_step(g * rng.uniform(.8, 1.0)), t, pan + rng.uniform(-.05, .05)); t += per * rng.uniform(.93, 1.07)
def kentongan_hit(g=1.0):
    """The kentongan: a hollow wooden slit drum - a loud, hollow 'TOK' with a woody ring."""
    n = int(1.2 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*330*x) * .8 + np.sin(2*np.pi*660*x) * .3 + np.sin(2*np.pi*170*x) * .5) * np.exp(-x*16)
    s += bp(rng.standard_normal(n), 800, 4000) * np.exp(-x*90) * .7
    return verb(s * .5 * g, .6)
def shimmer(dur=3.0, g=1.0):
    """Petals falling: a faint high sparkle."""
    o = np.zeros(int(dur * SR)); t = 0
    while t < dur - .5:
        f = rng.uniform(2400, 4200); n = int(.5 * SR); x = np.arange(n) / SR
        i = int(t * SR); o[i:i + n] += np.sin(2*np.pi*f*x) * np.exp(-x*9) * .02
        t += rng.uniform(.08, .3)
    return verb(o * g, .7)
def bolt(g=1.0):
    n = int(.7 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1500, 6000) * env(n, .02, .1) * (x < .45) * .15
    s += np.sin(2*np.pi*900*x) * np.exp(-(x - .5).clip(0) * 40) * (x > .5) * .2
    return verb(s * g, .2)
def door_open(g=1.0):
    return np.concatenate([creak(1.0, 1.4), np.zeros(int(.2 * SR))]) * g


LV = dict(hook=.8, setup=.35, rule=.3, lamp=.6, mistake=.7, cliff=.9, recap=.6, closet=.85, stairs=.7, door=.5, twist=.45, explain=.3, outro=.3)
WIND = dict(hook=.3, setup=.5, rule=.15, lamp=.2, mistake=.25, cliff=.15, recap=.15, closet=.1, stairs=.3, door=.5, twist=.05, explain=.3, outro=.35)
def curve(Dd, a):
    c = np.zeros(N)
    for s in T: c[int(st[s["id"]] * SR):int((st[s["id"]] + s["dur"]) * SR)] = Dd[s["id"]]
    c[int(TOT * SR):] = c[int(TOT * SR) - 1]
    return lp(c, a)
lvl, wl = curve(LV, .0006), curve(WIND, .0004)
drone = ((np.sin(2*np.pi*36.7*tt) + .5*np.sin(2*np.pi*55*tt) + .3*np.sin(2*np.pi*77.8*tt + np.sin(2*np.pi*.17*tt))) * .05
         + lp(rng.standard_normal(N), .008) * .22) * lvl
wmod = .6 + .4 * np.sin(2*np.pi*.07*tt) * np.sin(2*np.pi*.19*tt + 1)
windL = bp(rng.standard_normal(N), 200, 1500) * .07 * wmod; windR = bp(rng.standard_normal(N), 220, 1600) * .07 * wmod[::-1]
L += drone + windL * wl; R += drone + windR * wl
def creaks(t0, t1, every=1.3, g=1.0):
    t = t0
    while t < t1:
        add(creak(rng.uniform(.6, 1.2), g), t, rng.uniform(-.6, .6)); t += every * rng.uniform(.7, 1.4)
SIL = []
def knocks3(t0, per, g=1.0, contact=.14):
    for i in range(3): add(wood_knock(g), t0 + i * per + contact, .1)
def dust(t0, t1, g=1.0):
    n = int((t1 - t0) * SR)
    gr = (rng.random(n) > .996).astype(float)
    add(lfilter([1], [1, -.6], gr) * bp(rng.standard_normal(n), 3000, 9000) * .12 * g, t0, -.1)
def die_beep(g=1.0):
    n = int(.9 * SR); x = np.arange(n) / SR
    f = 1200 * np.exp(-x * 2.2)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * env(n, .01, .3) * .08 * g



def knocks(t0, g=1.0):
    for i in range(3): add(wood_knock(g), t0 + i * .32, -.35)





# ---------------------------------------------------------------- ep17 sounds (Thailand)
THAI = [270.0 * 2 ** (k / 7) for k in range(-3, 11)]               # Thai 7-step equal scale
def ranat(f, g=1.0, dur=1.0):
    """Ranat ek: a hard-mallet wooden bar - bright attack, woody partials, short ring."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*x) * np.exp(-x*7) + .45 * np.sin(2*np.pi*f*3.93*x) * np.exp(-x*22) + .2 * np.sin(2*np.pi*f*9.2*x) * np.exp(-x*45))
    s += bp(rng.standard_normal(n), 2000, 7000) * np.exp(-x*200) * .4
    return verb(s * .06 * g, .3)
_rn = {}
def rn(k, g=1.0):
    k = int(np.clip(k, 0, len(THAI) - 1))
    if k not in _rn: _rn[k] = ranat(THAI[k])
    return _rn[k] * g
def ranat_line(t0, t1, g=1.0, per=.22, seed=0):
    """Running piphat-style line: pairs of notes (octave-ish doubling) wandering in the Thai scale."""
    r = np.random.default_rng(seed); t = t0; k = 5
    while t < t1:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(THAI) - 8))
        add(rn(k, g), t, -.3); add(rn(k + 7, g * .5), t + .01, .3)
        t += per * r.choice([1, 1, 1, 2])
def ching(g=1.0, closed=False):
    n = int((.25 if closed else 2.2) * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*x + rng.uniform(0, 6)) for f, a in ((3180, 1), (4710, .7), (6930, .5), (8100, .3)))
    s *= np.exp(-x * (30 if closed else 2.2))
    s += bp(rng.standard_normal(n), 4000, 10000) * np.exp(-x*60) * .5
    return s * .025 * g
def chings(t0, t1, per=1.6, g=1.0):
    t = t0; k = 0
    while t < t1:
        add(ching(g, closed=k % 2 == 1), t, .4 if k % 2 else -.4); t += per / 2; k += 1
def khong(f, g=1.0):
    n = int(2.4 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*x) + .35 * np.sin(2*np.pi*f*2.71*x) * np.exp(-x*3)) * np.exp(-x*1.6)
    return verb(s * np.minimum(1, x / .004) * .05 * g, .4)
def khong_line(t0, t1, g=1.0, per=.6, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1:
        k = int(np.clip(k + r.choice([-1, 1, 2, -2]), 0, 7))
        add(khong(THAI[k] / 2, g), t, r.uniform(-.4, .4)); t += per * r.choice([1, 1, 2])
LULL = [5, 4, 3, 4, 5, 5, 3, 2, 1, 2, 3, 1]
def lullaby(t0, t1, g=1.0, per=.9):
    """A woman humming a slow lullaby (formant 'mm' voice), wavering, a little out of tune."""
    t = t0; i = 0
    while t < t1 - .3:
        f = THAI[LULL[i % len(LULL)] + 3] * 1.0 * (1 + rng.uniform(-.012, .012))
        d = per * (1.6 if i % 4 == 3 else 1.0)
        v = sfx._formant_voice(f, d + .15, "mm", vib=4.5)
        v = v * env(len(v), .12, .25)
        add(verb(v * .02 * g, .6), t, -.2); t += d; i += 1
def pestle(g=1.0):
    """A wooden pestle into a clay mortar (krok): dull thud + clay knock."""
    n = int(.4 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(110 - 40*x/.4)*x) * np.exp(-x*22) * .7 + bp(rng.standard_normal(n), 400, 1800) * np.exp(-x*60) * .5
    return s * .5 * g
def pounding(t0, t1, per=.63, g=1.0):
    t = t0
    while t < t1:
        add(pestle(g), t, .45); t += per * rng.uniform(.96, 1.04)
def roll(dur=1.1, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    bumps = (np.sin(2*np.pi*16*x) > .85).astype(float)
    s = bp(rng.standard_normal(n), 300, 2500) * (.3 + bumps) * .12
    return s * env(n, .05, .1) * g
def lime_drop(g=1.0):
    n = int(.5 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(180 - 80*x/.5)*x) * np.exp(-x*25) * .5 + bp(rng.standard_normal(n), 300, 1500) * np.exp(-x*50) * .3
    o = np.zeros(int(.9 * SR)); o[:n] += s; o[int(.22*SR):int(.22*SR)+n] += s * .35        # a little bounce
    return o * g
def stretch(dur=2.5, g=1.0):
    """Her arm stretching: wet creaks, bone clicks, a low groan rising."""
    n = int(dur * SR); x = np.arange(n) / SR
    f = 55 + 40 * x / dur
    gr = np.sin(2*np.pi*np.cumsum(f)/SR) * (.6 + .4*np.sin(2*np.pi*3*x)) * env(n, .3, .3) * .25
    o = gr + np.pad(creak(dur, 1.4), (0, 0))[:n]
    o = o[:n]
    t = .1
    while t < dur - .3:
        bc = bone_crack(.8, 2); i = int(t * SR); m = min(len(bc), n - i); o[i:i+m] += bc[:m]; t += rng.uniform(.25, .5)
    return o * g
def oar(g=1.0):
    n = int(1.0 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 300, 2400) * np.sin(np.pi * np.clip(x / .6, 0, 1)) ** 2 * .2
    s += lp(rng.standard_normal(n), .02) * np.exp(-x*6) * .3
    return s * g
def strokes(t0, t1, per=1.7, g=1.0):
    t = t0
    while t < t1:
        add(oar(g), t, .3); add(bamboo_creak(.35), t + .3, .3); t += per
def dirt_steps(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        n = int(.16 * SR); x = np.arange(n) / SR
        s = np.sin(2*np.pi*(80 - 30*x/.16)*x) * np.exp(-x*30) * .5 + bp(rng.standard_normal(n), 300, 2500) * np.exp(-x*35) * .35
        add(s * g, t, pan + rng.uniform(-.05, .05)); t += per * rng.uniform(.94, 1.06)
def scare1(t, g=1.0):
    """Part 1 scare (sfx2): braam + sub drop + taiko + metal hit + glitch, with a tape-stopped tail."""
    add(sfx.braam(3.0, g), t); add(sfx.sub_drop(2.0, g), t); add(sfx.taiko(g * .9), t); add(sfx.glitch(.5, g * .8), t, .2)
    add(sfx.tape_stop(sfx.metal_hit(g * .9), 1.6), t + .05, -.2)
def scare2(t, g=1.0):
    add(choir_stab(1.2 * g), t); add(boom(1.2 * g), t); add(violin_screech(1.0, .9 * g), t + .02); add(sfx.metal_hit(.6 * g), t + .05, .3)


# ============================================================ ep19: new sounds
GONG = [293.7, 329.6, 370.0, 440.0, 493.9, 587.3, 659.3, 740.0]     # D gong pentatonic (D E F# A B)
def cicadas(t0, t1, g=1.0, pan=0.3):
    """Evening mountain cicadas: a bright buzzing pulse (AM ~45 Hz) swelling in long waves."""
    n = int((t1 - t0) * SR)
    if n <= 0: return
    x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 4200, 7500) * (0.55 + 0.45 * np.sin(2*np.pi*46*x)) * (0.6 + 0.4 * np.sin(2*np.pi*x/3.7))
    s2 = bp(rng.standard_normal(n), 3000, 5200) * (0.5 + 0.5 * np.sin(2*np.pi*31*x + 1)) * (0.5 + 0.5 * np.sin(2*np.pi*x/5.3 + 2))
    e = env(n, .4, .3)
    add((s * .05 + s2 * .035) * e * g, t0, pan); add((s2 * .04) * e * g, t0, -pan)
def muyu(g=1.0, f=820):
    """A temple muyu woodblock: a hollow wooden 'tok'."""
    n = int(.25 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*x) + .5 * np.sin(2*np.pi*f*2.4*x)) * np.exp(-x * 38) + bp(rng.standard_normal(n), 800, 3000) * np.exp(-x * 160) * .4
    return s * .5 * g
def muyu_line(t0, t1, per=.6, g=1.0):
    t = t0
    while t < t1:
        add(muyu(g), t, -.2); t += per
def erhu(f, dur=1.6, g=1.0, bend=0.0):
    """An erhu-like bowed note: a bright sawtooth with slow vibrato, a nasal body resonance, a soft bow attack."""
    n = int(dur * SR); x = np.arange(n) / SR
    ff = f * (1 + bend * np.clip(x / dur, 0, 1) ** 2) * (1 + .012 * np.sin(2*np.pi*5.5*x) * np.clip(x / .4, 0, 1))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    saw = sum(np.sin(h * ph) / h for h in range(1, 14))
    s = bp(saw, 400, 3800) * .7 + bp(saw, 900, 1400) * .6 + bp(rng.standard_normal(n), 2000, 6000) * .03
    return verb(s * env(n, .18, .45) * .12 * g, .5)
def erhu_line(t0, t1, g=1.0, per=1.4, seed=0, low=False):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .6:
        k = int(np.clip(k + r.choice([-2, -1, 1, 2]), 0, len(GONG) - 1))
        d_ = per * r.choice([1, 1, 1.5, 2])
        f = GONG[k] / (2 if low else 1)
        add(erhu(f, min(d_, t1 - t) + .2, g, bend=r.choice([0, 0, -.06, .06])), t, r.uniform(-.3, .3)); t += d_
def tape_whirr(dur, g=1.0):
    """The home video playing: tape hiss, a motor whirr and a faint 15.7 kHz-ish line hum (filtered down)."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 2000, 9000) * .03 + np.sin(2*np.pi*120*x) * .012 * (1 + .3 * np.sin(2*np.pi*.8*x)) + bp(rng.standard_normal(n), 200, 600) * .02
    return s * env(n, .05, .05) * g
def fuse(dur=1.5, g=1.0):
    """A burning fuse: sizzling hiss with tiny crackles."""
    n = int(dur * SR)
    s = bp(rng.standard_normal(n), 3000, 9000) * .18 * (0.7 + 0.3 * rng.random(n))
    for k in range(int(dur * 25)):
        i = int(rng.uniform(0, n - 200)); s[i:i + 60] += rng.standard_normal(60) * .4
    return s * env(n, .05, .1) * g
def pop(g=1.0):
    """One small firecracker: a sharp crack with a short low body and a little room."""
    n = int(.22 * SR); x = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-x * 90) * .9 + np.sin(2*np.pi*90*x) * np.exp(-x * 40) * .6
    return verb(bp(s, 60, 9000) * g, .25)
def string_bangs(t0, dur=1.8, g=1.0):
    """A whole string of firecrackers going off: a fast irregular crackle with louder bangs, panning across."""
    t = t0; k = 0
    while t < t0 + dur:
        add(pop(g * rng.uniform(.5, 1.0) * (1.6 if k % 7 == 0 else 1.0)), t, rng.uniform(-.7, .7)); t += rng.uniform(.03, .09); k += 1
    add(sfx.sub_drop(1.2, .7 * g), t0); add(sfx.taiko(.8 * g), t0)
CH = {}
def child(text, g=1.0, near=False, pitch=1.28, voice="af_sky", speed=.85):
    """A little girl's voice: a soft voice pitched up; near = breathy, dry and close; else = faint with an echo."""
    key = (text, near, pitch)
    if key not in CH:
        try:
            a = _kokoro(text, voice, speed)
            up = resample(a, int(len(a) / pitch)); up = up / (np.abs(up).max() + 1e-9)
            if near:
                breathy = bp(rng.standard_normal(len(up)), 1500, 8000) * np.abs(lp(up, .05)) * 5.0
                v = bp(up, 300, 6000) * .45 + breathy
                CH[key] = v / (np.abs(v).max() + 1e-9) * .5
            else:
                v = bp(up, 500, 5000)
                o = np.zeros(len(v) + int(1.8 * SR))
                for dl, a_ in ((0, .6), (.19, .35), (.41, .22), (.7, .14), (1.1, .08)):
                    i = int(dl * SR); o[i:i + len(v)] += lp(v, .4) * a_
                CH[key] = verb(o * .6, .7)
        except Exception as e:
            print("child voice failed", e); CH[key] = np.zeros(SR)
    return CH[key] * g
CALL = {}
def call(text, g=1.0, voice="am_michael", fake=False):
    """Someone calling far away in the fog, with a long echo. fake = the same call, but slowed and wrong (too low,
    smeared) - the thing pretending to be Grandpa."""
    key = (text, fake)
    if key not in CALL:
        try:
            a = _kokoro(text, voice, .9)
            if fake:
                a = resample(a, int(len(a) * 1.12))
            v = bp(a / (np.abs(a).max() + 1e-9), 300, 3500)
            o = np.zeros(len(v) + int(2.5 * SR))
            for dl, a_ in ((0, .55), (.3, .35), (.62, .24), (1.0, .15), (1.5, .09)):
                i = int(dl * SR); o[i:i + len(v)] += lp(v, .3) * a_
            CALL[key] = verb(o * .7, .9)
        except Exception as e:
            print("call failed", e); CALL[key] = np.zeros(SR)
    return CALL[key] * g
def small_steps(t0, t1, n_, g=1.0, pan=0.0):
    """Small, light footsteps on leaves and earth (a child), n_ steps evenly between t0 and t1."""
    for k in range(n_):
        m = int(.18 * SR); x = np.arange(m) / SR
        s = bp(rng.standard_normal(m), 600, 5000) * np.exp(-x * 30) * .35 + np.sin(2*np.pi*140*x) * np.exp(-x * 45) * .3
        add(s * g, t0 + (t1 - t0) * k / max(1, n_ - 1), pan + rng.uniform(-.05, .05))
def stone_steps(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(stone_step(g * rng.uniform(.8, 1.0)), t, pan + rng.uniform(-.1, .1)); t += per * rng.uniform(.94, 1.06)
def end(sid): return st[sid] + DUR[sid]


# ============================================================ ep20: new sounds (Malaysia / the toyol)
HIJAZ = [293.7, 311.1, 370.0, 392.0, 440.0, 466.2, 523.3, 587.3, 622.3]     # D Eb F# G A Bb C D' Eb'
def serunai(f, dur=1.2, g=1.0, bend=0.0):
    """A serunai-like double reed: a buzzy, nasal reed tone with fast vibrato and a breathy attack."""
    n = int(dur * SR); x = np.arange(n) / SR
    ff = f * (1 + bend * np.clip(x / dur, 0, 1)) * (1 + .009 * np.sin(2*np.pi*6.5*x) * np.clip(x / .25, 0, 1))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    sq = sum(np.sin(h * ph) / h ** .8 for h in range(1, 18, 1))
    s = bp(sq, 700, 4500) * .6 + bp(sq, 1200, 2000) * .5 + bp(rng.standard_normal(n), 1500, 6000) * .04
    return verb(s * env(n, .06, .25) * .07 * g, .45)
def serunai_line(t0, t1, g=1.0, per=.55, seed=0, low=False):
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1 - .4:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(HIJAZ) - 1))
        d_ = per * r.choice([1, 1, 2, .5, 3])
        f = HIJAZ[k] / (2 if low else 1)
        add(serunai(f, min(d_, t1 - t) + .1, g, bend=r.choice([0, 0, 0, -.03])), t, r.uniform(-.3, .3)); t += d_
def gambus(f, g=1.0):
    """A gambus (Malay lute) pluck: Karplus-Strong with a short woody body."""
    n = int(1.6 * SR); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .994
    return verb(bp(out, 120, 5000) * env(n, .002, .5) * .18 * g, .35)
_GB = {}
def gambus_line(t0, t1, g=1.0, per=.42, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .3:
        k = int(np.clip(k + r.choice([-1, 1, -2, 2]), 0, 6))
        f = HIJAZ[k] / 2
        if f not in _GB: _GB[f] = gambus(f)
        add(_GB[f] * g * r.uniform(.7, 1.0), t, r.uniform(-.4, .4)); t += per * r.choice([1, 1, .5, 2])
def rebana(g=1.0, high=False):
    """A rebana frame drum: 'dum' (low) or 'tak' (high, slapped)."""
    n = int(.4 * SR); x = np.arange(n) / SR
    if high:
        s = bp(rng.standard_normal(n), 800, 5000) * np.exp(-x * 40) * .5 + np.sin(2*np.pi*420*x) * np.exp(-x * 35) * .3
    else:
        s = np.sin(2*np.pi*(95 - 30*x)*x) * np.exp(-x * 10) * .9 + bp(rng.standard_normal(n), 100, 800) * np.exp(-x * 50) * .3
    return s * .5 * g
def rebana_beat(t0, t1, per=.5, g=1.0):
    t = t0; k = 0
    while t < t1:
        add(rebana(g, high=k % 4 in (1, 3)), t, .2 if k % 2 else -.2); t += per / 2; k += 1
def tick(g=1.0):
    n = int(.06 * SR); x = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 2500, 8000) * np.exp(-x * 160) * .4 + np.sin(2*np.pi*3100*x) * np.exp(-x * 120) * .15) * g
def ticking(t0, t1, g=1.0):
    t = t0; k = 0
    while t < t1:
        add(tick(g * (1 if k % 2 else .75)), t, -.35); t += .5; k += 1
def coin(g=1.0, f=None):
    n = int(.35 * SR); x = np.arange(n) / SR
    f = f or rng.uniform(2600, 3800)
    s = sum(np.sin(2*np.pi*f*m*x) * np.exp(-x * (18 + 8 * m)) for m in (1, 1.6, 2.3)) * .07 + bp(rng.standard_normal(n), 3000, 9000) * np.exp(-x * 120) * .1
    return s * g
def coins_count(t0, t1, per=.32, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(coin(g), t, pan + rng.uniform(-.1, .1)); t += per * rng.uniform(.85, 1.15)
def notes_flip(t0, t1, per=.28, g=1.0):
    t = t0
    while t < t1:
        n = int(.12 * SR); x = np.arange(n) / SR
        add(bp(rng.standard_normal(n), 1500, 7000) * np.sin(np.pi * x / .12) * .12 * g, t, .1); t += per * rng.uniform(.9, 1.1)
def bean(g=1.0):
    n = int(.08 * SR); x = np.arange(n) / SR
    return (np.sin(2*np.pi*rng.uniform(1800, 2600)*x) * np.exp(-x * 90) * .08 + bp(rng.standard_normal(n), 2000, 8000) * np.exp(-x * 160) * .1) * g
def bean_pick(t0, t1, per=.6, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(bean(g), t, pan); add(bean(g * .6), t + .03, pan); t += per
def beans_scatter(t0, dur=1.6, g=1.0):
    """A whole bowl of green beans flung out: a dense rattle that bounces and thins out."""
    for k in range(260):
        u = rng.random() ** 1.7
        add(bean(g * (1 - u * .7) * rng.uniform(.4, 1.0)), t0 + .05 + u * dur, rng.uniform(-.8, .8))
def wet_step(g=1.0):
    n = int(.22 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 500, 4000) * np.exp(-x * 26) * .35 + np.sin(2*np.pi*170*x) * np.exp(-x * 50) * .25
    s += bp(rng.standard_normal(n), 3000, 9000) * (np.exp(-np.abs(x - .05) * 140)) * .25      # the wet smack
    return s * g
def wet_steps(t0, t1, n_, g=1.0, pan=0.0):
    for k in range(n_):
        add(wet_step(g), t0 + (t1 - t0) * k / max(1, n_ - 1), pan + rng.uniform(-.05, .05))
def shutter(dur=1.4, g=1.0):
    """A rolling shutter being pulled down: metal rattle with a final clang."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 300, 4000) * (0.6 + 0.4 * np.sign(np.sin(2*np.pi*22*x))) * .18 * env(n, .05, .1)
    m = int(.6 * SR); y = np.arange(m) / SR
    cl = sum(np.sin(2*np.pi*f*y) * np.exp(-y * 9) for f in (420, 690, 1130)) * .1
    o = np.zeros(n + m); o[:n] += s; o[n - int(.05 * SR):n - int(.05 * SR) + m] += cl
    return verb(o * g, .3)
def tin_shake(dur=1.6, g=1.0):
    t = 0; o = np.zeros(int((dur + .5) * SR))
    while t < dur:
        for k in range(int(rng.integers(3, 7))):
            c = coin(.8); i = int((t + rng.uniform(0, .05)) * SR); o[i:i + len(c)] += c[:len(o) - i]
        n = int(.06 * SR); i = int(t * SR); o[i:i + n] += bp(rng.standard_normal(n), 500, 3000) * .15
        t += .16
    return o * g
def tin_drop(g=1.0):
    n = int(.9 * SR); x = np.arange(n) / SR
    s = sum(np.sin(2*np.pi*f*x) * np.exp(-x * 7) for f in (510, 870, 1430)) * .09 + bp(rng.standard_normal(n), 200, 3000) * np.exp(-x * 40) * .4
    return verb(s * g, .3)
def tube_die(g=1.0):
    """The fluorescent tube flickering out: buzzing clicks then a dull pop."""
    n = int(1.0 * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*100*x) + .5*np.sign(np.sin(2*np.pi*100*x))) * .05 * (np.sin(2*np.pi*13*x) > 0) * np.exp(-x * 2)
    for k in range(6):
        i = int(rng.uniform(0, .8) * SR); s[i:i + 300] += rng.standard_normal(300) * .4
    s[int(.85 * SR):int(.85 * SR) + 2400] += np.sin(2*np.pi*90*x[:2400]) * np.exp(-x[:2400] * 30) * .6
    return s * g
def frogs_crickets(t0, t1, g=1.0):
    n = int((t1 - t0) * SR)
    if n <= 0: return
    x = np.arange(n) / SR
    cr = bp(rng.standard_normal(n), 4200, 5200) * (np.sin(2*np.pi*28*x) > .2) * (np.sin(2*np.pi*.9*x) > -.3) * .03
    fr = sum(np.sin(2*np.pi*f*x) * (np.sin(2*np.pi*r_*x + p) > .92) for f, r_, p in ((480, 1.7, 0), (620, 1.3, 2), (390, 2.1, 4))) * .012
    add((cr + fr) * env(n, .5, .5) * g, t0, .3); add(cr * .7 * env(n, .5, .5) * g, t0, -.4)
GIG = {}
def toyol_giggle(g=1.0, near=True):
    """The toyol's giggle: a child's 'hee hee hee' pitched up, then a croaky low copy underneath (wrong, two voices)."""
    if near not in GIG:
        try:
            a = _kokoro("hee hee hee hee", "af_sky", 1.05)
            up = resample(a, int(len(a) / 1.45)); up = up / (np.abs(up).max() + 1e-9)
            lo = resample(a, int(len(a) * 1.5)); lo = bp(lo / (np.abs(lo).max() + 1e-9), 100, 1500)[:len(up)]
            lo = np.pad(lo, (0, max(0, len(up) - len(lo))))
            v = bp(up, 400, 7000) * .6 + lo * .35
            GIG[near] = (v * .45) if near else verb(v * .4, .7)
        except Exception as e:
            print("giggle failed", e); GIG[near] = np.zeros(SR)
    return GIG[near] * g
def end(sid): return st[sid] + DUR[sid]




# ============================================================ ep21: new sounds (Japan / Yuki-onna)
INSEN = [293.7, 311.1, 392.0, 440.0, 466.2, 587.3, 622.3]     # D Eb G A Bb D' Eb' (in-sen)
def shakuhachi(f, dur=1.8, g=1.0, bend=0.03):
    """A breathy bamboo-flute note that slides up into pitch (meri-kari) with a breath accent and late vibrato."""
    n = int(dur * SR); x = np.arange(n) / SR
    fb = f * (1 - bend * np.exp(-x * 6))
    vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * x) * np.clip((x - .4) / .4, 0, 1)
    ph = 2 * np.pi * np.cumsum(fb * vib) / SR
    tone = np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph)
    br = bp(rng.standard_normal(n), f * .8, min(f * 3.5, 11000)) * .45
    acc = bp(rng.standard_normal(n), 600, 4000) * np.exp(-x * 10) * .6
    e = env(n, .18, .6)
    return verb((tone * .5 + br * (.6 + .4 * np.exp(-x * 3)) + acc) * e * .28 * g, .6)
def shaku_line(t0, t1, g=1.0, per=1.6, seed=0):
    r = np.random.default_rng(seed); t = t0; i = int(r.integers(2, 5))
    while t < t1 - .5:
        i = int(np.clip(i + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(INSEN) - 1)); d = min(per * r.uniform(.8, 1.5), t1 - t)
        add(shakuhachi(INSEN[i], d + .4, g, bend=r.uniform(.01, .05)), t, r.uniform(-.3, .3)); t += d
def rin(g=1.0, f=1180):
    """A small Buddhist rin bowl struck once: long beating shimmer."""
    n = int(5 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * dc) for m, a, dc in ((1, .6, .6), (2.71, .3, 1.1), (5.1, .15, 2.0)))
    s = s * (1 + .3 * np.sin(2 * np.pi * 3.2 * x))
    return verb(s * .22 * g, .5)
def blizzard(t0, t1, g=1.0):
    """Roaring blizzard: low rumble + hiss in slow gusts, with whistling wind howls (sfx2) across the stereo field."""
    n = int((t1 - t0) * SR)
    if n <= SR: return
    x = np.arange(n) / SR
    nz = rng.standard_normal(n)
    gm = .55 + .45 * np.sin(2 * np.pi * .11 * x + rng.uniform(0, 6)) * np.sin(2 * np.pi * .23 * x + 1)
    s = (lp(nz, .02) * 1.6 + bp(nz, 1500, 6000) * .25) * gm * .22 * env(n, .6, .6)
    add(s * g, t0, -.3); add(s[::-1] * g * .8, t0, .3)
    k = t0 + rng.uniform(0, 1.5)
    while k < t1 - 2:
        add(sfx.dog_howl(min(4.5, t1 - k), rng.uniform(380, 700), .55, g=.45 * g, seed=int(rng.integers(0, 9999))), k, rng.uniform(-.7, .7)); k += rng.uniform(3, 5)
def crackle(t0, t1, g=1.0):
    """The wood stove: pops and ticks over a soft low roar."""
    n = int((t1 - t0) * SR)
    if n <= 0: return
    o = np.zeros(n); k = 0
    while k < n:
        m = int(.01 * SR)
        if k + m < n: o[k:k + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 400) * rng.uniform(.2, 1)
        k += int(rng.exponential(.09) * SR) + 1
    o = bp(o, 800, 6000) * .35 + lp(rng.standard_normal(n), .01) * .5
    add(o * g * env(n, .2, .3), t0, .45)
def crunch(g=1.0):
    n = int(.22 * SR); x = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 700, 5000) * (rng.random(n) > .6) * np.exp(-x * 14) * .6 + bp(rng.standard_normal(n), 100, 500) * np.exp(-x * 25) * .4) * g
def crunches(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1: add(crunch(g), t, pan + rng.uniform(-.1, .1)); t += per * rng.uniform(.9, 1.1)
def frost_crackle(dur=2.0, g=1.0):
    """Ice spreading: tiny high crystalline ticks and a thin hiss."""
    n = int(dur * SR); o = np.zeros(n)
    for _ in range(int(70 * dur)):
        m = int(rng.uniform(.01, .05) * SR); i = int(rng.uniform(0, n - m - 1)); f = rng.uniform(3000, 7500)
        xx = np.arange(m) / SR; o[i:i + m] += np.sin(2 * np.pi * f * xx) * np.exp(-xx * 120) * rng.uniform(.2, 1)
    o += bp(rng.standard_normal(n), 4000, 9000) * .08
    return verb(o * env(n, .3, .3) * .35 * g, .5)
def icy_breath(dur=2.5, g=1.0):
    """Her breath: a long airy exhale with a thin cold whistle in it."""
    n = int(dur * SR); x = np.arange(n) / SR; u = x / dur
    s = bp(rng.standard_normal(n), 400, 3500) * np.sin(np.pi * u) ** 1.2 * .6
    s += np.sin(2 * np.pi * (1800 + 300 * u) * x) * np.sin(np.pi * u) ** 2 * .05
    return verb(s * g * .5, .6)
def snow_thump(g=1.0):
    n = int(.6 * SR); x = np.arange(n) / SR
    return (lp(rng.standard_normal(n), .05) * np.exp(-x * 9) * 1.2 + np.sin(2 * np.pi * 60 * x) * np.exp(-x * 12) * .6) * g
def end(sid): return st[sid] + DUR[sid]


# ============================================================ ep22: new sounds (Sri Lanka / Mohini)
BHAIRAVI = [293.7, 311.1, 349.2, 392.0, 440.0, 466.2, 523.3, 587.3, 622.3]     # D Eb F G A Bb C D' Eb'
def horanewa_line(t0, t1, g=1.0, per=.5, seed=0, low=False):
    """A shrill horanewa-like double reed (serunai voice) wandering in a Bhairavi-style scale, with slides."""
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1 - .4:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(BHAIRAVI) - 1))
        d_ = per * r.choice([1, 1, 2, .5, 3])
        f = BHAIRAVI[k] * (1 if not low else .5)
        add(serunai(f, min(d_, t1 - t) + .1, g, bend=r.choice([0, 0, .02, -.03])), t, r.uniform(-.3, .3)); t += d_
def bera(g=1.0, kind="dhom"):
    """Kandyan geta bera: 'dhom' = the deep left head, 'tha' = a bright slap on the right head, 'ta' = a light tap."""
    n = int(.6 * SR); x = np.arange(n) / SR
    if kind == "dhom":
        s = np.sin(2 * np.pi * (110 - 45 * np.clip(x * 4, 0, 1)) * x) * np.exp(-x * 7) + bp(rng.standard_normal(n), 80, 600) * np.exp(-x * 40) * .4
    elif kind == "tha":
        s = bp(rng.standard_normal(n), 900, 6000) * np.exp(-x * 45) * .7 + np.sin(2 * np.pi * 380 * x) * np.exp(-x * 22) * .45
    else:
        s = bp(rng.standard_normal(n), 1500, 7000) * np.exp(-x * 70) * .4 + np.sin(2 * np.pi * 520 * x) * np.exp(-x * 40) * .2
    return s * .55 * g
def bera_beat(t0, t1, per=.42, g=1.0, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 0
    pat = ["dhom", "ta", "tha", "ta", "dhom", "dhom", "tha", "ta"]
    while t < t1:
        kd = pat[k % len(pat)]
        if r.random() > .12: add(bera(g * (1.0 if kd == "dhom" else .8), kd), t, -.2 if kd == "dhom" else .25)
        t += per / 2; k += 1
def monsoon(t0, t1, g=1.0):
    """Heavy tropical rain: a dense hiss on leaves and tarmac with heavier drops in it."""
    n = int((t1 - t0) * SR)
    if n <= SR // 4: return
    x = np.arange(n) / SR
    e = env(n, .6, .6) * (.8 + .2 * np.sin(2 * np.pi * .13 * x))
    hiss = bp(rng.standard_normal(n), 1200, 9000) * .09 + bp(rng.standard_normal(n), 250, 1200) * .05
    drops = (rng.random(n) > .996).astype(float)
    drops = lfilter([1], [1, -.85], drops) * bp(rng.standard_normal(n), 1500, 7000) * .22
    add((hiss + drops) * e * g, t0, -.3); add((bp(rng.standard_normal(n), 1200, 9000) * .085 + drops[::-1]) * e * g, t0, .3)
def canvas_rain(t0, t1, g=1.0):
    """Rain drumming on the tuk-tuk's canvas roof: dense, muffled taps with a low drum body."""
    n = int((t1 - t0) * SR)
    if n <= SR // 4: return
    taps = (rng.random(n) > .992).astype(float) * rng.uniform(.3, 1, n)
    body = lfilter([1], [1, -.97], taps) * .02
    s = bp(lfilter([1], [1, -.8], taps), 150, 1800) * .35 + lp(body, .1)
    add(s * env(n, .4, .4) * g, t0, .1)
def thunder(g=1.0, dur=4.0):
    n = int(dur * SR); x = np.arange(n) / SR
    crack = bp(rng.standard_normal(n), 400, 5000) * np.exp(-x * 9) * .6
    rumble = lp(rng.standard_normal(n), .006) * 6 * np.exp(-x * .9) * (1 + .5 * np.sin(2 * np.pi * 1.3 * x))
    return verb((crack + rumble) * .5 * g, .5)
def koel(g=1.0, n_=4):
    """The Asian koel at dawn: 'ko-EL' calls rising in pitch each time."""
    o = np.zeros(int((n_ * .75 + .6) * SR))
    for k in range(n_):
        for j, (f0, f1, d) in enumerate(((700, 760, .16), (900, 1150, .26))):
            m = int(d * SR); x = np.arange(m) / SR
            f = (f0 + (f1 - f0) * x / d) * (1 + .08 * k)
            s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** .6
            i = int((k * .75 + j * .2) * SR); o[i:i + m] += s
    return verb(o * .12 * g, .5)
def pirith(t0, dur, g=1.0):
    """Dawn pirith through a temple loudspeaker: a man chanting on two or three recitation tones in a steady syllable
    rhythm, band-limited and slightly clipped like an old horn speaker, with a long outdoor echo."""
    n = int(dur * SR); o = np.zeros(n); t = .2; k = 0
    tones = [146.8, 164.8, 146.8, 130.8, 146.8, 146.8, 174.6, 164.8]
    vow = ["aa", "oo", "ee", "aa", "oo", "aa"]
    while t < dur - .5:
        d = .22 if k % 7 else .6
        f = tones[(k // 3) % len(tones)]
        try:
            v = sfx._formant_voice(f, d + .05, vow[k % len(vow)], vib=3.0)
        except Exception:
            m = int((d + .05) * SR); xx = np.arange(m) / SR; v = np.sin(2 * np.pi * f * xx)
        v = v * env(len(v), .03, .06)
        i = int(t * SR); o[i:i + len(v)] += v[:n - i]
        t += d + (.04 if k % 7 else .25); k += 1
    o = np.tanh(bp(o, 350, 3200) * 3.0) * .3
    o2 = np.zeros(n + int(.5 * SR)); o2[:n] += o; o2[int(.33 * SR):int(.33 * SR) + n] += o * .35
    add(verb(o2, .6) * g * .5, t0, -.35)
def bat_screech(g=1.0):
    n = int(.6 * SR); x = np.arange(n) / SR
    f = 2600 + 900 * np.sin(2 * np.pi * 9 * x)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 4) * (np.sin(2 * np.pi * 23 * x) > 0)
    return verb(bp(s, 1500, 6000) * .3 * g, .3)
def baby_near(dur=3.0, g=1.0):
    """The same cry, but close and dry (in the back seat / in his arms)."""
    v = baby_cry(dur, 1.0)
    return bp(v, 500, 5000) * 2.2 * g
def end(sid): return st[sid] + DUR[sid]



# ============================================================ ep23: new sounds (Malaysia / the Hantu Tinggi)
PELOG = [293.7, 311.1, 349.2, 440.0, 466.2, 587.3, 622.3, 698.5]      # D Eb F A Bb D' Eb' F' (dark pelog-like)
def seruling(f, dur=1.4, g=1.0, bend=0.0):
    """A breathy bamboo flute: sine + a little 2nd/3rd harmonic, slow vibrato, a lot of air."""
    n = int(dur * SR); x = np.arange(n) / SR
    ff = f * (1 + bend * np.clip(x / dur, 0, 1)) * (1 + .006 * np.sin(2*np.pi*5.2*x) * np.clip(x / .4, 0, 1))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    s = np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph)
    air = bp(rng.standard_normal(n), 1200, 6000) * (.25 + .2 * np.sin(2*np.pi*3*x) ** 2)
    return verb((s * .8 + air * .5) * env(n, .12, .35) * .06 * g, .55)
def seruling_line(t0, t1, g=1.0, per=.7, seed=0, low=False):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .4:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(PELOG) - 1))
        d_ = per * r.choice([1, 1, 2, 2, 3])
        f = PELOG[k] * (0.5 if low else 1.0)
        add(seruling(f, min(d_, t1 - t) + .2, g, bend=r.choice([0, 0, -.02, .015])), t, r.uniform(-.35, .35)); t += d_
def gendang(g=1.0, kind="dung"):
    n = int(.6 * SR); x = np.arange(n) / SR
    if kind == "dung":
        s = np.sin(2*np.pi*(78 - 24*x)*x) * np.exp(-x * 6) * 1.0 + bp(rng.standard_normal(n), 80, 600) * np.exp(-x * 40) * .3
    else:
        s = bp(rng.standard_normal(n), 700, 4000) * np.exp(-x * 45) * .6 + np.sin(2*np.pi*330*x) * np.exp(-x * 30) * .25
    return s * .45 * g
def gendang_beat(t0, t1, per=.9, g=1.0, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 0
    while t < t1:
        add(gendang(g, "dung" if k % 4 in (0, 3) else "pak"), t, .15 if k % 2 else -.15); t += per * r.choice([1, 1, .5]); k += 1
def giant_step(g=1.0, dist=0.0):
    """A footstep you feel: a 30-45 Hz ground thump, a low rumble, a little debris; dist 0..1 makes it far + dull."""
    n = int(2.4 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(46 - 16*x)*x) * np.exp(-x * 3.2) * 1.0
    s += lp(rng.standard_normal(n), .01) * np.exp(-x * 2.0) * 3.0
    s += bp(rng.standard_normal(n), 200, 1200) * np.exp(-x * 14) * .35
    deb = (rng.random(n) > .9985).astype(float) * np.exp(-x * 2.5)
    s += lfilter([1], [1, -.5], deb) * bp(rng.standard_normal(n), 2000, 7000) * .3 * (1 - dist)
    if dist > 0: s = lp(s, .2 * (1 - dist) + .02)
    return s * .55 * g * (1 - .5 * dist)
FB = {}
def far_breath(dur=4.0, g=1.0, seed=0):
    """Slow, huge breathing from high above: low-passed air, long inhale + exhale, a deep chest resonance, big reverb."""
    key = (round(dur, 1), seed)
    if key not in FB:
        r = np.random.default_rng(seed)
        n = int(dur * SR); x = np.arange(n) / SR
        cyc = 2.2
        ph = (x % cyc) / cyc
        e = np.where(ph < .45, np.sin(np.pi * ph / .45) ** 2 * .7, np.sin(np.pi * (ph - .45) / .55) ** 2)
        s = bp(r.standard_normal(n), 150, 900) * e * .5 + bp(r.standard_normal(n), 60, 200) * e * .6
        s += np.sin(2*np.pi*58*x) * e * .05
        FB[key] = verb(s * env(n, .3, .5) * .5, .8)
    return FB[key] * g
def tin_creak(dur=1.6, g=1.0):
    """Corrugated tin flexing under weight: a stick-slip metallic groan with pops."""
    n = int(dur * SR); x = np.arange(n) / SR
    f = 240 + 260 * np.abs(np.sin(2*np.pi*.7*x)) + 40 * rng.standard_normal(n).cumsum() / np.sqrt(n)
    saw = ((np.cumsum(f) / SR) % 1.0) * 2 - 1
    ss_ = (np.sin(2*np.pi*13*x) > .2).astype(float)
    s = bp(saw * ss_, 300, 3500) * .35 + bp(saw, 1800, 4200) * .08
    pops = (rng.random(n) > .9993).astype(float)
    s += lfilter([1], [1, -.9], pops) * bp(rng.standard_normal(n), 1000, 6000) * .5
    return verb(s * env(n, .05, .3) * .5 * g, .35)
def nail_drag(dur=1.5, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 2500, 7000) * (.5 + .5 * np.sin(2*np.pi*23*x)) * .3
    s += np.sin(2*np.pi*(1800 + 300*np.sin(2*np.pi*.8*x))*x) * .03
    return s * env(n, .05, .2) * g
def branch_snap(g=1.0):
    n = int(1.2 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1200, 9000) * np.exp(-x * 60) * 1.2
    s += np.sin(2*np.pi*(220 - 80*x)*x) * np.exp(-x * 25) * .5
    for k in range(5):                                                  # splinters
        i = int((.015 + k * .018) * SR)
        s[i:i + 300] += bp(rng.standard_normal(300), 3000, 9000) * np.exp(-np.arange(300) / 60) * .6
    return verb(s * .8 * g, .5)
DW = {}
def deep_whisper(text, g=1.0, down=1.35):
    """The giant's voice: the whisper slowed and pitched down, then a big reverb."""
    if text not in DW:
        v = whisper(text, "am_michael", 1.0)
        v = resample(v, int(len(v) * down))
        DW[text] = verb(lp(v, .5) * 1.4, .7)
    return DW[text] * g
def lorry_away(dur=6.0, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 38 + 6 * np.sin(2*np.pi*.3*x)
    s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * .3 + bp(rng.standard_normal(n), 80, 500) * .4
    return lp(s, .05) * np.exp(-x / (dur / 3)) * .4 * g
def moss_steps(t0, t1, per, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        n = int(.2 * SR); x = np.arange(n) / SR
        s = bp(rng.standard_normal(n), 200, 1800) * np.exp(-x * 22) * .4 + np.sin(2*np.pi*(70 - 25*x)*x) * np.exp(-x * 30) * .35
        add(s * g, t, pan + rng.uniform(-.05, .05)); t += per * rng.uniform(.93, 1.07)
def end(sid): return st[sid] + DUR[sid]


# ============================================================ ep24: new sounds (Japan / the noppera-bo)
INSEN = [164.8, 174.6, 220.0, 246.9, 293.7, 329.6, 349.2, 440.0, 493.9, 587.3]   # E F A B D (in-sen)
def shamisen(f, g=1.0, dur=1.6):
    """A shamisen note: a hard bachi slap, a bright plucked string with the buzzing sawari tail, quick decay."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = sum(np.sin(2*np.pi*f*k*x*(1 + .0015*k)) * np.exp(-x * (3.5 + 2.2 * k)) / k for k in range(1, 9))
    buzz = np.sign(np.sin(2*np.pi*f*x)) * np.exp(-x * 5) * .18
    slap = bp(rng.standard_normal(n), 1500, 7000) * np.exp(-x * 120) * .9
    return verb((s * .5 + bp(buzz, 800, 5000) + slap) * .22 * g, .35)
def shamisen_line(t0, t1, g=1.0, per=.55, seed=0, low=False):
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1 - .3:
        k = int(np.clip(k + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(INSEN) - 1))
        f = INSEN[k] * (.5 if low else 1.0)
        add(shamisen(f, g * r.uniform(.7, 1.0)), t, r.uniform(-.3, .3))
        if r.random() < .25:                                           # a quick grace note
            add(shamisen(INSEN[max(0, k - 1)] * (.5 if low else 1.0), g * .5, .6), t + .09, .1)
        t += per * r.choice([1, 1, 2, 2, 3])
def city_hum(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    s = lp(rng.standard_normal(n), .01) * 2.2 + np.sin(2*np.pi*48*x) * .02
    s *= .7 + .3 * np.sin(2*np.pi*.07*x)
    add(s * .5 * g, t0, -.1); add(np.roll(s, SR) * .5 * g, t0, .2)
def far_train(dur=8.0, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    e = np.sin(np.pi * x / dur) ** 2
    s = bp(rng.standard_normal(n), 60, 400) * e * .5
    clk = np.zeros(n)
    for k in range(int(dur / .45)):
        i = int(k * .45 * SR + rng.uniform(0, .05) * SR)
        if i + 800 < n: clk[i:i + 800] += bp(rng.standard_normal(800), 300, 2000) * np.exp(-np.arange(800) / 150)
    return lp(s + clk * e * .4, .3) * g
def willow_wind(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    am = .4 + .6 * np.clip(np.sin(2*np.pi*.18*x + 1.5*np.sin(2*np.pi*.05*x)), 0, 1) ** 2
    s = bp(rng.standard_normal(n), 2500, 8000) * am * .05 + bp(rng.standard_normal(n), 200, 900) * am * .05
    add(s * g, t0, -.4); add(np.roll(s, SR // 2) * g * .7, t0, .4)
def freewheel(t0, t1, g=1.0, rate=7.0):
    """The bike's freewheel ratchet ticking as it is pushed: tiny metallic clicks, like a clock running out."""
    t = t0
    while t < t1:
        n = int(.03 * SR); x = np.arange(n) / SR
        add(bp(rng.standard_normal(n), 3000, 9000) * np.exp(-x * 400) * .25 * g + np.sin(2*np.pi*4200*x) * np.exp(-x * 300) * .05 * g, t, .25)
        t += 1 / rate * rng.uniform(.9, 1.1)
def bike_bell(g=1.0):
    n = int(1.4 * SR); x = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(2):
        i = int(k * .14 * SR)
        y = x[:n - i]
        s[i:] += (np.sin(2*np.pi*2600*y) + .6*np.sin(2*np.pi*3790*y) + .3*np.sin(2*np.pi*5300*y)) * np.exp(-y * 5)
    return s * .06 * g
def bike_fall(g=1.0):
    n = int(1.2 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 400, 6000) * np.exp(-x * 9) * .6
    s += sum(np.sin(2*np.pi*f*x) * np.exp(-x * 6) for f in (1400, 2210, 3100)) * .08
    return s * g
SOB = {}
def sob(dur=2.4, g=1.0, seed=0):
    """A girl crying with her face hidden: short shaking breaths in, a high wavering 'hh-uu' falling away, wet sniffs."""
    key = (round(dur, 1), seed)
    if key not in SOB:
        r = np.random.default_rng(seed)
        o = np.zeros(int((dur + 1.2) * SR)); t = 0.0
        while t < dur:
            k = r.integers(3)
            if k == 0:                                                  # a shaky breath in
                n = int(.35 * SR); x = np.arange(n) / SR
                s = bp(r.standard_normal(n), 900, 5000) * np.sin(np.pi * x / .35) ** 2 * (.6 + .4 * np.sin(2*np.pi*14*x)) * .25
            else:                                                       # a falling sob
                d_ = r.uniform(.4, .8); n = int(d_ * SR); x = np.arange(n) / SR
                f0 = r.uniform(330, 420)
                ph = np.cumsum(f0 * (1 - .25 * x / d_) * (1 + .03 * np.sin(2*np.pi*9*x))) / SR
                src = (ph % 1.0) * 2 - 1
                v = sum(bp(src, f_ * .85, f_ * 1.15) * a for f_, a in ((380, 1.0), (900, .5), (2500, .2)))
                s = (v * .5 + bp(r.standard_normal(n), 1500, 6000) * .25) * np.sin(np.pi * x / d_) ** 1.5 * .35
            i = int(t * SR); o[i:i + len(s)] += s; t += len(s) / SR + r.uniform(.08, .3)
        SOB[key] = verb(o, .5)
    return SOB[key] * g
def cat_hiss(g=1.0):
    n = int(1.0 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 2500, 9000) * np.exp(-x * 4) * np.clip(x / .03, 0, 1) * .5
    y = sfx._formant_voice(620, .5, "ee")[:int(.5 * SR)] * np.sin(np.pi * np.arange(int(.5 * SR)) / SR / .5) * .25
    s[int(.2 * SR):int(.2 * SR) + len(y)] += y
    return s * g
def notif(g=1.0):
    n = int(.4 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*1320*x) * np.exp(-x * 18) * (x < .09) + np.sin(2*np.pi*1760*x) * np.exp(-(x - .09).clip(0) * 14) * (x >= .09)
    return s * .12 * g
def glass_squeak(dur=1.8, g=1.0):
    """Skin dragging across glass: a stick-slip squeal that wavers in pitch."""
    n = int(dur * SR); x = np.arange(n) / SR
    f = 900 + 300 * np.sin(2*np.pi*.7*x) + 120 * np.sin(2*np.pi*3.1*x)
    ph = np.cumsum(f) / SR
    saw = (ph % 1.0) * 2 - 1
    gate = (np.sin(2*np.pi*11*x + 3*np.sin(2*np.pi*.9*x)) > -.2).astype(float)
    return verb(bp(saw * gate, 700, 4000) * env(n, .1, .3) * .1 * g, .3)
def glass_tap(g=1.0):
    n = int(.6 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1500, 7000) * np.exp(-x * 90) * .7 + sum(np.sin(2*np.pi*f*x) * np.exp(-x * 22) for f in (2300, 3700)) * .1
    return s * g
def pot_boil(t0, t1, g=1.0):
    t = t0
    while t < t1:
        n = int(.08 * SR); x = np.arange(n) / SR
        f = rng.uniform(300, 900)
        add(np.sin(2*np.pi*f*(1 + 2*x)*x) * np.exp(-x * 60) * .08 * g, t, rng.uniform(-.3, .1)); t += rng.uniform(.04, .16)
    n = int((t1 - t0) * SR)
    add(bp(rng.standard_normal(n), 2000, 7000) * .01 * g, t0, -.2)
LAUGH2 = {}
def old_laugh(g=1.0):
    """The soba man's soft laugh: 'heh heh heh...' from an old man's voice, slowed a little, close."""
    if "a" not in LAUGH2:
        try:
            v = _kokoro("heh heh heh heh...", "am_michael", .7)
            v = resample(v, int(len(v) * 1.15)); v = v / (np.abs(v).max() + 1e-9)
            LAUGH2["a"] = verb(bp(v, 150, 5000) * .35, .35)
        except Exception as e:
            print("laugh failed", e); LAUGH2["a"] = np.zeros(SR)
    return LAUGH2["a"] * g
def lantern_out(g=1.0):
    n = int(1.0 * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 300, 3000) * np.exp(-x * 6) * np.clip(x / .05, 0, 1) * .4
    s += bp(rng.standard_normal(n), 1500, 6000) * (rng.random(n) > .992) * np.exp(-x * 4) * .5           # paper flutter
    return s * g
def asphalt_run(t0, t1, per=.3, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        n = int(.14 * SR); x = np.arange(n) / SR
        s = np.sin(2*np.pi*(90 - 40*x/.14)*x) * np.exp(-x * 35) * .5 + bp(rng.standard_normal(n), 800, 5000) * np.exp(-x * 45) * .3
        s += bp(rng.standard_normal(n), 3000, 8000) * np.exp(-x * 25) * .1                          # wet splash
        add(s * g, t, pan + rng.uniform(-.1, .1)); t += per * rng.uniform(.92, 1.08)
def train_ride(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 50, 300) * .5 + bp(rng.standard_normal(n), 300, 1200) * .12
    s += np.sin(2*np.pi*(180 + 4*np.sin(2*np.pi*.2*x))*x) * .03                                    # motor whine
    add(s * g, t0, -.1); add(np.roll(s, SR // 4) * g, t0, .1)
    t = t0 + .3
    while t < t1 - .2:                                                  # rail joints: ta-tan, ta-tan
        for dt in (0, .14):
            m = int(.12 * SR); y = np.arange(m) / SR
            add(bp(rng.standard_normal(m), 150, 1500) * np.exp(-y * 40) * .5 * g + np.sin(2*np.pi*70*y) * np.exp(-y * 30) * .3 * g, t + dt)
        t += 1.1
def door_chime(g=1.0):
    o = np.zeros(int(1.6 * SR))
    for k, f in enumerate((880.0, 698.5)):
        n = int(.9 * SR); x = np.arange(n) / SR
        i = int(k * .42 * SR); o[i:i + n] += (np.sin(2*np.pi*f*x) + .3*np.sin(2*np.pi*2*f*x)) * np.exp(-x * 4) * .12
    return o * g
def end(sid): return st[sid] + DUR[sid]


# ============================================================ ep25: new sounds (Philippines / the aswang)
def tik(g=1.0, near=False):
    """The tik-tik call: a dry, hollow tongue-click. far = LOUD with a long echo across the fields;
    near = soft, dry, breathy, right at your ear."""
    n = int(.05 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*1750*x) * np.exp(-x*140) * .7 + bp(rng.standard_normal(n), 1200, 5200) * np.exp(-x*220) * .6
    s += np.sin(2*np.pi*620*x) * np.exp(-x*90) * .35
    if near:
        o = np.zeros(int(.25 * SR)); o[:n] += s * .5
        o[:int(.25 * SR)] += bp(rng.standard_normal(int(.25 * SR)), 2500, 8000) * np.exp(-np.arange(int(.25*SR))/SR*25) * .05
        return o * g
    o = np.zeros(n + int(1.6 * SR))
    for dl, a in ((0, 1.0), (.16, .45), (.34, .28), (.55, .16), (.8, .09), (1.1, .05)):
        i = int(dl * SR); o[i:i + n] += lp(s, .5) * a
    return verb(o, .7) * g
def tiks(t0, n_=3, per=.3, g=1.0, near=False, pan=0.0):
    for k in range(n_):
        add(tik(g, near), t0 + k * per, pan + rng.uniform(-.05, .05))
def cane_wind(t0, t1, g=1.0):
    """Wind through tall sugarcane: a dry hiss of long leaves rubbing, in slow waves, with sudden gusts."""
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    if n <= 0: return
    am = .45 + .35 * np.sin(2*np.pi*.17*x + 1) + .2 * np.sin(2*np.pi*.43*x)
    s = bp(rng.standard_normal(n), 900, 6500) * am * .06 + bp(rng.standard_normal(n), 150, 600) * .03
    rattle = bp(rng.standard_normal(n), 2500, 7000) * (np.abs(np.sin(2*np.pi*3.1*x)) ** 8) * .03
    add((s + rattle) * g, t0, -.3); add((bp(rng.standard_normal(n), 900, 6500) * am * .05) * g, t0, .3)
def bandurria(f, g=1.0, dur=1.0):
    """A bandurria-like tremolo: a bright little 14-string lute, the note picked fast (about 13 per second)."""
    n = int(dur * SR); x = np.arange(n) / SR
    base = pluck(f, dur + .2, 1.0)[:n] if len(pluck(f, dur + .2, 1.0)) >= n else np.zeros(n)
    trem = .55 + .45 * np.abs(np.sin(2*np.pi*6.5*x)) ** 2
    s = sum(np.sin(2*np.pi*f*m*x) * a for m, a in ((1, 1), (2.003, .45), (3.01, .2), (4.0, .1))) * trem * env(n, .01, .3) * .12
    return (s + base * .3) * g
PHRY = [220.0, 233.1, 261.6, 293.7, 329.6, 349.2, 392.0, 440.0]     # A Phrygian (a dark Spanish-Filipino minor)
def bandurria_line(t0, t1, g=1.0, per=.9, seed=0, low=False):
    r = np.random.default_rng(seed); t = t0; k = int(r.integers(2, 6))
    while t < t1:
        f = PHRY[k] * (.5 if low else 1.0)
        add(bandurria(f, g * r.uniform(.7, 1.0), per * 1.1), t, r.uniform(-.3, .3))
        k = int(np.clip(k + r.choice((-2, -1, -1, 1, 1, 2)), 0, len(PHRY) - 1)); t += per * r.choice((1, 1, 1.5))
def growl(dur=2.0, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    f = 70 + 12 * np.sin(2*np.pi*5*x)
    s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * (.6 + .4 * np.abs(np.sin(2*np.pi*23*x)))
    s = bp(s + rng.standard_normal(n) * .4, 60, 900)
    return s * env(n, .2, .5) * .25 * g
def sizzle(dur=1.2, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    crack = (rng.random(n) < .02) * rng.standard_normal(n)
    return (bp(rng.standard_normal(n), 3000, 9000) * .3 + bp(crack, 1500, 8000) * 1.5) * np.exp(-x*2.2) * env(n, .01, .3) * g
def throw_swish(g=1.0):
    n = int(.35 * SR); x = np.arange(n) / SR
    return bp(rng.standard_normal(n), 800, 5000) * np.sin(np.pi * x / .35) ** 2 * .35 * g
def murmur(t0, t1, g=1.0):
    """Mourners talking softly under the tent: low formant babble in syllable-like bursts + a card slap now and then."""
    n = int((t1 - t0) * SR)
    if n <= 0: return
    x = np.arange(n) / SR
    am = np.clip(np.sin(2*np.pi*3.7*x + 2*np.sin(2*np.pi*.6*x)), 0, 1) * (.5 + .5*np.sin(2*np.pi*.23*x))
    s = bp(rng.standard_normal(n), 250, 1300) * am * .08 + bp(rng.standard_normal(n), 400, 2000) * np.clip(np.sin(2*np.pi*2.9*x+1), 0, 1) * .04
    add(s * g, t0, .2)
    t = t0 + .8
    while t < t1:
        add(slap(.25 * g), t, rng.uniform(-.5, .5)); t += rng.uniform(1.5, 3.0)
def gallop_dog(t0, t1, per=.22, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        m = int(.08 * SR); x = np.arange(m) / SR
        s = bp(rng.standard_normal(m), 200, 1800) * np.exp(-x*50) * .3 + np.sin(2*np.pi*90*x) * np.exp(-x*40) * .2
        add(s * g, t, pan + rng.uniform(-.1, .1)); t += per * rng.uniform(.85, 1.15)
def end(sid): return st[sid] + DUR[sid]



# ============================================================ ep27: new sounds (Indonesia / the genderuwo)
PELOG = [293.7, 311.1, 349.2, 415.3, 440.0, 466.2, 554.4, 587.3, 622.3]   # D Eb F Ab A Bb C# d eb (pelog-ish, dark)
def bonang(f, g=1.0, dur=1.6):
    """A bonang kettle-gong: a bright pitched strike with a beating second partial and a short metallic ring."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*x) + .5*np.sin(2*np.pi*f*2.01*x) * np.exp(-x*3) + .25*np.sin(2*np.pi*f*2.93*x) * np.exp(-x*5)) * np.exp(-x*2.2)
    s += bp(rng.standard_normal(n), 2000, 6000) * np.exp(-x*80) * .2
    return verb(s * np.minimum(1, x / .002) * .09 * g, .45)
def bonang_line(t0, t1, g=1.0, per=.45, seed=0, low=False):
    r = np.random.default_rng(seed); t = t0; k = int(r.integers(2, 6))
    while t < t1:
        f = PELOG[k] * (.5 if low else 1.0)
        add(bonang(f, g * r.uniform(.6, 1.0)), t, r.uniform(-.5, .5))
        k = int(np.clip(k + r.choice((-2, -1, 1, 1, 2)), 0, len(PELOG) - 1)); t += per * r.choice((1, 1, 2, .5))
def gender_(f, g=1.0, dur=3.2):
    """A gender metallophone note: soft mallet, long hum over a bamboo resonator."""
    n = int(dur * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*x) * (1 + .3*np.sin(2*np.pi*3.1*x)) + .2*np.sin(2*np.pi*f*4.02*x) * np.exp(-x*4)) * np.exp(-x*.9)
    return verb(s * np.minimum(1, x / .01) * .07 * g, .6)
def gender_line(t0, t1, g=1.0, per=1.2, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1:
        add(gender_(PELOG[k] * .5, g * r.uniform(.7, 1.0)), t, r.uniform(-.3, .3))
        k = int(np.clip(k + r.choice((-1, -1, 1, 2, -2)), 0, len(PELOG) - 1)); t += per * r.choice((1, 1, 1.5))
def rebab(f, dur=1.8, g=1.0, bend=0.0):
    n = int(dur * SR); x = np.arange(n) / SR
    ff = f * (1 + bend * np.clip(x / dur, 0, 1) ** 1.5) * (1 + .012 * np.sin(2*np.pi*5.5*x) * np.clip(x / .4, 0, 1))
    ph = 2*np.pi*np.cumsum(ff)/SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 10))
    s = bp(saw, 400, 2800) + bp(saw, 700, 1100) * .7 + bp(rng.standard_normal(n), 1500, 5000) * .06
    return s * env(n, .2, .5) * .065 * g
def rebab_line(t0, t1, g=1.0, per=1.6, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 4
    while t < t1:
        add(rebab(PELOG[k], per * 1.1, g * r.uniform(.7, 1.0), bend=r.choice((0, -.04, .05))), t, r.uniform(-.3, .3))
        k = int(np.clip(k + r.choice((-1, -1, 1, 2)), 0, len(PELOG) - 1)); t += per
def kendang(g=1.0, kind="dhung"):
    n = int(.5 * SR); x = np.arange(n) / SR
    if kind == "dhung":
        s = np.sin(2*np.pi*(110 + 70*np.exp(-x*25))*x) * np.exp(-x*8)
    elif kind == "tak":
        s = bp(rng.standard_normal(n), 1200, 5000) * np.exp(-x*60) * 1.1 + np.sin(2*np.pi*420*x) * np.exp(-x*40) * .3
    else:
        s = np.sin(2*np.pi*(240 + 40*np.exp(-x*20))*x) * np.exp(-x*14) + bp(rng.standard_normal(n), 800, 3000) * np.exp(-x*40) * .4
    return s * .32 * g
def kendang_beat(t0, t1, per=.4, g=1.0):
    pat = ["dhung", "tak", "tlang", "tak", "dhung", "dhung", "tak", "tlang"]; t = t0; i = 0
    while t < t1:
        add(kendang(g * rng.uniform(.8, 1.0), pat[i % 8]), t, rng.uniform(-.2, .2)); t += per; i += 1
def bedug(g=1.0):
    """The mosque's big bedug drum: a huge low skin boom with a slap on top and a long room tail."""
    n = int(3.5 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(52 + 40*np.exp(-x*9))*x) * np.exp(-x*1.8) + np.sin(2*np.pi*(104 + 30*np.exp(-x*9))*x) * np.exp(-x*3) * .3
    s += bp(rng.standard_normal(n), 300, 2000) * np.exp(-x*30) * .5
    return verb(s * .55 * g, .6)
def bedug_roll(t0, g=1.0):
    """dum ... dum ... dum . dum . dum-dum-dum-dum (slow to fast), the call before the dawn prayer."""
    t = t0; gap = 1.1
    for k in range(14):
        add(bedug(g * (1.0 if k < 3 else .8)), t, rng.uniform(-.1, .1)); t += gap; gap = max(.16, gap * .78)
def pebble(g=1.0, roof=False):
    """A small stone landing: a sharp click and a smaller bounce; roof = a ringing TOK on zinc."""
    n = int(.7 * SR); x = np.arange(n) / SR
    if roof:
        s = sum(np.sin(2*np.pi*f*x) * np.exp(-x*d) for f, d in ((523, 9), (1187, 14), (2210, 20))) * .5
        s += bp(rng.standard_normal(n), 2000, 8000) * np.exp(-x*90) * .6
        s += lp(rng.standard_normal(n), .05) * np.exp(-x*25) * .6
        return verb(s * .4 * g, .5)
    o = np.zeros(n)
    for k, (tt, a) in enumerate(((0, 1.0), (.14, .45), (.24, .2))):
        m = int(.05 * SR); xx = np.arange(m) / SR
        c = bp(rng.standard_normal(m), 1800, 7000) * np.exp(-xx * 160) * a + np.sin(2*np.pi*rng.uniform(900, 1600)*xx) * np.exp(-xx*120) * .4 * a
        i = int(tt * SR); o[i:i + m] += c
    return verb(o * .55 * g, .4)
def stone_rain(t0, t1, g=1.0, per=.3):
    t = t0
    while t < t1:
        add(pebble(g * rng.uniform(.5, 1.0)), t, rng.uniform(-.8, .8)); t += per * rng.uniform(.4, 1.6)
def giant_step(g=1.0):
    n = int(1.6 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*(38 + 24*np.exp(-x*10))*x) * np.exp(-x*4) + lp(rng.standard_normal(n), .03) * np.exp(-x*9) * 1.4
    s += bp(rng.standard_normal(n), 2000, 7000) * np.exp(-x*20) * .08
    return s * .6 * g
def giant_steps(t0, t1, per=1.0, g=1.0, pan=0.0):
    t = t0
    while t < t1:
        add(giant_step(g * rng.uniform(.85, 1.0)), t, pan); t += per * rng.uniform(.95, 1.05)
def phone_buzz(g=1.0):
    n = int(.9 * SR); x = np.arange(n) / SR
    s = np.sin(2*np.pi*170*x) * (np.sin(2*np.pi*3.3*x) > -.2) * (x < .8) * .08 + bp(rng.standard_normal(n), 100, 400) * .04 * (np.sin(2*np.pi*3.3*x) > -.2)
    return s * g
VOX = {}
def stolen(text, voice="af_nicole", g=1.0, slow=1.12, near=False):
    """A voice the genderuwo copies: the real voice, but a little too slow and too low, with a sub-octave shadow that
    should not be there; near = dry and close, else from inside the empty factory with a long echo."""
    key = (text, voice, slow, near)
    if key not in VOX:
        try:
            a = _kokoro(text, voice, .85)
            a = a / (np.abs(a).max() + 1e-9)
            v = resample(a, int(len(a) * slow))
            low = resample(a, int(len(a) * 2.0))[:len(v)]
            v = bp(v, 150, 6000) + np.pad(lp(low, .2), (0, max(0, len(v) - len(low)))) * .35
            v = v / (np.abs(v).max() + 1e-9)
            if near:
                VOX[key] = verb(v * .45, .25)
            else:
                o = np.zeros(len(v) + int(2.2 * SR))
                for dl, a_ in ((0, .6), (.23, .35), (.5, .22), (.85, .13), (1.3, .07)):
                    i = int(dl * SR); o[i:i + len(v)] += lp(v, .35) * a_
                VOX[key] = verb(o * .6, .8)
        except Exception as e:
            print("stolen voice failed", e); VOX[key] = np.zeros(SR)
    return VOX[key] * g
DL = {}
def deep_laugh(g=1.0):
    """Its laugh: a slow 'heh... heh... heh' from deep in a huge chest - an octave and a half down, with growl."""
    if "x" not in DL:
        try:
            a = _kokoro("Heh... heh... heh... heh.", "am_michael", .7)
            a = a / (np.abs(a).max() + 1e-9)
            v = resample(a, int(len(a) * 2.2))
            v2 = resample(a, int(len(a) * 1.6))
            v = v + np.pad(v2, (0, len(v) - len(v2))) * .5
            n = len(v); x = np.arange(n) / SR
            v = bp(v, 60, 3000) * (1 + .5 * np.sin(2*np.pi*31*x))
            DL["x"] = verb(v / (np.abs(v).max() + 1e-9) * .5, .6)
        except Exception as e:
            print("laugh failed", e); DL["x"] = np.zeros(SR)
    return DL["x"] * g
def sodium_buzz(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    s = (np.sin(2*np.pi*100*x) + .4*np.sin(2*np.pi*200*x) + .2*np.sin(2*np.pi*300*x)) * .01 * (1 + .5*(np.sin(2*np.pi*.37*x) > .9))
    add(s * g, t0, -.3)
def dust_fall(t0, dur=1.4, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    add(bp(rng.standard_normal(n), 2500, 9000) * np.exp(-x * 2.5) * (np.abs(np.sin(2*np.pi*13*x)) ** 4) * .05 * g, t0, .2)


SIL = []; POST = []


# ============================================================ ep28: new sounds (Japan / the rokurokubi)
NOH = [349.2, 392.0, 440.0, 523.3, 587.3, 698.5, 784.0, 880.0]
def nohkan(f, dur=1.6, g=1.0, scoop=.06):
    """Noh flute: very breathy, scooping up into the note, a hard 'hishi' edge, uneven vibrato."""
    n = int(dur * SR); x = np.arange(n) / SR
    ff = f * (1 - scoop * np.exp(-x * 5)) * (1 + .01 * np.sin(2*np.pi*6.3*x) * np.clip((x - .3) / .4, 0, 1))
    ph = 2*np.pi*np.cumsum(ff)/SR
    tone = np.sin(ph) + .35*np.sin(2*ph) + .15*np.sin(3*ph)
    br = bp(rng.standard_normal(n), f, min(f * 5, 10000)) * .7
    return verb((tone * .45 + br) * env(n, .08, .5) * .16 * g, .6)
def noh_line(t0, t1, g=1.0, per=1.4, seed=0):
    r = np.random.default_rng(seed); t = t0; k = 3
    while t < t1 - .4:
        d = min(per * r.uniform(.8, 1.6), t1 - t)
        add(nohkan(NOH[k], d + .3, g * r.uniform(.7, 1.0), scoop=r.uniform(.03, .1)), t, r.uniform(-.3, .3))
        k = int(np.clip(k + r.choice((-2, -1, 1, 2)), 0, len(NOH) - 1)); t += d
def hishigi(g=1.0, dur=1.3):
    """The Noh flute's piercing shriek: a very high overblown note with a hard breath attack."""
    n = int(dur * SR); x = np.arange(n) / SR
    ff = 2650 * (1 + .03 * np.exp(-x * 6)) * (1 + .006 * np.sin(2*np.pi*7*x))
    ph = 2*np.pi*np.cumsum(ff)/SR
    s = np.sin(ph) * .6 + bp(rng.standard_normal(n), 2000, 7000) * .5 * np.exp(-x * 3)
    return verb(s * env(n, .02, .4) * .2 * g, .5)
def tsuzumi(g=1.0, kind="pon"):
    n = int(.9 * SR); x = np.arange(n) / SR
    if kind == "pon":                                                         # kotsuzumi: round, the pitch bends
        s = np.sin(2*np.pi*(300 + 160*np.exp(-x*18))*x) * np.exp(-x*7) + .3*np.sin(2*np.pi*620*x) * np.exp(-x*14)
    else:                                                                     # otsuzumi: hard dry 'ta'
        s = bp(rng.standard_normal(n), 1500, 6000) * np.exp(-x*70) * 1.2 + np.sin(2*np.pi*900*x) * np.exp(-x*50) * .4
    return verb(s * .3 * g, .35)
def tsuzumi_beat(t0, t1, per=1.3, g=1.0):
    t = t0; i = 0; pat = ["pon", None, "ta", "pon", None, "pon", "ta", None]
    while t < t1:
        k = pat[i % 8]
        if k: add(tsuzumi(g * rng.uniform(.8, 1.0), k), t, rng.uniform(-.2, .2))
        t += per * rng.uniform(.85, 1.2); i += 1
KG = {}
def kakegoe(g=1.0):
    """A far drummer's call 'Yooo...' (slowed, echoing)."""
    if "x" not in KG:
        try:
            a = _kokoro("Yoooo...", "am_michael", .6); a = a / (np.abs(a).max() + 1e-9)
            v = resample(a, int(len(a) * 1.3))
            KG["x"] = verb(bp(v, 150, 4000) * .35, .9)
        except Exception as e:
            print("kakegoe failed", e); KG["x"] = np.zeros(SR)
    return KG["x"] * g
def slurp(g=1.0, dur=.9):
    """A soft, wet sip: bubbly band-passed noise whose band rises, with tiny clicks."""
    n = int(dur * SR); x = np.arange(n) / SR; u = x / dur
    nz = rng.standard_normal(n)
    s = np.zeros(n)
    for k in range(8):
        i0, i1 = int(k * n / 8), int((k + 1) * n / 8)
        s[i0:i1] = bp(nz[i0:i1], 400 + 900 * k / 8, 1400 + 1500 * k / 8)
    s *= np.sin(np.pi * u) ** .7 * (1 + .6 * np.sin(2*np.pi*23*x))
    clicks = np.zeros(n)
    for _ in range(10):
        i = int(rng.uniform(0, n - 200)); clicks[i:i + 120] += np.sin(2*np.pi*rng.uniform(1500, 3000)*np.arange(120)/SR) * np.exp(-np.arange(120)/SR*300)
    return verb((s * .5 + clicks * .3) * .5 * g, .3)
def neck_slide(dur=2.0, g=1.0, wood=False):
    """The long neck dragging: a soft skin-on-tatami hiss that swells and fades in slow waves (wood = drier, squeakier)."""
    n = int(dur * SR); x = np.arange(n) / SR
    nz = rng.standard_normal(n)
    s = bp(nz, 250, 1800) * (.6 + .4 * np.sin(2*np.pi*.9*x + 1)) * env(n, .3, .4)
    if wood:
        s += np.sin(2*np.pi*(900 + 120*np.sin(2*np.pi*2.2*x))*x) * .05 * (np.sin(2*np.pi*1.1*x) > .6)
    return s * .35 * g
def floor_creak(g=1.0):
    """An old floorboard: a chirping squeak that slides up and down (uguisubari) with a low wood groan."""
    n = int(.9 * SR); x = np.arange(n) / SR
    ff = 1400 + 900 * np.sin(np.pi * np.clip(x / .5, 0, 1)) + 200 * np.sin(2*np.pi*13*x)
    s = np.sin(2*np.pi*np.cumsum(ff)/SR) * (np.sin(2*np.pi*31*x) > 0) * np.exp(-x*3) * .25
    s += np.sin(2*np.pi*(120 + 30*x)*x) * np.exp(-x*4) * .4 + bp(rng.standard_normal(n), 300, 1500) * np.exp(-x*6) * .2
    return verb(s * .6 * g, .3)
def slide_door(dur=1.0, g=1.0):
    n = int(dur * SR); x = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 200, 2500) * np.sin(np.pi * x / dur) ** .8 * (1 + .4 * np.sin(2*np.pi*17*x))
    s[-int(.06 * SR):] += np.sin(2*np.pi*180*np.arange(int(.06 * SR))/SR) * .4
    return s * .3 * g
def furin(g=1.0, n_=3):
    """The glass wind chime: bright glassy partials, a few quick strikes as it swings."""
    o = np.zeros(int(3.5 * SR))
    for k in range(n_):
        m = int(2.6 * SR); x = np.arange(m) / SR; f = 2350 * rng.uniform(.98, 1.02)
        s = sum(a * np.sin(2*np.pi*f*mm*x) * np.exp(-x*dc) for mm, a, dc in ((1, .6, 2.2), (2.76, .3, 4), (5.4, .15, 7)))
        i = int(k * rng.uniform(.25, .45) * SR); o[i:i + m] += s * (1 - .3 * k)
    return verb(o * .12 * g, .4)
def bonsho(g=1.0):
    """A big temple bell: a deep beating hum with a long tail."""
    n = int(7 * SR); x = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*x) * np.exp(-x*dc) for f, a, dc in ((98, .7, .35), (99.6, .5, .35), (196.5, .35, .6), (266, .25, .8), (437, .15, 1.4)))
    s += lp(rng.standard_normal(n), .05) * np.exp(-x * 20) * .8
    return verb(s * .4 * g, .5)
def rain_eaves(t0, t1, g=1.0):
    n = int((t1 - t0) * SR)
    if n <= SR // 2: return
    x = np.arange(n) / SR
    s = (bp(rng.standard_normal(n), 900, 7000) * .25 + lp(rng.standard_normal(n), .03) * .5) * (.8 + .2 * np.sin(2*np.pi*.13*x)) * env(n, .4, .4)
    add(s * g * .5, t0, -.3); add(s[::-1] * g * .45, t0, .3)
    t = t0
    while t < t1 - .3:
        add(drip(.5 * g), t, rng.uniform(-.7, .7)); t += rng.uniform(.4, 1.1)
def lamp_hiss(t0, t1, g=1.0):
    n = int((t1 - t0) * SR)
    if n <= 0: return
    add(bp(rng.standard_normal(n), 3000, 8000) * .02 * g * (1 + .5 * np.sin(np.arange(n) / SR * 2*np.pi*.7)), t0, -.4)
def diesel(t0, t1, g=1.0):
    n = int((t1 - t0) * SR)
    if n <= 0: return
    x = np.arange(n) / SR
    s = sum(np.sin(2*np.pi*f*x) / k for k, f in enumerate((38, 76, 114, 152), 1)) * .2 * (1 + .3 * np.sin(2*np.pi*12*x))
    s += lp(rng.standard_normal(n), .02) * .8
    add(s * .4 * g * env(n, .5, .5), t0, .1)
def door_hiss(g=1.0):
    n = int(1.2 * SR); x = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 2000, 8000) * np.exp(-x * 3) * .4 + np.sin(2*np.pi*90*x) * np.exp(-x*8) * .3 * (x > .9)) * g
def her_hum(t0, dur=4.0, g=1.0):
    """Her slow sleep-hum: a soft low falling tune, a bit too slow."""
    notes = [440.0, 392.0, 349.2, 392.0, 329.6, 293.7]
    t = t0; d = dur / len(notes)
    for f in notes:
        n = int(d * 1.2 * SR); x = np.arange(n) / SR
        ff = f * .5 * (1 + .01 * np.sin(2*np.pi*5*x))
        ph = 2*np.pi*np.cumsum(ff)/SR
        s = (np.sin(ph) + .3*np.sin(2*ph) + .1*np.sin(3*ph)) * env(n, .15, .3)
        add(verb(bp(s, 150, 2500) * .06 * g, .5), t, .2); t += d


SIL = []; POST = []
if PART == "p1":
    h0 = st["hook"]; c2 = cap("hook", 1); jt = end("hook") - .7
    rain_eaves(h0, jt, .7); lamp_hiss(h0, jt, 1.0)
    noh_line(h0 + .2, c2, .55, 1.3, seed=1)
    add(tsuzumi(.9, "pon"), h0 + .15); add(tsuzumi(.8, "ta"), h0 + .9)
    for tt in (1.4, 2.6): add(slurp(1.1), h0 + tt, .1)
    for tt in (1.3, 2.2, 3.1, 3.8): add(sfx.taiko(.35), h0 + tt); add(neck_slide(.7, .7), h0 + tt, .2)
    add(sfx.heartbeat_accel(jt - c2, .9, .5, .8), c2)
    add(sfx.riser(1.0, .8), jt - 1.05); SIL.append((jt - .22, jt - .02))
    scare1(jt, 1.2); add(hishigi(1.0), jt + .02)
    s0 = st["setup"]; t2 = cap("setup", 1); t3 = cap("setup", 2)
    rain_eaves(s0, end("setup"), 1.0)
    asphalt_run(s0 + .2, t3 - .2, .55, .35)
    add(pad(DUR["setup"], (174.6, 220.0, 261.6), .014), s0)
    noh_line(s0 + 1.0, t3, .45, 1.6, seed=3)
    tsuzumi_beat(s0 + .5, t3, 1.6, .5)
    add(kakegoe(.5), s0 + 4.2, -.6)
    add(slide_door(1.0, .8), t3 - .2, .3)
    add(sfx.dog_howl(4.0, 560, .8, .35), s0 + 6.5, .6)
    her_hum(t3 + .8, 2.6, .6)
    add(sfx.glitch(.25, .6), t3 + 2.4); add(sfx.metal_hit(.5), t3 + 2.4)
    r0 = st["rule"]; c2 = cap("rule", 1); c3 = cap("rule", 2)
    rain_eaves(r0, end("rule"), .6); lamp_hiss(r0, end("rule"), 1.0)
    add(pad(DUR["rule"], (174.6, 185.0, 261.6), .02), r0)
    noh_line(r0 + .4, end("rule") - .3, .5, 1.8, seed=5)
    for tt in (r0 + .3, c2 - .1, c3 - .1): add(tsuzumi(.6, "pon"), tt)
    add(slurp(.6), c2 + 1.3, -.4)
    add(sfx.reverse_whisper(1.6, .5), c3 + .8, .6)
    add(neck_slide(2.2, .5, wood=True), c3 + 1.6, -.5)
    l0 = st["lamp"]; c2 = cap("lamp", 1); c3 = cap("lamp", 2); fs = c2 + 1.1
    rain_eaves(l0, end("lamp"), .5); lamp_hiss(l0, end("lamp"), 1.3)
    for tt in (.6, 1.5, 2.4, 3.3): add(slurp(1.0), l0 + tt, -.2)
    add(sfx.heartbeat_accel(DUR["lamp"], .95, .55, .7), l0)
    SIL.append((fs - .25, fs)); add(lantern_out(1.0), fs); add(sfx.taiko(.8), fs); add(sfx.glitch(.3, .6), fs)
    noh_line(c3, end("lamp") - .4, .55, 1.0, seed=7)
    add(neck_slide(DUR["lamp"] - (c3 - l0), .9, wood=True), c3, .3)
    for k in range(6): add(sfx.taiko(.25), c3 + .4 + k * (end("lamp") - .8 - c3 - .4) / 6)
    add(hishigi(.6), end("lamp") - 1.0)
    add(sfx.dog_howl(4.0, 520, .75, .35), l0 + .5, -.6)
    m0 = st["mistake"]; c2 = cap("mistake", 1); c3 = cap("mistake", 2); crk = c3 + .35; eo = c3 + 2.4
    add(slide_door(1.6, .7), m0 + .7, .2)
    rain_eaves(m0, crk - .1, .4); lamp_hiss(m0, end("mistake"), 1.2)
    add(pad(DUR["mistake"], (174.6, 185.0, 246.9), .025), m0)
    add(neck_slide(c3 - c2, .8, wood=True), c2, .4)
    her_hum(c2 + .5, 3.0, .7)
    add(sfx.heartbeat_accel(crk - m0, .9, .55, .7), m0)
    SIL.append((crk - .2, crk)); add(floor_creak(1.4), crk, -.2)
    SIL.append((crk + .9, crk + 1.3))
    add(sfx.heartbeat_accel(end("mistake") - crk, .9, .45, 1.0), crk + .2)
    add(sfx.sub_drop(2.0, .8), eo); add(sfx.metal_hit(.8), eo); add(hishigi(.8), eo + .05)
    add(sfx.riser(1.2, .7), end("mistake") - 1.3)
    b0 = st["cliff"]; c2 = cap("cliff", 1); c3 = cap("cliff", 2); jt = end("cliff") - 1.1
    add(slide_door(.5, 1.0), b0 + .2, .3)
    breath(b0 + .7, c2, .8, 1.0)
    add(pad(DUR["cliff"], (174.6, 185.0, 233.1), .025), b0)
    add(neck_slide(c3 - c2 + .5, 1.2), c2 + .2, .5); add(neck_slide(2.0, .8), c2 + 2.0, -.3)
    add(sfx.heartbeat_accel(jt - b0, .95, .45, 1.0), b0 + .5)
    SIL.append((c3 - .1, c3 + .4))
    add(slide_door(.6, .6), c3 + .4, .1); add(slide_door(.6, .6), c3 + 1.6, .1)
    add(whisper("Guest...", "af_nicole", .6), c3 + 1.0, .2)
    noh_line(c3 + .4, jt - .6, .5, 1.0, seed=9)
    add(sfx.riser(1.5, 1.0), jt - 1.65); SIL.append((jt - .4, jt))
    scare1(jt, 1.3); add(hishigi(1.2), jt + .02)
else:
    r0 = st["recap"]
    add(sfx.heartbeat_accel(DUR["recap"], .95, .8, .7), r0); breath(r0, end("recap"), .7, .9)
    add(neck_slide(DUR["recap"], .6), r0, .3); lamp_hiss(r0, end("recap"), 1.0)
    add(tsuzumi(.8, "pon"), r0 + .1)
    c0 = st["closet"]; c2 = cap("closet", 1); c3 = cap("closet", 2); jt = c2 - .25; sl = c3 + 2.0
    add(whisper("Are you awake... guest?", "af_nicole", 1.1), c0 + .25, .1)
    SIL.append((jt - .18, jt - .02)); scare2(jt, 1.3); add(hishigi(.9), jt + .02)
    breath(c2, c3, .9, 1.4)
    add(sfx.heartbeat_accel(end("closet") - c2, .9, .6, .8), c2)
    add(pad(DUR["closet"], (174.6, 185.0, 233.1), .02), c0)
    add(neck_slide(2.5, .6), c3 + .3, .2); add(sfx.reverse_whisper(1.6, .5), c3 + .4, -.5)
    add(neck_slide(DUR["closet"] - (sl - c0) + .4, .9), sl - .2, .5)
    noh_line(c3, end("closet") - .3, .4, 1.4, seed=11)
    s0 = st["stairs"]; c2 = cap("stairs", 1); c3 = cap("stairs", 2)
    counts = [c3 + 1.05, c3 + 1.75, c3 + 2.4]; tw = counts[2] + .1
    rain_eaves(s0, end("stairs"), .4)
    add(pad(DUR["stairs"], (174.6, 185.0, 246.9), .022), s0)
    tsuzumi_beat(s0 + .3, c3, 1.2, .55)
    add(sfx.heartbeat_accel(DUR["stairs"], .9, .5, .9), s0)
    for k, c in enumerate(counts): add(floor_creak(.35 + .1 * k), c, -.2); add(tsuzumi(.7, "ta"), c)
    add(neck_slide(2.0, .4, wood=True), s0 + 1.0, .3)
    SIL.append((tw - .2, tw)); add(neck_slide(.6, 1.6, wood=True), tw, .2); add(sfx.taiko(.9), tw); add(sfx.glitch(.3, .7), tw)
    d0 = st["door"]; c2 = cap("door", 1); c3 = cap("door", 2); sc_t = c3 + .15; run_t = c3 + 1.6
    rain_eaves(d0, end("door"), .7)
    add(pad(sc_t - d0, (174.6, 185.0, 233.1), .02), d0)
    her_hum(d0 + .8, 3.6, .6)
    noh_line(d0 + .5, c2, .4, 1.6, seed=13)
    add(slide_door(1.4, 1.0), c2 + .4, .2); add(furin(1.2, 3), c2 + .9, .1)
    add(sfx.heartbeat_accel(sc_t - c2, .9, .5, .8), c2)
    SIL.append((sc_t - .25, sc_t))
    add(shriek(1.4, 1.2), sc_t, -.3); add(hishigi(1.1), sc_t); add(sfx.braam(2.5, .7), sc_t); add(neck_slide(1.0, 1.3, wood=True), sc_t + .1, -.4)
    asphalt_run(run_t - .5, end("door") - 1.2, .28, .9); breath(run_t - .5, end("door") - 1.2, .4, 1.0)
    add(sfx.pulse_beat(end("door") - run_t, 110, 160, .5), run_t - .3)
    add(bonsho(1.1), end("door") - 1.6, .1)
    t0_ = st["twist"]; c2 = cap("twist", 1); c3 = cap("twist", 2); jt = end("twist") - .9
    diesel(t0_, jt, 1.0); add(door_hiss(.7), t0_ + .1, .5)
    add(pad(jt - t0_, (174.6, 220.0, 261.6), .018), t0_)
    noh_line(t0_ + .6, c3, .35, 1.6, seed=15)
    add(sfx.heartbeat_accel(jt - c2, .95, .5, .8), c2)
    SIL.append((c3 - .1, c3 + .1))
    add(sfx.sub_drop(2.0, .8), c3 + .1); add(neck_slide(jt - c3, 1.0), c3 + .3, .3)
    for k in range(5): add(sfx.taiko(.3), c3 + .3 + k * (jt - .5 - c3 - .3) / 5)
    add(child("Good morning... guest.", .9, near=True, pitch=1.1), c3 + 1.4, .3)
    add(sfx.riser(1.0, .8), jt - 1.05); SIL.append((jt - .18, jt - .02))
    scare2(jt, 1.3); add(hishigi(1.0), jt + .02)
    e0 = st["explain"]
    add(tsuzumi(1.0, "pon"), e0 + .1); add(nohkan(NOH[2], 2.0, .8), e0 + .1)
    add(pad(DUR["explain"] + DUR["outro"], (174.6, 220.0, 261.6), .02), e0)
    noh_line(e0 + .8, end("explain") - .5, .4, 1.8, seed=19)
    tsuzumi_beat(e0 + 1.0, end("explain") - .5, 1.8, .4)
    rain_eaves(e0, end("outro"), .35)
    o0 = st["outro"]
    add(slurp(.6), o0 + 4.6, .4)
_bL, _bR = sfx.bed(N / SR + 1, seed=81 if PART == "p1" else 82)
L += _bL[:N] * 1.0; R += _bR[:N] * 1.0
for a, b in SIL:
    m = np.ones(N); m[int(a * SR):int(b * SR)] = 0.0; m = lp(m, .02); L *= m; R *= m
for sig_, t_, pan_ in POST:
    add(sig_, t_, pan_)
duck = np.ones(N)
for s in T:
    for c in s["caps"]: duck[int((st[s["id"]] + c[1]) * SR):int((st[s["id"]] + c[2]) * SR)] = .55
duck = lp(duck, .0008); L *= duck; R *= duck
_bgk = .7 if PART == "p1" else .85                       # keep the narration on top; soft-limit the scare peaks
L = .8 * np.tanh(L * _bgk / .8); R = .8 * np.tanh(R * _bgk / .8)
vo = np.concatenate([sf.read(f"{PART}/vo/{s['id']}.wav")[0] for s in T]); vo = vo / np.abs(vo).max() * .85
L[:len(vo)] += vo; R[:len(vo)] += vo
mix = np.stack([L, R], 1)[:int(TOT * SR)]; mix /= max(1.0, np.abs(mix).max() / .97)
sf.write(f"{PART}/mix.wav", mix.astype(np.float32), SR); print(PART, "ok", round(TOT, 2))
