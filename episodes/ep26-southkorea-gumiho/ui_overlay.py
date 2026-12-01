"""Re-burn the ticking-clock pill (VILLAGE distance + TAILS counter) crisp on top of the BLACK-graded video: the grade
greys it out. The pill is copied from the ungraded raw video (same frames) through a rounded-rectangle mask, only
while it is fully shown. Usage: python3 ui_overlay.py p1 raw.mp4 in.mp4 out.mp4"""
import json, sys, subprocess
from PIL import Image, ImageDraw
P, RAW, IN, OUT = sys.argv[1:5]
T = json.load(open(f"{P}/timing.json"))
st = {}; acc = 0
for s in T:
    st[s["id"]] = acc; acc += s["dur"]
C = {s["id"]: s["caps"] for s in T}; D = {s["id"]: s["dur"] for s in T}
def cap(sid, i): return C[sid][i][1]
if P == "p1":
    win = [("setup", cap("setup", 1) + .35, D["setup"], 200), ("rule", 0.0, D["rule"], 200), ("pass", 0.0, D["pass"], 200),
           ("woman", 0.0, cap("woman", 1) - .35, 200), ("woman", cap("woman", 2) + .45, D["woman"] - .65, 200),
           ("cliff", .65, cap("cliff", 2) + 2.3, 200)]
else:
    win = [("recap", 2.45, D["recap"], 1120), ("bead", cap("bead", 1) + .9, D["bead"], 200), ("field", 0.0, D["field"], 200)]
m = Image.new("L", (860, 112), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 859, 111], 32, fill=255)
m.save(f"{P}/uimask.png")
chain = []; last = "0:v"
for i, (sid, a, b, y) in enumerate(win):
    a += st[sid]; b += st[sid]
    chain.append(f"[1:v]crop=860:112:110:{y}[c{i}];[c{i}][2:v]alphamerge[u{i}];[{last}][u{i}]overlay=110:{y}:enable='between(t,{a:.3f},{b:.3f})'[v{i}]")
    last = f"v{i}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-i", RAW, "-loop", "1", "-i", f"{P}/uimask.png", "-filter_complex", ";".join(chain),
                "-map", f"[{last}]", "-map", "0:a", "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", "-shortest", OUT], check=True)
print(P, len(win), "ui windows re-burned")
