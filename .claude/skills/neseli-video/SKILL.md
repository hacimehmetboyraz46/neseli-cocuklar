---
name: neseli-video
description: Neşeli Çocuklar kanalı için baştan sona video üretimi. Tek bölüm dosyasından Türkçe seslendirme (yerel Chatterbox, sınırsız; isteğe bağlı Gemini), yazıya dökerek kontrol, kendi müziğimiz, Pamuk ve Fıstık ile 3D sahneler, altyazı ve birleştirme yapar; onaydan sonra GitHub ve YouTube (Windsor) yüklemesi. Kullanıcı yeni video, Shorts, bölüm, "video yap", "seslendir", "3D", "kanala yükle" dediğinde veya animasyon/Blender/explainer becerilerini birlikte kullanmak istediğinde kullan.
---

# Neşeli Video Fabrikası

Kanal: "Neşeli Çocuklar" (2–5 yaş). Kahramanlar: **Pamuk** (beyaz yavru tavşan, kırmızı fular) ve **Fıstık** (turuncu sincap, yeşil sırt çantası). Her şey Türkçe; kullanıcı İngilizce bilmez.

## Kurallar (değişmez)
- Metinler TDK yazımına uygun: "Pamuk'un", "Fıstık'ın", virgüller ("Merhaba, çocuklar!").
- Kendi özgün karakterlerimiz ve tarzımız. Var olan oyun, çizgi film ya da içerik üreticisi taklidi yok (animasyon kitindeki minecraft/roblox/sims/zach tarzlarını **görünüş olarak** kullanma).
- Yükleme ve yayın yalnızca kullanıcı onayından sonra. made_for_kids = true, kategori 27 (Eğitim).
- Her güncellemeyi bu repoya (hacimehmetboyraz46/neseli-cocuklar) push et.
- Anahtar sohbete, dosyaya ya da değişkene yazılmaz: Gemini anahtarını ortamın ağ gizli anahtarı ekler (başlık `x-goog-api-key`).

## Ana yol: `arac/uret.py`
1. **Bölüm dosyası** yaz: `bolumler/<ad>.json`
   ```json
   {"ad": "sayilar", "baslik": "...", "stil": "neseli|hareketli|ninni", "gece": false,
    "satirlar": [
      {"metin": "Merhaba, çocuklar!", "kim": "ikisi", "hareket": "salla"},
      {"metin": "Hadi sayalım! Bir, iki...", "kim": "ikisi", "hareket": "dur", "nesne": {"tur": "elma", "sayi": 2}},
      {"metin": "Üç!", "kim": "ikisi", "hareket": "zipla", "nesne": {"tur": "elma", "sayi": 3}}]}
   ```
   - `kim`: `pamuk`, `fistik`, `ikisi`. `hareket`: `dur`, `zipla`, `salla` (el sallar), `esne`, `hop` (her hecede zıplar).
   - `nesne.tur`: `elma`, `cicek`, `yildiz`, `balon`, `top`. `renk`: `kirmizi sari mavi yesil turuncu mor pembe beyaz`. Nesneler sahnede tek tek belirir (sayma için). Aynı türden önceki satırdaki nesneler hazır gelir.
   - Her satır bir sahne. Satır başına 1 kısa cümle; 15 sn'lik Shorts için 3–5 satır.
   - `gece: true` ay, yıldızlar ve gece çayırı (ninni bölümleri için `stil: "ninni"` ile).
2. `python3 arac/uret.py bolumler/<ad>.json --kareler` → `~/nv-cikti/<ad>/onizleme.png`. Kareye bak (Read) ve kusurları düzelt.
3. `python3 arac/uret.py bolumler/<ad>.json` → `~/nv-cikti/<ad>/<ad>.mp4` (1080×1920). Çizim yazılımsal WebGL ile kare başına ~0,75 sn.
   - Ses varsayılan olarak **yerel Chatterbox** (MIT, sınırsız, kotasız): `arac/ses_yerel.py`, ortam `~/tts/cb`. Kullanıcı 17.12.2026'da "B" ayarını seçti: örnek ses `arac/ses/ornek-ses.wav` (Sarı videosunun Leda sesi), cfg 0.3, abartı 0.4, sıcaklık 0.7. Her satır ayrı üretilir, arasına 0,7 sn boşluk konur. CPU'da satır başına ~30 sn.
   - `--gemini` ile Gemini TTS (Leda) kullanılır; kota dolarsa kendiliğinden yerel sese düşer. Gemini ücretsiz kotası: model başına günde 10 istek, 11.00'de (İstanbul) yenilenir. Gemini 3.8 sesi `arac/temizle.py` ile tık/cızırtıdan temizlenir.
   - Her ses yazıya dökülüp metinle karşılaştırılır (fazla/eksik kelime). Hatalıysa farklı tohumla yeniden dener. `--yeni-ses` sesi baştan üretir.
   - Reddedilen sesler: Freya TTS (kullanıcı beğenmedi), Piper/XTTS/MMS (ticari kullanıma kapalı). Google Cloud TTS 1.500 TL ön ödeme istediği için şimdilik yok.
