#!/bin/bash
set -euo pipefail
bash tools/compile.sh
build/scene 1080 1 0 408 | ffmpeg -threads 2 -hide_banner -loglevel error -f rawvideo -pixel_format rgb24 -video_size 1080x1920 -framerate 24 -i - -an -c:v libx264rgb -preset ultrafast -crf 9 -threads 3 -y build/set-v2.mkv
