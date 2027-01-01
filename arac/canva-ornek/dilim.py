# Portakal dilimi katmanı üretir: hayvan/dilim_k0.png  (python dilim.py)
import cv2, numpy as np
K = 2.4; S = 2; W, H = 1080 * S, 1920 * S; y, x = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy, R = W / 2, 900. * S, 330. * S
dx, dy = (x - cx) / R, (y - cy) / (R * .97); r = np.hypot(dx, dy); a = np.arctan2(dy, dx); rs = np.random.RandomState(4)
def gur(s, sy=None): return cv2.GaussianBlur(rs.randn(H // 2, W // 2).astype(np.float32), (0, 0), s, sigmaY=sy or s)
def nrm(g): g = cv2.resize(g, (W, H)); return g / g.std()
n1, n2 = nrm(gur(3)), nrm(gur(22)); N = 9; u = (a + .2 + .02 * n2) * N / (2 * np.pi); f = np.abs(u - np.round(u)) * 2 * np.pi / N * r   # dilim aralarına uzaklık
yum = lambda v, w: np.clip(v / w + .5, 0, 1)[..., None]
et = np.float32([22, 140, 255]) * (1 - .25 * r[..., None]) + np.float32([40, 60, 0]) * (1 - r[..., None])
ps = cv2.GaussianBlur(np.tile(rs.randn(1400, 700).astype(np.float32), (3, 1)), (0, 0), 20, sigmaY=5)[1400:2800]; ps /= ps.std()                                    # ışınsal etli doku (açı x yarıçap)
lif = cv2.remap(ps, np.clip(r, 0, 1) * 690, (a + np.pi) / (2 * np.pi) * 1399, cv2.INTER_LINEAR)
et = et + lif[..., None] * np.float32([8, 16, 6]) + np.clip(lif - 1.1, 0, 2)[..., None] * np.float32([45, 50, 25])
zar = np.float32([150, 215, 255]); im = et * yum(f - .028, .02) + zar * (1 - yum(f - .028, .02))
im = im * yum(r - .09, .03) + zar * (1 - yum(r - .09, .03)); im = im * yum(.86 + .008 * n2 - r, .025) + np.float32([196, 236, 255]) * (1 - yum(.86 + .008 * n2 - r, .025))
kb = np.float32([20, 135, 250]) * (1 + .035 * n1[..., None]); im = im * yum(.935 - r, .02) + kb * (1 - yum(.935 - r, .02))
im *= (1.04 - .16 * np.clip(dx * .6 + dy * .8, -1, 1))[..., None]                                                                    # ışık sol üstten
im += (np.exp(-((dx + .38) ** 2 / .07 + (dy + .45) ** 2 / .03)) * 42)[..., None]
al = np.clip((1 - r) * R / 3, 0, 1) * 255
o = cv2.resize(np.dstack([np.clip(im, 0, 255), al]).astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_AREA); cv2.imwrite("hayvan/dilim_k0.png", o)
