#!/bin/bash
# Builds the six films from scratch: characters, sound, backgrounds, 3D picture, lettering. Run setup.sh first.
# About two and a half hours on four cores. Finished backgrounds and seconds are kept, so a stopped build can simply be started again.
# Changed a scene? Delete its seconds in raw/ (raw_yellow/ and raw_orange/ for the Shorts) first. Changed a background? Delete its files in plates/ first.
set -euo pipefail; cd "$(dirname "$0")"; P=.venv/bin/python; mkdir -p mesh sfx mus out seg klart _tmp; rm -f raw/*.lock raw_*/*.lock

echo "Figurer, ljudeffekter och musik"; $P sprites.py; $P meshes.py; $P sfx.py; $P music.py

plate(){ local n=$1$3; [ -s "plates/$n.npy" ] && return 0; echo "Bakgrund $n"; SPP=$2 $P plates.py "$1" final ${3:+vertical} >"_tmp/$n.log" 2>&1 || { tail -n 5 "_tmp/$n.log"; return 1; }; }   # set, samples, _v = upright
for s in red blue purple pink yellow meadow party; do plate $s 40 ""; done; plate green 56 ""; plate orange 56 ""; plate yellow 40 _v; plate orange 48 _v

echo "Ljudmix"; for l in sv en; do $P mix.py $l; $P mix.py $l short:yellow; $P mix.py $l short:orange; done

echo "3D-bild, fyra program delar på sekunderna"
for w in 1 2 3 4; do ($P short.py render yellow $w; $P short.py render orange $w; $P show.py $w raw) & sleep .7; done; wait
n(){ ls "$1" | grep -cE '^[0-9]+\.mkv$'; }; [ "$(n raw) $(n raw_yellow) $(n raw_orange)" = "180 28 16" ] || { echo "FEL: sekunder saknas. Starta bygg.sh igen."; exit 1; }

echo "Text i bild och färdiga filmer"; rm -f seg/*.mp4
for l in sv en; do
  if [ $l = sv ]; then f=vem-ar-i-agget-sv; a="Vem är i ägget?"; b="Vem är i det lilla ägget?"; c="Vem ryter i ägget?"; else f=whos-in-the-egg-en; a="Who's in the egg?"; b="Who's in the tiny egg?"; c="Who's roaring in the egg?"; fi
  $P finish.py yellow $l 0 1; bash join.sh yellow $l 1 klart/short-elefant-$l.mp4 "$b"
  $P finish.py orange $l 0 1; bash join.sh orange $l 1 klart/short-lejon-$l.mp4 "$c"
  for p in 0 1 2 3; do $P finish.py film $l $p 4 19 & done; wait
  [ "$(ls seg/film_${l}_?.mp4 | wc -l)" = 4 ] || { echo "FEL: en del av filmen saknas"; exit 1; }
  bash join.sh film $l 4 klart/$f.mp4 "$a"
done
bash visning.sh; $P texts.py; $P sida.py; echo "ALLT KLART: filmerna ligger i pip-video/klart"
