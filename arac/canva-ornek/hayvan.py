# Uçan hayvan katmanları: hayvan/kus.png (Canva, yeşil fon) -> hayvan/kus_k0.png; kelebek kodla çizilir -> hayvan/kelebek_k0.png. python hayvan.py
import cv2, numpy as np
a = cv2.imread("hayvan/kus.png").astype(np.float32); B, G, R = a[..., 0], a[..., 1], a[..., 2]
fark = G - np.maximum(B, R); al = 1 - np.clip((fark - 6) / 34, 0, 1); al[:424] = 0; al[1496:] = 0            # yeşillik payı -> saydamlık
al = cv2.erode(al, np.ones((3, 3))); al = cv2.GaussianBlur(al, (0, 0), .8)
n, lab, st, _ = cv2.connectedComponentsWithStats((al > .4).astype(np.uint8)); b = 1 + np.argmax(st[1:, 4]); al *= cv2.dilate((lab == b).astype(np.float32), np.ones((9, 9)))
a[..., 1] = np.minimum(G, np.maximum(B, R) * 1.0 + 4)                                                       # kenardaki yeşil yansımayı al
cv2.imwrite("hayvan/kus_k0.png", np.dstack([np.clip(a, 0, 255), al * 255]).astype(np.uint8))
# kelebek: 450x800 biriminde merkez (225, 400)
y, x = np.mgrid[0:1920, 0:1080].astype(np.float32) / 2.4; X = np.abs(x - 225); Y = y - 400; im = np.zeros((1920, 1080, 3), np.float32); A = np.zeros((1920, 1080), np.float32)
def el(cx, cy, rx, ry, d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); u, v = X - cx, Y - cy; return np.sqrt(((u * c + v * s) / rx) ** 2 + ((-u * s + v * c) / ry) ** 2)
def koy(m, renk): global im, A; m = np.clip(m, 0, 1); im = im * (1 - m[..., None]) + renk * m[..., None]; A = np.maximum(A, m)
k = lambda d, r, s=.9: np.clip((1 - d) * r * s, 0, 1)
for cx, cy, rx, ry, d, ic, dis in ((62, 52, 58, 44, 38, (120, 205, 255), (60, 130, 245)), (82, -46, 86, 58, -38, (90, 190, 255), (45, 105, 240))):   # alt ve üst kanat
    e = el(cx, cy, rx, ry, d); koy(k(e, rx), np.float32([52, 58, 108])); e2 = el(cx, cy, rx * .87, ry * .84, d); g = np.clip(e2, 0, 1)[..., None] ** 1.6
    koy(k(e2, rx * .4), np.float32(ic) * (1 - g) + np.float32(dis) * g); koy(np.exp(-el(cx - rx * .15, cy - ry * .4, rx * .5, ry * .22, d) ** 2 * 2) * .45 * (e2 < 1), np.float32([215, 240, 255]))
for cx, cy, r in ((118, -78, 13), (132, -48, 9), (90, -95, 7), (92, 72, 10), (72, 86, 6)): koy(k(el(cx, cy, r, r, 0), r) * .95, np.float32([235, 248, 255]))
for cx, cy, r in ((70, -40, 17), (56, 50, 13)): koy(k(el(cx, cy, r, r, 0), r), np.float32([150, 110, 240])); koy(k(el(cx - 4, cy - 5, r * .4, r * .35, 0), r * .4) * .8, np.float32([240, 225, 255]))
for q in np.linspace(0, 1, 40): koy(k(el(6 + 26 * q ** 1.4, -78 - 44 * q, 2.6, 2.6, 0), 3), np.float32([52, 62, 100]))                                   # duyarga
koy(k(el(33, -124, 6.5, 6.5, 0), 6), np.float32([80, 140, 250]))
e = el(0, 22, 15, 62, 0); koy(k(e, 15), (np.float32([90, 125, 185]) - np.clip(e, 0, 1)[..., None] * np.float32([35, 45, 60])) * (1 - .14 * (np.sin(y * .42) > .3)[..., None]))
e = el(0, -52, 31, 29, 0); koy(k(e, 30), np.float32([130, 185, 238]) + (np.clip(-Y / 90, 0, 1)[..., None] - np.clip(e, 0, 1)[..., None] ** 3) * np.float32([22, 25, 14]))
koy(np.exp(-el(20, -43, 7, 5, 0) ** 2) * .55, np.float32([135, 130, 250]))
koy(k(el(11.5, -55, 6.8, 8.6, 0), 7), np.float32([38, 32, 45])); koy(k(np.sqrt(((x - 225 - 13.5 * np.sign(x - 225)) / 2.6) ** 2 + ((Y + 58) / 2.9) ** 2), 2.6), np.float32([255, 255, 255]))
m = (np.abs(np.sqrt(X ** 2 + (Y + 46) ** 2) - 7.5) < 1.5) & (Y > -43); koy(cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8), np.float32([45, 45, 95]))
cv2.imwrite("hayvan/kelebek_k0.png", np.dstack([np.clip(im, 0, 255), A * 255]).astype(np.uint8))
# renkli kelebekler: kelebek2 (pembe), 3 (mavi), 4 (sarı), 5 (mor); gövde ve yüz aynı kalır
k0 = cv2.imread("hayvan/kelebek_k0.png", -1); govde = (np.minimum(el(0, -52, 30.5, 28.5, 0), el(0, 22, 17, 64, 0)) < 1) | (Y < -84) & (X < 36)
for i, (ton, doy, par) in enumerate(((-18, 1.0, 1.0), (96, .85, 1.0), (16, 1.0, 1.05), (128, .7, 1.0)), 2):
    h = cv2.cvtColor(k0[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32); w = (h[..., 1] > 60) & ~govde
    h[..., 0] = np.where(w, (h[..., 0] + ton) % 180, h[..., 0]); h[..., 1] = np.where(w, h[..., 1] * doy, h[..., 1]); h[..., 2] = np.where(w, np.minimum(255, h[..., 2] * par), h[..., 2])
    cv2.imwrite(f"hayvan/kelebek{i}_k0.png", np.dstack([cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR), k0[..., 3]]))
