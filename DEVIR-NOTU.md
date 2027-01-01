# Neşeli Çocuklar devir notu (1 Ocak 2027)

Yeni bir sohbet bu dosyayı okuyarak işe kaldığı yerden devam edebilir. Kurallar ve üretim adımları: `.claude/skills/neseli-video/SKILL.md`; konu planı: `YAYIN-PLANI.md`; şarkılar: `arac/sarki/OKU.md`. Güncel sıra için `yukleme.json` ve `yukleme-2.json` esastır.

## Özet
- Kanal: neselicocuklar. Karakterler: Pamuk (beyaz tavşan, kırmızı fular) ve Fıstık (sincap, yeşil çanta). 2-5 yaş, tamamı Türkçe.
- 17 Aralık 2026'da başladı: kanal resmi, kapak, açıklama ve 4 oynatma listesi kuruldu; ilk bölümler hazırlandı.
- Denenip bırakılanlar: kodla çizilen 3D görünüm (beğenilmedi), ücretli Google sesi, ücretli yükleme paketleri.
- Bugünkü yöntem: Canva çizgi film sahnelerinden kesilmiş hareketli karakterler, yerel ücretsiz ses (Chatterbox, B ayarı), yerel şarkı üretimi (ACE-Step, çocuk korosu).
- Hazır bütün videolar `videolar/` klasöründe.

## Kararlar
- 18.00 videosunu Claude yükler (Windsor, günde 1 ücretsiz hak, 11.00'de yenilenir). 12.00 videosunu kanal sahibi YouTube Studio'dan yükler; `yukleme-2.json` videoları Windsor'la YÜKLENMEZ.
- Claude her gün sormadan 2 yeni video üretir. Pazartesi haftalık izlenmeye bakar.
- "Çocuklara özel" açık, kategori 27, özgün karakterler, TDK imlası. Ücretli paket önerilmez. Gizli anahtar hiçbir dosyaya yazılmaz.
- Shorts 20-35 sn; olay ilk cümlede başlar.

## Yayın sıraları
Tarihler ve durumlar yalnızca `yukleme.json` (18.00, Claude) ve `yukleme-2.json` (12.00, kanal sahibi) dosyalarında tutulur. `video_id` olan kayıt yüklenmiştir; kanal sahibi "yükledim" deyince kayda `"yuklendi": true` yazılır. Tarihi geçen ve yüklenmeyen 12.00 videosu ilk boş güne alınır.

## Oynatma listeleri
Renkleri Öğreniyoruz PLRa6n4NTlijU · Hayvanları Tanıyoruz PLYLNdY6W6kRk · Mini Masallar PLbQ6vpQOQZek · Uyku Öncesi Ninniler PLC0Dvu1AObh4

## Üretimde öğrenilenler
- Zıplayan ya da kenara değen karakterde `kenar: 1` kullan; uçan hayvan (`uc`) sahnenin son katmanı olmalı ve kadrajdan taşmaması için o satırda `kamera` sabit kalmalı.
- Çok kısa cümleler bozuk seslendiriliyor; cümleyi uzat. Tek satır düzeltme: `arac/ekle.sh`. Sahnelerin toplu görünümü: `arac/canva-ornek/tabaka.py`.
- Şarkıda birkaç tohum üret, sözleri tam olanı seç, bozuk yeri `repaint` ile onar. Bellek yetmediği için video işleme ile söz ölçümü aynı anda çalıştırılmaz.
- Canva yapay zekâ görsel hakkı 28 Aralık'ta bitti; yenilenene kadar hazır katmanlar kullanılır.

## Bu depoda olmayanlar
Ses ve şarkı modelleri (büyük; indirme adresleri SKILL.md ve `arac/sarki/OKU.md` içinde) ile bölümlerin ara ses dosyaları. İkisi de yeniden kurulabilir.
