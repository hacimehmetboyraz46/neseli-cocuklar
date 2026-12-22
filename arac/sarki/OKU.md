# Şarkı denemesi (ACE-Step 1.5, MIT, ticari kullanım serbest)
- Kod: github.com/ace-step/ACE-Step-1.5 -> ~/sarki/ace; model: hf ACE-Step/Ace-Step1.5 -> ~/sarki/ace/checkpoints (9,4 GB).
- Venv: Python 3.12, PyPI'den torch/torchaudio 2.10.0, torchvision 0.25.0, torchcodec<0.11 (download-r2.pytorch.org kapalı).
- `python uret.py zipla.json <klasor> 1,2,3` (şarkı başına ~45 sn), sonra `python coz.py <klasor>` (bellek yetmediği için ayrı adım, ~40 sn), `python3 dinle.py x.wav` sözleri yazıya döker.
- Durum: kullanıcı örnekleri henüz onaylamadı.
