"""Voice for ep91: narrator am_puck; "K:" lines = Paolo (am_michael); "M:" lines = Mika (af_heart pitched up).
Writes <part>/vo/<scene>.wav and <part>/timing.json (captions keep the spelling, dialogue gets quotes)."""
import json, os, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.getcwd())
from scipy.signal import resample
from kokoro_onnx import Kokoro
from script_v import PARTS, SAY
TK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolkit")
k = Kokoro(os.path.join(TK, "models", "kokoro.onnx"), os.path.join(TK, "models", "voices.bin")); SR = 24000; GAP = 0.35
VS = float(os.environ.get("VSPEED", "0.92"))


def pitch(a, f):          # resample: f > 1 = higher + shorter
    return resample(a, int(len(a) / f)).astype(np.float32)


for part, scenes in PARTS.items():
    os.makedirs(f"{part}/vo", exist_ok=True); timing = []
    for sid, lines, hold, slow in scenes:
        parts = [np.zeros(int(0.25 * SR))]; caps = []; t = 0.25
        for ln in lines:
            who = None
            if ln[:2] in ("K:", "M:", "E:"):
                who, ln = ln[0], ln[2:]
            spoken = ln
            for w_, s_ in SAY.items():
                spoken = spoken.replace(w_, s_)
            if who in ("K", "E"):
                eerie = who == "E"
                a, _ = k.create(spoken, voice="am_michael", speed=0.8 if eerie else 1.05, lang="en-us")
                if eerie:
                    a = pitch(a, 0.93)
            elif who == "M":
                a, _ = k.create(spoken, voice="af_heart", speed=1.0, lang="en-us"); a = pitch(a, 1.22)
            else:
                a, _ = k.create(spoken, voice="am_puck", speed=(0.86 if slow else 0.95) * VS, lang="en-us")
            d = len(a) / SR
            caps.append([f"“{ln}”" if who else ln, round(t, 3), round(t + d, 3)])
            parts += [a, np.zeros(int(GAP * SR))]; t += d + GAP
        parts.append(np.zeros(int(hold * SR)))
        audio = np.concatenate(parts).astype(np.float32)
        sf.write(f"{part}/vo/{sid}.wav", audio, SR)
        timing.append({"id": sid, "dur": len(audio) / SR, "caps": caps})
    json.dump(timing, open(f"{part}/timing.json", "w"), indent=1)
    print(part, [(x["id"], round(x["dur"], 1)) for x in timing], "total", round(sum(x["dur"] for x in timing), 1))
