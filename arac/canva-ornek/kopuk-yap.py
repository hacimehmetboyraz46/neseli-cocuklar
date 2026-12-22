# "Köpük Köpük" el yıkama şarkısı klibi. python kopuk-yap.py -> kopuk-kur.json, kopuk.json, bolum, ağız sesi. Söz zamanları: arac/sarki/kopuk-sozler.json
import json, os, sys, numpy as np, soundfile as sf
D = os.path.expanduser("~/nv-cikti/kopuk/"); W = json.load(open("../sarki/kopuk-sozler.json")); AY = json.load(open("../sarki/kopuk-ayar.json"))
B, P0, T, BAS = AY["vurus"], AY["ilk"], AY["sure"], AY["satir"]      # satir: 12 dizenin başlangıç saniyesi
TMP = 2 * np.pi / (2 * B); P, F, I = "pamuk", "fistik", "ikisi"; E = "el-yikama/"
k = lambda e, i=0, **a: {"kaynak": E + e, "i": i, "sure": B, **a}
s = lambda e, *c, **a: {"arka": E + e, "karakter": list(c), **a}
IK = {"salla": .06, "boy": 450, "faz": 0}
SH = {"a": s("e5", k("e5", salla=.03, sure=B * 2), enaz=1.1, kelebek=[.8, .1]), "b": s("e6", k("e6", salla=.05, yukseklik=26), enaz=1.05, kelebek=[.25, .1]),
 "c": s("e9", k("e9", salla=.045, sure=B * 2, yukseklik=16), enaz=1.06, ic=1, baloncuk=14), "d": s("e8", k("e8", salla=.03), ic=1, baloncuk=8),
 "e": s("e7", k("e7", salla=.025), ic=1, baloncuk=4), "f": s("e11", k("e11", salla=.035, yukseklik=22), enaz=1.1, ic=1, baloncuk=6),
 "g": s("e10", k("e10", 0, salla=.05, boy=430, faz=0), k("e10", 1, salla=.05, faz=0), ic=1, baloncuk=3), "h": s("e12", k("e12", salla=.035), ic=1),
 "j": s("e11", k("e9", ayna=1, salla=.045, sure=B * 2, yukseklik=16), enaz=1.1, ic=1, baloncuk=16),
 "i": s("e13", k("e13", 0, **IK), k("e13", 1, **IK), ic=1)}
L = [("a", P, {P: .5}, ["Ellerimiz çamur oldu,"]), ("b", F, {F: 1}, ["Haydi, suya koşalım!"]), ("c", F, {F: .8}, ["Köpük köpük, yıka yıka,"]), ("d", I, {}, ["Ellerini yıka yıka!"]),
 ("e", I, {}, ["Sular akar şırıl şırıl,"]), ("f", P, {P: 1}, ["Eller olur pırıl pırıl!"]), ("g", I, {P: .7, F: .7}, ["Havluyla kurulayalım,"]), ("h", I, {}, ["Şimdi yemek yiyelim!"]),
 ("j", F, {F: .8}, ["Köpük köpük, yıka yıka,"]), ("d", I, {}, ["Ellerini yıka yıka!"]), ("e", I, {}, ["Sular akar şırıl şırıl,"]), ("i", I, {P: 1, F: 1}, ["Eller olur pırıl pırıl!"])]
vur = lambda t: P0 + B * round((t - P0) / B)
Z = [([1.0, 1.1], [[.5, .5], [.5, .53]]), ([1.1, 1.0], [[.5, .5], [.5, .5]])]; sah, cap, sat = [], [], {}
OZ = {9: ([1.32, 1.4], [[.5, .56], [.5, .58]]), 10: ([1.45, 1.55], [[.45, .4], [.45, .42]])}      # tekrarlanan sahnelerde yakın plan
for n, (r, _, z, y) in enumerate(L):
    son = vur(BAS[n + 1]) if n + 1 < len(L) else T; zm, mk = OZ.get(n, Z[n % 2])
    sah.append({"resim": f"kopuk/{r}.png", "bitis": round(son, 3), "zoom": zm, "merkez": mk}); cap.append([max(.1, BAS[n]), BAS[n + 1] if n + 1 < len(L) else AY["son"], y[0]]); sat[str(n)] = {"zipla": z, "tempo": TMP}
sat["11"]["bit"] = AY["son"] - BAS[11]
yaz = lambda p, d: json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
yaz("kopuk-kur.json", {"satir": sat, "sahneler": {"kopuk/" + a: v for a, v in SH.items()}})
yaz("kopuk.json", {"fontlar": ["fonts/b-latin.ttf", "fonts/b-latin-ext.ttf"], "ses": D + "ses.wav", "ses_bas": 0, "sahneler": sah, "altyazi": cap})
yaz("../../bolumler/kopuk.json", {"ad": "kopuk", "tur": "sarki", "baslik": "Köpük Köpük", "satirlar": [{"kim": q, "metin": y[0]} for _, q, _, y in L]})
sr = 24000; e = np.zeros(int(sr * T)); t = np.arange(len(e)) / sr       # ağız: söz söylenirken hece hece açılıp kapanır (canli.py 0,8 sn kaydırır)
for w, a, b in W:
    a = max(a, b - 1.2); h = max(1, sum(c in "aeıioöuü" for c in w.lower())); q = (t >= a) & (t < b); e[q] = np.abs(np.sin(np.pi * (t[q] - a) / (b - a) * h)) ** .7
sf.write(D + "agiz.wav", (e * np.sin(2 * np.pi * 400 * t) * .6)[int(.8 * sr):], sr, subtype="PCM_16")
