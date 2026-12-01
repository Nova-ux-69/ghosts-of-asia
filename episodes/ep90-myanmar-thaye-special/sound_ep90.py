"""Myanmar SPECIAL (Thayé) sound - built on the TRAILER kit toolkit/sfx_trailer.py (new for this episode)."""
import json, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit"))
import sfx_trailer as X
PART = sys.argv[1]; SR = X.SR
T = json.load(open(f"{PART}/timing.json"))
st = {}; acc = 0
for s in T: st[s["id"]] = acc; acc += s["dur"]
TOT = acc; N = int(TOT * SR) + 2 * SR
L = np.zeros(N); R = np.zeros(N)
C = {s["id"]: s["caps"] for s in T}; DUR = {s["id"]: s["dur"] for s in T}
def cap(sid, i): return st[sid] + C[sid][i][1]
def add(sig, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * g * np.sqrt((1 - pan) / 2) * 1.41; R[i:i + len(sig)] += sig * g * np.sqrt((1 + pan) / 2) * 1.41
SIL = []
w = X.wind(TOT + 1, 1.0); L[:len(w)] += w[:N]; R[:len(w)] += w[::-1][:N]

if PART == "p1":
    # hook: title card whoosh, gong, hne motif, the big title BRAAAM
    add(X.whoosh_hit(.9), st["hook"] + 0.6); add(X.gong(1.0), st["hook"] + 1.6)
    add(X.hne(4.0, g=.6), st["hook"] + 2.2, -.3)
    add(X.drum_pattern(cap("hook", 2) - st["hook"] - 1.5, 84, .55), st["hook"] + 1.6)
    t2 = cap("hook", 2) + 0.9
    add(X.reverse_cymbal(1.6, .8), t2 - 1.6); add(X.braam(4.0, 1.1), t2); add(X.sub_boom(.9), t2)
    # village: dead silent noon, a buzzing fly, a hot hum; the sister's breathing
    v = st["village"]
    add(X.saung([293.7, 349.2, 392, 349.2, 293.7, 261.6], 0.55, .5, detune=0.012), v + 0.4, .2)
    add(X.heartbeat(DUR["village"] - 4.5, 0.95, .5), cap("village", 1))
    # grandma: the thread, her whisper; MIDNIGHT card hit
    add(X.saung([220, 261.6, 293.7, None, 261.6, 220], 0.6, .45, detune=0.02), st["grandma"] + .3, -.2)
    add(X.hne(3.0, (277.2, 261.6, 246.9), .5), cap("grandma", 1), .3)
    add(X.whoosh_hit(1.0), cap("grandma", 2) - 1.0); add(X.gong(1.1, 61.7), cap("grandma", 2))
    # night: dogs bark... then stop dead. Giant wet footsteps
    q = cap("night", 0) + 2.6
    SIL.append((q, q + 0.9))
    add(X.steps(st["night"] + DUR["night"] - cap("night", 1) + 0.3, 1.25, .9), cap("night", 1) + 0.2)
    add(X.heartbeat(DUR["night"] - 3.5, 0.8, .7), q + 0.9)
    # shape: drums build, tongue drags, BRAAAM on the window face
    add(X.drum_pattern(DUR["shape"] - 0.5, 96, .7), st["shape"])
    add(X.tongue_drag(4.0, .9), cap("shape", 1) + 1.0, .3)
    add(X.reverse_cymbal(1.8, 1.0), cap("shape", 2) - 1.8)
    add(X.braam(3.5, 1.2, 49.0), cap("shape", 2) - 0.1); add(X.sub_boom(1.0), cap("shape", 2) - 0.1)
    # thread: burning crackle, whisper of the sister's name (reverse saung)
    add(X.burn(DUR["thread"] - 2.5, 1.0), cap("thread", 1) - 0.3, .2)
    add(X.saung([392, 370, 349.2], 0.4, .6, detune=0.03)[::-1], cap("thread", 2), .6)
    add(X.heartbeat(DUR["thread"], 0.6, .8), st["thread"])
    # cliff: candle out (silence), door creak (hne bend), final lunge BRAAAM
    SIL.append((st["cliff"] + 0.55, st["cliff"] + 1.2))
    add(X.hne(2.5, (233.1, 220.0, 207.7), .7), cap("cliff", 1) + 0.2, -.5)
    jt = st["cliff"] + DUR["cliff"] - 1.0
    add(X.reverse_cymbal(2.0, 1.0), jt - 2.0); SIL.append((jt - 0.15, jt))
    add(X.braam(3.0, 1.3, 46.2), jt); add(X.scream(1.6, .7), jt); add(X.sub_boom(1.1), jt)
else:
    add(X.whoosh_hit(1.0), st["recap"] + 0.3); add(X.gong(1.0), st["recap"] + 1.4)
    add(X.burn(DUR["recap"] - 1.5, .8), st["recap"] + 1.5)
    add(X.drum_pattern(DUR["recap"] + DUR["door"], 104, .6), st["recap"] + 1.5)
    add(X.drum(1.2, 44), st["door"] + 1.15)                                # shoulder slams the door
    add(X.tongue_drag(DUR["door"] - 2.6, 1.1), cap("door", 1) - 0.2, -.4)
    add(X.chant(DUR["chant"] + 0.5, 1.0), st["chant"] + 0.2)
    add(X.braam(4.0, .8, 41.2), cap("chant", 1))
    add(X.hne(3.0, (261.6, 246.9, 233.1, 220.0), .6), cap("chant", 2), .4)
    # gone: the scream, then silence; dawn - a sad harp; the empty mat
    add(X.scream(2.2, 1.2), st["gone"]); SIL.append((st["gone"] + 1.0, st["gone"] + 2.4))
    add(X.saung([293.7, 329.6, 392, 440, 392, 329.6, 293.7, 261.6, 293.7], 0.7, .55), st["gone"] + 2.6, .1)
    add(X.strings_pad(DUR["gone"] + DUR["twist"] - 2, g=.9), st["gone"] + 2.4)
    add(X.gong(.6, 98.0), cap("gone", 2))
    # twist: the two sets of footprints, the walk to the cemetery; a slow sad hne + harp, one last gong
    add(X.saung([392, 349.2, 293.7, 261.6, 293.7, None, 261.6, 220], 0.85, .5), st["twist"] + 0.5, -.1)
    add(X.hne(5.0, (293.7, 277.2, 261.6, 246.9, 220.0), .45), cap("twist", 2), .2)
    add(X.gong(.9, 61.7), cap("twist", 3)); add(X.sub_boom(.6), cap("twist", 3))
    add(X.saung([220, 261.6, 293.7, 261.6, 220, 196], 0.9, .4), st["explain"] + 0.5)
    add(X.strings_pad(DUR["explain"], (110, 146.8, 174.6, 220), .6), st["explain"])
    add(X.saung([293.7, 261.6, 220], 0.9, .4), st["outro"] + 0.3)
    add(X.gong(.5), st["outro"] + DUR["outro"] - 3.5)

for a, b in SIL:
    m = np.ones(N); m[int(a * SR):int(b * SR)] = 0.0
    m = np.convolve(m, np.ones(480) / 480, mode="same"); L *= m; R *= m
duck = np.ones(N)
for s in T:
    for c in s["caps"]: duck[int((st[s["id"]] + c[1]) * SR):int((st[s["id"]] + c[2]) * SR)] = .5
duck = np.convolve(duck, np.ones(SR // 5) / (SR // 5), mode="same"); L *= duck; R *= duck
vo = np.concatenate([sf.read(f"{PART}/vo/{s['id']}.wav")[0] for s in T]); vo = vo / np.abs(vo).max() * .85
L[:len(vo)] += vo; R[:len(vo)] += vo
mix = np.stack([L, R], 1)[:int(TOT * SR)]; mix /= max(1.0, np.abs(mix).max() / .97)
sf.write(f"{PART}/mix.wav", mix.astype(np.float32), SR); print(PART, "ok", round(TOT, 2))
