"""Seslendirmeyi satır satır yazıya döküp metinle karşılaştırır; kötü satırı başka tohumla üretilen kayıttan alır.
~/sarki/v/bin/python arac/ses_denetle.py klasor                     -> klasor/s.json + ses.wav denetimi (benzerlik, süre)
~/sarki/v/bin/python arac/ses_denetle.py klasor yeni.wav 3,8        -> yeni.wav yalnız bu satırları içerir (sırayla); ses.wav'a yerleştirir"""
import json, os, re, sys, difflib, numpy as np, soundfile as sf
D = sys.argv[1].rstrip("/") + "/"; S = json.load(open(D + "s.json"))
x, sr = sf.read(D + "ses.wav"); X = json.load(open(D + "ses.wav.json"))
if len(sys.argv) > 2:
    y, _ = sf.read(sys.argv[2]); Y = json.load(open(sys.argv[2] + ".json")); sec = {int(i): n for n, i in enumerate(sys.argv[3].split(","))}
    P, Z, t = [], [], 0
    for i, s in enumerate(S):
        (a, b), k = (Y[sec[i]], y) if i in sec else (X[i], x)
        c = k[max(0, int((a - .1) * sr)):int((b + .15) * sr)].copy(); n = int(.02 * sr); c[:n] *= np.linspace(0, 1, n); c[-n:] *= np.linspace(1, 0, n)
        Z.append([round(t + min(a, .1), 3), round(t + min(a, .1) + b - a, 3)]); g = np.zeros(int(sr * (s.get("bosluk", .7) + .15))); P += [c, g]; t += (len(c) + len(g)) / sr
    sf.write(D + "ses.wav", np.concatenate(P[:-1]), sr, subtype="PCM_16"); json.dump(Z, open(D + "ses.wav.json", "w")); x, X = np.concatenate(P[:-1]), Z
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8", cpu_threads=4)
sade = lambda t: re.sub(r"[^\wçğıöşü ]", "", t.replace("I", "ı").replace("İ", "i").lower()).split()
for i, (s, (a, b)) in enumerate(zip(S, X)):
    q = resample_poly(x[max(0, int((a - .15) * sr)):int((b + .2) * sr)], 2, 3).astype(np.float32)
    t = "".join(w.text for w in m.transcribe(q, language="tr")[0]).strip(); r = difflib.SequenceMatcher(None, " ".join(sade(s["metin"])), " ".join(sade(t))).ratio()
    print(f"{'  ' if r > .93 else '!!'} {i} {r:.2f} {b-a:.1f}sn {len(s['metin'])/(b-a):.0f}hrf/sn | {s['metin']} | {t}", flush=True)
