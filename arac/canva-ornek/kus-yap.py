# "Mavi Kuş" klibi. python kus-yap.py -> kus-kur.json, kus.json, bolum, ağız sesi. Söz zamanları: arac/sarki/kus-sozler.json
import json, os, numpy as np, soundfile as sf
D = os.path.expanduser("~/nv-cikti/kus/"); os.makedirs(D, exist_ok=True); W = json.load(open("../sarki/kus-sozler.json")); AY = json.load(open("../sarki/kus-ayar.json")); B, P0, T = AY["vurus"], AY["ilk"], AY["sure"]
TMP = 2 * np.pi / (2 * B); P, F, I = "pamuk", "fistik", "ikisi"
k = lambda s, i=0, **a: {"kaynak": s, "i": i, "sure": B, **a}; s = lambda arka, *c, **a: {"arka": arka, "karakter": list(c), **a}; IK = {"salla": .06, "boy": 450, "faz": 0}
KA = [.3, np.pi / B]          # kanat: iki vuruşta bir çırpış
kus = lambda o, x, y, uc: k("hayvan/kus", olcek=o, dx=round(x - 225 * o, 1), dy=round(y - 400 * o, 1), uc=uc, salla=.05)
kel = lambda n, o, x, y, uc: k("hayvan/kelebek" + ("" if n == 1 else str(n)), olcek=o, dx=round(x - 225 * o, 1), dy=round(y - 400 * o, 1), uc=uc, faz=n * 1.3)
GOK = lambda *c, **a: s("turuncu/sunset", k("turuncu/sunset", 0, salla=.05, faz=0, yukseklik=20), k("turuncu/sunset", 1, salla=.05, faz=0, yukseklik=20), *c, gunduz=1, gok=372, ic=1, **a)
SH = {"mavi": GOK(kus(.62, 225, 185, [-380, 60, 0, 0, .7])),
 "kanat": s("el-yikama/e4", k("el-yikama/e11", don=[{"m": [105, 565], "r": 75, "mil": [150, 680], "aci": 6.5, "hiz": 2 * np.pi / B}, {"m": [358, 550], "r": 75, "mil": [320, 670], "aci": -6.5, "hiz": 2 * np.pi / B}], salla=.035, yukseklik=22), kus(.32, 365, 130, [230, -80, 0, 0, .8]), enaz=1.08, ic=1),
 "uc": GOK(kus(.5, 250, 130, [-420, 150, 0, 0, 2.8]), gokkusagi=[225, 300, 235, 78]),
 "gel": s("turuncu/t1", k("sahne/s3", olcek=.9, dx=45, dy=90, salla=.03), kel(1, .4, 95, 165, [-250, 60, 0, 0, 1.2]), kel(5, .4, 255, 115, [300, -80, 0, 0, 1.8]), ic=1, kenar=1),
 "cicek": s("el-yikama/e1", kel(2, .5, 120, 330, [-260, -200, 0, 0, 1.4, .7]), kel(3, .5, 330, 250, [300, -200, 0, 0, 1.8, .7]), kel(4, .5, 235, 470, [60, 420, 0, 0, 2.2, .7]), ic=1),
 "uc2": GOK(kus(.44, 200, 190, [420, 40, 0, 0, 2.4]), kel(1, .28, 370, 120, [300, -80, 0, 0, 1.6]), kel(4, .28, 80, 90, [-250, -60, 0, 0, 2.0])),
 "son": s("turuncu/t1", k("el-yikama/e13", 0, dy=40, **IK), k("el-yikama/e13", 1, dy=40, **IK), kus(.34, 238, 100, [-380, 40, 0, 0, 1.0]), kel(5, .3, 385, 115, [220, -60, 0, 0, 1.3]), ic=1)}
L = [("mavi", I, {P: .6, F: .6}, "Mavi kuş, mavi kuş,|cik cik cik!"), ("kanat", P, {P: .8}, "Kanat çırp, kanat çırp,|pır pır pır!"), ("uc", I, {P: 1, F: 1}, "Uç, uç, mavi kuş,|gökyüzünde uç!"),
 ("gel", F, {F: .7}, "Kelebek, kelebek,|gel, gel, gel!"), ("cicek", I, {}, "Çiçekler|seni bekler!"), ("uc2", I, {P: 1, F: 1}, "Uç, uç, uç,|mavi kuş,"), ("son", I, {P: 1, F: 1}, "Gökyüzünde|uç!")]
vur = lambda t: P0 + B * round((t - P0) / B); KM = {6: ([1.0, 1.0], [[.5, .4], [.5, .4]]), 0: ([1.03, 1.08], [[.5, .4], [.5, .4]]), 2: ([1.03, 1.03], [[.5, .4], [.5, .4]]), 5: ([1.03, 1.03], [[.5, .4], [.5, .4]])}; bas, i = [], 0; sah, cap, sat = [], [], {}
for _, _, _, y in L:
    a, b = (len(q.split()) for q in y.split("|")); bas.append((W[i][1], W[i + a][1])); i += a + b
assert i == len(W), (i, len(W))
for n, (r, _, z, y) in enumerate(L):
    son = vur(bas[n + 1][0]) if n + 1 < len(L) else T; zm, mk = KM.get(n, [([1.0, 1.1], [[.5, .5], [.5, .53]]), ([1.1, 1.0], [[.5, .5], [.5, .5]])][n % 2])
    sah.append({"resim": f"kus/{r}.png", "bitis": round(son, 3), "zoom": zm, "merkez": mk}); a, b = y.split("|")
    cap += [[max(.1, bas[n][0]), bas[n][1], a], [bas[n][1], bas[n + 1][0] if n + 1 < len(L) else AY["son"], b]]; sat[str(n)] = {"zipla": z, "tempo": TMP}
sat[str(len(L) - 1)]["bit"] = AY["son"] - bas[-1][0]
yaz = lambda p, d: json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
yaz("kus-kur.json", {"satir": sat, "sahneler": {"kus/" + a: v for a, v in SH.items()}})
yaz("kus.json", {"fontlar": ["fonts/b-latin.ttf", "fonts/b-latin-ext.ttf"], "ses": D + "ses.wav", "ses_bas": 0, "sahneler": sah, "altyazi": cap})
yaz("../../bolumler/kus.json", {"ad": "kus", "tur": "sarki", "baslik": "Mavi Kuş", "satirlar": [{"kim": q, "metin": y.replace("|", " ")} for _, q, _, y in L]})
sr = 24000; e = np.zeros(int(sr * T)); t = np.arange(len(e)) / sr       # ağız: hece hece açılıp kapanır (canli.py 0,8 sn kaydırır)
for w, a, b in W:
    a = max(a, b - 1.2); h = max(1, sum(c in "aeıioöuü" for c in w.lower())); q = (t >= a) & (t < b); e[q] = np.abs(np.sin(np.pi * (t[q] - a) / (b - a) * h)) ** .7
sf.write(D + "agiz.wav", (e * np.sin(2 * np.pi * 400 * t) * .6)[int(.8 * sr):], sr, subtype="PCM_16")
