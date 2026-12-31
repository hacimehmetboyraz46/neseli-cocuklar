# "Günaydın" klibi. python gunaydin-yap.py -> gunaydin-kur.json, gunaydin.json, bolum, ağız sesi. Söz zamanları: arac/sarki/gunaydin-sozler.json
import json, os, numpy as np, soundfile as sf
D = os.path.expanduser("~/nv-cikti/gunaydin/"); os.makedirs(D, exist_ok=True); W = json.load(open("../sarki/gunaydin-sozler.json")); AY = json.load(open("../sarki/gunaydin-ayar.json")); B, P0, T = AY["vurus"], AY["ilk"], AY["sure"]
TMP = 2 * np.pi / (2 * B); P, F, I = "pamuk", "fistik", "ikisi"
k = lambda s, i=0, **a: {"kaynak": s, "i": i, "sure": B, **a}; s = lambda arka, *c, **a: {"arka": arka, "karakter": list(c), **a}; IK = {"salla": .06, "boy": 450, "faz": 0}
e = "el-yikama/"; EL = {"don": [{"m": [105, 565], "r": 75, "mil": [150, 680], "aci": 6.5, "hiz": 2 * np.pi / B}, {"m": [358, 550], "r": 75, "mil": [320, 670], "aci": -6.5, "hiz": 2 * np.pi / B}], "salla": .035, "yukseklik": 22}
SH = {"dogdu": s("turuncu/sunset", k("turuncu/sunset", 0, salla=.05, faz=0, yukseklik=20), k("turuncu/sunset", 1, salla=.05, faz=0, yukseklik=20), gunduz=1, gok=372, kelebek=[.55, .2]),
 "sabah": s(e + "e6", k(e + "e6", salla=.03, yukseklik=18), kelebek=[.25, .12]),
 "gul": s(e + "e4", k(e + "e11", **EL), enaz=1.08, kelebek=[.3, .06]),
 "yika": s(e + "e9", k(e + "e9", salla=.03), baloncuk=14, ic=1),
 "sofra": s(e + "e12", k(e + "e12", salla=.02), ic=1),
 "son": s(e + "e13", k(e + "e13", 0, **IK), k(e + "e13", 1, **IK), ic=1)}
L = [("dogdu", I, {P: .7, F: .7}, "Günaydın, günaydın,|güneş doğdu!"), ("sabah", F, {F: .6}, "Günaydın, günaydın,|sabah oldu!"), ("gul", P, {P: .8}, "Gülümse, gülümse,|haydi, gülümse!"),
 ("yika", F, {}, "Elini|yıka, yıka!"), ("sofra", I, {}, "Kahvaltı hazır,|sofraya koş!"), ("son", I, {P: 1, F: 1}, "Gülümse, gülümse,|haydi, haydi!")]
vur = lambda t: P0 + B * round((t - P0) / B); KM = {}; bas, i = [], 0; sah, cap, sat = [], [], {}
for _, _, _, y in L:
    a, b = (len(q.split()) for q in y.split("|")); bas.append((W[i][1], W[i + a][1])); i += a + b
assert i == len(W), (i, len(W))
for n, (r, _, z, y) in enumerate(L):
    son = vur(bas[n + 1][0]) if n + 1 < len(L) else T; zm, mk = KM.get(n, [([1.0, 1.1], [[.5, .5], [.5, .53]]), ([1.1, 1.0], [[.5, .5], [.5, .5]])][n % 2])
    sah.append({"resim": f"gunaydin/{r}.png", "bitis": round(son, 3), "zoom": zm, "merkez": mk}); a, b = y.split("|")
    cap += [[max(.1, bas[n][0]), bas[n][1], a], [bas[n][1], bas[n + 1][0] if n + 1 < len(L) else AY["son"], b]]; sat[str(n)] = {"zipla": z, "tempo": TMP}
sat[str(len(L) - 1)]["bit"] = AY["son"] - bas[-1][0]
yaz = lambda p, d: json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
yaz("gunaydin-kur.json", {"satir": sat, "sahneler": {"gunaydin/" + a: v for a, v in SH.items()}})
yaz("gunaydin.json", {"fontlar": ["fonts/b-latin.ttf", "fonts/b-latin-ext.ttf"], "ses": D + "ses.wav", "ses_bas": 0, "sahneler": sah, "altyazi": cap})
yaz("../../bolumler/gunaydin.json", {"ad": "gunaydin", "tur": "sarki", "baslik": "Günaydın", "satirlar": [{"kim": q, "metin": y.replace("|", " ")} for _, q, _, y in L]})
sr = 24000; e = np.zeros(int(sr * T)); t = np.arange(len(e)) / sr       # ağız: hece hece açılıp kapanır (canli.py 0,8 sn kaydırır)
for w, a, b in W:
    a = max(a, b - 1.2); h = max(1, sum(c in "aeıioöuü" for c in w.lower())); q = (t >= a) & (t < b); e[q] = np.abs(np.sin(np.pi * (t[q] - a) / (b - a) * h)) ** .7
sf.write(D + "agiz.wav", (e * np.sin(2 * np.pi * 400 * t) * .6)[int(.8 * sr):], sr, subtype="PCM_16")
