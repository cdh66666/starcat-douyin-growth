#!/bin/bash
set -euo pipefail
dest=build/lift
mkdir -p "$dest"
python3 tools/city/config.py
g++ -Ibuild/city -O3 -std=c++17 -fopenmp -march=native -ffast-math ${CPPFLAGS:-} -DRIVER -DFOUNDRY -DSHORT_STAGE='"lift/stage.h"' tools/scene.cpp -l:libembree4.so.4 -o "$dest/beam"
"$dest/beam" 1080 3 1152 1153 | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -i - -frames:v 1 "$dest/cover.png"
METRICS_ONLY=1 PROJECTIONS=1 "$dest/beam" 1080 1 0 1152 2>"$dest/points.txt"
PROJECTIONS=1 "$dest/beam" 1080 1 0 1152 2>"$dest/frames.txt" | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -framerate 24 -i - -an -c:v libx264rgb -threads 3 -crf 10 -preset ultrafast "$dest/scene.mkv"
