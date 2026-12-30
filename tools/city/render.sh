#!/bin/bash
set -euo pipefail
python3 tools/city/config.py
d=build/city
g++ -O3 -std=c++17 -fopenmp -march=native -ffast-math -I"$d" ${CPPFLAGS:-} -DRIVER -DSHORT_STAGE='"city/city.h"' tools/scene.cpp -l:libembree4.so.4 -o "$d/beam"
METRICS_ONLY=1 PROJECTIONS=1 "$d/beam" 1080 1 0 266 2>"$d/points.txt"
if [ "${PROOF:-0}" = 1 ];then exit;fi
"$d/beam" 1080 1 0 264 2>"$d/frames.txt" | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -framerate 24 -i - -an -c:v libx264rgb -threads 3 -crf 10 -preset ultrafast "$d/scene.mkv"
for i in 264 265; do
"$d/beam" 1080 3 "$i" "$((i+1))" | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -i - -frames:v 1 "$d/city$i.png"
done
