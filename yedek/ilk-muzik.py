"""Telifsiz, özgün arka plan müziği üretir (numpy ile sentez). Kullanım: python muzik.py <neseli|ninni> <saniye> <cikti.wav>"""
import sys, wave, numpy as np
SR = 44100
def note(freq, dur, kind):
    t = np.arange(int(SR*dur))/SR
    if kind == "pluck":   # ukulele benzeri
        w = sum(np.sin(2*np.pi*freq*k*t)/k**1.6 for k in range(1, 6))
        env = np.exp(-t*5.0)
    else:                 # müzik kutusu / çan
        w = np.sin(2*np.pi*freq*t) + 0.3*np.sin(2*np.pi*freq*2.76*t)*np.exp(-t*6)
        env = np.exp(-t*2.2)
    a = int(SR*0.005); env[:a] *= np.linspace(0, 1, a)
    return w*env
def hz(n): return 440*2**((n-69)/12)
def build(style, seconds):
    out = np.zeros(int(SR*(seconds+2)))
    if style == "neseli":
        beat = 60/100; kind = "pluck"
        mel = [72,74,76,79,76,74,72,74, 76,79,81,79,76,74,76,72]   # C majör pentatonik
        bass = [48,48,53,53,55,55,48,48]
    else:
        beat = 60/66; kind = "bell"
        mel = [76,79,84,79,76,74,72,74, 76,72,74,67,72,74,76,72]
        bass = [48,53,55,48]
    rng = np.random.default_rng(7)
    i = 0; t = 0.0
    while t < seconds:
        n = note(hz(mel[i % len(mel)]), beat*2, kind)*0.35
        s = int(t*SR); out[s:s+len(n)] += n[:len(out)-s]
        if i % 2 == 0:
            b = note(hz(bass[(i//2) % len(bass)]), beat*2, "pluck")*0.25
            out[s:s+len(b)] += b[:len(out)-s]
        t += beat if style == "neseli" else beat*(1 if rng.random() > .3 else 2)
        i += 1
    out = out[:int(SR*seconds)]
    f = int(SR*1.5); out[-f:] *= np.linspace(1, 0, f)          # sonda yumuşak bitiş
    return out/np.max(np.abs(out))*0.9
style, sec, path = sys.argv[1], float(sys.argv[2]), sys.argv[3]
x = (build(style, sec)*32767).astype(np.int16)
with wave.open(path, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
print("yazildi", path)
