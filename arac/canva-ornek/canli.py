# Katmanlı sahnelerden hareketli bölüm: zıplama, sallanma, el sallama, göz kırpma, konuşurken ağız, kelebek/yaprak.
# Kullanım: python canli.py ayar.json(yap.py ayarı) hareket.json bolum.json ses.wav cikti.mp4 [kare1,kare2,... -> sadece önizleme]
import json, math, os, subprocess, sys, wave, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
cv2.setNumThreads(1)
FPS, W, H, K, OFF = 30, 1080, 1920, 2.4, 0.8
cfg, hrk, bol = (json.load(open(p)) for p in sys.argv[1:4]); out = sys.argv[5]
SC = cfg["sahneler"]; toplam = SC[-1]["bitis"]; N = int(toplam * FPS)
kim = [x["kim"] for x in bol["satirlar"]]; eyl = hrk.get("satir", {})
FONTS = [(ImageFont.truetype(p, 78), set(TTFont(p).getBestCmap())) for p in cfg["fontlar"]]
hf = lambda c: next((f for f, m in FONTS if ord(c) in m), FONTS[0][0])
gen = lambda t: sum(hf(c).getlength(c) for c in t)
def altyazi(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); sat, cur = [], ""
    for w in t.split():
        if cur and gen(cur + " " + w) > W - 160: sat.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    sat.append(cur); y = int(H * .8) - 50 * len(sat)
    for s in sat:
        x = (W - gen(s)) / 2
        for c in s: d.text((x, y), c, font=hf(c), fill="white", stroke_width=9, stroke_fill=(40, 30, 60)); x += hf(c).getlength(c)
        y += 100
    a = np.array(im); y0, y1 = np.where(a[..., 3].any(1))[0][[0, -1]]
    return y0, y1 + 1, a[y0:y1 + 1]
CAP = [(a, b, *altyazi(t)) for a, b, t in cfg["altyazi"]]
w = wave.open(sys.argv[4]); sr = w.getframerate(); x = np.frombuffer(w.readframes(-1), np.int16).astype(np.float32)[::w.getnchannels()] / 32768
ENV = np.array([np.sqrt(np.mean(x[max(0, int((i/FPS-OFF)*sr)):max(1, int((i/FPS-OFF+.045)*sr))]**2) + 1e-9) if i/FPS > OFF and int((i/FPS-OFF)*sr) < len(x) else 0 for i in range(N)])
ENV = np.clip(ENV / (np.percentile(ENV, 93) + 1e-6), 0, 1); ENV = np.convolve(ENV, [.25, .5, .25], "same")
yum = lambda t: t * t * (3 - 2 * t)
G = {}
def yukle(ad):
    if ad not in G:
        s = hrk["sahneler"][ad.replace(".png", "")]; b = ad.replace(".png", ""); ks = []
        for i, c in enumerate(s["karakter"]):
            k = cv2.imread(f"{b}_k{i}.png", -1).astype(np.float32); k[..., :3] *= k[..., 3:] / 255; ks.append(k.astype(np.uint8))
        on = None
        if s.get("on"): on = cv2.imread(b + "_on.png", -1).astype(np.float32); on[..., :3] *= on[..., 3:] / 255; on = on.astype(np.uint8)
        G.clear(); G[ad] = (s, cv2.imread(b + "_arka.jpg"), ks, on)
    return G[ad]
