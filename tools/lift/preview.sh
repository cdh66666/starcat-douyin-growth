set -euo pipefail
v=review/EXP03_下楼发电/final.mp4
d=/workspace/delivery/lift03;mkdir -p "$d"
for j in 1 2 3 4;do s=$(( (j-1)*12 ));q=$([ $j -lt 4 ] && echo 12 || echo 12);f=$d/Starcat-Lift03-$j.gif;ffmpeg -v error -y -ss $s -t $q -i "$v" -vf 'fps=8,scale=306:544:flags=lanczos,split[v][p];[p]palettegen=max_colors=192[p2];[v][p2]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle' -an -loop 0 "$f";done
ffmpeg -v error -y -i "$v" -an -vf "select='eq(n,12)+eq(n,118)+eq(n,216)+eq(n,312)+eq(n,408)+eq(n,516)+eq(n,612)+eq(n,708)+eq(n,804)+eq(n,900)+eq(n,1020)+eq(n,1116)',scale=432:768,tile=4x3" -frames:v 1 -q:v 2 "$d/Starcat-Lift03-storyboard.jpg"
