#!/bin/bash
# Толық видеоны 4 параллель бөлікпен жасап, соңында дыбысты қосады.
set -e
cd "$(dirname "$0")"
if [ "$LANG_VIDEO" = "en" ]; then B=build_en; OUT=zymyran_en.mp4; else B=build; OUT=zymyran.mp4; fi
TOTAL=$(python3 -c "import json;print(json.load(open('$B/timeline.json'))['total'])")
N=4
CH=$(python3 -c "import math;print(math.ceil($TOTAL/$N))")
for i in $(seq 0 $((N-1))); do
  python3 render.py --from $((i*CH)) --preview $CH --out $B/part$i.mp4 > $B/part$i.log 2>&1 &
done
wait
: > $B/parts.txt
for i in $(seq 0 $((N-1))); do echo "file 'part$i.mp4'" >> $B/parts.txt; done
ffmpeg -y -v error -f concat -safe 0 -i $B/parts.txt -i $B/voice.wav -i $B/music.wav \
  -filter_complex "[2:a]volume=0.13[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest $OUT
echo DONE
