#!/bin/bash
# mindre.sh IN.mp4 OUT.mp4 [MB] : a copy of a certain size, in two passes. Without MB: 92, below the limit of 100 MB for one file on GitHub
set -euo pipefail; MB=${3:-92}; a=$([ "$MB" -gt 150 ] && echo 384 || echo 192); s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); b=$(.venv/bin/python -c "print(int($MB*8*1024*1024/$s/1000-$a))"); t=$(mktemp -d); trap 'rm -rf $t' EXIT
V="-c:v libx264 -preset slow -b:v ${b}k -maxrate $((b*3))k -bufsize $((b*5))k -profile:v high -pix_fmt yuv420p -g 48 -x264-params aq-mode=3 -passlogfile $t/p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -v error -y -i "$1" -an $V -pass 1 -f null /dev/null; ffmpeg -v error -y -i "$1" $V -pass 2 -c:a aac -b:a ${a}k -movflags +faststart "$2"; ls -la "$2"
