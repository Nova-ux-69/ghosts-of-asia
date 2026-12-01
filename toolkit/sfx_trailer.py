"""Sound kit #3 'TRAILER' (made for the Myanmar Thayé special, 2026-12-02). Different from sfx.py and sfx2.py:
brass BRAAAMs, big trailer drums, whoosh-hits for title cards, reverse cymbals, a deep Burmese gong, a detuned saung
(Burmese harp), a reedy hne (Burmese oboe) line, a low chanting choir, wet giant footsteps, a tongue dragging,
a burning thread, a tearing-metal scream, and a sad harp + strings ending. Mono float arrays at SR."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 24000
_r = np.random.default_rng(90)


def _t(d): return np.arange(int(d * SR)) / SR
def _bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def _lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def _hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def _env(n, a, r):
    e = np.ones(n); a, r = min(int(a * SR), n // 2), min(int(r * SR), n // 2)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def _norm(x, p=1.0): return x / (np.abs(x).max() + 1e-9) * p
def _verb(s, wet=0.5, size=1.0, tail=2.5):
    o = np.zeros(len(s) + int(tail * size * SR)); o[:len(s)] += s
    for dl, a in ((.04, .55), .09 and (.09, .5), (.15, .45), (.23, .38), (.34, .32), (.5, .25), (.72, .18), (1.0, .12), (1.4, .08), (1.9, .05)):
        i = int(dl * size * SR); o[i:i + len(s)] += _lp(s, 3000) * a * wet
    return o
def _saw(f, t): return 2 * ((np.cumsum(f) / SR) % 1.0) - 1 if np.ndim(f) else 2 * ((f * t) % 1.0) - 1


def braam(dur=4.0, g=1.0, root=55.0):
    """Huge brass trailer horn: stacked detuned saws, the filter blooms open, a little grit."""
    t = _t(dur)
    s = np.zeros(len(t))
    for f, a in ((root, 1), (root * 1.5, .6), (root * 2, .7), (root * 0.5, .8), (root * 3, .25)):
        for det in (-0.6, 0.0, 0.7):
            s += _saw(f + det, t) * a
    cut = 200 + 2400 * np.minimum(1, t / 0.35) * np.exp(-t * 0.6)
    out = np.zeros(len(t)); blk = 1200
    for i in range(0, len(t), blk):
        out[i:i + blk] = _lp(s[i:i + blk], max(120, float(cut[i])))
    out = np.tanh(out * 0.4) * _env(len(t), 0.03, dur * 0.5)
    return _norm(_verb(out, 0.4, 1.2)[:len(t)], 0.9) * g


def drum(g=1.0, pitch=52):
    t = _t(1.8)
    s = np.sin(2 * np.pi * np.cumsum(pitch + 60 * np.exp(-t * 18)) / SR) * np.exp(-t * 3.2)
    s += _bp(_r.standard_normal(len(t)), 100, 900) * np.exp(-t * 25) * 0.7
    return _norm(_verb(s, 0.55, 1.3)[:len(t) + SR], 0.9) * g


def drum_pattern(dur, bpm=96, g=1.0, build=True):
    """DUM . . DUM-DUM . DUM . . : the trailer pulse, getting louder."""
    n = int(dur * SR); o = np.zeros(n + 2 * SR)
    beat = 60 / bpm; pat = (0, 3, 3.5, 5, 6, 6.5, 7)
    k = 0.0
    while k * beat < dur:
        for p in pat:
            tt = (k + p / 2) * beat
            if tt < dur:
                i = int(tt * SR); d = drum(1.0, 48 + 8 * (p % 2))
                o[i:i + len(d)] += d[:len(o) - i] * (0.5 + 0.5 * (tt / dur if build else 1))
        k += 4
    return o[:n] * g


def whoosh_hit(g=1.0):
    """Title-card transition: rising air whoosh into a punchy low hit."""
    t = _t(1.0)
    w = _bp(_r.standard_normal(len(t)), 300, 3000) * np.linspace(0, 1, len(t)) ** 3 * 0.6
    h = drum(1.0, 40)
    o = np.zeros(len(t) + len(h)); o[:len(t)] += w; o[len(t) - 200:len(t) - 200 + len(h)] += h
    return _norm(o, 0.9) * g


def reverse_cymbal(dur=2.0, g=1.0):
    t = _t(dur)
    s = _hp(_r.standard_normal(len(t)), 4000) * np.exp(-t * 2.2)
    return _norm(s[::-1], 0.5) * g


def gong(g=1.0, f0=73.4):
    """Deep Burmese gong with beating partials."""
    t = _t(7.0)
    s = sum(a * np.sin(2 * np.pi * f * t + _r.uniform(0, 6)) * np.exp(-t * d) for f, a, d in
            ((f0, 1, .35), (f0 * 1.003, .8, .35), (f0 * 2.01, .5, .6), (f0 * 2.76, .35, .9), (f0 * 4.1, .2, 1.4), (f0 * 5.4, .12, 2)))
    s *= np.minimum(1, t / 0.01)
    return _norm(_verb(s, 0.4)[:len(t)], 0.8) * g


def saung(freqs, per=0.5, g=1.0, detune=0.0, decay=2.2):
    """Burmese harp: plucked strings (Karplus-Strong), optional detune for a creepy, broken sound."""
    n = int((len(freqs) * per + 3) * SR); o = np.zeros(n)
    for k, f in enumerate(freqs):
        if f is None:
            continue
        f = f * (1 + _r.uniform(-detune, detune))
        N = int(SR / f); buf = _r.uniform(-1, 1, N)
        L = int(3 * SR); out = np.zeros(L)
        for i in range(L):
            out[i] = buf[i % N]
            buf[i % N] = 0.5 * (buf[i % N] + buf[(i + 1) % N]) * (1 - 1.0 / (decay * SR / N + 50))
        i0 = int(k * per * SR)
        o[i0:i0 + L] += out[:n - i0] * 0.4
    return _verb(o, 0.4)[:n] * g


def hne(dur=3.0, notes=(311.1, 293.7, 311.1, 277.2), g=1.0):
    """Reedy Burmese oboe line, bent and wavering (creepy)."""
    t = _t(dur); seg = len(t) // len(notes)
    f = np.concatenate([np.full(seg, n) for n in notes] + [np.full(len(t) - seg * len(notes), notes[-1])])
    f = _lp(f, 6) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
    s = _saw(f, t)
    s = sum(_bp(s, fc * 0.85, fc * 1.15) * a for fc, a in ((700, 1), (1200, .7), (2600, .35)))
    return _norm(_verb(s * _env(len(t), 0.1, 0.4), 0.5)[:len(t)], 0.5) * g


def chant(dur=8.0, g=1.0, f0=98.0, rate=2.2):
    """Low chanting voices, rhythmic syllables (protection prayers), several men slightly out of time."""
    t = _t(dur); o = np.zeros(len(t))
    for v, (det, ph) in enumerate(((0, 0), (0.6, 0.13), (-0.5, 0.27), (1.1, 0.41))):
        f = (f0 + det) * (1 + 0.006 * np.sin(2 * np.pi * 4.5 * t + v))
        src = _saw(f, t)
        syl = 0.55 + 0.45 * np.abs(np.sin(np.pi * (t * rate + ph))) ** 0.6
        F1 = 500 + 250 * np.sin(np.pi * (t * rate + ph)) ** 2
        blk = 960; s = np.zeros(len(t))
        for i in range(0, len(t), blk):
            fc = float(F1[i]); s[i:i + blk] = _bp(src[i:i + blk], fc * 0.8, fc * 1.25) + 0.5 * _bp(src[i:i + blk], 1050, 1350)
        o += s * syl
    return _norm(_verb(o * _env(len(t), 0.6, 0.8), 0.6, 1.4)[:len(t)], 0.6) * g


def footstep(g=1.0):
    """A giant, wet footstep: deep thump + squelch."""
    t = _t(1.2)
    th = np.sin(2 * np.pi * (38 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 6)
    sq = _bp(_r.standard_normal(len(t)), 300, 1500) * np.exp(-((t - 0.08) / 0.06) ** 2) * 0.5
    return _norm(_verb(th + sq, 0.3)[:len(t)], 0.9) * g


def steps(dur, per=1.3, g=1.0):
    n = int(dur * SR); o = np.zeros(n + SR * 2); k = 0.0
    while k < dur:
        f = footstep(1.0); i = int(k * SR); o[i:i + len(f)] += f
        k += per * _r.uniform(0.95, 1.05)
    return o[:n] * g


def tongue_drag(dur=4.0, g=1.0):
    t = _t(dur)
    s = _bp(_r.standard_normal(len(t)), 150, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.3 * t) ** 2)
    clicks = np.zeros(len(t)); idx = _r.integers(0, len(t), int(dur * 18)); clicks[idx] = _r.uniform(.3, 1, len(idx))
    s += _bp(clicks, 800, 4000) * 0.8
    return _norm(s * _env(len(t), 0.4, 0.5), 0.5) * g


def burn(dur=4.0, g=1.0):
    t = _t(dur)
    hiss = _hp(_r.standard_normal(len(t)), 3000) * 0.15 * np.linspace(0.3, 1, len(t))
    cr = np.zeros(len(t)); idx = _r.integers(0, len(t), int(dur * 40)); cr[idx] = _r.uniform(-1, 1, len(idx))
    return _norm(hiss + _bp(cr, 1500, 8000) * 1.5, 0.5) * g * _env(len(t), 0.2, 0.3)


def scream(dur=2.2, g=1.0):
    """A scream like tearing metal: falling metal partials + a strained formant voice."""
    t = _t(dur)
    f = 900 * np.exp(-t * 0.5) + 200
    met = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) * a for m, a in ((1, 1), (1.41, .6), (2.13, .4), (2.97, .3)))
    v = _saw(f * 0.5, t)
    v = _bp(v, 800, 1300) + 0.6 * _bp(v, 2400, 3200)
    s = np.tanh((met * 0.6 + v) * 2.5) * _env(len(t), 0.02, 0.8)
    return _norm(_verb(s, 0.6, 1.5)[:len(t) + SR], 0.95) * g


def heartbeat(dur, period=0.85, g=1.0):
    n = int(dur * SR); o = np.zeros(n + SR); k = 0.0
    while k < dur:
        for dt, a in ((0, 1), (0.17, .6)):
            i = int((k + dt) * SR); m = int(0.25 * SR); x = np.arange(m) / SR
            o[i:i + m] += np.sin(2 * np.pi * (44 + 20 * np.exp(-x * 30)) * x) * np.exp(-x * 14) * a
        k += period
    return _lp(o[:n], 700) * 1.5 * g


def strings_pad(dur, chord=(146.8, 174.6, 220.0, 293.7), g=1.0):
    t = _t(dur); s = np.zeros(len(t))
    for f in chord:
        for det in (-0.4, 0.4):
            s += _saw(f + det, t)
    s = _lp(s, 1600) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t))
    return _norm(s * _env(len(t), 1.5, 2.0), 0.35) * g


def sub_boom(g=1.0):
    t = _t(3.0)
    s = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 1.2) + 26) / SR) * np.exp(-t * 0.9)
    return _norm(np.tanh(s * 2), 0.9) * g


def wind(dur, g=1.0):
    t = _t(dur)
    s = _bp(_r.standard_normal(len(t)), 200, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t) * np.sin(2 * np.pi * 0.07 * t + 1))
    return s * 0.12 * g
