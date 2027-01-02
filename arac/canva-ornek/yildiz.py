# Parlak, kabarık yıldız katmanı üretir: hayvan/yildiz_k0.png  (python yildiz.py). Gece sahnesinde kur.json'da "isik":1 ile kullan.
import cv2, numpy as np
W, H = 1080, 1920; m = np.zeros((H, W), np.uint8); cx, cy = W / 2, 960
p = [(cx + r * np.sin(i * np.pi / 5), cy - r * np.cos(i * np.pi / 5)) for i in range(10) for r in [300 if i % 2 == 0 else 165]]
cv2.fillPoly(m, [np.int32(p)], 255, cv2.LINE_AA)
b = cv2.GaussianBlur(m, (0, 0), 34).astype(np.float32) / 255; al = np.clip((b - .42) * 34, 0, 1)                                    # köşeler yuvarlanır
d = cv2.distanceTransform((al > .5).astype(np.uint8), cv2.DIST_L2, 5); h = cv2.GaussianBlur(np.sqrt(np.clip(d / 120, 0, 1)), (0, 0), 14)
gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=5); isik = np.clip((gx * .5 + gy * .85) * 4, -1, 1)[..., None]  # üst sol ışık
im = np.float32([70, 205, 255]) + isik * np.float32([60, 42, 8]) + h[..., None] * np.float32([25, 18, 0])
y, x = np.mgrid[0:H, 0:W].astype(np.float32); im += (np.exp(-(((x - cx + 62) / 46) ** 2 + ((y - cy + 92) / 26) ** 2)) * 120)[..., None]
hale = np.exp(-(np.hypot(x - cx, y - cy) / 330) ** 2) * .42; a = al + (1 - al) * hale; c = (im * al[..., None] + np.float32([150, 235, 255]) * ((1 - al) * hale)[..., None]) / np.maximum(a, 1e-3)[..., None]
cv2.imwrite("hayvan/yildiz_k0.png", np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8))
