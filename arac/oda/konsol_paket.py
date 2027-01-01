"""Oyun Odası çizimleri → uygulamanın okuduğu dosyalar.
   konsol_paket.py plaka <çizim klasörü> <public/oyun> <src/dunya/veri/konsol.json>   tam kare (lamba, gok, ekran), derinlik, yedek kare
   konsol_paket.py iz    <çizim klasörü> <klip>                                       klibin hareket ettiği alan
   konsol_paket.py klip  <çizim klasörü> <klip> <public/oyun> <konsol.json> [crf]     2x2 döşeme: lamba, gok / ekran, alan (oyna ve gol aynı alanı kullanır)"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from salon_bak import oku, egri; from PIL import Image, ImageFilter
KAT = ["lamba", "gok", "ekran"]; GRUP = {"oyna": ("oyna", "gol"), "gol": ("oyna", "gol"), "ara": ("ara",)}
def kod(c, m): return np.cbrt(np.clip(np.nan_to_num(c) / m, 0, 1))
def yaz(a, yol, en, k=90, tit=True):
    if tit: a = a + (np.random.default_rng(3).random(a.shape) - .5) / 255
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))
    if im.size[0] != en: im = im.resize((en, round(en * im.size[1] / im.size[0])), Image.LANCZOS)
    im.save(yol, quality=k, method=6)
if sys.argv[1] == "plaka":
    K, C, V = sys.argv[2:5]; os.makedirs(C, exist_ok=True); D = json.load(open(f"{K}/konsol.json")); O = {}; R = oku(f"{K}/oyun.exr"); en = R["alfa"].shape[1]
    for k in KAT: c = R[k]; q = float(np.clip(np.percentile(c.max(-1), 99.95), .05, 8.)); O[k] = round(q, 4); e = kod(c, q); yaz(e, f"{C}/{k}-2.webp", en, 92); yaz(e, f"{C}/{k}-1.webp", 1440, 86)
    import OpenEXR; F = OpenEXR.File(f"{K}/z.exr", separate_channels=True); z = next(np.asarray(c.pixels, np.float32) for p in F.parts for a, c in p.channels.items() if a.split(".")[0] == "z"); Z = 1 / np.clip(z, .55, 60.)
    im = Image.fromarray((np.clip(Z / 1.0, 0, 1) ** .5 * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.4)).resize((1280, 720), Image.LANCZOS); im.convert("RGB").save(f"{C}/derin.webp", quality=92, method=6)
    for ad, a, e, p in (("oyun", .42, (.50, 1.0, .62), 1.3), ("ara", 1.15, (.10, .22, .30), .5)): c = R["lamba"] * a + R["ekran"] * np.array(e, np.float32) * p; i = Image.fromarray((egri(np.nan_to_num(c) * 1.5) ** (1 / 2.2) * 255).astype("uint8")).resize((1600, 900), Image.LANCZOS); i.save(f"{C}/yedek-{ad}.webp", quality=84, method=6)
    D["olcek"] = O; D["klip"] = ["oyna", "gol", "ara"]; json.dump(D, open(V, "w"), separators=(",", ":")); print(O, round(sum(os.path.getsize(f"{C}/{q}") for q in os.listdir(C)) / 1e6, 1), "MB"); sys.exit()
import cv2; from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1)
K, ad = sys.argv[2:4]; D = json.load(open(f"{K}/konsol.json")); x0, y0, x1, y1 = D["kirp"]; h, w = y1 - y0, x1 - x0; N = D["fps"] * D["sn"]; AR = 24 // D["fps"]; P = oku(f"{K}/oyun.exr"); O = [round(float(np.clip(np.percentile(P[k].max(-1), 99.95), .05, 8.)), 4) for k in KAT]
E0 = np.concatenate([kod(np.maximum(cv2.resize(np.nan_to_num(P[k]), (1920, 1080), interpolation=cv2.INTER_AREA), 0)[y0:y1, x0:x1], m) for k, m in zip(KAT, O)], -1).astype(np.float32); del P
def yum(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def kare(i): R = oku(f"{K}/{ad}/{ad}-{i:03d}.exr"); return np.concatenate([kod(R[k], m) for k, m in zip(KAT, O)], -1).astype(np.float32)
if sys.argv[1] == "iz":
    with ThreadPoolExecutor(4) as H: M = np.max(list(H.map(lambda i: cv2.GaussianBlur(np.abs(kare(i) - E0).max(-1), (0, 0), 1.8), range(0, N, 2))), 0)
    np.save(f"{K}/{ad}-iz.npy", M); print(ad, "%", round(float((M > .03).mean() * 100), 1)); sys.exit()
C, _ = sys.argv[4:6]; M = np.max([np.load(f"{K}/{q}-iz.npy") for q in GRUP[ad]], 0); e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); k_ = cv2.morphologyEx((M > .030).astype(np.uint8), cv2.MORPH_OPEN, e(7)); k_ = cv2.dilate(cv2.morphologyEx(k_, cv2.MORPH_CLOSE, e(25)), e(25)).astype(np.float32); ALAN = np.repeat(cv2.GaussianBlur(k_, (0, 0), 7)[..., None], 3, -1); import subprocess
with ThreadPoolExecutor(4) as H:
    def temiz(i): f = kare(i); d = cv2.GaussianBlur(np.abs(f - E0).max(-1), (0, 0), 2.2); m = yum(.012, .028, d); m = np.maximum(m, cv2.GaussianBlur(m, (0, 0), 5))[..., None]; return E0 * (1 - m) + f * m
    T = list(H.map(temiz, range(N))); G = [(np.clip(t[..., :3] * .5 + t[..., 6:9] * .5, 0, 1).mean(-1) * 255).astype(np.uint8) for t in T]; XY = np.stack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)), -1)
    def akis(i): d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); a, b = G[i], G[(i + 1) % N]; return cv2.GaussianBlur(d.calc(a, b, None), (0, 0), 1.5), cv2.GaussianBlur(d.calc(b, a, None), (0, 0), 1.5)
    A = list(H.map(akis, range(N)))
    def ara(j):
        i, k = divmod(j, AR); t = k / AR; a, b = T[i], T[(i + 1) % N]
        if not k: q = a
        else: fa, fb = A[i]; bk = lambda im, m: np.concatenate([cv2.remap(im[..., s:s + 3], m, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for s in (0, 3, 6)], -1); q = bk(a, XY - t * fa) * (1 - t) + bk(b, XY - (1 - t) * fb) * t
        return (np.clip(np.concatenate([np.concatenate([q[..., 0:3], q[..., 3:6]], 1), np.concatenate([q[..., 6:9], ALAN], 1)], 0), 0, 1) * 255 + .5).astype(np.uint8).tobytes()
    os.makedirs(C, exist_ok=True); f = f"{C}/{ad}.mp4"; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{2 * h}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", sys.argv[6] if len(sys.argv) > 6 else "21", "-g", "240", "-x264-params", "aq-mode=3:deblock=0,0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", f], stdin=subprocess.PIPE)
    for q in range(0, N * AR, 16):
        for b in H.map(ara, range(q, min(N * AR, q + 16))): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; print(ad, f"{2 * w}x{2 * h}", round(os.path.getsize(f) / 1e6, 2), "MB")
