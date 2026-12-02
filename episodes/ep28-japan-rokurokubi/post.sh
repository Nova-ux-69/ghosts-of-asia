#!/usr/bin/env bash
# p1|p2 -> concat + mux (finalize.sh), lift the mids (the BLACK grade alone crushes these night scenes), BLACK grade,
# re-burn crisp captions on top. Usage: bash post.sh p1 1 "hook setup ..."
set -e
P=$1; N=$2; IDS=$3
[ -f ep28_part${N}_raw.mp4 ] || bash finalize.sh $P "$IDS" ep28_part${N}_raw.mp4
ffmpeg -v error -y -i ep28_part${N}_raw.mp4 -vf "curves=all='0/0 0.06/0.2 0.3/0.58 0.65/0.86 1/1'" -c:v libx264 -crf 18 -preset veryfast -c:a copy ep28_part${N}_lift.mp4
bash ../../toolkit/grade_black.sh ep28_part${N}_lift.mp4 ep28_part${N}_graded.mp4
python3 caps_overlay.py $P ep28_part${N}_graded.mp4 ep28_part${N}_caps.mp4
python3 header_overlay.py $P ep28_part${N}_caps.mp4 ep28_part${N}_hdr.mp4
python3 ui_overlay.py $P ep28_part${N}_raw.mp4 ep28_part${N}_hdr.mp4 ep28_part${N}.mp4
# Part 2: the explain + outro cards are text - show them ungraded so they stay readable (the BLACK grade dims them to <55%)
if [ "$P" = "p2" ]; then
  EX=$(python3 -c "import json;T=json.load(open('p2/timing.json'));a=0
for s in T:
    if s['id']=='explain': print(round(a,3)); break
    a+=s['dur']")
  ffmpeg -v error -y -i ep28_part2.mp4 -i ep28_part2_raw.mp4 -filter_complex "[1:v]eq=saturation=0.85[r];[0:v][r]overlay=0:0:enable='gte(t,$EX)'[v]" -map "[v]" -map 0:a -c:v libx264 -crf 26 -preset veryfast -pix_fmt yuv420p -c:a copy -movflags +faststart ep28_part2_fix.mp4 && mv ep28_part2_fix.mp4 ep28_part2.mp4
fi
