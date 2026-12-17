#!/usr/bin/env python3
"""Neşeli Video Fabrikası: bir bölüm dosyasından (bolumler/*.json) bitmiş 9:16 video üretir.

  python3 arac/uret.py bolumler/sayilar.json            # ses + müzik + 3D + altyazı + birleştirme
  python3 arac/uret.py bolumler/sayilar.json --kareler  # yalnız önizleme kareleri (hızlı kontrol)
  python3 arac/uret.py bolumler/sayilar.json --yeni-ses # seslendirmeyi baştan üret
  python3 arac/uret.py bolumler/sayilar.json --gemini   # yerel ses yerine Gemini TTS (günde ~20 istek)

Ses: varsayılan yerel Chatterbox (sınırsız, ~/tts/cb ortamı, arac/ses_yerel.py). --gemini ile Gemini;
Gemini kotası dolarsa yerel sese düşer.

Adımlar: Gemini TTS (tek istek, tüm satırlar) -> yazıya döküp kontrol -> satır zamanları ->
altyazılar + sahneler (src/episode.js) -> three.js ile çizim (headless Chrome) -> müzik -> birleştirme.
Gemini anahtarı ortamın ağ gizli anahtarından gelir (x-goog-api-key, proxy ekler).
"""
import base64, json, os, re, shutil, subprocess, sys, time, urllib.request, urllib.error, unicodedata

ARAC = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.join(ARAC, "motor")
KIT_NM = os.path.expanduser("~/claude-animation-skills/kit/node_modules")
CIKTI = os.environ.get("NV_CIKTI", os.path.expanduser("~/nv-cikti"))
OFF = 0.8          # seslendirme videonun kaçıncı saniyesinde başlar
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
TTS_MODELLER = ["gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts"]
STT_MODELLER = ["gemini-3.7-flash", "gemini-3.5-flash-lite"]
STIL = {
    "neseli": "Read aloud in a warm, cheerful, gentle storyteller voice for toddlers, slowly, in standard Istanbul Turkish, with a long pause between lines:",
    "hareketli": "Read aloud in a bouncy, playful voice for toddlers, at a lively pace, in standard Istanbul Turkish:",
    "ninni": "Read aloud in a soft, calm, gentle storyteller voice for toddlers, slowly, in standard Istanbul Turkish, with a long pause between lines:",
}


def log(*a): print("[uret]", *a, flush=True)


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw)


def gemini(model, body, timeout=180):
    req = urllib.request.Request(API.format(model), data=json.dumps(body).encode(), headers={
        "Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy")})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower().replace("ı", "i"))
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if not unicodedata.combining(c))).split()


def stt(wav):
    data = base64.b64encode(open(wav, "rb").read()).decode()
    body = {"contents": [{"parts": [{"text": "Bu Türkçe ses kaydını harfi harfine yazıya dök. Sadece duyduğun metni yaz."},
                                    {"inlineData": {"mimeType": "audio/wav", "data": data}}]}]}
    for m in STT_MODELLER:
        try:
            r = gemini(m, body, 120)
            return "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
        except Exception as e:
            log("yazıya dökme", m, "olmadı:", str(e)[:80])
    return None


def dur(path):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout)


YEREL_PY = os.path.expanduser("~/tts/cb/bin/python")


def kontrol(wav, beklenen, etiket):
    """Sesi yazıya döküp metinle karşılaştırır. True: kabul."""
    yazi = stt(wav) or ""
    duyulan = norm(yazi)
    fazla = [w for w in duyulan if w not in beklenen]
    log(f"{etiket}: {dur(wav):.1f} sn, duyulan: {yazi.strip()[:120]}")
    if not yazi:  # yazıya dökme çalışmadıysa sesi kaybetme: kabul et, kullanıcı dinleyerek onaylar
        log("UYARI: yazıya dökülemedi, ses kontrolsüz kabul edildi"); return True
    eksik = [w for w in beklenen if w not in duyulan]
    if len(fazla) <= 2 and len(eksik) <= 2 and len(duyulan) <= len(beklenen) * 1.3:
        return True
    log("seslendirme hatalı (fazla:", fazla[:6], "eksik:", eksik[:6], ")")
    return False


