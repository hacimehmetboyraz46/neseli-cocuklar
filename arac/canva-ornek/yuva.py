# Dallardan örülmüş kuş yuvası katmanı üretir: hayvan/yuva_k0.png  (python yuva.py). Kuş katmanından SONRA koy; kuşun altını örter.
import cv2, numpy as np
S = 2; W, H = 1080 * S, 1920 * S; r = np.random.RandomState(7); im = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
cx, cy, A, B = W / 2, 960 * S, 440 * S, 270 * S                                                        # ağız çizgisi cy'de, çanak aşağı doğru
t = np.linspace(-1, 1, 200); kenar = lambda u: cy + 60 * S * (1 - u ** 2)                               # ön kenar hafif sarkık
p = np.int32([(cx + u * A, kenar(u)) for u in t] + [(cx + u * A * .98, kenar(u) + B * np.sqrt(max(0, 1 - u ** 2)) ** 1.15) for u in t[::-1]])
m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p], 255); im[m > 0] = (38, 62, 96); al[m > 0] = 1
def dal(u0, u1, v0, v1, k, c):                                                                          # çanağa sarılan tek dal: gölge + gövde + ışık
    q = np.linspace(0, 1, 24); u = u0 + (u1 - u0) * q; v = v0 + (v1 - v0) * q + .035 * np.sin(q * 5 + r.rand() * 6)
    P = np.stack([cx + u * A, kenar(np.clip(u, -1, 1)) + v * B * np.sqrt(np.clip(1 - np.clip(u, -1, 1) ** 2, 0, 1)) ** 1.1], 1)
    for d, kk, cc in ((5, k + 5, c * .45), (0, k, c), (-k * .22, max(2, k * .3), np.minimum(c * 1.45 + 18, 255))):
        g = np.int32((P + [0, d]) * 8); cv2.polylines(im, [g], False, tuple(map(float, cc)), int(kk), cv2.LINE_AA, 3); cv2.polylines(al, [g], False, 1., int(kk), cv2.LINE_AA, 3)
R = np.float32([[70, 118, 172], [58, 98, 150], [92, 148, 200], [50, 84, 130], [80, 140, 180]])
for i in range(330):
    v = r.rand() * .97; u = r.uniform(-1, .75); b = r.uniform(.25, .7); dal(u, min(1, u + b), v, np.clip(v + r.uniform(-.22, .22), 0, 1), r.randint(9, 19), R[r.randint(5)] * (1.08 - .42 * v) * r.uniform(.85, 1.1))
for i in range(46): u = r.uniform(-1.04, .7); dal(u, min(1.05, u + r.uniform(.35, .7)), r.uniform(-.09, .05), r.uniform(-.09, .05), r.randint(14, 24), R[r.randint(5)] * r.uniform(1, 1.18))  # kalın ağız kenarı
x = np.abs(np.mgrid[0:H, 0:W][1] - cx) / A; im *= (1.06 - .32 * np.clip(x, 0, 1) ** 2)[..., None]
o = cv2.resize(np.dstack([np.clip(im * al[..., None], 0, 255), al * 255]), (1080, 1920), interpolation=cv2.INTER_AREA); o[..., :3] /= np.maximum(o[..., 3:], 1) / 255
cv2.imwrite("hayvan/yuva_k0.png", np.clip(o, 0, 255).astype(np.uint8))
