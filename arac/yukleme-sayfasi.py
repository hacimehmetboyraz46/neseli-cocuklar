"""yukleme-2.json'dan kullanıcının YouTube Studio yükleme sayfasını üretir.
Kullanım: python3 arac/yukleme-sayfasi.py cikti.html   (ffmpeg gerekir)
"yuklendi": true olan kayıtlar sayfaya girmez."""
import json, sys, base64, subprocess, html, datetime, pathlib
K = pathlib.Path(__file__).resolve().parent.parent
HAM = "https://raw.githubusercontent.com/hacimehmetboyraz46/neseli-cocuklar/main/videolar/"
LISTE = {"PLRa6n4NTlijU": "Renkleri Öğreniyoruz", "PLYLNdY6W6kRk": "Hayvanları Tanıyoruz",
         "PLbQ6vpQOQZek": "Mini Masallar", "PLC0Dvu1AObh4": "Uyku Öncesi Ninniler"}
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
GUN = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
ORTAK = ["çocuk videoları", "eğitici çocuk videoları", "okul öncesi eğitim", "bebek videoları",
         "çizgi film", "Pamuk ve Fıstık", "Neşeli Çocuklar", "shorts"]
TANITIM = ("\n\nNeşeli Çocuklar kanalında 2-5 yaş çocuklar için her gün yeni kısa videolar var: renkler, sayılar, "
           "hayvanlar, mini masallar ve ninniler. 🐰🐿️\nAbone olun, her gün birlikte öğrenelim!\n\n"
           "#shorts #çocukvideoları #okulöncesi")
