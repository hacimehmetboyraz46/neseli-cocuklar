# Canva sahne resimlerinden "masal kitabı" tarzı video: yavaş yakınlaşma/kaydırma, altyazı, ses.
# Kullanım: python3 yap.py sahne.json cikti.mp4
import json, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
FPS, W, H = 30, 1080, 1920
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
FONTS = []
for p in cfg["fontlar"]:
    FONTS.append((ImageFont.truetype(p, 78), set(TTFont(p).getBestCmap())))
def harf_font(c):
    for f, cm in FONTS:
        if ord(c) in cm: return f
    return FONTS[0][0]
def yazi_genislik(t): return sum(harf_font(c).getlength(c) for c in t)
def yazi(d, x, y, t):
    for c in t:
        f = harf_font(c)
        d.text((x, y), c, font=f, fill="white", stroke_width=9, stroke_fill=(40, 30, 60))
        x += f.getlength(c)
def altyazi_katmani(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    sat, cur = [], ""
    for w in t.split():
        if cur and yazi_genislik(cur + " " + w) > W - 160: sat.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    sat.append(cur)
    y = int(H * 0.80) - 50 * len(sat)
    for s in sat:
        yazi(d, (W - yazi_genislik(s)) / 2, y, s); y += 100
    return im
resimler = {}
def resim(p):
    if p not in resimler:
        resimler[p] = Image.open(p).convert("RGB").resize((W * 2, H * 2), Image.LANCZOS)
    return resimler[p]
def ease(x): return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))
sahneler = cfg["sahneler"]; toplam = sahneler[-1]["bitis"]
caps = [(c[0], c[1], c[2], altyazi_katmani(c[2])) for c in cfg["altyazi"]]
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-ss", str(cfg["ses_bas"]), "-t", str(toplam), "-i", cfg["ses"],
    "-af", f"afade=t=out:st={toplam-0.6}:d=0.6", "-map", "0:v", "-map", "1:a",
    "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
for i in range(int(toplam * FPS)):
    t = i / FPS
    s = next(x for x in sahneler if t < x["bitis"])
    bas = sahneler[sahneler.index(s) - 1]["bitis"] if sahneler.index(s) else 0
    k = ease((t - bas) / (s["bitis"] - bas))
    z = s["zoom"][0] + (s["zoom"][1] - s["zoom"][0]) * k          # 1.0 = tam kare
    cx = s["merkez"][0][0] + (s["merkez"][1][0] - s["merkez"][0][0]) * k
    cy = s["merkez"][0][1] + (s["merkez"][1][1] - s["merkez"][0][1]) * k
    src = resim(s["resim"]); cw, ch = 2 * W / z, 2 * H / z
    x0 = min(max(cx * 2 * W - cw / 2, 0), 2 * W - cw); y0 = min(max(cy * 2 * H - ch / 2, 0), 2 * H - ch)
    kare = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
    for a, b, _, im in caps:
        if a <= t < b: kare.alpha_composite(im)
    if t < 0.25: kare = Image.blend(Image.new("RGBA", (W, H), "black"), kare, t / 0.25)
    ff.stdin.write(kare.convert("RGB").tobytes())
ff.stdin.close(); ff.wait(); print("HAZIR", out)
