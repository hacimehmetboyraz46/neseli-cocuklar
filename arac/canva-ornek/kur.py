# Hazır katmanlardan yeni sahne kurar (resim hakkı gerektirmez): karakteri ölçekler, kaydırır, aynalar; koordinatlarını da çevirir.
# Kullanım: python kur.py kur.json hareket.json   -> <ad>_k*.png, <ad>_arka.jpg, (varsa) <ad>_on.png ve hareket.json
# kur.json: {"satir":{...}, "sahneler":{"x/a":{"arka":"turuncu/pk","on":"x/onu.png","karakter":[{"kaynak":"sahne/s3","i":0,"olcek":.7,"dx":0,"dy":0,"ayna":1, ...üstüne yazılacak ayarlar}], ...sahne ayarları}}}
# Yeni x = olcek*x + dx (aynada olcek*(450-x) + dx), yeni y = olcek*y + dy; birim 450x800.
import glob, json, os, shutil, sys, cv2, numpy as np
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
        for d in c.get("don", []): d["m"] = P(*d["m"]); d["mil"] = P(*d["mil"]); d["r"] *= o; d["aci"] *= -1 if ay else 1
        if k.get("goz_kapali"):                 # gözleri kapat: gözü çevredeki tüyle doldur, kirpik çizgisi çek
            p = f"{ad}_k{n}.png"; q = cv2.imread(p, -1); al = q[..., 3].copy(); r = q[..., :3].copy()
            for x, yy, rx, ry in c["goz"]:
                X, Y, RX, RY = (v * K for v in (x, yy, rx, ry)); m = np.zeros(al.shape, np.uint8); cv2.ellipse(m, (int(X), int(Y)), (int(RX * 1.28), int(RY * 1.42)), 0, 0, 360, 255, -1)
                d = cv2.inpaint(cv2.resize(r, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), cv2.resize(m, None, fx=.25, fy=.25), 5, cv2.INPAINT_TELEA); d = cv2.resize(cv2.GaussianBlur(d, (0, 0), 3), (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32)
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
json.dump(cik, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
