#!/bin/bash
set -euo pipefail
d=build/lift;out=review/EXP03_下楼发电
mkdir -p "$out"
ffmpeg -v error -y -threads 3 -f rawvideo -pix_fmt rgba -s 1080x1920 -r 24 -i "$d/title.rgba" -i "$d/scene.mkv" -filter_complex "[1:v][0:v]overlay=format=rgb:shortest=1,scale=out_color_matrix=bt709,format=yuv420p,eq=contrast=1.045:saturation=1.055[v]" -map '[v]' -an -c:v libx264 -crf 17 -preset veryfast -g 48 -maxrate 8800k -bufsize 16M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$d/video.mp4"
ffmpeg -v error -y -i "$d/video.mp4" -i "$d/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out/final.mp4"
ffmpeg -v error -y -i "$out/final.mp4" -map 0:v -map 0:a -c:v libx264 -crf 20 -maxrate 2200k -bufsize 2800k -g 48 -pix_fmt yuv420p -c:a copy -movflags +faststart "$out/light.mp4"
