#!/usr/bin/env python3
"""Yerel, sınırsız seslendirme (Chatterbox Multilingual, MIT, ResembleAI).

Kendi ortamında çalışır: ~/tts/cb/bin/python arac/ses_yerel.py satirlar.json cikti.wav [tohum]
satirlar.json: ["1. satır", "2. satır", ...]. Her satır ayrı üretilir, aralarına 0,7 sn sessizlik konur
(uret.py satır zamanlarını bu boşluklardan bulur). Ses tonu arac/ses/ornek-ses.wav'dan alınır
(kullanıcının seçtiği "B" ayarı: cfg 0.3, abartı 0.4, sıcaklık 0.7).
"""
import functools, json, os, sys
import torch, torchaudio
torch.load = functools.partial(torch.load, map_location="cpu")  # model GPU'da kaydedilmiş; CPU'ya aç
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ORNEK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ses", "ornek-ses.wav")
satirlar = json.load(open(sys.argv[1], encoding="utf-8"))
tohum = int(sys.argv[3]) if len(sys.argv) > 3 else 1
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
parcalar, zaman, t = [], [], 0
for i, s in enumerate(satirlar):
    torch.manual_seed(tohum + i)
    w = m.generate(s, language_id="tr", audio_prompt_path=ORNEK, exaggeration=0.4, cfg_weight=0.3, temperature=0.7)
    ses = (w.abs() > 0.02).nonzero()[:, 1]  # satırın gerçekten konuşulan kısmı
    a, b = (int(ses[0]), int(ses[-1])) if len(ses) else (0, w.shape[1])
    zaman.append([round((t + a) / m.sr, 3), round((t + b) / m.sr, 3)])
    bosluk = torch.zeros(1, int(m.sr * 0.7))
    parcalar += [w, bosluk]
    t += w.shape[1] + bosluk.shape[1]
torchaudio.save(sys.argv[2], torch.cat(parcalar[:-1], dim=1), m.sr)
json.dump(zaman, open(sys.argv[2] + ".json", "w"))  # uret.py satır zamanlarını buradan alır
print("tamam", len(satirlar), "satır")
