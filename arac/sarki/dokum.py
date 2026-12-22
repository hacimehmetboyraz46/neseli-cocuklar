# python dokum.py klasor  -> klasördeki bütün denemelerin sözlerini ve kelime zamanlarını çıkarır (tek model yüklemesi)
import sys,glob,json,soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m=WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2",device="cpu",compute_type="int8",cpu_threads=4)
for f in sorted(glob.glob(sys.argv[1]+"/[0-9]*.wav")):
    n=f.split("/")[-1][:-4]
    if not n.isdigit(): continue
    x,sr=sf.read(f); x=resample_poly(x.mean(1),1,3).astype(np.float32)
    s,_=m.transcribe(x,language="tr",word_timestamps=True,condition_on_previous_text=False); W=[]
    print("###",n,flush=True)
    for q in s:
        print(round(q.start,1),round(q.end,1),q.text,flush=True); W+=[(w.word.strip(),round(w.start,2),round(w.end,2)) for w in q.words]
    json.dump(W,open(f"{sys.argv[1]}/{n}.json","w"),ensure_ascii=False)
