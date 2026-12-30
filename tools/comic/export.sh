#!/bin/bash
set -euo pipefail
mkdir -p build/comic
target=review/S01E01_最后一颗鱼丸
mkdir -p "$target"
if [[ ${1:-all} != sound ]]; then
  python3 tools/comic/episode.py | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - \
    -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:v libx264 -threads 4 -crf 18 -preset fast -g 48 -an build/comic/animation.mp4
fi
if [[ ${1:-all} != picture ]]; then
  python3 tools/comic/sound.py
  ffmpeg -v error -y -i build/comic/animation.mp4 -i build/comic/sound.wav -map 0:v -map 1:a \
    -c:v copy -c:a aac -b:a 224k -movflags +faststart "$target/final.mp4"
fi
