#!/bin/bash
# Smaller viewing copies for the publishing page (each under 32 MiB) and posters for the Shorts.
cd "$(dirname "$0")"; mkdir -p seg
for f in vem-ar-i-agget-sv whos-in-the-egg-en short-elefant-sv short-elefant-en short-lejon-sv short-lejon-en; do [ -s klart/$f.mp4 ] || { echo "FEL: $f saknas"; exit 1; }; done
enc(){ L=seg/p_$(basename $2 .mp4); C="-vf scale=$3:$4:flags=lanczos -c:v libx264 -preset slow -b:v $5k -maxrate $(($5*3))k -bufsize $(($5*4))k -profile:v high -pix_fmt yuv420p -g 60 -passlogfile $L"
  ffmpeg -v error -y -i $1 $C -pass 1 -an -f null - && ffmpeg -v error -y -i $1 $C -pass 2 -c:a aac -b:a 128k -movflags +faststart $2; }
for l in sv en; do for k in elefant lejon; do t=1.6; [ $k = lejon ] && t=1.5; ffmpeg -v error -y -ss $t -i klart/short-$k-$l.mp4 -frames:v 1 -vf scale=540:-1:flags=lanczos -q:v 3 sida/short-$k-$l.jpg; done; done
enc klart/vem-ar-i-agget-sv.mp4 sida/film-sv.mp4 1280 720 1210; enc klart/whos-in-the-egg-en.mp4 sida/film-en.mp4 1280 720 1210
for l in sv en; do for k in elefant lejon; do enc klart/short-$k-$l.mp4 sida/short-$k-$l.mp4 720 1280 2200; done; done
ls -la sida; echo "VISNINGSKOPIOR KLARA"
