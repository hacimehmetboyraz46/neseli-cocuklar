# Hikâye bölümü + sahne listesinden yap.py ayarı üretir.
# Kullanım: python3 ayarla.py bolumler/x.json ses.wav.json ses_kaynagi toplam_sure sahne1,sahne2,... > ayar.json
import json, sys
ep = json.load(open(sys.argv[1])); zaman = json.load(open(sys.argv[2]))
ses, toplam = sys.argv[3], float(sys.argv[4]); res = sys.argv[5].split(",")
OFF = 0.8
HAREKET = [([1.0, 1.12], [[0.5, 0.5], [0.45, 0.6]]), ([1.05, 1.16], [[0.5, 0.5], [0.52, 0.42]]),
           ([1.14, 1.02], [[0.55, 0.45], [0.5, 0.5]]), ([1.04, 1.15], [[0.45, 0.5], [0.55, 0.45]])]
sahneler, caps = [], []
for i, (s, (a, b)) in enumerate(zip(ep["satirlar"], zaman)):
    son = toplam if i == len(zaman) - 1 else OFF - 0.05 + zaman[i + 1][0]  # sahne, sonraki altyazıyla aynı anda değişir
    ayni = i and res[i] == res[i - 1]
    z, m = HAREKET[i % 4]
    if ayni: z, m = [sahneler[-1]["zoom"][1], sahneler[-1]["zoom"][1] + 0.08], [sahneler[-1]["merkez"][1]] * 2
    sahneler.append({"resim": res[i] + ".png", "bitis": round(son, 2), "zoom": z, "merkez": m})
    # altyazı: uret.py ile aynı bölme (noktalamada böl, 4 kelimeden uzunsa eşit parçala)
    cumle, cur = [], []
    for w in s["metin"].split():
        cur.append(w)
        if w[-1] in ".!?…": cumle.append(cur); cur = []
    if cur: cumle.append(cur)
    parca = []
    for c in cumle:
        k = -(-len(c) // 4); n = -(-len(c) // k)
        parca += [" ".join(c[j:j + n]) for j in range(0, len(c), n)]
    tl = sum(len(x) for x in parca); t = a
    for x in parca:
        caps.append([round(t + OFF - 0.05, 2), None, x]); t += (b - a) * len(x) / tl
for j in range(len(caps)):
    caps[j][1] = caps[j + 1][0] if j + 1 < len(caps) else round(min(toplam, zaman[-1][1] + OFF + 1.0), 2)
for i, (z, m) in ep.get("kamera", {}).items(): sahneler[int(i)].update(zoom=z, merkez=m)      # bölüm dosyasında satıra özel kamera: {"3":[[1.2,1.8],[[.5,.5],[.9,.2]]]}
print(json.dumps({"fontlar": ["fonts/b-latin.ttf", "fonts/b-latin-ext.ttf"], "ses": ses, "ses_bas": 0,
                  "sahneler": sahneler, "altyazi": caps}, ensure_ascii=False, indent=1))
