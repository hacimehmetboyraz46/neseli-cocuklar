#!/bin/bash
# Bitmiş videoyu denetler: süre, ses düzeyi, siyah kare ve her 3 sn'de bir kare (cikti.png). bash video_denetle.sh video.mp4 cikti.png
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of csv=p=0 "$1"
ffmpeg -nostdin -hide_banner -i "$1" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E " I:|Peak:" | tail -2 &
ffmpeg -nostdin -hide_banner -i "$1" -an -vf "scale=270:-2,blackdetect=d=0.1:pix_th=0.06,fps=1/3,tile=9x2" -frames:v 1 -y "$2" 2>&1 | grep blackdetect
wait
