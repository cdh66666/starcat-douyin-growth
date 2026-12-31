set -eo pipefail
g++ -O3 -march=native -ffast-math -fopenmp render.cpp -o build/render
build/render 1440 $(seq 0 1103) | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1440x2560 -r 24 -i - -vf "scale=1080:1920:flags=lanczos:out_color_matrix=bt709,format=yuv444p" -threads 3 -c:v libx264 -preset ultrafast -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 build/raw.mp4
