#!/bin/bash
# Толық видеоны 4 параллель бөлікпен жасап, соңында дыбысты қосады.
set -e
cd "$(dirname "$0")"
TOTAL=$(python3 -c "import json;print(json.load(open('build/timeline.json'))['total'])")
N=4
CH=$(python3 -c "import math;print(math.ceil($TOTAL/$N))")
for i in $(seq 0 $((N-1))); do
  python3 render.py --from $((i*CH)) --preview $CH --out build/part$i.mp4 > build/part$i.log 2>&1 &
done
wait
: > build/parts.txt
for i in $(seq 0 $((N-1))); do echo "file 'part$i.mp4'" >> build/parts.txt; done
ffmpeg -y -v error -f concat -safe 0 -i build/parts.txt -i build/voice.wav -i build/music.wav \
  -filter_complex "[2:a]volume=0.13[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest zymyran.mp4
echo DONE
