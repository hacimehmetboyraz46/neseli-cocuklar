#!/bin/bash
# Seslendirme hazır olunca bölümü bitirir (ses: ~/nv-cikti/<ad>/ses.wav ve ses.wav.json).
# bash bitir.sh <ad> sahne1,sahne2,...            -> karışım, ayar ve satır başına önizleme karesi (~/nv-cikti/<ad>/onizleme.png)
# bash bitir.sh <ad> sahne1,... ../../videolar/NN-Ad.mp4  -> tam video (~2,5 dk; arka planda çalıştır)
set -e
A=$1; D=$HOME/nv-cikti/$A; PY=$HOME/oyun/seg/bin/python; cd "$(dirname "$0")"
STIL=$(python3 -c "import json;print(json.load(open('../../bolumler/$A.json')).get('stil','neseli'))")
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/ses.wav | awk '{printf "%.2f",$1+2}')
if [ ! -s $D/ses-muzik.wav ] || [ $D/ses.wav -nt $D/ses-muzik.wav ]; then
  python3 ../muzik.py $STIL $(awk "BEGIN{print $T+.5}") $D/m.wav >/dev/null
  ffmpeg -nostdin -y -v error -i $D/ses.wav -i $D/m.wav -filter_complex "[0]aresample=44100,adelay=800:all=1,apad[a];[1]volume=0.12[b];[a][b]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=.89" -ar 44100 -t $T $D/ses-muzik.wav
fi
S=$(echo $2 | tr , '\n' | sed "s#^#$A/#" | paste -sd,)
python3 ayarla.py ../../bolumler/$A.json $D/ses.wav.json $D/ses-muzik.wav $T $S > $A.json
if [ -n "$3" ]; then
  $PY canli.py $A.json $A-hareket.json ../../bolumler/$A.json $D/ses.wav "$(realpath -m $3)"
else
  K=$(python3 -c "import json;z=json.load(open('$D/ses.wav.json'));print(','.join(str(round(a+.8+(b-a)*.6,2)) for a,b in z))")
  $PY canli.py $A.json $A-hareket.json ../../bolumler/$A.json $D/ses.wav $D/onizleme.png $K
fi
echo "BITTI $A $T sn"
