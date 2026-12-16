#!/bin/bash
# Аниме стиліндегі, сөзсіз нұсқа: тек музыка. → quymaq_anime.mp4
set -e
cd "$(dirname "$0")"
export ANIME=1
TOTAL=$(python3 -c "import json;print(json.load(open('build/timeline.json'))['total'])")
N=4
CH=$(python3 -c "import math;print(math.ceil($TOTAL/$N))")
for i in $(seq 0 $((N-1))); do
  python3 render.py --from $((i*CH)) --preview $CH --out build/apart$i.mp4 > build/apart$i.log 2>&1 &
done
wait
: > build/aparts.txt
for i in $(seq 0 $((N-1))); do echo "file 'apart$i.mp4'" >> build/aparts.txt; done
ffmpeg -y -v error -f concat -safe 0 -i build/aparts.txt -i build/music.wav \
  -filter_complex "[1:a]volume=0.75[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart -shortest quymaq_anime.mp4
echo DONE
