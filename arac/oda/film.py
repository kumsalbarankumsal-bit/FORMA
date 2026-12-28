"""EXR kareleri → uygulamanın filmi. bv python: film.py yol <kare klasörü> <çıktı.mp4> [kbit]  ·  film.py saha <şerit klasörü> <durağan.exr> <public/masa> <veri/saha.json> [kbit]
Pozlama koridorda gözün alışması gibi yavaş değişir; renk eğrisi tek yerdedir ki film, durağan kare ve şerit birbirini tutsun."""
import sys, os, glob, json, math, subprocess, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bak import oku; from PIL import Image
def ton(a, k):
    b = np.maximum(a, 0) * k; b = b * np.array([1.02, 1., .985]); y = (b * np.array([.3, .55, .15])).sum(-1, keepdims=True); b = np.maximum(y + (b - y) * 1.12, 0); b = (b * (2.51 * b + .03)) / (b * (2.43 * b + .59) + .14); b = np.clip(b, 0, 1) ** (1 / 2.2); return b
def parla(a, k):
    """ışıkların çevresindeki yumuşak parlama"""
    h, w = a.shape[:2]; q = max(1, w // 480); H, W = h // q * q, w // q * q; p = np.clip(a * k - 1.6, 0, 12.)[:H, :W].reshape(H // q, q, W // q, q, 3).mean((1, 3)); B = W // q // 3; g = np.pad(p, ((B, B), (B, B), (0, 0))); F = np.fft.rfft2(g, axes=(0, 1)); fy, fx = np.fft.fftfreq(g.shape[0])[:, None], np.fft.rfftfreq(g.shape[1])[None]; w_ = W / q; t = sum(np.exp(-2 * (math.pi * r * w_) ** 2 * (fx ** 2 + fy ** 2)) * c for r, c in ((1 / 260, .30), (1 / 70, .22), (1 / 22, .16))); t = np.fft.irfft2(F * t[..., None], s=g.shape[:2], axes=(0, 1))[B:-B, B:-B]; t = np.stack([np.asarray(Image.fromarray(t[..., c].astype("f4"), "F").resize((w, h), Image.BICUBIC)) for c in range(3)], -1); t = np.maximum(t, 0)
    return a + t / k
def sekiz(b, i=0): r = np.random.default_rng(i); return (np.clip(b + (r.random(b.shape) - .5) / 255, 0, 1) * 255 + .5).astype("uint8")
SAHA_K = .40
def yaz(kare, cik, en, boy, fps, kbit, dongu=False):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{en}x{boy}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryslow", "-profile:v", "high", "-pix_fmt", "yuv420p", "-b:v", f"{kbit}k", "-maxrate", f"{kbit * 2}k", "-bufsize", f"{kbit * 3}k", "-x264-params", "aq-mode=3:aq-strength=1.1:deblock=-1,-1", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-movflags", "+faststart", cik], stdin=subprocess.PIPE)
    for k in kare: p.stdin.write(k.tobytes())
    p.stdin.close(); p.wait()
