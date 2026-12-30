#!/bin/bash
set -euo pipefail
target=review/20261230_01_第四颗
build/scene 1080 4 408 409 | ffmpeg -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -i - -frames:v 1 -y build/key.png
python3 tools/foley.py
python3 tools/finish.py | ffmpeg -v error -threads 3 -i build/set-v2.mkv -f rawvideo -pixel_format rgba -video_size 1080x1920 -framerate 24 -i - -i build/workshop.wav -filter_complex_threads 2 -filter_complex '[0:v][1:v]overlay=format=rgb:shortest=1,scale=out_color_matrix=bt709,format=yuv420p[v]' -map '[v]' -map 2:a:0 -af volume=-1dB -c:v libx264 -threads 4 -crf 16 -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -y "$target/final.mp4"
