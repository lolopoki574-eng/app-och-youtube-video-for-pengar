#!/bin/bash
# visning.sh : small copies for the page ../pip-video/sida (a file there may be at most 32 MB). Needs the finished files in klart/ and leverans/.
set -euo pipefail; cd "$(dirname "$0")"; S=../pip-video/sida; t=$(mktemp -d); trap 'rm -rf $t' EXIT
enc(){ C="-vf scale=$3:$4:flags=lanczos -c:v libx264 -preset slow -b:v $5k -maxrate $(($5*3))k -bufsize $(($5*4))k -profile:v high -pix_fmt yuv420p -g 48 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile $t/$(basename $2 .mp4)"
  ffmpeg -v error -y -i $1 $C -pass 1 -an -f null - && ffmpeg -v error -y -i $1 $C -pass 2 -c:a aac -b:a 128k -movflags +faststart $2; }
enc klart/old-macdonald-en-master.mp4 $S/ny-film.mp4 1280 720 940
for n in grisen:7.6 elefanten:7.6; do a=${n%%:*}; enc klart/old-macdonald-short-$a.mp4 $S/ny-short-$a.mp4 720 1280 2200; ffmpeg -v error -y -ss ${n##*:} -i klart/old-macdonald-short-$a.mp4 -frames:v 1 -vf scale=540:960:flags=lanczos -q:v 3 $S/ny-short-$a.jpg; done
.venv/bin/python -W ignore - <<'PY'
from PIL import Image
S='../pip-video/sida/'
Image.open('leverans/ny-kanalbanner.jpg').resize((1280,720),Image.LANCZOS).save(S+'ny-kanalbanner.jpg',quality=86,optimize=True)
Image.open('leverans/ny-kanalbild.png').convert('RGB').resize((400,400),Image.LANCZOS).save(S+'ny-kanalbild.jpg',quality=88,optimize=True)
Image.open('leverans/old-macdonald-miniatyr.jpg').save(S+'ny-miniatyr.jpg',quality=84,optimize=True)
PY
ls -la $S/ny-*
