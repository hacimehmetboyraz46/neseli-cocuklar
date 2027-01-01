# Sohbet Özeti: Kanalın Kuruluş Günü (17 Aralık 2026)

Bu dosya, Neşeli Çocuklar kanalının kurulduğu ilk sohbetin yedeğidir.
Gizli bilgi (anahtar, şifre, e-posta, süreli indirme bağlantısı) içermez.

## 1. Kararlar

- **Kanal:** Ayrı bir kanal açıldı: "neselicocuklar". Windsor.ai üzerinden bağlandı (YouTube hesabı 216485).
- **Yaş grubu:** 2–5 yaş.
- **İçerik:** Eğitici kısa bilgiler, mini masallar, şarkı ve tekerlemeler.
- **Görünüm:** 3D çizgi film.
- **Maskotlar:**
  - **Pamuk:** Kırmızı fularlı, beyaz yavru tavşan.
  - **Fıstık:** Yeşil sırt çantalı, turuncu sincap.
  - Karakter kâğıdı onaylandı (Canva görsel numarası: MAHd9pnZblg).
- **Haftalık düzen:**
  - Pazartesi: renkler
  - Salı: mini masal
  - Çarşamba: sayılar
  - Perşembe: şarkı ya da tekerleme
  - Cuma: hayvanlar ve sesleri
  - Cumartesi: mini masal
  - Pazar: iyi geceler
- **Günlük hedef:** Kullanıcı günde 3 video istedi.
- **Kurallar:**
  - Her videoda "çocuklar için yapıldı" (made for kids) işareti açık olacak.
  - Kategori: Eğitim (27).
  - Sadece özgün karakterler kullanılacak.
  - Bütün metinler TDK imla kılavuzuna uygun olacak.

## 2. Neler yapıldı

1. **Canva:**
   - Ücretsiz planın yapay zekâ hakkı tek videoda bitti. Yedek model Türkçeyi bozuk okudu.
   - Kullanıcı Canva Business aldı. Gelişmiş model (seedance, 720p) Türkçeyi düzgün okudu ve kullanıcı onayladı.
2. **İlk video yayınlandı:** "Kırmızı Renk 🍎 Pamuk ve Fıstık ile Renkleri Öğreniyoruz #shorts"
   - https://www.youtube.com/watch?v=u4LX4wZ9W40
3. **Haftalık paket:**
   - 4 video üretildi: İnek Ne Der, Paylaşmak Güzeldir, İyi Geceler, Sarı Renk.
   - 3 video Canva'nın aylık hakkı bittiği için üretilemedi: Yardımlaşmak, Bir İki Üç, Zıpla Zıpla.
4. **Seslendirme sorunu:**
   - Canva'nın sesi "Fıstık" yerine "Fistik", "Pamuk'un" yerine "Pamuka" dedi.
   - Kullanıcının kuralı: "Bu kanal tamamen Türkçe. O yüzden seslendirmeleri Türkçe imla kılavuzuna göre ayarla."
   - Metinler TDK'ye göre yeniden yazıldı (bkz. `ilk-seslendirme-metinleri.md`).
5. **Ücretsiz Piper sesi reddedildi:** Denendi, robotik bulundu. Kullanıcının isteği: ücretli araçlar alındı, sonuç profesyonel olmalı.
6. **Gemini Türkçe sesi:**
   - Kullanıcı bir Gemini API anahtarı aldı.
   - "Bearer" biçimindeki kayıtla Gemini ses vermedi.
   - Anahtar ortam değişkeni olarak eklendi (`GEMINI_API_KEY`).
   - İş yeni bir oturumda devam etti. Bu oturum, yeni oturuma 6 Canva videosunun kayıt numaralarını ve yeni indirme bağlantılarını gönderdi.
7. **Müzik:** Telifsiz, özgün arka plan müziği üreten bir betik yazıldı: "neşeli" ve "ninni" (bkz. `ilk-muzik.py`).

## 3. Canva video kayıtları

| Video | Canva iş numarası | Canva video |
|---|---|---|
| İnek Ne Der | 71969e6c-48da-4ad7-9858-ba29389989d8 | VAHd9y8w48s |
| Paylaşmak Güzeldir | 2b443aa0-c3b1-4489-8383-d55aa46a308e | VAHd99l7T8c |
| İyi Geceler | fa1295f4-8030-4c52-a9f7-793c38cf5fec | VAHd91mtCpc |
| Sarı Renk | c4d40e33-97c3-437d-b1da-ed13d053b21d | VAHd9y3CrAY |
| Kırmızı Renk (yayında) | 82937afb-8a91-4163-8509-e6c70ed10b16 | VAHd94Yi0cI |
| Kırmızı Renk Deneme (kullanılmadı) | a3532f2a-cef4-4802-ab50-ae0786cb956e | VAHd93vxZdI |

## 4. Bu sohbetten çıkan dersler

- Sohbet her zaman Türkçe olacak.
- Önce profesyonel kalitedeki çözüm sunulacak. Ücretsiz ve robotik yedekler ana cevap olarak sunulmayacak.
- Seslendirmede "Pamuk" ve "Fıstık" doğru okunacak; metinler TDK kurallarına uyacak:
  - özel adlara gelen eklerde kesme işareti (Pamuk'un, Fıstık'ın),
  - ünlemden ve seslenmeden sonra virgül ("Merhaba, çocuklar!"),
  - bağlaç olan "de" ayrı yazılır.
- Gemini'nin Türkçe ses modeli, anahtar `x-goog-api-key` başlığıyla gönderildiğinde çalışır.
