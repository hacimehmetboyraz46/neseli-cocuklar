#!/usr/bin/env python3
"""Yerel, sınırsız seslendirme (Chatterbox Multilingual, MIT, ResembleAI).

Kendi ortamında çalışır: ~/tts/cb/bin/python arac/ses_yerel.py satirlar.json cikti.wav [tohum]
satirlar.json: ["1. satır", ...] ya da [{"metin": "...", "kim": "anlatici|pamuk|fistik"}, ...].
Her satır ayrı üretilir, aralarına 0,7 sn sessizlik konur; satır sınırları cikti.wav.json'a yazılır.
Ses tonu arac/ses/ornek-ses.wav'dan alınır (kullanıcının seçtiği "B" ayarı: cfg 0.3, abartı 0.4, sıcaklık 0.7).
Karakter sesleri aynı sesten perde kaydırmayla yapılır (ffmpeg rubberband): Pamuk biraz ince, Fıstık biraz daha ince; ikisi de hızlı ve virgülde durmadan konuşur.
"""
import functools, json, os, subprocess, sys, tempfile
import torch, torchaudio
torch.load = functools.partial(torch.load, map_location="cpu")  # model GPU'da kaydedilmiş; CPU'ya aç
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ORNEK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ses", "ornek-ses.wav")
# kim: (abartı, perde çarpanı, hız çarpanı)
SESLER = {"anlatici": (0.4, 1.0, 1.0), "pamuk": (0.55, 1.1, 1.14), "fistik": (0.6, 1.22, 1.18)}
# karakterler virgülde durmasın (kullanıcı isteği, 17.12.2026); altyazıda virgül kalır (TDK)
VIRGULSUZ = {"pamuk", "fistik"}


def kaydir(w, sr, perde, hiz):
    if perde == 1.0 and hiz == 1.0: return w
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        torchaudio.save(a, w, sr)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", a, "-af",
                        f"rubberband=pitch={perde}:tempo={hiz}:transients=smooth", "-ar", str(sr), "-ac", "1", b], check=True)
        return torchaudio.load(b)[0]


satirlar = [s if isinstance(s, dict) else {"metin": s, "kim": "anlatici"} for s in json.load(open(sys.argv[1], encoding="utf-8"))]
tohum = int(sys.argv[3]) if len(sys.argv) > 3 else 1
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
parcalar, zaman, t = [], [], 0
for i, s in enumerate(satirlar):
    abarti, perde, hiz = SESLER.get(s.get("kim"), SESLER["anlatici"])
    torch.manual_seed(tohum + i)
    metin = s["metin"].replace(",", "") if s.get("kim") in VIRGULSUZ else s["metin"]
    w = m.generate(metin, language_id="tr", audio_prompt_path=ORNEK, exaggeration=abarti, cfg_weight=0.3, temperature=0.7)
    w = kaydir(w, m.sr, perde, hiz)
    ses = (w.abs() > 0.02).nonzero()[:, 1]  # satırın gerçekten konuşulan kısmı
    a, b = (int(ses[0]), int(ses[-1])) if len(ses) else (0, w.shape[1])
    zaman.append([round((t + a) / m.sr, 3), round((t + b) / m.sr, 3)])
    bosluk = torch.zeros(1, int(m.sr * s.get("bosluk", 0.7)))
    parcalar += [w, bosluk]
    t += w.shape[1] + bosluk.shape[1]
    print(f"satır {i + 1}/{len(satirlar)} ({s.get('kim')})", flush=True)
torchaudio.save(sys.argv[2], torch.cat(parcalar[:-1], dim=1), m.sr)
json.dump(zaman, open(sys.argv[2] + ".json", "w"))  # uret.py satır zamanlarını buradan alır
print("tamam", len(satirlar), "satır")
