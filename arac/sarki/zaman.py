import sys,soundfile
from faster_whisper import WhisperModel
m=WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2",device="cpu",compute_type="int8",cpu_threads=4)
for ip in (None,"Güneş doğdu, uyandık, bahçede toplandık. Pamuk geldi zıplaya zıplaya, Fıstık geldi oynaya oynaya. Zıpla Pamuk, zıpla, hop hop hop! Dans et Fıstık, dans et! Ellerini çırp, şap şap şap! Bizimle dans et, sen de yap!"):
    print("-----",bool(ip)); s,_=m.transcribe(soundfile.read(sys.argv[1],dtype="float32")[0],language="tr",word_timestamps=True,initial_prompt=ip,condition_on_previous_text=False,vad_filter=False)
    for x in s: print(round(x.start,2),round(x.end,2),x.text,"|"," ".join(f"{w.word.strip()}@{w.start:.2f}" for w in x.words))
