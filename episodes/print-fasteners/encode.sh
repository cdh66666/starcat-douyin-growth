set -eo pipefail
python titles.py
ffmpeg -v error -y -i build/raw.mp4 -f concat -safe 0 -i build/type.ffconcat -i build/mix.wav -filter_complex "[1:v]scale=iw:ih:out_color_matrix=bt709,format=yuva444p[fg];[0:v][fg]overlay=format=yuv444:shortest=1,format=yuv420p[v]" -map '[v]' -map 2:a -t 46 -c:v libx264 -preset fast -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart final.mp4