V = [x for x in json.load(open(K / "yukleme-2.json")) if not x.get("yuklendi")]
kart = ""
for i, x in enumerate(sorted(V, key=lambda x: x["publish_at"])):
    yol = K / "videolar" / x["file"]
    jpg = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(x.get("kapak_sn", 8)), "-i", str(yol), "-frames:v", "1",
                          "-vf", "scale=360:-2", "-q:v", "5", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout
    d = datetime.datetime.fromisoformat(x["publish_at"])
    e = html.escape
    n = x["file"].split("-")[0]
    alan = lambda ad, k, metin: (f'<div class="alan"><div class="ust"><b>{ad}</b>'
        f'<button type="button" data-k="{k}{n}">Kopyala</button></div><p id="{k}{n}">{e(metin)}</p></div>')
    kart += f'''<section class="v r{i % 3}" id="video-{n}"><div class="ic">
<img alt="Videodan bir kare" src="data:image/jpeg;base64,{base64.b64encode(jpg).decode()}">
<div><p class="gun">{d.day} {AY[d.month-1]} {GUN[d.weekday()]}, saat {d:%H.%M}</p>
<h2>{e(x["title"].split(" | ")[0].replace(" #shorts",""))}</h2>
<a class="indir" href="{HAM}{x["file"]}">Videoyu indir ({yol.stat().st_size/1e6:.0f} MB)</a>
{alan("Başlık", "b", x["title"])}{alan("Açıklama", "a", x["description"] + TANITIM)}{alan("Etiketler", "e", ", ".join(x["tags"] + ORTAK))}
<p>Oynatma listesi: <b>{LISTE.get(x.get("playlist"), "seçmene gerek yok")}</b></p>
<label><input type="checkbox" id="t{n}"> Bunu yükledim</label></div></div></section>'''
sayfa = '''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Öğle videoları yükleme paketi</title>
<meta name="claude:search" content="Neşeli Çocuklar kanalının saat 12.00 videoları için yükleme sayfası. Her videonun indirme düğmesi, kopyalanacak başlığı, açıklaması, etiketleri ve yayın tarihi var. Yüklenen videolar işaretlenir.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700&family=Nunito:wght@400;700&display=swap" rel="stylesheet">
<style>:root{color-scheme:light dark;--ink:light-dark(#33180c,#fff1e4);--bg:light-dark(#fff,#2a150c);--r0:light-dark(#ffd9a8,#5a2f12);--r1:light-dark(#ffc9bf,#5e221c);--r2:light-dark(#ffe98f,#514008);--d:light-dark(#b3261e,#ffb4a8);--dt:light-dark(#fff,#4a0b06);--top:#d9480f}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Nunito,sans-serif;overflow-x:clip}
h1,h2{font-family:"Baloo 2",sans-serif;line-height:1.1;margin:0;text-wrap:balance}h1{font-size:clamp(32px,7vw,50px)}h2{font-size:28px;margin:4px 0 14px}
header{background:#b93a08;color:#fff}.ic,header>div,.adim{max-width:1000px;margin:auto;padding:28px 18px}header p{margin:10px 0 0;max-width:60ch}
.adim ol{padding-inline-start:1.4em;margin:12px 0 0}.adim li{margin:7px 0}
.v{background:var(--r0)}.r1{background:var(--r1)}.r2{background:var(--r2)}.v .ic{display:grid;grid-template-columns:minmax(0,260px) minmax(0,1fr);gap:28px;align-items:start}
img{width:100%;border-radius:18px;display:block}.gun{font-weight:700;margin:0}
.indir{display:inline-block;background:var(--d);color:var(--dt);font-weight:700;text-decoration:none;padding:12px 20px;border-radius:14px}
.alan{background:var(--bg);border-radius:14px;padding:10px 14px;margin:12px 0}.alan p{margin:4px 0;white-space:pre-line;overflow-wrap:anywhere;font-size:15px}
.ust{display:flex;justify-content:space-between;align-items:center}button{font:700 16px Nunito,sans-serif;min-height:44px;padding:0 16px;border:2px solid var(--d);border-radius:12px;background:none;color:var(--d);cursor:pointer}
label{display:flex;gap:10px;align-items:center;min-height:44px;font-weight:700}input{width:24px;height:24px;accent-color:var(--d)}
:focus-visible{outline:3px solid var(--ink);outline-offset:2px}.bitti img,.bitti .alan,.bitti .indir{opacity:.45}
@media(max-width:640px){.v .ic{grid-template-columns:minmax(0,1fr)}img{max-width:190px}}</style></head><body>
<header><div><h1>Öğle videoları yükleme paketi</h1><p>''' + str(len(V)) + ''' video hazır. Hepsini bugün yükle, YouTube her birini kendi gününde saat 12.00'de yayınlasın.</p></div></header>
<div class="adim"><h2>Her video için yapılacaklar</h2><ol>
<li><b>Videoyu indir</b> düğmesine bas.</li>
<li>YouTube Studio'da <b>Oluştur</b>, sonra <b>Video yükle</b> de ve indirdiğin dosyayı seç.</li>
<li>Başlığı ve açıklamayı buradan kopyalayıp yapıştır. Varsa oynatma listesini seç.</li>
<li>Kitle sorusunda <b>Evet, çocuklara özel</b> seçeneğini işaretle.</li>
<li><b>Daha fazla göster</b> bölümüne etiketleri yapıştır, kategoriyi <b>Eğitim</b> yap.</li>
<li>Görünürlük adımında <b>Planla</b> de, videonun üstünde yazan günü ve saati gir, kaydet.</li></ol></div>
''' + kart + '''<script>{
for(const b of document.querySelectorAll('button[data-k]'))b.onclick=async()=>{const p=document.getElementById(b.dataset.k);
try{await navigator.clipboard.writeText(p.textContent);b.textContent='Kopyalandı'}catch{getSelection().selectAllChildren(p);b.textContent='Seçildi, kopyala'}
setTimeout(()=>b.textContent='Kopyala',2000)};
for(const c of document.querySelectorAll('input')){const s=()=>c.closest('.v').classList.toggle('bitti',c.checked);
try{c.checked=localStorage.getItem('yuk-'+c.id)==='1'}catch{}s();
c.onchange=()=>{s();try{localStorage.setItem('yuk-'+c.id,c.checked?'1':'0')}catch{}}}
}</script></body></html>'''
open(sys.argv[1], "w").write(sayfa)
