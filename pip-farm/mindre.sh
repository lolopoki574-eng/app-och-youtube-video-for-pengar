#!/bin/bash
# mindre.sh IN.mp4 OUT.mp4 : a copy below 100 MB (the limit for one file on GitHub), in two passes
set -euo pipefail; s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); b=$(.venv/bin/python -c "print(int(92*8*1024*1024/$s/1000-192))"); t=$(mktemp -d)
ffmpeg -v error -y -i "$1" -an -c:v libx264 -preset slow -b:v ${b}k -maxrate $((b*3))k -bufsize $((b*5))k -pass 1 -passlogfile $t/p -f null /dev/null
ffmpeg -v error -y -i "$1" -c:v libx264 -preset slow -b:v ${b}k -maxrate $((b*3))k -bufsize $((b*5))k -pass 2 -passlogfile $t/p -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$2"; rm -rf $t; ls -la "$2"
