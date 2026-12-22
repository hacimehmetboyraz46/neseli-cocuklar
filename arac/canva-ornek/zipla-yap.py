# "Zıpla Pamuk, Zıpla" şarkı klibi: sahneler vuruşa oturur. python zipla-yap.py -> zipla-kur.json, zipla.json, bolum ve ağız sesi
import json, os, numpy as np, soundfile as sf
D = os.path.expanduser("~/nv-cikti/zipla/"); B, P0 = .5175, .08; T = 44.4; TMP = 2 * np.pi / (2 * B); EL = 2 * np.pi / B
P, F = "pamuk", "fistik"; S13 = {"kaynak": "el-yikama/e13", "i": 0}; T3 = {"kaynak": "turuncu/t3"}
el = [{"m": [105, 565], "r": 75, "mil": [150, 680], "aci": 6.5, "hiz": EL}, {"m": [358, 550], "r": 75, "mil": [320, 670], "aci": -6.5, "hiz": EL}]
SH = {"p": {"arka": "turuncu/t3", "kelebek": [.72, .12], "karakter": [{**T3, "sure": B * 2, "salla": .05}]},
 "f": {"arka": "turuncu/t2", "enaz": 1.06, "kelebek": [.3, .07], "karakter": [{"kaynak": "sahne/s3", "sure": B * 2, "yukseklik": 26, "salla": .06}]},
 "z": {"arka": "el-yikama/e1", "kelebek": [.6, .1], "karakter": [{**T3, "olcek": .78, "dx": 48, "dy": 70, "sure": B, "yukseklik": 60, "salla": .05}]},
 "d": {"arka": "turuncu/t1", "kelebek": [.6, .1], "karakter": [{**S13, "olcek": 1.35, "dx": -210, "dy": -175, "sure": B, "yukseklik": 24, "salla": .1}]},
 "c": {"arka": "el-yikama/e4", "enaz": 1.08, "kelebek": [.3, .06], "karakter": [{"kaynak": "el-yikama/e11", "don": el, "salla": .035, "sure": B, "yukseklik": 22}]},
 "i": {"arka": "el-yikama/e1", "kelebek": [.6, .1], "karakter": [{**S13, "sure": B, "salla": .06, "boy": 450, "faz": 0}, {"kaynak": "el-yikama/e13", "i": 1, "sure": B, "salla": .06, "boy": 450, "faz": 0}]},
 "b": {"arka": "turuncu/pk", "on": "saklambac/onu.png", "kenar": 1, "kelebek": [.35, .2], "karakter": [{**S13, "ayna": 1, "dx": 205, "dy": -190, "golge": None, "sure": B * 2, "yukseklik": 45, "salla": .06}, {**T3, "olcek": .5, "dx": -5, "dy": 255, "sure": B, "yukseklik": 45, "salla": .05}]},
 "k": {"arka": "turuncu/t2", "enaz": 1.06, "kelebek": [.55, .07], "karakter": [{"kaynak": "turuncu/t2", "salla": .085, "sure": B, "yukseklik": 14}]},
 "s": {"arka": "turuncu/t1", "kelebek": [.6, .16], "karakter": [{"kaynak": "turuncu/t1", "i": 0, "sure": B, "salla": .05, "boy": 390, "faz": 0}, {"kaynak": "turuncu/t1", "i": 1, "sure": B, "salla": .05, "boy": 390, "faz": 0}]}}
# (sahne, başlangıç, zıplayanlar, [(altyazı başı, metin)])
L = [("p", 0, {P: .8}, [(.1, "Pamuk geldi"), (2.94, "zıplaya zıplaya,")]), ("f", 5.04, {F: .7}, [(5.04, "Fıstık geldi"), (6.7, "oynaya oynaya.")]),
 ("z", 9.22, {P: 1}, [(9.22, "Zıpla Pamuk, zıpla,"), (12.16, "hop hop hop!")]), ("d", 13.48, {F: 1}, [(13.48, "Dans et Fıstık, dans et,"), (16.58, "hop hop hop!")]),
 ("c", 17.6, {P: 1}, [(17.6, "Ellerini çırp,"), (19.7, "şap şap şap!")]), ("s", 21.26, {P: .6, F: .6}, [(21.26, "Ellerini çırp,"), (23.36, "şap şap şap!")]),
 ("i", 25.26, {P: .9, F: .9}, [(25.26, "Bizimle dans et,"), (27.32, "sen de yap!")]), ("b", 29.16, {P: 1, F: 1}, [(29.16, "Zıpla Pamuk, zıpla,"), (32.5, "hop hop hop!")]),
 ("k", 33.34, {F: .8}, [(33.34, "Dans et Fıstık, dans et,"), (36.82, "hop hop hop!")]), ("c", 37.78, {P: 1}, [(37.78, "Ellerini çırp, şap!")]), ("i", 40.0, {P: 1, F: 1}, [(40.0, "Bizimle dans et,"), (41.28, "sen de yap!")])]
vur = lambda t: P0 + B * round((t - P0) / B)
Z = [([1.0, 1.1], [[.5, .5], [.48, .55]]), ([1.1, 1.0], [[.5, .5], [.5, .5]])]; sah, cap, sat = [], [], {}
for n, (s, b, z, y) in enumerate(L):
    son = vur(L[n + 1][1]) if n + 1 < len(L) else T; zm, mk = ([1.14, 1.17], [[.44, .5], [.43, .52]]) if s == "f" else ([1.12, 1.14], [[.5, .53], [.5, .53]]) if s == "c" else Z[n % 2]
    sah.append({"resim": f"zipla/{s}.png", "bitis": round(son, 3), "zoom": zm, "merkez": mk}); cap += [[t, 0, m] for t, m in y]; sat[str(n)] = {"zipla": z, "tempo": TMP}
for j in range(len(cap)): cap[j][1] = cap[j + 1][0] if j + 1 < len(cap) else 43.2
sat["10"]["bit"] = 2.6
kim = {"p": P, "f": F, "z": P, "d": F, "c": P, "s": "ikisi", "i": "ikisi", "b": "ikisi", "k": F}
yaz = lambda p, d: json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
yaz("zipla-kur.json", {"satir": sat, "sahneler": {"zipla/" + k: v for k, v in SH.items()}})
yaz("zipla.json", {"fontlar": ["fonts/b-latin.ttf", "fonts/b-latin-ext.ttf"], "ses": D + "ses.wav", "ses_bas": 0, "sahneler": sah, "altyazi": cap})
yaz("../../bolumler/zipla.json", {"ad": "zipla", "tur": "sarki", "baslik": "Zıpla Pamuk, Zıpla", "satirlar": [{"kim": kim[s], "metin": " ".join(m for _, m in y)} for s, _, _, y in L]})
# ağız hareketi: yalnız söz söylenirken, hece gibi açılıp kapanır (canli.py 0,8 sn kaydırır)
sr = 24000; e = np.zeros(int(sr * 44)); t = np.arange(len(e)) / sr
for w, a, b in json.load(open(D + "w14.json")):
    a = max(a, b - 1.2); h = max(1, sum(c in "aeıioöuü" for c in w.lower())); q = (t >= a) & (t < b); e[q] = np.abs(np.sin(np.pi * (t[q] - a) / (b - a) * h)) ** .7
sf.write(D + "agiz.wav", (e * np.sin(2 * np.pi * 400 * t) * .6)[int(.8 * sr):], sr, subtype="PCM_16")
