set -euo pipefail
mkdir -p build
g++ -O3 -march=native -ffast-math -fopenmp -Ibuild/headers/usr/include stage.cpp -l:libembree4.so.4 -o build/render
build/render 1080 4 432 433 | ffmpeg -v error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24 -i - -frames:v 1 build/hero.png
build/render 1080 2 0 432 2>build/render.log | ffmpeg -v error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24 -r 24 -i - -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv444p' -c:v libx264 -preset ultrafast -crf 12 -threads 3 -colorspace bt709 -color_trc bt709 -color_primaries bt709 build/raw.mp4
