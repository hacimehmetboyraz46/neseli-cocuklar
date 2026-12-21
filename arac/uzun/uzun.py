# Uzun yatay video (1920x1080): acilis + baslik kartlari + bolumler + kapanis. python uzun.py cikti.mp4 [kart onizleme]
import cv2, json, math, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
O = os.path.expanduser("~/oyun"); R = "/home/user/nc-repo"; C = R + "/arac/canva-ornek/"; W, H, FPS = 1920, 1080, 30
L = [("Turuncu Renk", O+"/turuncu.mp4", "turuncu/pk"), ("Sırayla Oynayalım", O+"/sirayla.mp4", "sahne/s7"), ("İnek Ne Der?", R+"/videolar/1-Inek-Ne-Der.mp4", "turuncu/t1"),
     ("Ellerimizi Yıkayalım", O+"/el-yikama.mp4", "el-yikama/e8"), ("Sarı Renk", R+"/videolar/4-Sari-Renk.mp4", "turuncu/t2"), ("Paylaşmak Güzeldir", R+"/videolar/2-Paylasmak-Guzeldir.mp4", "el-yikama/e3"),
     ("Bir, İki, Üç", R+"/videolar/5-Bir-Iki-Uc.mp4", "el-yikama/e6"), ("Mavi Renk", R+"/videolar/8-Mavi-Renk-3D.mp4", "el-yikama/e1"), ("Yardımlaşmak", R+"/videolar/6-Yardimlasmak.mp4", "turuncu/t4"),
     ("Zıpla Zıpla", R+"/videolar/7-Zipla-Zipla.mp4", "turuncu/t3"), ("İyi Geceler", R+"/videolar/3-Iyi-Geceler.mp4", "turuncu/sunset")]
FP = [C + "fonts/b-latin.ttf", C + "fonts/b-latin-ext.ttf"]; CM = [set(TTFont(p).getBestCmap()) for p in FP]
def yazi(t, boy, renk="white"):
    F = [ImageFont.truetype(p, boy) for p in FP]; f = lambda c: next((F[i] for i in (0, 1) if ord(c) in CM[i]), F[0]); g = sum(f(c).getlength(c) for c in t)
    im = Image.new("RGBA", (int(g) + 60, int(boy * 1.6))); d = ImageDraw.Draw(im); x = 30
    for c in t: d.text((x, 20), c, font=f(c), fill=renk, stroke_width=max(6, boy // 9), stroke_fill=(40, 30, 60)); x += f(c).getlength(c)
    return np.array(im)[..., [2, 1, 0, 3]].astype(np.float32)
def kes(p, h):
    k = cv2.imread(p, -1); ys, xs = np.where(k[..., 3] > 20); k = k[ys.min():ys.max()+1, xs.min():xs.max()+1].astype(np.float32); k[..., :3] *= k[..., 3:] / 255
    return cv2.resize(k, (int(k.shape[1] * h / k.shape[0]), h), interpolation=cv2.INTER_AREA)
F_, P_ = kes(C + "el-yikama/e6_k0.png", 690)[:, ::-1].copy(), kes(C + "turuncu/t3_k0.png", 790)
def koy(f, im, cx, alt, sx=1, sy=1, on=False):
    im = cv2.resize(im, (max(1, int(im.shape[1] * sx)), max(1, int(im.shape[0] * sy)))); h, w = im.shape[:2]; x, y = int(cx - w / 2), int(alt - h)
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if xb <= xa or yb <= ya: return
    s = im[ya-y:yb-y, xa-x:xb-x]; a = s[..., 3:] / 255; f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - a) + (s[..., :3] if on else s[..., :3] * a)
def kart(bas, alt, arka, n):
    b = cv2.imread(C + arka + "_arka.jpg"); b = cv2.GaussianBlur(cv2.resize(b, (W, int(W * 16 / 9)))[900:900 + H + 80], (0, 0), 14).astype(np.float32) * .92
    boy = 150
    while yazi(bas, boy).shape[1] > 860: boy -= 6
    T, A = yazi(bas, boy), yazi(alt, 62, (255, 214, 90))
    for i in range(n):
        t = i / FPS; dy = int(20 + 20 * math.sin(t)); f = b[dy:dy + H].copy(); v = (t * 2) % 1; hop = 4 * v * (1 - v)
        for im, x, faz in ((P_, P_.shape[1] / 2 - 2, 0), (F_, W - F_.shape[1] / 2 + 2, .5)):
            v = (t * 2 + faz) % 1; hop = 4 * v * (1 - v); ez = .05 * max(0, 1 - hop * 3); gir = 1 - (1 - min(1, t / .45)) ** 3
            g = np.zeros((H, W), np.uint8); cv2.ellipse(g, (int(x), 1012), (170, 22), 0, 0, 360, int(90 - 45 * hop), -1); f[980:1045] *= 1 - cv2.GaussianBlur(g[980:1045], (0, 0), 7)[..., None] / 255 * gir
            koy(f, im, x + (1 - gir) * (-600 if x < 900 else 600), 1015 - 62 * hop, 1, 1 - ez, True)
        u = min(1, max(0, (t - .15) / .45)); z = u * (1 + .35 * math.sin(u * math.pi)) if u < 1 else 1 + .015 * math.sin(t * 6)
        if z > .03: koy(f, T, W / 2, 560 + T.shape[0] * z / 2, z, z); koy(f, A, W / 2, 400, min(1, z), min(1, z))
        son = min(1, (n - i) / 8, i / 5 if i < 5 else 1); yield np.clip(f * son, 0, 255).astype(np.uint8)
MASK = np.zeros((H, W), np.uint8); KY, KH = 24, 1032; KW = int(KH * 1080 / 1500) // 2 * 2; KX = (W - KW) // 2
def yuv(x0, y0, x1, y1, r):
    m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0+r, y0), (x1-r, y1), 255, -1); cv2.rectangle(m, (x0, y0+r), (x1, y1-r), 255, -1)
    for a in (x0+r, x1-r):
        for b in (y0+r, y1-r): cv2.circle(m, (a, b), r, 255, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), .8).astype(np.float32)[..., None] / 255
