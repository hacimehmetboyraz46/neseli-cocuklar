# Pamuk ve Fıstık tema müziği (tamamen kodla, telifsiz): python acilis.py sure cikti.wav [yarım ton kaydırma] [vuruş/dk] [ezgi tohumu, 0 = tema]
import numpy as np, sys, wave
SR = 44100; A = sys.argv[3:] + ["0", "120", "0"][len(sys.argv) - 3:]; TON = int(A[0]); BPM = float(A[1]); TOH = int(A[2]); V = 60 / BPM; sure = float(sys.argv[1]); y = np.zeros((int(SR * (sure + 3)), 2)); rs = np.random.RandomState(3)
hz = lambda n: 440 * 2 ** ((n + TON - 69) / 12)
def koy(t, s, g=1, pan=0):
    a = int(t * SR); s = s[:max(0, len(y) - a)]; y[a:a+len(s), 0] += s * g * (1 - max(0, pan)); y[a:a+len(s), 1] += s * g * (1 + min(0, pan))
def tel(f, d, par=.5):                       # ukulele: Karplus-Strong
    N = int(SR / f); b = rs.uniform(-1, 1, N); b = np.convolve(np.r_[b, b], np.ones(3) / 3, "same")[:N]; n = int(SR * d); o = np.zeros(n)
    for i in range(0, n, N): k = min(N, n - i); o[i:i+k] = b[:k]; b = .996 * (par * b + (1 - par) * np.roll(b, 1))
    return o * np.minimum(1, np.arange(n)[::-1] / 2000)
def can(f, d=1.2):
    t = np.arange(int(SR * d)) / SR; return (np.sin(2*np.pi*f*t) * np.exp(-3.5*t) + .35 * np.sin(2*np.pi*f*4*t) * np.exp(-9*t) + .12 * np.sin(2*np.pi*f*9.2*t) * np.exp(-20*t))
def bas(f, d=.45):
    t = np.arange(int(SR * d)) / SR; return np.tanh(1.6 * np.sin(2*np.pi*f*t)) * np.exp(-4*t) * np.minimum(1, t * 200)
def alkis():
    t = np.arange(int(SR * .12)) / SR; n = np.convolve(rs.randn(len(t)), [1, -.9], "same"); return n * (np.exp(-60*t) + .6 * np.exp(-60*np.abs(t-.012)))
def tekme():
    t = np.arange(int(SR * .22)) / SR; return np.sin(2*np.pi*(50*t + 6*(1-np.exp(-30*t)))) * np.exp(-14*t)
def marakas():
    t = np.arange(int(SR * .05)) / SR; return np.diff(rs.randn(len(t) + 1)) * np.exp(-90*t)
AK = {"C": (60, 64, 67, 72), "F": (60, 65, 69, 72), "G": (59, 62, 67, 71), "Am": (60, 64, 69, 72)}; KOK = {"C": 36, "F": 41, "G": 43, "Am": 45}
SIRA = ["C", "F", "G", "C", "Am", "F", "G", "C"]
# (vuruş, nota): sek sek bir soru-cevap ezgisi, 8 ölçü
EZ = [(0,79),(.5,76),(1,79),(2,84),(3,79), (4,81),(4.5,79),(5,77),(6,81), (8,79),(8.5,77),(9,74),(10,79),(11,77), (12,76),(13,79),(14,84),
      (16,84),(16.5,83),(17,81),(18,76),(19,81), (20,81),(20.5,79),(21,77),(22,72),(23,77), (24,79),(24.5,81),(25,83),(26,86),(27,83), (28,84),(29,79),(30,84)]
if TOH:                                      # renk ezgileri: aynı akorlar üstünde yeni ezgi (ilk 2 ölçü nakarat gibi döner)
    r = np.random.RandomState(TOH); R = [(0, .5, 1, 2, 3), (0, 1, 1.5, 2, 3), (0, 1, 2, 2.5, 3)]; EZ = []; kal = {}
    for o, a in enumerate(SIRA):
        c = [n + 12 for n in AK[a]]
        if o in (0, 1): kal[o] = [(v, r.randint(4)) for v in R[r.randint(3)]]
        kl = kal[o] if o < 2 else kal[o % 4] if o % 4 < 2 else [(v, r.randint(4)) for v in R[r.randint(3)]]
        if o == 7: kl = [(0, 2), (1, 1), (2, 3)]
        EZ += [(o * 4 + v, c[i]) for v, i in kl]
b = 0
while b * V < sure:
    a = SIRA[(b // 4) % 8]; t = b * V
    for d, g, ters in ((0, .5, 0), (.5, .28, 1), (.75, .34, 0)):
        for j, n in enumerate(AK[a][::-1] if ters else AK[a]): koy(t + d * V + j * .011, tel(hz(n), .6), g * .42, -.25)
    koy(t, bas(hz(KOK[a] + (7 if b % 2 else 0))), .34); koy(t, tekme(), .5 if b % 2 == 0 else 0)
    if b % 2: koy(t, alkis(), .16, .2)
    for d in (0, .5): koy(t + d * V, marakas(), .05 + .03 * (d > 0), .4)
    b += 1
k = 0
while k * 32 * V < sure:
    for v, n in EZ:
        if (k * 32 + v) * V < sure: koy((k * 32 + v) * V, can(hz(n)), .3, .15); koy((k * 32 + v) * V, tel(hz(n - 12), .5), .28, .1)
    k += 1
y = y[:int(SR * sure)]; f = int(min(1.2, sure / 3) * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
y = np.tanh(y / np.abs(y).max() * 1.5) * .82
w = wave.open(sys.argv[2], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
