# Hazır katmanlardan yeni sahne kurar (resim hakkı gerektirmez): karakteri ölçekler, kaydırır, aynalar; koordinatlarını da çevirir.
# Kullanım: python kur.py kur.json hareket.json   -> <ad>_k*.png, <ad>_arka.jpg, (varsa) <ad>_on.png ve hareket.json
# kur.json: {"satir":{...}, "sahneler":{"x/a":{"arka":"turuncu/pk","on":"x/onu.png","karakter":[{"kaynak":"sahne/s3","i":0,"olcek":.7,"dx":0,"dy":0,"ayna":1, ...üstüne yazılacak ayarlar}], ...sahne ayarları}}}
# Yeni x = olcek*x + dx (aynada olcek*(450-x) + dx), yeni y = olcek*y + dy; birim 450x800.
import glob, json, math, os, shutil, sys, cv2, numpy as np
K = 2.4; T = {}
for p in glob.glob("*-hareket.json"):
    if p != sys.argv[2]: T.update(json.load(open(p))["sahneler"])
kur = json.load(open(sys.argv[1])); cik = {"sahneler": {}, "satir": kur.get("satir", {})}
for ad, s in kur["sahneler"].items():
    y = {a: b for a, b in s.items() if a not in ("arka", "on", "karakter")}; y["karakter"] = []
    shutil.copy(s["arka"] + "_arka.jpg", ad + "_arka.jpg")
    if "on" in s: shutil.copy(s["on"], ad + "_on.png"); y["on"] = 1
    for n, k in enumerate(s["karakter"]):
        c = json.loads(json.dumps(T[k["kaynak"]]["karakter"][k.get("i", 0)])); o, dx, dy, ay = k.get("olcek", 1), k.get("dx", 0), k.get("dy", 0), k.get("ayna", 0)
        P = lambda x, y: [o * (450 - x if ay else x) + dx, o * y + dy]
        M = np.float32([[-o if ay else o, 0, (450 * o if ay else 0) * K + dx * K], [0, o, dy * K]])
        im = cv2.imread(f"{k['kaynak']}_k{k.get('i', 0)}.png", -1).astype(np.float32)
        for a, b, x1, y1 in k.get("sil", []): im[int(b*K):int(y1*K), int(a*K):int(x1*K), 3] = 0      # komşu karakterden kalan artık (kaynak koordinatı)
        im[..., :3] *= im[..., 3:] / 255
        im = cv2.warpAffine(im, M, (1080, 1920), flags=cv2.INTER_AREA if o < 1 else cv2.INTER_CUBIC); im[..., :3] /= np.maximum(im[..., 3:], 1) / 255
        cv2.imwrite(f"{ad}_k{n}.png", np.clip(im, 0, 255).astype(np.uint8))
        c["ayak"] = P(*c["ayak"]); c["boy"] *= o; c.pop("bolge", 0); c.pop("yama", 0)
        for g in ("golge", "yukseklik"):
            if g in c: c[g] *= o
        if "agiz" in c: c["agiz"] = P(*c["agiz"][:2]) + [v * o for v in c["agiz"][2:]]
        c["goz"] = [P(*g[:2]) + [v * o for v in g[2:]] for g in c.get("goz", [])]
        if "kanat" in c: c["kanat"] = [P(c["kanat"][0], 0)[0], c["kanat"][1], c["kanat"][2] * o]
        for d in c.get("don", []): d["m"] = P(*d["m"]); d["mil"] = P(*d["mil"]); d["r"] *= o; d["aci"] *= -1 if ay else 1
        if k.get("goz_kapali"):                 # gözleri kapat (1; 1.2 gibi bir sayı ya da göz başına [1.2, 1] silinen alanı büyütür): gözü çevredeki tüyle doldur, kirpik çizgisi çek
            p = f"{ad}_k{n}.png"; q = cv2.imread(p, -1); al = q[..., 3].copy(); r = q[..., :3].copy()
            for gi, (x, yy, rx, ry) in enumerate(c["goz"]):
                gk = k["goz_kapali"]; gk = gk[gi] if isinstance(gk, list) else gk
                X, Y, RX, RY = (v * K for v in (x, yy, rx, ry)); m = np.zeros(al.shape, np.uint8); cv2.ellipse(m, (int(X), int(Y)), (int(RX * 1.28 * gk), int(RY * 1.42 * gk)), 0, 0, 360, 255, -1)
                mm = m | (((al < 235) & (cv2.dilate(m, np.ones((81, 81), np.uint8)) > 0)) * np.uint8(255))      # saydam kenarın koyu rengi göze sızmasın
                d = cv2.inpaint(cv2.resize(r, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (cv2.resize(mm, None, fx=.25, fy=.25) > 0).astype(np.uint8), 5, cv2.INPAINT_TELEA); d = cv2.resize(cv2.GaussianBlur(d, (0, 0), 3), (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32)
                g = np.random.RandomState(1).randn(1920, 1080).astype(np.float32); d += (cv2.GaussianBlur(g, (0, 0), 1.6, sigmaY=4) * 14)[..., None]
                a = cv2.GaussianBlur(m, (0, 0), 4 * k.get("olcek", 1) + 1)[..., None].astype(np.float32) / 255; r = np.clip(r * (1 - a) + d * a, 0, 255).astype(np.uint8)
                cv2.ellipse(r, (int(X), int(Y - RY * .15)), (int(RX * .95), int(RY * .55)), 0, 15, 165, (38, 42, 62), max(3, int(RX * .13)), cv2.LINE_AA)
            cv2.imwrite(p, np.dstack([r, al])); c["goz"] = []
        for a, b in k.items():
            if a in ("kaynak", "i", "olcek", "dx", "dy", "ayna", "sil", "goz_kapali"): continue
            if b is None: c.pop(a, 0)
            else: c[a] = b
        y["karakter"].append(c)
    cik["sahneler"][ad] = y
def gece(ad, s, n):                       # "gece":1 -> gündüz sahnesini geceye çevirir; "ay":[x,y,r], "yildiz": yıldızların inebileceği en alt y, "gunes_sil":[x,y,r]
    def ton(a, k=1.0):
        a = a.astype(np.float32) / 255; g = a.mean(2, keepdims=True); a = g + (a - g) * .62
        return np.clip(a ** 1.25 * np.float32([.98, .62, .46]) * k + np.float32([.055, .025, .015]), 0, 1) * 255
    p = ad + "_arka.jpg"; a = cv2.resize(cv2.imread(p), (1080, 1920), interpolation=cv2.INTER_CUBIC); y, x = np.mgrid[0:1920, 0:1080] / np.float32(K)
    if s.get("gok"):                         # gökyüzünü ufka kadar düz gece rengiyle boya
        h = s["gok"]; m = np.clip((h - y) / 45, 0, 1)[..., None]; u = np.clip(y / h, 0, 1)[..., None]; gk = np.float32([92, 48, 26]) * (1 - u) + np.float32([165, 110, 78]) * u
        a = ton(a) * (1 - m) + gk * m
    else: a = ton(a)
    if "yildiz" in s:
        r = np.random.RandomState(5)
        for _ in range(70):
            X, Y, R = r.rand() * 450, r.rand() ** 1.3 * s["yildiz"], .5 + 1.2 * r.rand() ** 2
            d = (x - X) ** 2 + (y - Y) ** 2; a += (np.exp(-d / (R * R)) * 230 + np.exp(-d / (R * R * 14)) * 40)[..., None] * np.float32([1, .97, .9]) * (.5 + .5 * r.rand())
    if "ay" in s:
        X, Y, R = s["ay"]; d = np.sqrt((x - X) ** 2 + (y - Y) ** 2)
        a += (np.exp(-(d / (R * 2.6)) ** 2) * 105)[..., None] * np.float32([.75, .92, 1]); ic = np.clip((R - d) * 1.6, 0, 1)[..., None]
        yz = np.float32([178, 236, 255]) * (1 - .16 * np.clip((d / R) ** 3, 0, 1))[..., None]
        for q, w, e in ((-.45, -.38, .17), (.52, .42, .13), (.1, -.62, .1), (-.62, .22, .1)): yz -= (np.exp(-(((x - X) / R - q) ** 2 + ((y - Y) / R - w) ** 2) / e ** 2) * 22)[..., None]
        a = a * (1 - ic) + yz * ic; a = np.clip(a, 0, 255).astype(np.uint8); c = lambda u, v: (int((X + u * R) * K), int((Y + v * R) * K)); koy = (70, 105, 150); L = max(3, int(R * .16))
        for u in (-.33, .33): cv2.ellipse(a, c(u, -.08), (int(R * .3), int(R * .2)), 0, 15, 165, koy, L, cv2.LINE_AA)      # uyuyan gözler
        cv2.ellipse(a, c(0, .2), (int(R * .55), int(R * .45)), 0, 25, 155, koy, L, cv2.LINE_AA)
        for u in (-.6, .6): a = np.clip(a.astype(np.float32) + (np.exp(-(((x - X) / R - u) ** 2 + ((y - Y) / R - .2) ** 2) / .025) * 1)[..., None] * np.float32([-40, -45, 0]), 0, 255).astype(np.uint8)
    cv2.imwrite(p, np.clip(a, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    for q in [f"{ad}_k{i}.png" for i in range(n) if not s["karakter"][i].get("isik")] + ([ad + "_on.png"] if "on" in s else []):
        im = cv2.imread(q, -1); im[..., :3] = ton(im[..., :3], 1.22 if "_k" in q else 1).astype(np.uint8); cv2.imwrite(q, im)
def gunduz(ad, s, n):                     # "gunduz":1 -> gün batımı tepesini mavi gökyüzlü gündüze çevirir (gok: ufuk y); bulutlar çizilir
    ton = lambda a, c=(1.3, 1.32, 1.02): np.clip((lambda g: g + (a.astype(np.float32) - g) * .72)(a.astype(np.float32).mean(2, keepdims=True)) * np.float32(c) + 14, 0, 255)
    p = ad + "_arka.jpg"; a = ton(cv2.resize(cv2.imread(p), (1080, 1920), interpolation=cv2.INTER_CUBIC)); y, x = np.mgrid[0:1920, 0:1080] / np.float32(K); h = s["gok"]
    u = np.clip(y / h, 0, 1)[..., None]; g = np.float32([235, 150, 62]) * (1 - u) + np.float32([252, 226, 178]) * u; r = np.random.RandomState(3)
    for X, Y, R in ((95, 120, 30), (330, 85, 36), (235, 235, 24), (400, 270, 26)):
        d = np.full(x.shape, -9, np.float32)                                              # bulut: üst üste daireler, altı düz
        for q, w, e in ((-1.15, .08, .42), (-.55, -.28, .62), (.15, -.5, .72), (.78, -.15, .55), (1.3, .12, .36)): d = np.maximum(d, e - np.sqrt(((x - X) / R - q) ** 2 + ((y - Y) / R - w) ** 2))
        d = np.minimum(d, .45 - (y - Y) / R); b = np.clip(d * 5, 0, 1); b = (b * b * (3 - 2 * b))[..., None] * .95; t = np.clip((y - Y) / R + .5, 0, 1)[..., None]
        g = g * (1 - b) + (np.float32([255, 254, 252]) - t * np.float32([10, 24, 36])) * b
    m = np.clip((h - y) / 30, 0, 1)[..., None]; cv2.imwrite(p, np.clip(a * (1 - m) + g * m, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    for i in range(n): q = f"{ad}_k{i}.png"; im = cv2.imread(q, -1); im[..., :3] = ton(im[..., :3], (1.3, 1.16, 1.14)).astype(np.uint8); cv2.imwrite(q, im)
def yagmurlu(ad, s, n):                   # "yagmur":1 (ya da evin içi için damlasız "bulutlu":1) -> sahneyi serin, bulutlu bir havaya çevirir (damlaları canli.py çizer)
    def ton(a, k): a = a.astype(np.float32); g = a.mean(2, keepdims=True); return np.clip((g + (a - g) * k[0]) * np.float32(k[1]), 0, 255)
    p = ad + "_arka.jpg"; cv2.imwrite(p, ton(cv2.imread(p), (.5, (.92, .78, .70))).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    for i in range(n): q = f"{ad}_k{i}.png"; im = cv2.imread(q, -1); im[..., :3] = ton(im[..., :3], (.78, (.98, .88, .83))).astype(np.uint8); cv2.imwrite(q, im)
def gokkusagi(ad, s):                     # "gokkusagi":[x,y,dış yarıçap,kalınlık] -> karakterlerin arkasına yumuşak gökkuşağı
    p = ad + "_arka.jpg"; a = cv2.resize(cv2.imread(p), (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32); y, x = np.mgrid[0:1920, 0:1080] / np.float32(K); X, Y, R, L = s["gokkusagi"]
    v = (R - np.sqrt((x - X) ** 2 + (y - Y) ** 2)) / L * 6; RN = np.float32([[60, 60, 240], [40, 150, 255], [70, 225, 255], [90, 205, 100], [240, 170, 70], [215, 95, 150], [215, 95, 150]])
    i = np.clip(v, 0, 5.999); j = i.astype(int); f = np.clip((i - j - .82) / .18, 0, 1)[..., None]; c = RN[j] * (1 - f) + RN[j + 1] * f
    al = (np.clip(v * 2, 0, 1) * np.clip((6 - v) * 2, 0, 1) * np.clip((Y + 40 - y) / 110, 0, 1) * .8)[..., None]
    cv2.imwrite(p, np.clip(a * (1 - al) + (c * .9 + 25) * al, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
for ad, s in kur["sahneler"].items():
    if s.get("gunduz"): gunduz(ad, s, sum(not k["kaynak"].startswith("hayvan") for k in s["karakter"]))   # uçan hayvanlar listede sonda olmalı
    if s.get("yagmur") or s.get("bulutlu"): yagmurlu(ad, s, len(s["karakter"]))
    if "gokkusagi" in s: gokkusagi(ad, s)
    if s.get("gece"): gece(ad, s, len(s["karakter"]))
json.dump(cik, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
