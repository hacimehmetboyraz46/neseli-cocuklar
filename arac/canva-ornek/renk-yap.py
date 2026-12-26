# "Renkler Şarkısı" klibi. python renk-yap.py -> renk-kur.json, renk.json, bolum, ağız sesi. Söz zamanları: arac/sarki/renk-sozler.json
import json, os, numpy as np, soundfile as sf
D = os.path.expanduser("~/nv-cikti/renk/"); os.makedirs(D, exist_ok=True); W = json.load(open("../sarki/renk-sozler.json")); AY = json.load(open("../sarki/renk-ayar.json")); B, P0, T = AY["vurus"], AY["ilk"], AY["sure"]
TMP = 2 * np.pi / (2 * B); P, F, I = "pamuk", "fistik", "ikisi"
k = lambda s, i=0, **a: {"kaynak": s, "i": i, "sure": B, **a}; s = lambda arka, *c, **a: {"arka": arka, "karakter": list(c), **a}; IK = {"salla": .06, "boy": 450, "faz": 0}
SH = {"araba": s("sahne/s2", k("sahne/s2", salla=.02, ses=0, don=[], yukseklik=18), ic=1),
 "portakal": s("turuncu/t6", k("turuncu/t6", salla=.02, ses=0, yukseklik=18), enaz=1.06, kelebek=[.3, .24]),
 "kusak": s("turuncu/t1", k("turuncu/t1", 0, salla=.05, boy=390, faz=0), k("turuncu/t1", 1, salla=.05, boy=390, faz=0), gokkusagi=[225, 300, 235, 78], kelebek=[.6, .08]),
 "alkis": s("el-yikama/e4", k("el-yikama/e11", don=[{"m": [105, 565], "r": 75, "mil": [150, 680], "aci": 6.5, "hiz": 2 * np.pi / B}, {"m": [358, 550], "r": 75, "mil": [320, 670], "aci": -6.5, "hiz": 2 * np.pi / B}], salla=.035, yukseklik=22), enaz=1.08, kelebek=[.3, .06]),
 "gok": s("turuncu/sunset", k("turuncu/sunset", 0, salla=.05, faz=0, yukseklik=20), k("turuncu/sunset", 1, salla=.05, faz=0, yukseklik=20), gunduz=1, gok=372, kelebek=[.55, .2]),
 "yaprak": s("turuncu/t4", k("turuncu/t4", 0, salla=.04), k("turuncu/t4", 1, salla=.01, don=[], ses=0), kelebek=[.35, .14]),
 "son": s("el-yikama/e1", k("el-yikama/e13", 0, **IK), k("el-yikama/e13", 1, **IK), gokkusagi=[225, 330, 250, 82], kelebek=[.2, .1])}
L = [("araba", P, {P: .6}, "Kırmızı, kırmızı,|kırmızı araba!"), ("portakal", F, {F: .6}, "Turuncu, turuncu,|turuncu portakal!"), ("kusak", I, {P: 1, F: 1}, "Renkler, renkler,|güzel renkler,"), ("alkis", P, {P: 1}, "Haydi, birlikte|söyleyelim!"),
 ("gok", I, {P: .7, F: .7}, "Mavi, mavi,|masmavi gökyüzü!"), ("yaprak", P, {P: .5}, "Yeşil, yeşil,|yemyeşil yapraklar!"), ("kusak", I, {P: 1, F: 1}, "Renkler, renkler,|güzel renkler,"), ("son", I, {P: 1, F: 1}, "Haydi, birlikte|söyleyelim!")]
vur = lambda t: P0 + B * round((t - P0) / B); KM = {4: ([1.12, 1.0], [[.5, .3], [.5, .4]]), 6: ([1.25, 1.35], [[.5, .42], [.5, .42]])}; bas, i = [], 0; sah, cap, sat = [], [], {}
for _, _, _, y in L:
    a, b = (len(q.split()) for q in y.split("|")); bas.append((W[i][1], W[i + a][1])); i += a + b
assert i == len(W), (i, len(W))
for n, (r, _, z, y) in enumerate(L):
    son = vur(bas[n + 1][0]) if n + 1 < len(L) else T; zm, mk = KM.get(n, [([1.0, 1.1], [[.5, .5], [.5, .53]]), ([1.1, 1.0], [[.5, .5], [.5, .5]])][n % 2])
    sah.append({"resim": f"renk/{r}.png", "bitis": round(son, 3), "zoom": zm, "merkez": mk}); a, b = y.split("|")
    cap += [[max(.1, bas[n][0]), bas[n][1], a], [bas[n][1], bas[n + 1][0] if n + 1 < len(L) else AY["son"], b]]; sat[str(n)] = {"zipla": z, "tempo": TMP}
sat[str(len(L) - 1)]["bit"] = AY["son"] - bas[-1][0]
yaz = lambda p, d: json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
yaz("renk-kur.json", {"satir": sat, "sahneler": {"renk/" + a: v for a, v in SH.items()}})
yaz("renk.json", {"fontlar": ["fonts/b-latin.ttf", "fonts/b-latin-ext.ttf"], "ses": D + "ses.wav", "ses_bas": 0, "sahneler": sah, "altyazi": cap})
yaz("../../bolumler/renk.json", {"ad": "renk", "tur": "sarki", "baslik": "Renkler Şarkısı", "satirlar": [{"kim": q, "metin": y.replace("|", " ")} for _, q, _, y in L]})
sr = 24000; e = np.zeros(int(sr * T)); t = np.arange(len(e)) / sr       # ağız: hece hece açılıp kapanır (canli.py 0,8 sn kaydırır)
for w, a, b in W:
    a = max(a, b - 1.2); h = max(1, sum(c in "aeıioöuü" for c in w.lower())); q = (t >= a) & (t < b); e[q] = np.abs(np.sin(np.pi * (t[q] - a) / (b - a) * h)) ** .7
sf.write(D + "agiz.wav", (e * np.sin(2 * np.pi * 400 * t) * .6)[int(.8 * sr):], sr, subtype="PCM_16")
