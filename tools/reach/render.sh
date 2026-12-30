#!/bin/bash
set -euo pipefail
dest=build/reach
mkdir -p "$dest"
g++ -O3 -std=c++17 -fopenmp -march=native -ffast-math ${CPPFLAGS:-} -DRIVER -DSHORT_STAGE='"reach/river.h"' tools/scene.cpp -l:libembree4.so.4 -o "$dest/beam"
"$dest/beam" 1080 3 1296 1297 | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -i - -frames:v 1 "$dest/cover.png"
METRICS_ONLY=1 PROJECTIONS=1 "$dest/beam" 1080 1 0 1296 2>"$dest/points.txt"
PROJECTIONS=1 "$dest/beam" 1080 1 0 1296 2>"$dest/frames.txt" | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -framerate 24 -i - -an -c:v libx264rgb -threads 3 -crf 10 -preset ultrafast "$dest/scene.mkv"
