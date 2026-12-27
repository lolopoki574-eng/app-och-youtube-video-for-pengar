#!/bin/bash
# Builds "Old MacDonald Had a Farm" from scratch: instruments, voices, song, characters, farm, picture, words. Linux, four cores, 16 GB of memory, about eight hours.
# Whatever is finished is kept, so a stopped build can simply be started again. SUNG=1 uses the finished song (song.flac) and its lip-sync (lips.npz) instead of singing it anew.
# Changed a shot? Delete its number in raw/ and the pieces of it in done/ first. Changed a place? Delete its files in plates/ first.
set -euo pipefail; cd "$(dirname "$0")"; [ -x ../pip-video/.venv/bin/python ] && [ -d ../pip-video/dl/asr ] || bash ../pip-video/setup.sh check
ln -sfn ../pip-video/.venv .venv; ln -sfn ../pip-video/dl dl; P=".venv/bin/python -W ignore"; mkdir -p mesh plates _tmp raw rawv done klart leverans; rm -f raw/*.lock raw/*.tmp rawv/*.lock rawv/*.tmp done/*.tmp
[ -f ../pip-video/sprites.png ] || (cd ../pip-video && .venv/bin/python sprites.py); [ -d ../pip-video/sfx ] || (cd ../pip-video && mkdir -p sfx && .venv/bin/python sfx.py)

echo "Figurer och saker"; for n in pip cow pig sheep frog cat lion elephant; do [ -f mesh/${n}_low.pkl ] || $P models.py $n low; done
[ -f mesh/letters.pkl ] || $P letters.py; [ -f mesh/props.pkl ] || $P export.py; [ -f badge.png ] || $P badge.py

echo "Sången"
if [ -n "${SUNG:-}" ]; then ffmpeg -v error -y -i song.flac _tmp/song.wav; cp lips.npz _tmp/lips.npz
else
  bash samples.sh; $P band.py
  ID=$(.venv/bin/python -c "import song; I=[l['id'] for l in song.LINES if l['id'] not in('pig1','sheep1','cat1','lion1','elephant1')]; print(','.join(I[::2]),','.join(I[1::2]))")
  for g in $ID; do $P takes.py run $g > _tmp/takes_${g%%,*}.log & done; wait; $P takes.py join
  for k in 0 1 2; do $P vocals.py $k 3 & done; wait; $P mix.py _tmp/song.wav stems; $P lips.py
fi

echo "Bondgården, åtta platser"; L=; for p in farm yard eve mud meadow pond hay sun; do [ -f plates/$p.json ] || L="$L $p"; done; [ -z "$L" ] || JOBS=3 ./plates2.sh $L

echo "Bilden, fyra program delar på tagningarna"; for w in 1 2 3 4; do $P film.py & sleep 2; done; wait
[ "$(ls raw/*.mkv | wc -l)" = 92 ] || { echo "FEL: tagningar saknas. Starta bygg.sh igen."; exit 1; }
for k in 0 1 2 3; do $P finish.py $k 4 & done; wait; $P finish.py join klart/old-macdonald-en-master.mp4; bash mindre.sh klart/old-macdonald-en-master.mp4 klart/old-macdonald-en.mp4 265; bash mindre.sh klart/old-macdonald-en-master.mp4 klart/old-macdonald-en-mindre.mp4

echo "Shorts, texter och miniatyrbild"; $P film.py -v 15 16 17 18 19 20 21 22 & $P film.py -v 65 66 67 68 69 70 71 72 & wait
$P short.py pig klart/old-macdonald-short-grisen.mp4 & $P short.py elephant klart/old-macdonald-short-elefanten.mp4 & wait; $P texts.py; $P thumb.py; $P kanal.py; echo "ALLT KLART: filmerna ligger i pip-farm/klart"
