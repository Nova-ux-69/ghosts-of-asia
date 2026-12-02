"""Tiyanak SPECIAL sound - NEW kit #4 toolkit/sfx_dread.py (deep beats, shock stingers, sick drone, baby cries)
plus a few trailer-kit pieces. Usage: python3 sound_ep91.py p1|p2"""
import json, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit"))
import sfx_dread as X
import sfx_trailer as TR
PART = sys.argv[1]; SR = X.SR
T = json.load(open(f"{PART}/timing.json"))
st = {}; acc = 0
for s in T: st[s["id"]] = acc; acc += s["dur"]
TOT = acc; N = int(TOT * SR) + 4 * SR
L = np.zeros(N); R = np.zeros(N)
C = {s["id"]: s["caps"] for s in T}; DUR = {s["id"]: s["dur"] for s in T}
def cap(sid, i, end=False): return st[sid] + C[sid][i][2 if end else 1]
def add(sig, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * g * np.sqrt((1 - pan) / 2) * 1.41; R[i:i + len(sig)] += sig * g * np.sqrt((1 + pan) / 2) * 1.41
SIL = []


def name_whisper():
    from kokoro_onnx import Kokoro
    tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit", "models")
    k = Kokoro(os.path.join(tk, "kokoro.onnx"), os.path.join(tk, "voices.bin"))
    a, _ = k.create("Pow-loh...", voice="af_nicole", speed=0.7, lang="en-us")
    return X.whisper(a.astype(np.float64), 1.0)


if PART == "p1":
    h = st["hook"]
    add(X.tinnitus(2.4, .5), h + 0.1)                                         # warning card: a thin whine
    add(X.impact(.8), h + 2.6); add(X.sick_drone(DUR["hook"] - 2, .9), h + 2.6)
    add(X.crickets(DUR["hook"] + DUR["road"], .9), h + 2.6)
    add(TR.reverse_cymbal(1.5, .7), cap("hook", 1) - 1.5); add(X.kick808(.9), cap("hook", 1))
    add(X.baby_cry(3.0, .25, slow=0.6, seed=3), cap("hook", 2) + 0.5, .6)   # far, slow, wrong
    tc = cap("hook", 2, True) - 0.4
    add(X.riser(1.6, .8), tc - 1.6); add(X.shock(1.0), tc); add(TR.braam(3.5, .9, 41.2), tc)
    # road: the bike, a slow dark beat
    r = st["road"]
    add(X.engine(cap("road", 1) - r + 0.5, .7), r)
    add(X.beat(DUR["road"], 72, .55, half=True), r)
    add(X.engine(DUR["road"] - (cap("road", 1) - r) + 0.5, .5), cap("road", 1) - 0.2, .1)
    # crying: the engine dies, silence, then the baby in the roots
    c = st["crying"]
    add(X.engine(2.6, .6, die=True), c)
    add(X.crickets(DUR["crying"] + DUR["found"], .7), c + 2.4)
    add(X.baby_cry(DUR["crying"] - cap("crying", 1) + c + DUR["found"] * 0.85, .75, seed=1), cap("crying", 1) + 0.4, .2)
    add(X.sick_drone(DUR["crying"] + DUR["found"], .8, 36.7), c)
    # found: heartbeat; the crying STOPS dead when he picks it up
    f = st["found"]
    add(TR.heartbeat(DUR["found"], 0.9, .6), f)
    stop = cap("found", 2, True) - 0.3
    SIL.append((stop, f + DUR["found"]))
    add(X.tinnitus(DUR["found"] - (stop - f) + 0.5, .6, 7100), stop)
    # heavy: the beat comes in, creaking suspension, scraping metal
    hv = st["heavy"]
    add(X.engine(DUR["heavy"], .45, rpm=0.8), hv)
    add(X.beat(DUR["heavy"] + DUR["mirror"], 84, .75, build=1.0), hv)
    add(X.crash(.35), cap("heavy", 2) + 0.6, -.3)
    # mirror: everything drops to a sick drone + heartbeat; reveal stings
    m = st["mirror"]
    add(X.sick_drone(DUR["mirror"] + DUR["cliff"], 1.1, 34.6), m)
    add(TR.heartbeat(DUR["mirror"], 0.7, .8), m)
    add(X.reverse_hit(1.2, .8), cap("mirror", 1) - 1.2); add(X.kick808(1.0, 40), cap("mirror", 1))
    add(X.screech(.9, .7), cap("mirror", 2) - 0.1); add(X.impact(.8), cap("mirror", 2) - 0.1)
    # cliff: old man's laugh, the bite, the whisper, the shock
    cl = st["cliff"]
    add(X.old_laugh(.8), cl + 0.4, -.2)
    add(X.bite(1.0), cap("cliff", 1) + 0.1); add(X.impact(1.0), cap("cliff", 1) + 0.05); add(X.tinnitus(2.0, .8), cap("cliff", 1) + 0.3)
    add(name_whisper(), cap("cliff", 2, True) + 0.3, .7, g=.9)
    jt = cl + DUR["cliff"] - 1.3
    add(X.riser(1.4, .7), jt - 1.4); SIL.append((jt - 0.12, jt))
    add(X.shock(1.15), jt); add(X.baby_cry(1.0, .7, slow=0.5, seed=9), jt)
else:
    rc = st["recap"]
    add(X.impact(.9), rc + 0.2); add(X.engine(DUR["recap"] + 3, .6, rpm=1.3), rc + 1.5)
    add(X.beat(DUR["recap"] + 3.0, 96, .8, build=1.0), rc + 1.5)
    add(X.old_laugh(.5), rc + 4.0, .4)
    cr = st["crash"]
    add(X.baby_cry(1.2, .6, slow=0.7, seed=4), cr + 1.3, -.5)               # it shrieks as it's thrown
    add(X.crash(1.0), cap("crash", 1) - 0.05); SIL.append((cap("crash", 1) + 0.35, cap("crash", 1) + 1.0))
    add(X.tinnitus(3.0, .7), cap("crash", 1) + 0.35)
    add(X.crickets(DUR["crash"], .6), cap("crash", 1) + 1.0)
    add(X.sick_drone(DUR["crash"] + DUR["home"], .8, 38.9), cap("crash", 1) + 1.0)
    hm = st["home"]
    add(TR.heartbeat(DUR["home"], 0.55, .7), hm + 2)
    add(X.bolt(1.0), cap("home", 2) + 0.5); add(X.kick808(.8, 40), cap("home", 2) + 0.55)
    nt = st["nights"]
    add(X.crickets(DUR["nights"], .5), nt)
    add(X.baby_cry(3.5, .45, seed=5), cap("nights", 0) + 1.0, -.6)
    add(X.baby_cry(3.0, .5, slow=0.85, seed=6), cap("nights", 1) + 1.0, .5)
    add(X.baby_cry(3.0, .6, slow=0.7, seed=7), cap("nights", 2) + 0.6, 0.0)
    add(X.beat(DUR["nights"], 70, .5, half=True, hats=False), nt)
    add(X.dog_yelp(.8), cap("nights", 3, True) + 0.2, .3)
    SIL.append((cap("nights", 3, True) + 0.45, st["seventh"]))
    sv = st["seventh"]
    add(X.sick_drone(DUR["seventh"], 1.0, 32.7), sv)
    add(X.tinnitus(DUR["seventh"] * 0.5, .4, 6200), sv + 2)
    add(X.reverse_hit(1.0, .6), cap("seventh", 2) - 1.0); add(X.kick808(.8), cap("seventh", 2))
    add(X.giggle(.35), cap("seventh", 3, True) - 0.5, .7)
    bl = st["balete"]
    add(X.impact(.9), bl + 0.1); add(TR.strings_pad(DUR["balete"], (110.0, 116.5, 164.8, 174.6), .9), bl)
    add(X.beat(DUR["balete"], 64, .45, half=True, hats=False), bl)
    add(X.screech(.8, .45), cap("balete", 2)); add(X.impact(.7), cap("balete", 2))
    add(X.old_laugh(.5), cap("balete", 3, True) + 0.2, -.3)
    ca = st["call"]
    add(X.city(DUR["call"], .7), ca)
    add(X.sick_drone(DUR["call"], 1.0, 30.9), ca + 1)
    add(X.phone_buzz(cap("call", 2) - cap("call", 1), .9), cap("call", 1) - 0.2)
    add(X.baby_cry(cap("call", 3) - cap("call", 2) + 0.5, .55, seed=8), cap("call", 2) + 0.4, .1)
    add(TR.heartbeat(DUR["call"] - (cap("call", 3) - ca), 0.6, .9), cap("call", 3))
    jt = cap("call", 4, True) + 0.25
    add(X.riser(1.8, .8), jt - 1.8); SIL.append((jt - 0.12, jt))
    add(X.shock(1.15), jt); add(X.old_laugh(.8), jt + 0.2); add(TR.braam(3.0, 1.0, 36.7), jt)
    ou = st["outro"]
    add(X.sick_drone(DUR["outro"], .6), ou); add(X.baby_cry(2.0, .2, slow=0.6, seed=2), ou + DUR["outro"] - 3.0, .5)

for a, b in SIL:
    m = np.ones(N); m[int(a * SR):int(b * SR)] = 0.0
    m = np.convolve(m, np.ones(480) / 480, mode="same"); L *= m; R *= m
duck = np.ones(N)
for s in T:
    for c in s["caps"]: duck[int((st[s["id"]] + c[1]) * SR):int((st[s["id"]] + c[2]) * SR)] = .55
duck = np.convolve(duck, np.ones(SR // 5) / (SR // 5), mode="same"); L *= duck; R *= duck
vo = np.concatenate([sf.read(f"{PART}/vo/{s['id']}.wav")[0] for s in T]); vo = vo / np.abs(vo).max() * .85
L[:len(vo)] += vo; R[:len(vo)] += vo
mix = np.stack([L, R], 1)[:int(TOT * SR)]; mix /= max(1.0, np.abs(mix).max() / .97)
sf.write(f"{PART}/mix.wav", mix.astype(np.float32), SR); print(PART, "ok", round(TOT, 2))
