set -eo pipefail
python titles.py
ffmpeg -v error -y -i build/raw.mp4 -f concat -safe 0 -i build/type.ffconcat -i build/mix.wav -filter_complex "[1:v]scale=iw:ih:out_color_matrix=bt709,format=yuva444p[fg];[0:v][fg]overlay=format=yuv444:shortest=1,format=yuv420p[v]" -map '[v]' -map 2:a -t 54 -c:v libx264 -preset fast -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart master.mp4

# Two standalone encodes for the public repository
ffmpeg -y -v error -i master.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 22 -maxrate 910k -bufsize 1250k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 128k -movflags +faststart -t 54 final.mp4
ffmpeg -y -v error -i master.mp4 -i build/mix.wav -map 0:v -map 1:a -vf scale=720:1280:flags=lanczos -c:v libx264 -preset fast -crf 24 -maxrate 560k -bufsize 800k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 96k -movflags +faststart -t 54 lite.mp4