4. Videoyu kullanıcıya gönder (SendUserFile), onay iste.
5. Onaydan sonra: mp4'ü `videolar/` altına koy, `yukleme.json`'a başlık, açıklama ve etiket ekle, push et.
   - Yükleme Windsor youtube hesabı 216485 `upload_video` ile yapılır; video adresi `https://raw.githubusercontent.com/hacimehmetboyraz46/neseli-cocuklar/main/videolar/<dosya>`.
   - Ücretsiz Windsor planında günde 1 yükleme var. Fazlası gerekirse kullanıcı Studio'dan kendisi yükler; başlık ve açıklamayı ona hazır ver.

## Hikâye bölümleri (1 dakikalık, diyaloglu): `"tur": "hikaye"`

Örnek: `bolumler/kayip-araba.json`. Oda sahnesi (`arac/motor/src/oda.js`): halı, koltuk, oyuncak kutusu, kitaplık, pencere, oyuncak araba.
- Her satır bir çekimdir (kesmeyle geçer). Alanlar:
  - `kim`: konuşan (`anlatici`, `pamuk`, `fistik`). Hikâyede `kim` konuşanı belirtir; diğer bölümlerde ekranda kimin olduğunu.
  - `yer`: `orta` (halı), `kutu` (oyuncak kutusu), `raf` (kitaplık), `koltuk`.
  - `kamera`: `genis` (ikisi birden) ya da `yakin` (konuşan karakter; anlatıcıda geniş olur).
  - `araba`: `oyna`, `kac` (koltuğun altına kaçar), `yok`, `bul` (koltuğun altından çıkar), `elde`; hiçbir satırda yoksa araba gizlenir.
  - `kup`: `daginik` (6 renkli küp yerde), `topla` (tek tek uçup oyuncak kutusuna girer), `toplu`. Örnek: `bolumler/oda-toplama.json`.
  - `eylem`: `{"pamuk"|"fistik"|"ikisi": "dur|salla|zipla|sevin|uzgun|ara|egil"}`.
- Sesler: anlatıcı B sesi; Pamuk perde ×1,10 hız ×1,14, Fıstık perde ×1,22 hız ×1,18, karakterler virgülde durmaz (rubberband, `arac/ses_yerel.py` içindeki SESLER).
- Ağız hareketi: konuşanın ses gücünden kare kare (`agiz_izleri`), `EP.mouth`.
- 14 satırlık bölüm yaklaşık 1 dakika sürer. Yerel ses yaklaşık 8 dakika, çizim yaklaşık 25 dakika sürer. Arka planda uzun zaman sınırıyla çalıştır.
- Yeni mekân ya da eşya gerekirse `oda.js`'e ekle. İnsan karakter yok: tutarlılık için yalnızca Pamuk ve Fıstık.

## Oynatma listeleri
Renkleri Öğreniyoruz `PLRa6n4NTlijU` · Hayvanları Tanıyoruz `PLYLNdY6W6kRk` · Mini Masallar `PLbQ6vpQOQZek` · Uyku Öncesi Ninniler `PLC0Dvu1AObh4` (Windsor `add_video_to_playlist`).

