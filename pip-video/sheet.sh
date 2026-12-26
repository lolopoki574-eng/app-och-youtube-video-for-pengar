#!/bin/bash
# sheet.sh name t1..t12 : two processes, one jpg contact sheet
cd "$(dirname "$0")"; O=_tmp; mkdir -p $O; n=$1; shift; a=("$@"); h=$(( (${#a[@]}+1)/2 )); h=$(( (h+2)/3*3 ))
.venv/bin/python stills.py $O/$n.a.png "${a[@]:0:$h}" 2>&1 | tail -3 & .venv/bin/python stills.py $O/$n.b.png "${a[@]:$h}" 2>&1 | tail -3; wait
.venv/bin/python -c "import cv2,numpy as np; cv2.imwrite('$O/$n.jpg',np.vstack([cv2.imread('$O/$n.a.png'),cv2.imread('$O/$n.b.png')]),[1,88])"
