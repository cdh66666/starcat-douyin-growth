#!/bin/bash
set -euo pipefail
id=$1
case "$id" in clock|cup|bud) ;; *) echo "Choose clock, cup or bud" >&2; exit 2 ;; esac
mkdir -p build/shorts
g++ -O3 -std=c++17 -march=native -ffast-math -fopenmp ${CPPFLAGS:-} -DSHORT_STAGE="\"shorts/$id.h\"" tools/scene.cpp -l:libembree4.so.4 -o build/shorts/$id
if [[ "${2:-}" == preview ]];then
  for f in 0 36 72 102 123 148 167 192 236 264 296 330 378 384 385;do build/shorts/$id 234 1 $f $((f+1));done | ffmpeg -v error -f rawvideo -pixel_format rgb24 -video_size 234x416 -i - -vf tile=5x3 -frames:v 1 -y build/shorts/$id.jpg
else
  build/shorts/$id 1080 1 0 384 | ffmpeg -v error -f rawvideo -pixel_format rgb24 -video_size 1080x1920 -framerate 24 -i - -an -c:v libx264rgb -preset ultrafast -crf 9 -threads 3 -y build/shorts/$id.mkv
  build/shorts/$id 1080 3 384 385 | ffmpeg -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -i - -frames:v 1 -y build/shorts/$id.png
fi