YY, XX = np.mgrid[0:H//2, 0:W//2].astype(np.float32); XX = XX * 2 / K; YY = YY * 2 / K      # 450x800 birim
def sikistir(q, p, e, s):      # göz/ağız: merkeze doğru dikey sıkıştır, çevredeki tüy üstüne gelsin
    cx, cy, rx, ry = e; dx = (q - cx) / (rx * 1.45); yat = np.clip(1 - dx * dx, 0, 1); yat = np.minimum(1, yat * 2.2)
    ss = np.minimum(1.7, 1 - (1 - s) * yat); d = p - cy; u = np.abs(d) / ry; R2 = 1.75
    v = np.where(u < ss, u / ss, np.where(u < R2, 1 + (u - ss) * (R2 - 1) / (R2 - ss), u))
    return np.where(np.abs(dx) < 1, cy + np.sign(d) * v * ry, p).astype(np.float32)
def kirp(t, faz):              # 2,9 sn'de bir göz kırpma
    u = (t + faz) % 2.9
    return 1.0 if u > .24 else max(.1, abs(u - .12) / .12)
def hop(t, c, e):              # zıplama: yükseklik 0..1 ve ezilme
    T = c.get("sure", .62); u = (t % T) / T
    if u < .22: return 0, math.sin(u / .22 * math.pi) * .07 * e
    v = (u - .22) / .78; return 4 * v * (1 - v) * e, -.035 * e * math.sin(v * math.pi)
def kare(i):
    t = i / FPS; n = next(j for j, s in enumerate(SC) if t < s["bitis"]); s = SC[n]; bas = SC[n-1]["bitis"] if n else 0
    sh, arka, ks, on = yukle(s["resim"]); e = .5 - .5 * math.cos(math.pi * (t - bas) / (s["bitis"] - bas)); ey = eyl.get(str(n), {})
    z = max(sh.get("enaz", 1.03), s["zoom"][0] + (s["zoom"][1] - s["zoom"][0]) * e); mx, my = (s["merkez"][0][j] + (s["merkez"][1][j] - s["merkez"][0][j]) * e for j in (0, 1))
    x0 = min(max(mx - .5 / z, 0), 1 - 1 / z) * 450; y0 = min(max(my - .5 / z, 0), 1 - 1 / z) * 800
    f = cv2.warpAffine(arka, np.float32([[z, 0, -x0 * K * z], [0, z, -y0 * K * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    qx0, qy0 = XX / z + x0, YY / z + y0; tl = t - bas
    if "gunes" in sh:
        gx, gy, r = sh["gunes"]; g = np.exp(-((qx0 - gx)**2 + (qy0 - gy)**2) / (2 * r * r)) * (.22 + .1 * math.sin(t * 1.7))
        f += (cv2.resize(g, (W, H))[..., None] * np.float32([70, 170, 255]))
    f = np.clip(f, 0, 255).astype(np.uint8); arkada(f, t, n, sh); f = f.astype(np.float32)
    for c, kt in zip(sh["karakter"], ks):
        faz = c.get("faz", 0)
        ax, ay = 0, 0
        if "uc" in c:                    # uçma: [x0,y0,x1,y1,süre] kayma (450x800), varınca havada süzülür
            a0, b0_, a1, b1_, us, *sz = c["uc"]; sz = sz[0] if sz else 1; u = min(1, tl / us); u = 1 - (1 - u) ** 2.4; ax = a0 + (a1 - a0) * u + 7 * sz * math.sin(t * 1.7 + faz); ay = b0_ + (b1_ - b0_) * u - 26 * math.sin(u * math.pi) + 11 * sz * math.sin(t * 3.1 + faz)
        qx, qy = qx0 - ax, qy0 - ay
        konus = kim[n] in (c["ad"], "ikisi") or kim[n] in c.get("agizlar", {}); m = ENV[i] if konus else 0; faz = c.get("faz", 0); fx, fy = c["ayak"]; boy = c["boy"]
        zip_ = ey.get("zipla", {}).get(c["ad"], 0); sonme = 1 - yum(min(1, max(0, (tl - ey.get("bit", 99)) / .4)))
        yk, ez = hop(max(0, tl - c.get("gecik", 0)), c, zip_ * sonme) if zip_ else (0, 0)
        yk = yk * c.get("yukseklik", 34) + m * c.get("ses", 3); ez += .011 * math.sin(t * 3.6 + faz) - m * .012
        if c["ad"] in ey.get("cik", {}):      # saklandığı yerden çıkma/inme: [başlangıç, son, saniye]
            c0, c1, cs = ey["cik"][c["ad"]]; u = min(1, max(0, tl / cs)); yk += c0 + (c1 - c0) * (u * u * (3 - 2 * u) + .12 * math.sin(u * math.pi))
        eg = (c.get("salla", .035) * math.sin(t * ey.get("tempo", 2.6) + faz)) * (1.5 if konus else 1)
        if "golge" in c:
            a = np.exp(-(((qx - fx) / c["golge"])**2 + ((qy - fy + 2) / (c["golge"] * .16))**2) * 1.3) * .42 * (1 - min(.7, yk / 60))
            f *= 1 - cv2.resize(a, (W, H))[..., None]
        h = (fy - qy - yk); q = fx + (qx - fx) * (1 - ez * .8) - eg * h * np.clip(h / boy, 0, 1.3); p = fy - h / (1 - ez)
        if "kanat" in c: q = c["kanat"][0] + (q - c["kanat"][0]) / np.where(np.abs(q - c["kanat"][0]) < c["kanat"][2], 1, .76 + .24 * math.cos(t * c["kanat"][1] + faz * 2)).astype(np.float32)   # kelebek kanadı: [gövde x, hız, gövde yarı eni]
        for r in c.get("don", []):       # yerel dönme: el, kuyruk, kulak
            ang = math.radians(r["aci"]) * math.sin(t * r["hiz"] + r.get("faz", 0)) * (1 if not r.get("satir") or n in r["satir"] else .3)
            d2 = ((q - r["m"][0])**2 + (p - r["m"][1])**2) / r["r"]**2; wgt = np.clip(1.35 - d2, 0, 1); wgt = wgt * wgt * (3 - 2 * wgt)
            A = ang * wgt; px, py = r["mil"]; ux, uy = q - px, p - py; ca, sa = np.cos(A), np.sin(A); q, p = px + ca * ux + sa * uy, py - sa * ux + ca * uy
        for gi, g in enumerate(c.get("goz", [])):
            b = kirp(t, faz * 1.3 + (gi // 2) * 1.1)
            if b < 1: p = sikistir(q, p, g, b)
        ag = c.get("agizlar", {}).get(kim[n]) or c.get("agiz")
        for ag in (c["agizlar"].values() if kim[n] == "ikisi" and "agizlar" in c else [ag] if ag and konus else []): p = sikistir(q, p, ag, 1 + .9 * m if c.get("kapali") else .5 + .6 * min(1, m * 1.15))
        k = cv2.remap(kt, cv2.resize(q.astype(np.float32), (W, H)) * K, cv2.resize(p.astype(np.float32), (W, H)) * K, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT if "uc" in c else cv2.BORDER_REPLICATE if sh.get("kenar") else cv2.BORDER_REFLECT_101).astype(np.float32)
        if sh.get("kenar"): k *= cv2.resize(np.clip(p + 1, 0, 1).astype(np.float32), (W, H))[..., None]      # kulak ucunun üstünde iz kalmasın
        f = f * (1 - k[..., 3:] / 255) + k[..., :3]
    if on is not None:                   # karakterlerin önündeki nesne (balkabağı gibi)
        k = cv2.warpAffine(on, np.float32([[z, 0, -x0 * K * z], [0, z, -y0 * K * z]]), (W, H), flags=cv2.INTER_CUBIC).astype(np.float32); f = f * (1 - k[..., 3:] / 255) + k[..., :3]
    f = np.clip(f, 0, 255).astype(np.uint8); ustune(f, t, n, sh)
    for x, y, r, b0, sr_, renk, dolu in ey.get("halka", []):      # nesnenin çevresine çizilen parlak daire: x, y, yarıçap, başlangıç, çizim süresi, [b,g,r], dolu
        u = (tl - b0) / sr_
        if u <= 0: continue
        c0 = (int((x - x0) * z * K), int((y - y0) * z * K)); R = r * z * K * (1 + (.03 * math.sin((tl - b0 - sr_) * 5) if u > 1 else 0)); a = min(1, u); a = a * a * (3 - 2 * a)
        pt = np.int32([[c0[0] + R * math.sin(v), c0[1] - R * math.cos(v)] for v in np.linspace(0, 2 * math.pi * a, 90)]); kapali = u >= 1
        if dolu and kapali:
            q = f.copy(); cv2.circle(q, c0, int(R), renk, -1, cv2.LINE_AA); cv2.ellipse(q, (int(c0[0] - R * .38), int(c0[1] - R * .45)), (int(R * .26), int(R * .15)), -35, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
            f = cv2.addWeighted(q, min(1, (u - 1) * sr_ / .4) * .95, f, 1 - min(1, (u - 1) * sr_ / .4) * .95, 0)
        cv2.polylines(f, [pt], kapali, (255, 255, 255), 24, cv2.LINE_AA); cv2.polylines(f, [pt], kapali, renk, 13, cv2.LINE_AA)
        if not kapali: cv2.circle(f, tuple(int(v) for v in pt[-1]), 20, (255, 255, 255), -1, cv2.LINE_AA)
    for a, b, ya, yb, im in CAP:
        if a <= t < b: al = im[..., 3:].astype(np.float32) / 255; f[ya:yb] = (f[ya:yb] * (1 - al) + im[..., 2::-1] * al).astype(np.uint8)
    if t < .25: f = (f * (t / .25)).astype(np.uint8)
    return f
def ustune(f, t, n, sh):
    if sh.get("yagmur"):                 # yağmur damlaları ve yerde halkalar ("yagmur": yoğunluk, 1 = normal)
        r = np.random.RandomState(300 + n); q = f.copy(); m = sh["yagmur"]
        for _ in range(int(85 * m)):
            a, b, c, d = r.rand(4); v = 1.1 + .9 * d; T_ = t * v + a * 5; u = T_ % 1.15; x = ((b + int(T_ / 1.15) * .377) % 1.1) * W - 40 * u; y = (u - .08) * H; L_ = 34 + 46 * d
            cv2.line(q, (int(x), int(y)), (int(x - L_ * .09), int(y + L_)), (255, 240, 222), 2 + int(3 * d), cv2.LINE_AA)
        for _ in range(int(22 * m)):
            a, b, c, d = r.rand(4); T_ = t * (1.3 + .5 * d) + a * 7; u = T_ % 1; k = int(T_); x = (b + k * .618) % 1 * W; y = (.72 + .27 * ((c + k * .414) % 1)) * H; R = 8 + 30 * u
            if u < .8: cv2.ellipse(q, (int(x), int(y)), (int(R), int(R * .35)), 0, 0, 360, (255, 245, 230), 2, cv2.LINE_AA)
            if u < .3: cv2.circle(q, (int(x - 14 * u * 3), int(y - 30 * u * 2)), 4, (255, 248, 236), -1, cv2.LINE_AA); cv2.circle(q, (int(x + 14 * u * 3), int(y - 34 * u * 2)), 4, (255, 248, 236), -1, cv2.LINE_AA)
        f[:] = cv2.addWeighted(q, .78, f, .22, 0); return
    r = np.random.RandomState(7 + n); 
    for _ in range(16):                  # ışık tozları
        x, y, v, b = r.rand(4); X = (x + .03 * math.sin(t * (.5 + v) + b * 9)) * W; Y = ((y - t * (.012 + .02 * v)) % 1) * H
        a = (.25 + .3 * math.sin(t * 2 + b * 20)) ; R = 5 + 9 * b
        if a > 0:
            X0, Y0, r2 = int(X), int(Y), int(R * 2.5); ya, yb, xa, xb = max(0, Y0-r2), min(H, Y0+r2), max(0, X0-r2), min(W, X0+r2)
            if yb > ya and xb > xa:
                gy, gx = np.mgrid[ya:yb, xa:xb]; g = np.exp(-((gx-X)**2 + (gy-Y)**2) / (R*R))[..., None] * a
                f[ya:yb, xa:xb] = (f[ya:yb, xa:xb] * (1-g) + np.float32([150, 225, 255]) * g).astype(np.uint8)
    for j in range(sh.get("baloncuk", 0)):   # yükselen sabun baloncukları
        a, b, c, e = r.rand(4); u = (t * (.09 + .07 * a) + b) % 1.3 - .15; X, Y, R = int((c + .04 * math.sin(t * 1.3 + a * 9)) * W), int((1 - u) * H), int(22 + 48 * e * e)
        x0, y0, x1, y1 = max(0, X-R-6), max(0, Y-R-6), min(W, X+R+6), min(H, Y+R+6)
        if x1 - x0 < 8 or y1 - y0 < 8: continue
        gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = (gx-X) / R, (gy-Y) / R; d = np.sqrt(dx*dx + dy*dy); ic = np.clip((1 - d) * R / 2, 0, 1)
        hu = np.arctan2(dy, dx) + t * .6 + a * 6; renk = np.stack([235 + 20 * np.sin(hu), 215 + 40 * np.sin(hu * 2 + 2), 225 + 30 * np.sin(hu + 4)], -1)
        al = ic * (.06 + .62 * np.clip(d, 0, 1) ** 7); al = np.maximum(al, .9 * np.exp(-(((dx + .42) / .2)**2 + ((dy + .45) / .13)**2)) * ic)[..., None]
        f[y0:y1, x0:x1] = (f[y0:y1, x0:x1] * (1 - al) + np.clip(renk, 0, 255) * al).astype(np.uint8)
def arkada(f, t, n, sh):                 # karakterlerin arkasında: kuş, yaprak, kelebek
    r = np.random.RandomState(70 + n)
    if "gunes" in sh:                             # uzakta kuşlar
        for j in range(4):
            X, Y = (.95 - (t * .035 + j * .06) % 1.2) * W, (.17 + .025 * (j % 3) + .006 * math.sin(t + j)) * H; k = 15 * math.sin(t * 7 + j * 1.3)
            cv2.polylines(f, [np.int32([[X-30, Y-k], [X-14, Y-9-k*.3], [X, Y], [X+14, Y-9-k*.3], [X+30, Y-k]])], False, (30, 35, 70), 4, cv2.LINE_AA)
        return
    if sh.get("ic") or sh.get("yagmur"): return
    for j in range(5):                   # düşen yapraklar
        a, b, c = r.rand(3); u = (t * (.055 + .03 * a) + b) % 1.15 - .07; X = (c + .06 * math.sin(t * 1.1 + a * 9)) * W; Y = u * H
        cv2.ellipse(f, (int(X), int(Y)), (15, max(2, int(8 * abs(math.sin(t * 1.9 + b * 6))))), math.degrees(t * .9 + a * 7) % 360, 0, 360, [(40, 150, 240), (60, 180, 120), (30, 110, 225)][j % 3], -1, cv2.LINE_AA)
    kx, ky = sh.get("kelebek", [.5, .2]); X = (kx + .2 * math.sin(t * .55 + n) + .03 * math.sin(t * 2.3)) * W; Y = (ky + .035 * math.sin(t * 1.3) + .012 * math.sin(t * 4)) * H
    k = .25 + .75 * abs(math.sin(t * 9))
    for d in (-1, 1):
        cv2.ellipse(f, (int(X + d * 21 * k), int(Y - 13)), (max(2, int(22 * k)), 25), d * 25, 0, 360, (60, 140, 250), -1, cv2.LINE_AA)
        cv2.ellipse(f, (int(X + d * 16 * k), int(Y + 15)), (max(2, int(16 * k)), 18), -d * 20, 0, 360, (90, 185, 255), -1, cv2.LINE_AA)
        cv2.circle(f, (int(X + d * 23 * k), int(Y - 15)), max(2, int(8 * k)), (225, 245, 255), -1, cv2.LINE_AA)
    cv2.ellipse(f, (int(X), int(Y)), (5, 24), 0, 0, 360, (45, 50, 80), -1, cv2.LINE_AA)
if len(sys.argv) > 6:
    ts = [float(v) for v in sys.argv[6].split(",")]
    cv2.imwrite(out, np.hstack([cv2.resize(kare(int(v * FPS)), (360, 640), interpolation=cv2.INTER_AREA) for v in ts])); sys.exit()
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-t", str(toplam), "-i", cfg["ses"],
    "-af", f"afade=t=out:st={toplam-.6}:d=0.6", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
with Pool(4) as p:
    for f in p.imap(kare, range(N), 15): ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait(); print("HAZIR", out)