## Diğer beceriler: ne zaman hangisi
- **3D motor** (`arac/motor`, claude-animation-skills/zach-d-films motorundan, MIT): `src/characters.js` Pamuk ve Fıstık modelleri, `src/shots.js` sahne kurucu. Yeni hareket veya nesne gerekiyorsa buraya ekle.
- **claude-animation-skills** (`~/claude-animation-skills`): `low-poly`, `stick-figure`, `map-route`, `graph` gibi özel bölüm formatları için. Kit yolu ve Chromium bağlantısı ortam betiğinde.
- **explainer-video** (`~/explainer-video`, 132 şablon): uzun (16:9) derleme videolarının giriş ve bölüm geçişleri ile ebeveynlere yönelik bilgi videoları için.
- **Blender skill'leri** (`~/blender-skills`): Blender programı bu bulut ortamında kurulu değil. Ancak Blender kurulursa daha kaliteli karakter modeli ve render için kullanılabilir.
- **HyperFrames** (`hyperframes`, `hyperframes-registry` ~450 hazır blok, `media-use`, `style-sampling`): HTML tabanlı video, kayan yazı, geçiş ve başlık kartları. Örnek: 3D "Mavi Renk" (`arac/mavi-renk/`, `videolar/8-Mavi-Renk-3D.mp4`); Canva'dan alınmış 3D sahne resimleri + three.js balonlar. Çizim: `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render`.
- **Impeccable / Taste**: kapak, küçük resim ve web tasarımı kontrolü.
- Tüm beceriler "Neşeli Çocuklar (Gemini ses)" ortamının başlangıç betiğiyle her yeni oturumda sabit sürümlerle kurulur.
- **Canva** (create-video): AI video modeli. Aylık AI limiti var; kullanmadan önce kullanıcıya bildir.

## Uzun video
Günlük "1 uzun video" için Shorts'ları derle (ffmpeg concat, 16:9 kenar dolgulu ya da 9:16) ve araya kısa geçişler koy. Tekrarlayan içerik kuralı nedeniyle derlemeleri haftada 1–2 ile sınırla ve her birine yeni giriş/çıkış ekle.

## Yeni görünüm (19 Aralık'tan itibaren varsayılan): Canva çizgi film sahneleri
Kullanıcı kodla çizilen 3D görüntüyü "dandik" buldu; Canva tarzını seçti ve günlük üretim/yükleme için tam yetki verdi.
1. Hikâyeyi `bolumler/x.json`'a yaz, `python3 arac/uret.py bolumler/x.json` ile sesi (ve yedek 3D videoyu) üret.
2. Her satır için bir sahne: Canva `generate-image` (PORTRAIT_9_16), referans olarak Pamuk/Fıstık resimleri (`MAHeLJcFSh8` geniş, `MAHeLA7J5pI` Pamuk, `MAHeLBfe29o` Fıstık). İsteme "Same characters, same style and same playroom as the reference images" + Pixar-quality 3D + "No text" yaz. Aynı resim art arda iki satırda kullanılabilir.
3. Tam boyut: resimleri `create-design` (format "Your Story", references sırayla, "full-bleed, no text") ile tek tasarıma koy, `export-design` png pro → 1080x1920.
4. `arac/canva-ornek/ayarla.py bolum.json ses.wav.json <sesli mp4> <süre> s1,s2,... > ayar.json` ve `python3 arac/canva-ornek/yap.py ayar.json cikti.mp4` (yavaş yakınlaşma, Baloo altyazı, ~2 dk).
Örnek: `arac/canva-ornek/sirayla.json`, `videolar/13-Sirayla-Oynayalim.mp4`. Günlük görev: "Neşeli Çocuklar: günlük bölüm üret ve yükle" (13.07 İstanbul).

### Canva sınırları ve kredisiz indirme (21 Aralık)
- generate-image aynı anda en fazla ~6 iş; fazlası "jobId" şema hatası verir. Aynı hata AI kredisi bittiğinde de gelir.
- create-design AI kredisi harcar; kredi bitince `quota_exceeded` döner.
- Kredisiz tam boy PNG: hazır bir Story tasarımını `copy-design` ile kopyala (ör. DAHeWsBQTr8), `read-design open_transaction:true`, her sayfadaki tam sayfa dikdörtgene `update_fill({locator_id, asset_type:"image", asset_id:<MAH...>})`, commit, `export-design` png pro. 7 sayfa var; fazlası için tekrar düzenle ve tek sayfa dışa aktar.
- ayarla.py artık sahneyi sonraki satırın altyazısıyla aynı anda değiştirir.

