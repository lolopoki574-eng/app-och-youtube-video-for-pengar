#!/bin/bash
# join.sh KIND LANG NPARTS OUT.mp4  - joins the picture segments and adds the sound
cd "$(dirname "$0")"; k=$1; l=$2; n=$3; o=$4; L=seg/list_${k}_$l.txt; : > $L; for i in $(seq 0 $((n-1))); do echo "file '${k}_${l}_$i.mp4'" >> $L; done
A=out/audio_$l.wav; [ $k != film ] && A=out/audio_${l}_$k.wav
ffmpeg -v error -y -f concat -safe 0 -i $L -i $A -map 0:v -map 1:a -c:v copy -c:a aac -b:a 384k -ar 48000 -movflags +faststart -metadata title="$5" $o && ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate,color_space,pix_fmt -of compact $o
