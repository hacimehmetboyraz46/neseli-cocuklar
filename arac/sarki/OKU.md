# Şarkı denemesi (ACE-Step 1.5, MIT, ticari kullanım serbest)
- Kod: github.com/ace-step/ACE-Step-1.5 -> ~/sarki/ace; model: hf ACE-Step/Ace-Step1.5 -> ~/sarki/ace/checkpoints (9,4 GB).
- Venv: Python 3.12, PyPI'den torch/torchaudio 2.10.0, torchvision 0.25.0, torchcodec<0.11 (download-r2.pytorch.org kapalı).
- `python uret.py zipla.json <klasor> 1,2,3` (şarkı başına ~45 sn), sonra `python coz.py <klasor>` (bellek yetmediği için ayrı adım, ~40 sn), `python3 dinle.py x.wav` sözleri yazıya döker.
- Durum: kullanıcı 22 Aralık'ta çocuk korolu 2. örneği seçti (caption zipla2.json'da). Baş kısmı bozuktu; repaint ile (0-22 sn) düzeltildi, tohum 14.
- Az söz = temiz söz: 45 sn'ye 2 satır kıta + 2 nakarat sığıyor. Birkaç tohum üret, `zaman.py x.wav` (faster-whisper, kelime zamanları) ile sözleri tam olanı seç.
- Klip: arac/canva-ornek/zipla-yap.py (vuruşa oturan zıplama, kelimeye göre altyazı ve ağız) -> kur.py -> canli.py.

- 2. şarkı "Köpük Köpük": kopuk.json ile 6 tohum -> `dokum.py klasor` hepsini yazıya döker -> en iyisi (4) seçildi, bozuk tek dize kopuk2.json (repaint 7-11,4 sn, tohum 24) ile yeniden söyletildi. Klip: arac/canva-ornek/kopuk-yap.py.
- 3. şarkı "Renkler Şarkısı": renk.json, tohum 6 (6 denemede sözleri tam olan tek kayıt), 8,3. saniyeden kesildi. `uret.py`'ye dosya yollarını TAM ver (çalışma klasörünü değiştiriyor). Klip: arac/canva-ornek/renk-yap.py.
- 4. şarkı "Mavi Kuş": kus.json, tohum 4 (sözleri eksiksiz), 8,4. saniyeden 32,6 sn kesildi (ffmpeg -ss girdi dosyasından ÖNCE yazılmalı, yoksa afade kayar). Klip: arac/canva-ornek/kus-yap.py (~/sarki/v ile çalıştır).
- 5. şarkı "Günaydın": gunaydin.json tohum 2; ilk nakaratın sonu gunaydin2.json (repaint 20,9-24,6 sn, tohum 34) ile onarıldı. Klip: arac/canva-ornek/gunaydin-yap.py.
