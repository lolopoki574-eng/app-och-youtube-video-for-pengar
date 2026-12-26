#!/bin/bash
# Installs what is left out of git: programs, Python packages, voices, fonts and sound clips. Run once after cloning (Linux, Python 3.13).
# "bash setup.sh check" also fetches the speech and sound recognisers used by asr*.py and tag.py (about 1.2 GB).
set -euo pipefail; export PATH="$HOME/.local/bin:$PATH"; cd "$(dirname "$0")"; mkdir -p dl/font dl/esc/repo/audio
need(){ for p in ffmpeg fluidsynth rubberband uv; do command -v $p >/dev/null || return 0; done; [ ! -e /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || ! ldconfig -p | grep -q libEGL.so.1; }
if need; then S=; [ "$(id -u)" = 0 ] || S=sudo; $S apt-get update -qq; $S apt-get install -y -qq --no-install-recommends ffmpeg fluidsynth fluid-soundfont-gm rubberband-cli libegl1 libegl-mesa0 libgl1-mesa-dri libgles2; fi
command -v uv >/dev/null || { echo "Installera uv först: https://docs.astral.sh/uv/"; exit 1; }
[ -x .venv/bin/python ] || uv venv -q --python 3.13 .venv
uv pip install -q --python .venv/bin/python -r requirements.txt
# get FOLDER URL FLAG : unpacks an archive into dl/FOLDER, only if it is not there already
get(){ [ -e "dl/$1" ] && return 0; local t; t=$(mktemp -d dl/tmp.XXXXXX); if curl -fsSL --retry 3 "$2" | tar "x$3" -C "$t"; then mv "$t" "dl/$1"; echo "ok $1"; else rm -rf "$t"; echo "FEL $1"; return 1; fi; }
G=https://github.com/k2-fsa/sherpa-onnx/releases/download; N=https://registry.npmjs.org/@expo-google-fonts
get sv_alma $G/tts-models/vits-piper-sv_SE-alma-medium.tar.bz2 j
get kokoro $G/tts-models/kokoro-multi-lang-v1_0.tar.bz2 j
get font/expo-google-fonts-fredoka-0.4.1 $N/fredoka/-/fredoka-0.4.1.tgz z
get font/expo-google-fonts-baloo-2-0.4.2 $N/baloo-2/-/baloo-2-0.4.2.tgz z
if [ "${1:-}" = check ]; then get asr $G/asr-models/sherpa-onnx-whisper-turbo.tar.bz2 j; get tag $G/audio-tagging-models/sherpa-onnx-ced-small-audio-tagging-2024-04-19.tar.bz2 j; fi
# the eleven recordings sfx.py uses, all marked CC0 in ESC-50's licence list
for c in 1-121951-A-8 1-51805-D-33 2-158746-A-2 2-158746-B-2 3-140199-A-8 3-151557-B-28 3-163727-A-3 4-163697-A-13 4-164243-A-26 4-207124-A-0 5-214759-A-5; do
  f=dl/esc/repo/audio/$c.wav; [ -s $f ] || { curl -fsSL --retry 3 -o $f.tmp https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/$c.wav && mv $f.tmp $f; }; done
echo "Klart. Nu går det att bygga."