### Hareketli karakterler (22 Aralık'tan itibaren varsayılan)
Sahne PNG'leri hazır olunca: `ayarla.py` -> ayar.json; sonra `<ad>-hareket.json` yaz (örnek: turuncu-, sirayla-, el-yikama-hareket.json).
- Koordinatlar 450x800 birimde: her karakterin ayak, boy, goz [x,y,rx,ry], agiz, don (el/kuyruk/kulak dönmesi), iki karakter varsa bolge (sınır çokgeni). Izgaralı önizlemeden ölç.
- `katman.py x-hareket.json` karakterleri keser ve arkayı doldurur (BiRefNet_lite: hf onnx-community/BiRefNet_lite-ONNX onnx/model.onnx -> bir.onnx; LaMa: hf Carve/LaMa-ONNX lama_fp32.onnx -> lama.onnx; MODEL klasöründe, varsayılan ~/oyun). Venv: onnxruntime opencv-python-headless pillow numpy fonttools.
- `canli.py ayar.json hareket.json bolum.json ses.wav cikti.mp4 [saniyeler]` son argümanla sadece önizleme; tam bölüm ~2,5 dk.
- Kontrol: bir karakterin katmanında ötekinin parçası (ikinci göz!) kalmasın; masa/lavabo/kum kalesi gibi öndeki nesneleri bolge ile dışarıda bırak; kapalı mekânda "ic":1.
- Resim hakkı yoksa: bu katmanlar (karakter PNG + boş arka plan) yeni hikâyelerde yeniden kullanılabilir; eski 3D motor görünümünü kullanıcı beğenmiyor.
- Tema: arac/ses/tema/tema.mp3 (arac/acilis.py), renk melodileri: arac/ses/renkler/ (renk bölümünde muzik.py yerine kullan). Uzun yatay video arac/uzun/uzun.py. Konu sırası YAYIN-PLANI.md.
- Resim hakkı olmadan yeni sahne: `kur.py x-kur.json x-hareket.json` hazır karakterleri başka arka plana koyar (olcek, dx, dy, ayna, sil, goz_kapali; "on" = karakterin önündeki nesne, örn. saklambac/onu.png balkabağı). Örnek: saklambac-kur.json. Üretilen katmanlar depoya girmez, yeniden kurulur. Satır eylemi "cik": saklandığı yerden çıkma. Ayrı kullanılınca temiz kesilmiş olanlar: sahne/s3, turuncu/t2, turuncu/t3, el-yikama/e4, el-yikama/e13 k0 (yan yana çizilmiş ikililerin kenarında ötekinin artığı kalabilir).
- STT bir satırı yanlış yazarsa o satırı kesip tek başına birkaç kez yazdır; çoğunlukla ses doğrudur.
- Şarkılı bölüm: arac/sarki/OKU.md (kullanıcı çocuk korosu tarzını seçti).
- canli.py satır eylemi "halka": [[x,y,yarıçap,başlangıç,süre,[b,g,r],dolu]] nesnenin çevresine parlak daire çizer (örnek: daire-kur.json); sahne ayarı "baloncuk": n sabun baloncuğu uçurur. Satırda "bosluk": saniye, o satırdan sonraki sessizliği uzatır (soru sorunca bekleme).
- Uçan hayvanlar (28 Aralık): `python hayvan.py` mavi kuş (hayvan/kus.png) ve kelebek katmanlarını üretir; kur.json'da `hayvan/kus`, `hayvan/kelebek` kaynağı olarak kullan. Karakter ayarı `uc`:[x0,y0,x1,y1,saniye] uçarak gelme, `kanat` kelebek kanadı.
- Süre dersi (28 Aralık, az veri): 15 sn'lik videolar %40-80, 57 sn'likler %15-38 izleniyor. Shorts'u 20-35 sn tut, ilk cümlede olay başlasın ("Merhaba" ile açma).
- Ek katmanlar (`arac/canva-ornek/`): `dilim.py` portakal dilimi, `yildiz.py` parlak yıldız (gece sahnesinde `"isik":1`), `yuva.py` kuş yuvası (kuştan sonra gelir). Çıktıları `hayvan/` altına yazılır; `hayvan/dilim|yildiz|yuva` adıyla kullanılır. Uyuyan kuş: `"goz_kapali":1, "don":[]` + yuva.
