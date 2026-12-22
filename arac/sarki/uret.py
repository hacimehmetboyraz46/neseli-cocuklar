# python uret.py is.json cikti_klasoru tohum1,tohum2 [lm]
import json, os, sys, time, torch
A = os.path.expanduser("~/sarki/ace"); sys.path.insert(0, A); os.chdir(A); torch.set_num_threads(4)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
i = json.load(open(sys.argv[1])); t = time.time(); d = AceStepHandler()
print(d.initialize_service(project_root=A, config_path="acestep-v15-turbo", device="cpu")[1], round(time.time() - t), "sn", flush=True)
L = LLMHandler(); lm = len(sys.argv) > 4
if lm: print(L.initialize(checkpoint_dir=A + "/checkpoints", lm_model_path="acestep-5Hz-lm-1.7B", backend="pt", device="cpu", offload_to_cpu=False, dtype=None))
os.makedirs(sys.argv[2], exist_ok=True)
def sakla(self, lat, *a, **k):      # bellek yetmiyor: sese çevirme ayrı adımda (coz.py)
    torch.save(lat.float().cpu().clone(), f"{sys.argv[2]}/{s}.pt"); return torch.zeros(1, 2, lat.shape[-1] * 1920)
type(d).tiled_decode = sakla
def oku(self, a, *x, **k):          # kaynak şarkının kayıtlı hesabını (.pt) kullan
    l = torch.load(i["src_audio"][:-4] + ".pt", weights_only=True); print("kaynak", a.shape, l.shape, flush=True); return l[0] if a.dim() == 2 else l
if i.get("src_audio"): type(d).tiled_encode = oku
for s in map(int, sys.argv[3].split(",")):
    t = time.time(); r = generate_music(d, L, GenerationParams(thinking=lm, vocal_language="tr", inference_steps=8, shift=3.0, seed=s, use_cot_caption=False, use_cot_language=False, **i),
        GenerationConfig(batch_size=1, use_random_seed=False, seeds=[s], audio_format="wav"), save_dir=sys.argv[2])
    print(s, r.success, r.error, [x.get("path") for x in r.audios], round(time.time() - t), "sn", flush=True)
print("BITTI")
