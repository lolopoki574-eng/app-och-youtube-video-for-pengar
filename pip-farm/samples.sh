#!/bin/bash
# Fetches the recorded instruments the song uses. Both libraries are CC0 (free for everyone, no credit needed): Versilian's VCSL and VSCO 2 Community Edition.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p inst; export GIT_TERMINAL_PROMPT=0
get(){ # NAME REPO COMMIT < list of folders
  [ -e inst/$1/.ok ] && return 0; rm -rf inst/$1; git clone -q --filter=blob:none --no-checkout "$2" inst/$1; git -C inst/$1 config core.sparseCheckoutCone false; git -C inst/$1 sparse-checkout set --no-cone --stdin; git -C inst/$1 checkout -q "$3"; touch inst/$1/.ok; echo "ok $1"; }
get vcsl https://github.com/sgossner/VCSL.git 7f9e4b50cf48d03092cbcb8091c77bc67cd81409 <<'L' &
/LICENSE
/Chordophones/Composite Chordophones/Strumstick/
/Idiophones/Struck Idiophones/Glockenspiel/
/Idiophones/Struck Idiophones/Xylophone/
/Idiophones/Struck Idiophones/Marimba/
/Idiophones/Struck Idiophones/Claps/
/Idiophones/Struck Idiophones/Shaker, Small/
/Idiophones/Struck Idiophones/Tambourine 1/
/Idiophones/Struck Idiophones/Cowbells/
/Idiophones/Struck Idiophones/Woodblock/
/Idiophones/Struck Idiophones/Cajon/
/Idiophones/Struck Idiophones/Claves/
/Idiophones/Struck Idiophones/Guiro/
/Idiophones/Struck Idiophones/Ratchet/
/Idiophones/Struck Idiophones/Mark Trees/
/Idiophones/Struck Idiophones/Slapstick/
/Idiophones/Struck Idiophones/Suspended Cymbal 1/
/Idiophones/Struck Idiophones/Hi-Hat Cymbal/
/Idiophones/Struck Idiophones/Flexatone/
/Idiophones/Struck Idiophones/Triangles/
/Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C/
/Aerophones/Edge-blown Aerophones/Ball Whistle/
/Aerophones/Edge-blown Aerophones/Baroque Soprano Recorder/
/Aerophones/Edge-blown Aerophones/Train Whistle, Toy/
/Membranophones/Struck Membranophones/Bass Drum 2/
/Membranophones/Struck Membranophones/Snare Drum, Modern 1/
/Membranophones/Struck Membranophones/Bongos/
/Membranophones/Struck Membranophones/Tom 1/
L
get vsco https://github.com/sgossner/VSCO-2-CE.git 52ceb8232052f43e60090dbdccc6eff7d0252ac2 <<'L' &
/LICENSE
/Brass/Tuba/
/Brass/Trumpet/
/Brass/Tenor Trombone/
/Brass/OldTrombone/Fall/
/Keys/Upright Nr1/
/Strings/**/[Pp]izz*/
/Strings/**/[Ss]pic*/
/Woodwinds/Clarinet/
/Woodwinds/Bassoon/
/Woodwinds/Flute/
/Woodwinds/Piccolo/
L
wait; du -sh inst/*
