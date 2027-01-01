# Neşeli Çocuklar yayın planı
Yeni sohbet için özet ve devir notu: `DEVIR-NOTU.md`.

Her gün 18.00'de bir video. Ocak ayından itibaren her günün bir dizisi var:

| Gün | Dizi | Sıradaki konular (Ocak 2027) |
|---|---|---|
| Pazartesi | Renk günü | Yeşil, Mor, Pembe, Kahverengi |
| Salı | Hayvan günü | Kedi, Köpek, Ördek, Kuzu |
| Çarşamba | Sayı ve şekil günü | Dörde Kadar Say, Beşe Kadar Say, Kare |
| Perşembe | İyi alışkanlık günü | Dişlerimizi Fırçalayalım, Teşekkür Ederim, Çöpü Kutuya Atalım, Sebze Yiyelim |
| Cuma | Mini masal | Küçük Kar Tanesi, Kayıp Eldiven, Yağmurlu Gün, Yeni Arkadaş |
| Cumartesi | Hareket ve oyun | Saklambaç (hazır, 2 Ocak), Dans Edelim, Kardan Adam, Top Oynayalım |
| Pazar | Ninni ve uyku | Ay Dede, Uykucu Fıstık, Yumuşacık Battaniye, Sessiz Orman |

- Renk bölümlerinin kendi melodisi var: `arac/ses/renkler/`. Kanalın teması: `arac/ses/tema/tema.mp3`.
- Konular pazartesi günkü izlenme bakışına göre değişebilir.
- 18.00 sırası `yukleme.json`, 12.00 sırası `yukleme-2.json` dosyasında; tarih için her zaman bu iki dosyaya bak.
- Şarkı tutarsa cumartesi günleri şarkı günü olabilir (`arac/sarki/OKU.md`).

## Öğle kuşağı (27 Aralık 2026'dan itibaren, saat 12.00)

- Sıra `yukleme-2.json` dosyasında; bu videoları kanal sahibi YouTube Studio'dan yükler. Yükleme sayfası: `python3 arac/yukleme-sayfasi.py cikti/index.html`.
- Konu ağırlığı: mini masal, hayvan ve şarkı. 1 Ocak: Pamuk Bir Tohum Ekti. Akşam 2 Ocak: Haydi, Hareket Edelim.
- Süre: Shorts 20-35 sn, olay ilk cümlede başlasın (57 sn'lik videolar yarıda bırakılıyor).
- Yeni bölüm sırası: `bolumler/x.json` -> `ses_yerel.py` -> `ses_denetle.py` -> `x-kur.json` + `kur.py` -> `bitir.sh`.
- 2 Ocak 12.00: Renkler Şarkısı. 3 Ocak 18.00: Ay Dede. `kur.py` sahne seçenekleri: `gece` (+`ay`, `yildiz`, `gok`), `gunduz` (+`gok`), `gokkusagi`; bölüm dosyasında `kamera` ile satıra özel yakınlaşma.
- 3 Ocak 12.00: Gökkuşağı. 4 Ocak 18.00: Yeşil Renk. Yeni sahne seçenekleri: `yagmur` (yoğunluk; damla ve su halkaları), `bulutlu` (kapalı hava, damlasız).
