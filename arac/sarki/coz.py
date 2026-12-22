# python coz.py klasor : *.pt -> wav (yalnız VAE yüklü)
import glob, os, sys, torch, soundfile as sf
from diffusers import AutoencoderOobleck
torch.set_num_threads(4); v = AutoencoderOobleck.from_pretrained(os.path.expanduser("~/sarki/ace/checkpoints/vae")).eval(); C, O = 64, 12
with torch.inference_mode():
    for p in sorted(glob.glob(sys.argv[1] + "/*.pt")):
        l = torch.load(p, weights_only=True); T = l.shape[-1]; out = []
        for a in range(0, T, C):
            x0, x1 = max(0, a - O), min(T, a + C + O); w = v.decode(l[..., x0:x1]).sample[0]; h = w.shape[-1] // (x1 - x0)
            out.append(w[:, (a - x0) * h:(min(T, a + C) - x0) * h])
        w = torch.cat(out, 1); w = w / w.abs().max() * .89; sf.write(p[:-3] + ".wav", w.T.numpy(), 48000); print(p, w.shape, flush=True)
