# ekle.sh <bölüm> <kaynak klasör> <kaynak satır,...> <hedef satır,...>
set -e; cd ~/nv-cikti/$1; cp $2/ses.wav y1.wav; python3 -c "
import json,sys;z=json.load(open('$2/ses.wav.json'));json.dump([z[int(i)] for i in '$3'.split(',')],open('y1.wav.json','w'))"
~/sarki/v/bin/python /home/user/nc-repo/arac/ses_denetle.py . y1.wav $4 2>&1 | grep "sn |"
