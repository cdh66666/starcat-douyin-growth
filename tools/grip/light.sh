#!/bin/bash
# Keep the complete timeline and dimensions. Cap the rate for a decimal 20 MB limit.
set -euo pipefail
d=review/EXP02_四吸盘送餐车
ffmpeg -v error -y -threads 3 -i "$d/final.mp4" -map 0:v:0 -map 0:a:0 \
 -c:v libx264 -threads 4 -preset veryfast -crf 20 -maxrate 2330k -bufsize 2900k \
 -g 48 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -c:a copy -movflags +faststart "$d/light.mp4"
test "$(wc -c < "$d/light.mp4")" -lt 20000000
