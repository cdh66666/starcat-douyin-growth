set -euo pipefail
g++ -O3 -ffast-math -march=native -fopenmp radio.cpp -o build/render
build/render 1350 $(seq 0 1295) | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1350x2400 -r 24 -i - -vf "scale=1080:1920:flags=lanczos:out_color_matrix=bt709,format=yuv444p" -threads 3 -c:v libx264 -preset ultrafast -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 build/raw.mp4
