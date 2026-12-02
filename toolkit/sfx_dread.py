"""Sound kit #4 'DREAD' (made for the Philippines Tiyanak special, 2026-12-03): deep, cinematic, sickening.
Hybrid trailer beat (808 sub kick + gated noise snare + ticking hats), SHOCK stingers (string screech + impact + sub),
a sick detuned drone with tinnitus whine, synthesized newborn crying (normal / slowed + detuned / reversed),
a baby giggle and an old man's wet laugh, a wet bite, a 2-stroke motorbike that dies, a crash, a phone buzz,
a dog's yelp cut short, night jungle ambience, Manila city hum. Mono float arrays at SR."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 24000
_r = np.random.default_rng(91)


def _t(d): return np.arange(int(d * SR)) / SR
def _bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def _lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def _hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def _norm(x, p=1.0): return x / (np.abs(x).max() + 1e-9) * p
def _env(n, a, r):
    e = np.ones(n); a, r = min(int(a * SR), n // 2), min(int(r * SR), n // 2)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def _verb(s, wet=0.5, size=1.0, tail=2.5):
    o = np.zeros(len(s) + int(tail * size * SR)); o[:len(s)] += s
    for dl, a in ((.03, .5), (.07, .45), (.13, .4), (.21, .35), (.33, .3), (.48, .24), (.7, .18), (.98, .12), (1.4, .08), (1.9, .05)):
        i = int(dl * size * SR); o[i:i + len(s)] += _lp(s, 2500) * a * wet
    return o
def _resample(x, f):          # f > 1 = higher pitch, shorter
    idx = np.arange(0, len(x) - 1, f)
    return np.interp(idx, np.arange(len(x)), x)


# ---------------------------------------------------------------- beats + shocks
def kick808(g=1.0, f0=46, dur=1.2):
    t = _t(dur)
    s = np.sin(2 * np.pi * np.cumsum(f0 + 120 * np.exp(-t * 30)) / SR) * np.exp(-t * 2.6)
    s += _bp(_r.standard_normal(len(t)), 1000, 4000) * np.exp(-t * 200) * 0.3
    return np.tanh(s * 2.2) * 0.9 * g


def snare(g=1.0):
    t = _t(0.6)
    s = _bp(_r.standard_normal(len(t)), 400, 6000) * np.exp(-t * 9) + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 20) * 0.5
    return _norm(_verb(s, 0.5, 0.8)[:len(t) + SR // 2], 0.7) * g


def hat(g=1.0):
    t = _t(0.06)
    return _hp(_r.standard_normal(len(t)), 7000) * np.exp(-t * 90) * 0.35 * g


def beat(dur, bpm=80, g=1.0, half=False, hats=True, build=0.0):
    """Dark hybrid trailer beat: sub kick on 1 and the 'and' of 2, gated snare on 3, ticking 16th hats."""
    n = int(dur * SR); o = np.zeros(n + 2 * SR)
    b = 60 / bpm
    k = 0
    while k * b * 4 < dur:
        bar0 = k * b * 4
        lvl = 0.6 + 0.4 * min(1, (bar0 / max(dur, 1e-3)) * (1 + build))
        for p in ((0, 1.5) if not half else (0,)):
            i = int((bar0 + p * b) * SR); s = kick808(lvl); o[i:i + len(s)] += s[:len(o) - i]
        i = int((bar0 + 2 * b) * SR); s = snare(lvl * 0.8); o[i:i + len(s)] += s[:len(o) - i]
        if hats:
            for j in range(16):
                i = int((bar0 + j * b / 4) * SR); s = hat(lvl * (1.0 if j % 4 == 2 else 0.5)); o[i:i + len(s)] += s[:len(o) - i]
        k += 1
    return o[:n] * g


def screech(dur=1.2, g=1.0):
    """Violins scraped hard high up the neck, gliding up: the classic shock string stab."""
    t = _t(dur)
    s = np.zeros(len(t))
    for f0 in (1760, 1865, 2093, 2349):
        f = f0 * (1 + 0.15 * t) * (1 + 0.01 * np.sin(2 * np.pi * 7 * t))
        ph = np.cumsum(f) / SR
        s += (2 * (ph % 1) - 1)
    s += _bp(_r.standard_normal(len(t)), 2000, 7000) * 1.5          # bow noise
    s = np.tanh(_bp(s, 900, 8000) * 1.5) * np.exp(-t * 2.5) * _env(len(t), 0.005, 0.2)
    return _norm(_verb(s, 0.6, 1.2)[:len(t) + SR], 0.8) * g


def impact(g=1.0):
    """Huge hit: low tom + metal slam + sub drop with a long tail."""
    t = _t(3.5)
    s = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 12)) / SR) * np.exp(-t * 1.1)
    m = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((233, 3), (347, 4), (562, 5), (811, 7))) * 0.25
    s = np.tanh((s * 1.8 + m + _bp(_r.standard_normal(len(t)), 80, 2000) * np.exp(-t * 18)) * 1.5)
    return _norm(_verb(s, 0.4, 1.5)[:len(t) + SR], 0.95) * g


def shock(g=1.0):
    """SHOCK = screech + impact + a short noise burst, for jump scares."""
    s = impact(1.0); sc = screech(1.3, 0.8)
    o = np.zeros(max(len(s), len(sc))); o[:len(s)] += s; o[:len(sc)] += sc
    return _norm(o, 0.98) * g


def riser(dur=3.0, g=1.0):
    """Rising noise + rising detuned cluster, ends abruptly (put a shock right after)."""
    t = _t(dur)
    f = 80 * (1 + 6 * (t / dur) ** 2)
    s = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) for m in (1, 1.06, 1.5, 2.12)) * 0.3
    s += _bp(_r.standard_normal(len(t)), 800, 6000) * (t / dur) ** 2
    return _norm(s * (t / dur) ** 1.5, 0.7) * g


def reverse_hit(dur=1.5, g=1.0):
    return impact(1.0)[:int(dur * SR)][::-1] * g


# ---------------------------------------------------------------- sick atmosphere
def sick_drone(dur, g=1.0, root=41.2):
    """Detuned low cluster beating against itself + a sea-sick slow pitch wobble + a thin tinnitus whine."""
    t = _t(dur)
    wob = 1 + 0.012 * np.sin(2 * np.pi * 0.13 * t) + 0.006 * np.sin(2 * np.pi * 0.31 * t + 1)
    s = np.zeros(len(t))
    for m, a in ((1, 1), (1.03, .8), (1.5, .4), (1.47, .4), (2.01, .3), (2.53, .15)):
        s += np.sin(2 * np.pi * np.cumsum(root * m * wob) / SR) * a
    s = _lp(np.tanh(s * 0.8), 600)
    whine = np.sin(2 * np.pi * np.cumsum(7300 + 40 * np.sin(2 * np.pi * 0.2 * t)) / SR) * 0.035
    return (s * 0.5 + whine) * _env(len(t), 2.0, 2.0) * g


def tinnitus(dur, g=1.0, f=6800):
    t = _t(dur)
    return np.sin(2 * np.pi * f * t) * 0.15 * _env(len(t), 0.05, dur * 0.8) * g


# ---------------------------------------------------------------- the baby
def _glottal(f, t):
    ph = np.cumsum(f) / SR
    return (np.abs(2 * (ph % 1) - 1) ** 3) * 2 - 1


def baby_cry(dur=4.0, g=1.0, slow=1.0, seed=0):
    """Newborn crying: 'waaah' bursts, f0 ~420-520 Hz with a tight vibrato, gasps between.
    slow < 1: slowed + pitched down (wrong, sick). Returns mono."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR); o = np.zeros(n)
    tt = 0.0
    while tt < dur - 0.3:
        L = rng.uniform(0.7, 1.4)
        t = _t(L)
        f0 = rng.uniform(420, 520) * (1 + 0.18 * np.sin(np.pi * t / L) - 0.25 * (t / L) ** 3) * (1 + 0.025 * np.sin(2 * np.pi * 9 * t))
        src = _glottal(f0, t) + 0.15 * _r.standard_normal(len(t))
        F = (1000 + 300 * np.sin(np.pi * t / L).mean(), 2800, 4200)
        s = _bp(src, 850, 1350) + 0.7 * _bp(src, 2400, 3300) + 0.3 * _bp(src, 3800, 4800)
        s *= np.sin(np.pi * np.minimum(t / L, 1)) ** 0.6
        i = int(tt * SR); o[i:i + len(s)] += s[:n - i]
        tt += L + rng.uniform(0.15, 0.4)
        gm = int(0.25 * SR); x = np.arange(gm) / SR                       # sharp in-breath
        j = int((tt - 0.2) * SR)
        if 0 <= j < n - gm:
            o[j:j + gm] += _bp(_r.standard_normal(gm), 1500, 5000) * np.sin(np.pi * x / 0.25) * 0.15
    o = np.tanh(o * 1.5)
    if slow != 1.0:
        o = _resample(o, slow)
        o = np.concatenate([o, np.zeros(max(0, n - len(o)))])[:n] if slow > 1 else o
    return _norm(_verb(o, 0.35, 1.0)[:len(o) + SR // 2], 0.8) * g


def giggle(g=1.0, f0=480, n=6):
    """Baby giggle: short bright 'heh' bursts."""
    o = []
    for k in range(n):
        L = 0.11; t = _t(L)
        f = f0 * (1.1 - 0.15 * k / n) * (1 + 0.2 * np.exp(-t * 30))
        s = _glottal(f, t); s = _bp(s, 700, 1300) + 0.6 * _bp(s, 2200, 3200)
        s *= np.sin(np.pi * t / L) ** 0.8
        o += [s, np.zeros(int(0.06 * SR))]
    s = np.concatenate(o)
    return _norm(_verb(s, 0.5, 1.2)[:len(s) + SR], 0.7) * g


def old_laugh(g=1.0):
    """The same giggle slowed and dropped two octaves: a wet old man's laugh."""
    s = giggle(1.0, f0=420, n=7)
    s = _resample(s, 0.42)
    t = np.arange(len(s)) / SR
    s = s * (1 + 0.3 * np.sin(2 * np.pi * 23 * t)) + _bp(_r.standard_normal(len(s)), 200, 900) * 0.05
    return _norm(np.tanh(s * 2), 0.8) * g


def bite(g=1.0):
    """Wet bite: a crunch of fast clicks + a low squelch."""
    t = _t(0.7)
    cr = np.zeros(len(t)); idx = _r.integers(0, int(0.25 * SR), 120); cr[idx] = _r.uniform(-1, 1, 120)
    cr = _bp(cr, 1500, 7000) * 2
    sq = _lp(_r.standard_normal(len(t)), 500) * np.exp(-t * 6) * np.sin(2 * np.pi * (90 - 60 * t) * t)
    return _norm(cr * np.exp(-t * 8) + sq * 3, 0.9) * g


def whisper(sig, g=1.0):
    """Turn a voice clip into a breathy, close, wrong whisper (bandpassed + pitched down + reverb)."""
    s = _resample(sig, 0.85)
    s = _bp(s, 300, 5000) * (1 + 0.5 * _r.standard_normal(len(s)) * 0.3)
    return _norm(_verb(s, 0.5, 1.3)[:len(s) + SR], 0.8) * g


# ---------------------------------------------------------------- the world
def engine(dur, g=1.0, rpm=1.0, die=False):
    """Small 2-stroke motorbike: buzzy pulse train ~38 Hz firing with harmonics; die = coughs and stops."""
    t = _t(dur)
    f = 38 * rpm * (1 + 0.04 * np.sin(2 * np.pi * 0.7 * t))
    if die:
        f = f * np.clip(1 - (t / dur) ** 2 * 0.7, 0.3, 1)
    ph = np.cumsum(f) / SR
    s = np.exp(-((ph % 1) * 9)) * 2 - 0.4
    s = _bp(s, 60, 2500) + 0.3 * _bp(_r.standard_normal(len(t)), 1500, 4000) * np.exp(-((ph % 1) * 6))
    a = np.ones(len(t))
    if die:
        for c in (0.55, 0.7, 0.8):     # coughs
            i = int(c * dur * SR); a[i:i + int(0.12 * SR)] *= 0.15
        a *= np.clip((dur * 0.92 - t) / 0.2, 0, 1)
    return _norm(np.tanh(s * 1.5) * a, 0.5) * g


def crash(g=1.0):
    t = _t(2.0)
    s = _bp(_r.standard_normal(len(t)), 200, 6000) * np.exp(-t * 4)
    scrape = _bp(_r.standard_normal(len(t)), 2000, 5000) * np.exp(-t * 1.5) * (1 + np.sin(2 * np.pi * 37 * t)) * 0.5
    return _norm(impact(0.7)[:len(t)] + s + scrape, 0.95) * g


def bolt(g=1.0):
    t = _t(0.4)
    s = _bp(_r.standard_normal(len(t)), 800, 5000) * np.exp(-t * 25) + np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 40) * 0.5
    i = int(0.18 * SR); s[i:] += (np.sin(2 * np.pi * 150 * t[:len(t) - i]) * np.exp(-t[:len(t) - i] * 18) * 0.9)
    return _norm(s, 0.8) * g


def phone_buzz(dur, g=1.0):
    t = _t(dur)
    gate = ((t % 1.2) < 0.45).astype(float)
    s = (np.sin(2 * np.pi * 170 * t) + 0.5 * np.sign(np.sin(2 * np.pi * 170 * t))) * gate
    return _lp(s, 1200) * 0.4 * g


def dog_yelp(g=1.0):
    t = _t(0.35)
    f = 900 * np.exp(-t * 3)
    s = _glottal(f, t); s = _bp(s, 600, 2600) * np.exp(-t * 6)
    return _norm(s, 0.7) * g


def crickets(dur, g=1.0):
    t = _t(dur)
    s = np.sin(2 * np.pi * 4300 * t) * ((np.sin(2 * np.pi * 28 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2))
    s2 = np.sin(2 * np.pi * 5100 * t) * ((np.sin(2 * np.pi * 34 * t + 1) > 0.5) * (np.sin(2 * np.pi * 0.6 * t + 2) > 0))
    fr = _bp(_r.standard_normal(len(t)), 300, 900) * (np.sin(2 * np.pi * 2.1 * t) > 0.9) * 0.4      # frogs
    return (s * 0.05 + s2 * 0.035 + fr * 0.2) * g


def city(dur, g=1.0):
    t = _t(dur)
    return (_lp(_r.standard_normal(len(t)), 300) * 0.4 + np.sin(2 * np.pi * 60 * t) * 0.03) * g