M1, M2 = yuv(KX, KY, KX+KW, KY+KH, 44), yuv(KX-10, KY-10, KX+KW+10, KY+KH+10, 54); GOL = cv2.GaussianBlur(M2[..., 0], (0, 0), 22)[..., None] * .45
def bolum(p):
    q = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", p, "-vf", f"fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    while True:
        d = q.stdout.read(1080 * 1920 * 3)
        if len(d) < 1080 * 1920 * 3: break
        v = np.frombuffer(d, np.uint8).reshape(1920, 1080, 3); a = v[190:1690]          # yazı ve yüzler kalır
        k = cv2.resize(v[500:1108], (96, 54), interpolation=cv2.INTER_AREA); f = cv2.resize(cv2.GaussianBlur(k, (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * .85
        f *= 1 - GOL; f = f * (1 - M2) + 250 * M2; ic = np.zeros((H, W, 3), np.float32); ic[KY:KY+KH, KX:KX+KW] = cv2.resize(a, (KW, KH), interpolation=cv2.INTER_AREA)
        yield (f * (1 - M1) + ic * M1).astype(np.uint8)
    q.wait()
def yaz(kareler, ses_arg, ad, fc):
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ses_arg, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-shortest", ad], stdin=subprocess.PIPE)
    try:
        for f in kareler: ff.stdin.write(f.tobytes())
        ff.stdin.close()
    except BrokenPipeError: pass       # ses bitince ffmpeg kapanır
    assert ff.wait() == 0, ad
if __name__ == "__main__":
    tur = sys.argv[1]; os.makedirs(O + "/uz", exist_ok=True); Z = json.load(open(O + "/sarki/s.wav.json")); S = O + "/sarki/s.wav"; TM = O + "/sarki/tema.wav"
    LN = "loudnorm=I=-16:TP=-1.5:LRA=9"
    def kartyap(ad, bas, alt, arka, satirlar, gec=.7):
        d = sum(Z[k][1] - Z[k][0] + .35 for k in satirlar) + gec + .5; d = max(3.4, d); fc = []; g = []; t = gec
        for j, k in enumerate(satirlar): fc.append(f"[1:a]atrim={max(0,Z[k][0]-.05)}:{Z[k][1]+.15},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,adelay={int(t*1000)}:all=1[v{j}]"); g.append(f"[v{j}]"); t += Z[k][1] - Z[k][0] + .35
        fc = ";".join(fc) + f";[2:a]volume=.32,atrim=0:{d}[m];" + "".join(g) + f"[m]amix=inputs={len(g)+1}:duration=longest:normalize=0,atrim=0:{d},afade=t=out:st={d-.5}:d=0.5,{LN}[a]"
        yaz(kart(bas, alt, arka, int(d * FPS)), ["-i", S, "-i", TM], O + f"/uz/{ad}.mp4", fc)
    if tur == "kartlar":
        from multiprocessing import Process
        P = lambda *a: isler.append(Process(target=kartyap, args=a)); isler = []
        P("00", "Neşeli Çocuklar", "Pamuk ve Fıstık ile", "turuncu/t1", [0, 1, 2, 3, 4], .9)
        for i, (b, _, a) in enumerate(L): P(f"{i+1:02d}a", b, f"{i+1}. bölüm", a, [[5], [6], [7]][i % 3] if i else [3])
        P("99", "Hoşça kalın!", "Yarın yine görüşelim", "turuncu/sunset", [8])
        for g in range(0, len(isler), 4): [p.start() for p in isler[g:g+4]]; [p.join() for p in isler[g:g+4]]
        assert all(p.exitcode == 0 for p in isler)
    elif tur == "onizle":
        cv2.imwrite(O + "/kart.png", np.hstack([cv2.resize(list(kart("Ellerimizi Yıkayalım", "4. bölüm", "el-yikama/e8", 70))[42], (960, 540)), cv2.resize(next(f for i, f in enumerate(bolum(O + "/turuncu.mp4")) if i == 330), (960, 540))]))
    else:
        for i in map(int, tur.split(",")): yaz(bolum(L[i][1]), ["-i", L[i][1]], O + f"/uz/{i+1:02d}b.mp4", f"[1:a]{LN}[a]")
