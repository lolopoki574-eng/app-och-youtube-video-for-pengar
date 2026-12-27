#!/bin/sh
# Renders places in depth layers, at most JOBS at a time (each needs about 3.9 GB of memory and one processor core).
# plates2.sh PLACE.. ; LAYERS="ground mid" renders only these layers again. If memory runs out, everything else is stopped first.
cd "$(dirname "$0")"; mkdir -p _tmp; n() { pgrep -fc "^.venv/bin/python world.py [a-z]* final"; }
for p in ${*:-farm yard eve mud meadow pond hay sun}; do
  while [ "$(n)" -ge "${JOBS:-3}" ]; do sleep 3; done
  THR=1 SPP=${SPP:-26} RW=${RW:-2304} choom -n 0 -- nice -n 10 .venv/bin/python world.py $p final $LAYERS > _tmp/pl_$p.log 2>&1 &
  sleep 4
done; wait; echo "klart: $*"