def yerel_seslendir(ep, d, wav):
    if not os.path.exists(YEREL_PY):
        sys.exit("Yerel ses kurulu değil: ~/tts/cb (bkz. arac/ortam/neseli-ortam-kurulum.sh)")
    js = os.path.join(d, "satirlar.json")
    hikaye = ep.get("tur") == "hikaye"  # hikâyede "kim" konuşan karakterdir; diğerlerinde ekrandaki
    json.dump([{"metin": s["metin"], "kim": s.get("kim", "anlatici") if hikaye else "anlatici"} for s in ep["satirlar"]],
              open(js, "w", encoding="utf-8"), ensure_ascii=False)
    beklenen = norm(" ".join(s["metin"] for s in ep["satirlar"]))
    for deneme in range(3):
        log(f"yerel seslendirme (deneme {deneme + 1}, birkaç dakika sürer)")
        r = subprocess.run([YEREL_PY, os.path.join(ARAC, "ses_yerel.py"), js, wav, str(1 + 100 * deneme)],
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit("Yerel seslendirme hatası:\n" + r.stderr[-1500:])
        if kontrol(wav, beklenen, "yerel ses"):
            return wav
        shutil.copy(wav, wav.replace(".wav", f"_hatali_yerel{deneme}.wav"))
    sys.exit("Yerel seslendirme 3 denemede de kontrolü geçemedi.")


def seslendir(ep, d, yeni):
    wav = os.path.join(d, "ses.wav")
    if os.path.exists(wav) and not yeni:
        log("seslendirme hazır:", wav); return wav
    if os.path.exists(wav + ".json"): os.remove(wav + ".json")
    if "--gemini" not in sys.argv and ep.get("motor") != "gemini":
        return yerel_seslendir(ep, d, wav)
    metin = "\n\n".join(s["metin"] for s in ep["satirlar"])
    beklenen = norm(metin)
    for deneme in range(4):
        for model in TTS_MODELLER:
            body = {"contents": [{"parts": [{"text": STIL.get(ep.get("stil", "neseli"), STIL["neseli"]) + "\n\n" + metin}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"],
                                         "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": ep.get("ses", "Leda")}}}}}
            try:
                r = gemini(model, body)
            except urllib.error.HTTPError as e:
                log(model, "hata", e.code, "(429 = günlük kota doldu)" if e.code == 429 else ""); continue
            except Exception as e:
                log(model, "hata", str(e)[:80]); continue
            pcm = os.path.join(d, "ses.pcm")
            open(pcm, "wb").write(base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
            sh(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", pcm, wav])
            from temizle import temizle
            temizle(wav, wav)  # Gemini'nin baştaki tık ve sondaki cızırtısını kes
            if kontrol(wav, beklenen, model):
                return wav
            shutil.copy(wav, wav.replace(".wav", f"_hatali{deneme}{model[7:10]}.wav"))
        time.sleep(5)
    log("Gemini ile seslendirilemedi (kota dolmuş olabilir), yerel sese geçiliyor")
    return yerel_seslendir(ep, d, wav)


def konusma_parcalari(wav, esik=-35, sure=0.12):
    out = subprocess.run(["ffmpeg", "-nostdin", "-i", wav, "-af", f"silencedetect=n={esik}dB:d={sure}", "-f", "null", "-"],
                         text=True, capture_output=True).stderr
    bas = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    son = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    T = dur(wav)
    sessiz = list(zip(bas, son + [T] * (len(bas) - len(son))))
    parca, t = [], 0.0
    for a, b in sessiz:
        if a - t > 0.05: parca.append([t, a])
        t = b
    if T - t > 0.05: parca.append([t, T])
    return parca


def satir_zamanlari(wav, n):
    if os.path.exists(wav + ".json"):  # yerel ses satır sınırlarını kendisi yazar
        z = json.load(open(wav + ".json"))
        if len(z) == n: return z
    p = konusma_parcalari(wav)
    if len(p) < n:  # çok az parça: süreyi metin uzunluğuna göre böl
        a, b = p[0][0], p[-1][1]
        return [[a + (b - a) * i / n, a + (b - a) * (i + 1) / n] for i in range(n)]
    # en uzun n-1 boşluktan böl
    bosluk = sorted(range(len(p) - 1), key=lambda i: p[i + 1][0] - p[i][1], reverse=True)[:n - 1]
    kes = sorted(bosluk)
    satir, i0 = [], 0
    for k in kes + [len(p) - 1]:
        satir.append([p[i0][0], p[k][1]]); i0 = k + 1
    return satir


def altyazilar(ep, zaman):
    caps = []
    for s, (a, b) in zip(ep["satirlar"], zaman):
        cumle, cur = [], []
        for w in s["metin"].split():  # önce noktalama işaretinden böl
            cur.append(w)
            if w[-1] in ".!?…": cumle.append(cur); cur = []
        if cur: cumle.append(cur)
        parca = []
        for c in cumle:  # 4 kelimeden uzunsa eşit parçalara böl
            k = -(-len(c) // 4)
            n = -(-len(c) // k)
            parca += [" ".join(c[i:i + n]) for i in range(0, len(c), n)]
        toplam = sum(len(x) for x in parca)
        t = a
        for x in parca:
            caps.append([round(t + OFF - 0.05, 2), x])
            t += (b - a) * len(x) / toplam
    caps[-1].append(round(zaman[-1][1] + OFF + 1.0, 2))
    return caps


def sahneler(ep, zaman, wav, toplam):
    sc = []
    for i, (s, (a, b)) in enumerate(zip(ep["satirlar"], zaman)):
        bas = 0 if i == 0 else round((zaman[i - 1][1] + a) / 2 + OFF, 2)
        son = toplam + 0.2 if i == len(zaman) - 1 else round((b + zaman[i + 1][0]) / 2 + OFF, 2)
        spec = {"start": bas, "end": son, "who": s.get("kim", "ikisi"), "action": s.get("hareket", "dur")}
        if s.get("nesne"):
            onceki = ep["satirlar"][i - 1].get("nesne") if i else None
            spec["objects"] = {"already": onceki["sayi"] if onceki and onceki.get("tur") == s["nesne"].get("tur") else 0,
                               "kind": s["nesne"].get("tur", "top"), "count": s["nesne"].get("sayi", 1), "color": s["nesne"].get("renk")}
        if spec["action"] == "hop":  # her hece vuruşunda zıpla
            p = [x for x in konusma_parcalari(wav, -30, 0.04) if x[0] >= a - 0.02 and x[1] <= b + 0.02]
            spec["beats"] = [round(x[0] + OFF, 2) for x in p]
        sc.append(spec)
    return sc


def hikaye_sahneleri(ep, zaman, toplam):
    sc = []
    araba_var = any("araba" in s for s in ep["satirlar"])  # hikâyede araba yoksa hiç görünmesin
    for i, (s, (a, b)) in enumerate(zip(ep["satirlar"], zaman)):
        bas = 0 if i == 0 else round((zaman[i - 1][1] + a) / 2 + OFF, 2)
        son = toplam + 0.2 if i == len(zaman) - 1 else round((b + zaman[i + 1][0]) / 2 + OFF, 2)
        sc.append({"start": bas, "end": son, "kim": s.get("kim", "anlatici"), "yer": s.get("yer", "orta"),
                   "kamera": s.get("kamera", "genis"), "araba": s.get("araba", "yok" if araba_var else "gizli"), "eylem": s.get("eylem", {}), **({"kup": s["kup"]} if s.get("kup") else {})})
    return sc


def agiz_izleri(ep, zaman, wav, fps=30):
    """Konuşan karakterin ağzı için kare başına ses gücü (0-1)."""
    import array
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = array.array("h", raw); n = 16000 // fps
    rms = [(sum(v * v for v in x[i:i + n]) / n) ** 0.5 / 32768 for i in range(0, len(x) - n, n)]
    tepe = sorted(rms)[int(len(rms) * 0.97)] or 1
    iz = {"fps": fps, "off": OFF}
    for kim in ("pamuk", "fistik"):
        a = [0.0] * len(rms)
        for s, (t0, t1) in zip(ep["satirlar"], zaman):
            if s.get("kim") != kim: continue
            for k in range(int(t0 * fps), min(len(rms), int(t1 * fps) + 2)):
                a[k] = round(min(1, rms[k] / tepe), 2)
        iz[kim] = a
    return iz


def proje_hazirla(d):
    p = os.path.join(d, "proje")
    if os.path.exists(p): shutil.rmtree(p)
    shutil.copytree(MOTOR, p)
    if not os.path.isdir(KIT_NM): sys.exit("Animasyon kiti yok: ~/claude-animation-skills (ortamın başlangıç betiği kurar).")
    os.symlink(KIT_NM, os.path.join(p, "node_modules"))
    return p


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args: sys.exit(__doc__)
    ep = json.load(open(args[0], encoding="utf-8"))
    ad = ep["ad"]
    d = os.path.join(CIKTI, ad); os.makedirs(d, exist_ok=True)
    wav = seslendir(ep, d, "--yeni-ses" in sys.argv)
    zaman = satir_zamanlari(wav, len(ep["satirlar"]))
    toplam = round(max(zaman[-1][1] + OFF + 1.8, ep.get("min_sure", 6)), 2)
    EP = {"duration": toplam, "night": bool(ep.get("gece")), "captions": altyazilar(ep, zaman),
          "fades": [[toplam - 0.5, toplam, toplam + 0.1, toplam + 0.15]], "scenes": sahneler(ep, zaman, wav, toplam)}
    if ep.get("tur") == "hikaye":
        EP.update(tur="hikaye", scenes=hikaye_sahneleri(ep, zaman, toplam), mouth=agiz_izleri(ep, zaman, wav))
    log("satır zamanları:", [[round(a, 2), round(b, 2)] for a, b in zaman], "toplam", toplam, "sn")
    p = proje_hazirla(d)
    open(os.path.join(p, "src", "episode.js"), "w", encoding="utf-8").write("export const EP = " + json.dumps(EP, ensure_ascii=False, indent=1) + ";\n")
    env = dict(os.environ, GL=os.environ.get("GL", "swiftshader"))
    # önizleme kareleri: her sahnenin ortası
    ts = ",".join(str(round((s["start"] + min(s["end"], toplam)) / 2, 2)) for s in EP["scenes"])
    subprocess.run(["node", "render.mjs", "stills", ts, "kareler"], cwd=p, env=env, check=True, capture_output=True)
    kareler = sorted(os.listdir(os.path.join(p, "kareler")), key=lambda x: float(x[2:-4]))
    girdi = sum([["-i", os.path.join(p, "kareler", k)] for k in kareler], [])
    sh(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *girdi, "-filter_complex",
        "".join(f"[{i}]" for i in range(len(kareler))) + f"hstack={len(kareler)},scale={min(1800, 300 * len(kareler))}:-1" if len(kareler) > 1 else "scale=300:-1",
        os.path.join(d, "onizleme.png")])
    log("önizleme:", os.path.join(d, "onizleme.png"))
    if "--kareler" in sys.argv: return
    log("3D çizim başlıyor (yaklaşık", int(toplam * 30 * 0.75), "sn)")
    subprocess.run(["node", "render.mjs", "video", "sessiz.mp4", "30"], cwd=p, env=env, check=True, capture_output=True)
    muzik = os.path.join(d, "muzik.wav")
    sh([sys.executable, os.path.join(ARAC, "muzik.py"), "ninni" if ep.get("stil") == "ninni" else "neseli", str(toplam + 0.5), muzik])
    son = os.path.join(d, f"{ad}.mp4")
    ms = int(OFF * 1000)
    sh(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", os.path.join(p, "sessiz.mp4"), "-i", wav, "-i", muzik, "-filter_complex",
        f"[1:a]aresample=44100,loudnorm=I=-16:TP=-1.5,adelay={ms}|{ms}[v];[2:a]volume={ep.get('muzik_ses', 0.18)}[m];"
        f"[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:{toplam},afade=t=out:st={toplam - 1.0}:d=1.0,alimiter=limit=0.89:level=false[a]",
        "-map", "0:v", "-map", "[a]", "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", son])
    log("HAZIR:", son, f"({dur(son):.1f} sn)")


if __name__ == "__main__":
    main()
