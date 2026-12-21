# Sahne resimlerini katmanlara ayırır: her karakter saydam PNG, arkası doldurulmuş arka plan.
# Kullanım: python katman.py hareket.json [s1,s2]  (onnxruntime, opencv; modeller MODEL klasöründe: bir.onnx = BiRefNet_lite, lama.onnx = LaMa)
import json, os, sys, numpy as np, cv2, onnxruntime as ort
MODEL = os.environ.get("MODEL", os.path.expanduser("~/oyun"))
cfg = json.load(open(sys.argv[1])); W, H, K = 1080, 1920, 2.4   # yapılandırma 450x800 birimdedir
S = ort.InferenceSession(MODEL + "/bir.onnx"); L = ort.InferenceSession(MODEL + "/lama.onnx")
def matte(im):
    x = (cv2.resize(im, (1024, 1024)).astype(np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]
    m = S.run(None, {S.get_inputs()[0].name: x.astype(np.float32).transpose(2, 0, 1)[None]})[-1][0, 0]
    if m.min() < -.01 or m.max() > 1.01: m = 1 / (1 + np.exp(-m))
    return np.clip(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
def poly(p):
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [(np.array(p) * K).astype(np.int32)], 1.0)
    return cv2.GaussianBlur(m, (0, 0), 5)
for ad, s in cfg["sahneler"].items():
    if len(sys.argv) > 2 and ad.split("/")[-1] not in sys.argv[2].split(","): continue
    im = cv2.cvtColor(cv2.imread(ad + ".png"), cv2.COLOR_BGR2RGB); a = matte(im); hepsi = np.zeros((H, W), np.float32)
    for i, c in enumerate(s["karakter"]):
        m = a * poly(c["bolge"]) if "bolge" in c else a.copy()
        for x, y, rx, ry in c.get("yama", []):          # matın kaçırdığı parça: yumuşak kenarlı yama
            e = np.zeros((H, W), np.float32); cv2.ellipse(e, (int(x*K), int(y*K)), (int(rx*K), int(ry*K)), 0, 0, 360, 1.0, -1)
            m = np.maximum(m, cv2.GaussianBlur(e, (0, 0), 14))
        hepsi = np.maximum(hepsi, m)
        cv2.imwrite(f"{ad}_k{i}.png", np.dstack([im[..., ::-1], (m * 255).astype(np.uint8)]))
    h = cv2.dilate((hepsi > .05).astype(np.uint8), np.ones((31, 31)))
    si = cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    sm = (cv2.resize(h, (512, 512), interpolation=cv2.INTER_NEAREST) > 0).astype(np.float32); n = [i.name for i in L.get_inputs()]
    r = L.run(None, {n[0]: si.transpose(2, 0, 1)[None], n[1]: sm[None, None]})[0][0].transpose(1, 2, 0)
    if r.max() < 2: r = r * 255
    r = cv2.resize(np.clip(r, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    k = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 6)[..., None]
    cv2.imwrite(f"{ad}_arka.jpg", (im * (1 - k) + r * k).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(ad, flush=True)