if __name__ == "__main__":
    if sys.argv[1] == "yol":
        L = sorted(glob.glob(sys.argv[2] + "/k*.exr")); lum = []
        for f in L: a = oku(f)[..., :3]; lum.append(np.exp(np.log(a.mean(-1) + 2e-3).mean()))
        lum = np.array(lum); n = len(L); k = np.clip(.075 / lum, .3, 3.2); s = np.linspace(0, 1, n); w = np.clip((s - .86) / .14, 0, 1); k = np.exp(np.convolve(np.pad(np.log(k), 14, mode="edge"), np.hanning(29) / np.hanning(29).sum(), "valid")); k = k * (1 - w) + SAHA_K * w; h, en = oku(L[0]).shape[:2]
        yaz((sekiz(ton(parla(oku(f)[..., :3], k[i]), k[i]), i) for i, f in enumerate(L)), sys.argv[3], en, h, 24, int(sys.argv[4]) if len(sys.argv) > 4 else 7000); print("pozlama", k.round(2)[::12], round(os.path.getsize(sys.argv[3]) / 1e6, 2), "MB")
    elif sys.argv[1] == "klip":  # film.py klip <kare klasörü> <ad> <çıktı klasörü> <veri/film.js> [kbit] [pozlama]: üstte görüntü, altta iki takımın forma maskesi
        import OpenEXR, re; K, ad, cik, V = sys.argv[2:6]; kb = int(sys.argv[6]) if len(sys.argv) > 6 else 5200; pz = float(sys.argv[7]) if len(sys.argv) > 7 else .50; L = sorted(glob.glob(K + "/k*.exr")); os.makedirs(cik, exist_ok=True)
        def ac(f):
            with OpenEXR.File(f) as e: c = {n: v.pixels for q in e.parts for n, v in q.channels.items()}
            return next(v for n, v in c.items() if "Combined" in n)[..., :3].astype("f4"), next(v for n, v in c.items() if "biz" in n), next(v for n, v in c.items() if "rak" in n), next((v for n, v in c.items() if "Mist" in n), None)
        def yay(m):
            """maskedeki az örnek pürüzünü siler"""
            g = np.array([.06, .24, .40, .24, .06], "f4"); m = np.clip(np.asarray(m, "f4"), 0, 1)
            for ax in (0, 1): m = sum(np.roll(m, i - 2, ax) * g[i] for i in range(5))
            return m
        def puslu(a, ms):
            """yağmurlu havanın pusu: uzakta ışık yayılır, kontrast yumuşar; ışık direklerinin çevresinde yoğunlaşır"""
            if ms is None: return a
            m = yay(yay(ms))[..., None] ** .8; h_, w_ = a.shape[:2]; y = np.linspace(1, 0, h_)[:, None, None]; g = np.array([.056, .068, .090]) * (1.12 - .86 * y); return a * (1 - .20 * m) + g * m
        def renkle(b):
            """gece yayını: derin gölge, temiz ışık, çimde canlı yeşil"""
            y = b.mean(-1, keepdims=True); b = b + (b - y) * .10; b = np.clip(b, 0, 1); return np.clip(b * b * (3 - 2 * b) * .55 + b * .45, 0, 1)
        h, en = ac(L[0])[0].shape[:2]; h = h // 4 * 4
        def kare():
            for i, f in enumerate(L):
                a, m1, m2, ms = ac(f); a = puslu(a, ms); u = sekiz(renkle(ton(parla(a[:h], pz), pz)), i); m = np.concatenate([yay(q[:h])[::1, ::1].reshape(h // 2, 2, en // 2, 2).mean((1, 3)) for q in (m1, m2)], 1); yield np.ascontiguousarray(np.concatenate([u, np.repeat((m * 255 + .5).astype("uint8")[..., None], 3, -1)], 0))
        yaz(kare(), f"{cik}/{ad}.mp4", en, h + h // 2, 24, kb); j = json.load(open(K + "/yer.json")); j["sure"] = round(len(L) / 24, 3); eski = json.loads(re.search(r"KLIP = (\{.*\});", open(V).read()).group(1)) if os.path.exists(V) else {}; eski[ad] = j; open(V, "w").write("/* maç filminin çekimleri: süre, vuruş ve gol anı (saniye); arac/oda/film.py yazar */\nexport const KLIP = " + json.dumps(eski) + ";\n"); print(ad, j, round(os.path.getsize(f"{cik}/{ad}.mp4") / 1e6, 2), "MB")
    elif sys.argv[1] == "pencere":  # film.py pencere <kareler> <çıktı.mp4> <veri/mac.json> [kbit]: ham ışık, küp kök kodlu; renk eğrisini uygulama verir
        K, cik, V = sys.argv[2:5]; L = sorted(glob.glob(K + "/k*.exr")); j = json.load(open(K + "/yer.json")); m = float(max(np.percentile(oku(f)[..., :3], 99.95) for f in L[::12])); a = oku(L[0]); h, en = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; ad = (int(L[1][-8:-4]) - int(L[0][-8:-4])) if len(L) > 1 else 1
        yaz((sekiz(np.cbrt(np.clip(oku(f)[:h, :en, :3] / m, 0, 1)), i) for i, f in enumerate(L)), cik, en, h, round(24 / ad), int(sys.argv[5]) if len(sys.argv) > 5 else 2200); json.dump({"k": round(m, 4), "alt": round(j["alt"], 5), "ust": round(j["ust"], 5)}, open(V, "w")); print(m, os.path.getsize(cik) / 1e6, "MB")
    else:
        _, _, K, D, C, V = sys.argv[:6]; d = oku(D)[..., :3]; im = Image.fromarray(sekiz(ton(parla(d, SAHA_K), SAHA_K))); im.save(C + "/saha.webp", quality=88, method=6); L = sorted(glob.glob(K + "/k*.exr"))
        if L:
            j = json.load(open(K + "/yer.json")); a = oku(L[0]); h, en = a.shape[:2]
            h = h // 2 * 2; U = [ton(parla(oku(f)[..., :3], SAHA_K), SAHA_K).astype("f2")[:h] for f in L]; T = np.stack(U); med = np.concatenate([np.median(T[:, y:y + 30].astype("f4"), 0) for y in range(0, h, 30)]).astype("f4")
            def yay(m, n):
                for ax in (0, 1): m = sum(np.roll(m, i, ax) for i in range(-n, n + 1)) / (2 * n + 1)
                return m
            def kare():
                """zemin bütün karelerin ortancasıdır (pürüzsüz, titremeyen çim); yalnız kımıldayan yer o karenin kendisinden gelir"""
                for i, u in enumerate(U):
                    u = u.astype("f4"); f = np.abs(yay(u - med, 1)).max(-1); m = np.clip((f - .030) / .045, 0, 1); m = m * np.clip((yay(m, 5) - .09) / .07, 0, 1); m = np.clip(yay(np.maximum.reduce([np.roll(np.roll(m, dx, 1), dy, 0) for dx in (-2, 0, 2) for dy in (-2, 0, 2)]), 1), 0, 1)[..., None]; yield sekiz(med + (u - med) * m, i)
            yaz(kare(), C + "/saha.mp4", en, h, 24, int(sys.argv[6]) if len(sys.argv) > 6 else 5000); json.dump({"ust": round(1 - j["ust"], 5), "boy": round(h / (en * .625), 5)}, open(V, "w")); print(os.path.getsize(C + "/saha.mp4") / 1e6, "MB")
