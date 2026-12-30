#!/bin/bash
set -euo pipefail
id=$1
case "$id" in clock|cup|bud) ;; *) echo "Choose clock, cup or bud" >&2; exit 2 ;; esac
target=$(python3 tools/shorts/batch.py "$id" path)
mkdir -p "$target"
python3 tools/shorts/audio.py "$id"
filter='[0:v]null[cut]'
if [[ "$id" == cup ]]; then
 # Use the first 48 frames from each matched take for the two-second replay.
 filter='[0:v]split=4[first][rigid][suspended][last];[first]trim=end_frame=288,setpts=PTS-STARTPTS[a];[rigid]trim=end_frame=48,crop=1080:960:0:484,setpts=PTS-STARTPTS[r];[suspended]trim=start_frame=168:end_frame=216,crop=1080:960:0:484,setpts=PTS-STARTPTS[s];[r][s]vstack=inputs=2[b];[last]trim=start_frame=336,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0,setpts=N/(24*TB)[cut]'
fi
python3 tools/shorts/batch.py "$id" | ffmpeg -v error -threads 2 -i "build/shorts/$id.mkv" -f rawvideo -pixel_format rgba -video_size 1080x1920 -framerate 24 -i - -i "build/shorts/$id.wav" -filter_complex_threads 2 -filter_complex "$filter;[cut][1:v]overlay=format=rgb:shortest=1,scale=out_color_matrix=bt709,format=yuv420p[v]" -map '[v]' -map 2:a:0 -c:v libx264 -threads 3 -crf 16 -preset veryfast -r 24 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -y "$target/final.mp4"
