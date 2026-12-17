#!/usr/bin/env python3
"""Gemini TTS sesini temizler: baştaki "tık" sesini ve sondaki cızırtı patlamasını keser.
  python3 arac/temizle.py girdi.wav cikti.wav
Gemini 3.8 TTS çıktısının ilk ~10 ms'sinde sert bir tık, son ~0,2 sn'sinde tam güçte bir patlama oluyor."""
import sys, wave
import numpy as np


def temizle(src, dst):
    w = wave.open(src); sr = w.getframerate(); ch = w.getnchannels()
    y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    w.close()
    if ch > 1: y = y.reshape(-1, ch).mean(axis=1)
    # baş: ilk 30 ms'yi sustur, ardından 10 ms yumuşak giriş
    a, f = int(0.03 * sr), int(0.01 * sr)
    y[:a] = 0; y[a:a + f] *= np.linspace(0, 1, f)
    # son: son 0,6 sn'de tam güce yakın ilk örnekten 20 ms önce kes, 30 ms yumuşak çıkış
    tail = int(0.6 * sr)
    hot = np.where(np.abs(y[-tail:]) > 0.9)[0]
    if len(hot):
        cut = max(len(y) - tail + hot[0] - int(0.02 * sr), int(0.1 * sr))
        y = y[:cut]
    f = min(int(0.03 * sr), len(y)); y[-f:] *= np.linspace(1, 0, f)
    o = wave.open(dst, "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
    return len(y) / sr


if __name__ == "__main__":
    print(f"{temizle(sys.argv[1], sys.argv[2]):.2f} sn")
