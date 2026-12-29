"""Salon çizimleri → uygulamanın okuduğu dosyalar.
   salon_paket.py plaka <çizim klasörü> <public/salon> <src/dunya/veri/salon.json>   iki tam kare, pencere maskesi, derinlik
   salon_paket.py klip  <çizim klasörü> <klip> <ara klasör> <json>                   bir klibin kareleri (2x2 döşeme: lamba, gok / sabah, ikindi)
   salon_paket.py maske <public/salon>                                               her klibin hareket ettiği alan (alt alta: sakin, j1, j2, j3, mola)"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from salon_bak import oku; from PIL import Image, ImageFilter
KAT = ["lamba", "gok", "sabah", "ikindi"]
def kod(c, m): return np.cbrt(np.clip(np.nan_to_num(c) / m, 0, 1))
def yaz(a, yol, en, k=90, kayipsiz=False, tit=True):
    if tit: a = a + (np.random.default_rng(3).random(a.shape) - .5) / 255
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))
    if im.size[0] != en: im = im.resize((en, round(en * im.size[1] / im.size[0])), Image.LANCZOS)
    im.save(yol, quality=k, method=6, lossless=kayipsiz)
if sys.argv[1] == "plaka":
    K, C, V = sys.argv[2:5]; os.makedirs(C, exist_ok=True); D = json.load(open(f"{K}/salon.json")); O = {}; W = {}; Z = {}
    for m in ("ders", "mola"):
        R = oku(f"{K}/{m}.exr"); W[m] = 1 - np.clip(R["alfa"], 0, 1); en = R["alfa"].shape[1]
        for k in KAT:
            c = R[k]; q = float(np.clip(np.percentile(c.max(-1), 99.95), .05, 8.)); O[f"{m}-{k}"] = round(q, 4); e = kod(c, q); yaz(e, f"{C}/{m}-{k}-2.webp", en, 93 if k in ("lamba", "gok") else 88); yaz(e, f"{C}/{m}-{k}-1.webp", 1440, 86)
        import OpenEXR; F = OpenEXR.File(f"{K}/{m}-z.exr", separate_channels=True); z = next(np.asarray(c.pixels, np.float32) for p in F.parts for a, c in p.channels.items() if a.split(".")[0] == "z"); Z[m] = 1 / np.clip(z, .55, 60.)
    h, w = W["ders"].shape; mk = np.stack([W["ders"], W["mola"], np.zeros((h, w))], -1); yaz(mk, f"{C}/cam-2.webp", w, 100, True, False); yaz(mk, f"{C}/cam-1.webp", 1440, 100, True, False)
    # yakın yüzey komşusuna doğru biraz genişler: kayma sırasında kenarda delik açılmaz
    dz = [np.asarray(Image.fromarray((np.clip(Z[m] / 1.4, 0, 1) ** .5 * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.4)).resize((1280, 720), Image.LANCZOS)) / 255. for m in ("ders", "mola")]; yaz(np.stack([*dz, dz[0] * 0], -1), f"{C}/derin.webp", 1280, 92, False, False)
    D["olcek"] = O; json.dump(D, open(V, "w"), separators=(",", ":")); print(O, round(sum(os.path.getsize(f"{C}/{q}") for q in os.listdir(C)) / 1e6, 1), "MB")
if sys.argv[1] == "maske":
    # oyuncu kareyi yalnız burada klipten okur; dışarısı keskin tam karedir. Alan klip boyunca aynıdır, kenarı yumuşaktır: ne iz kalır ne titreme olur
    import cv2; C = sys.argv[2]; M = []
    for ad in ("sakin", "j1", "j2", "j3", "mola"):
        v = cv2.VideoCapture(f"{C}/{ad}.mp4"); ilk = None; ust = None; i = 0
        while v.grab():
            if i % 3 == 0:
                f = v.retrieve()[1].astype(np.float32) / 255
                if ilk is None: ilk = f; ust = np.zeros(f.shape[:2], np.float32)
                ust = np.maximum(ust, cv2.GaussianBlur(np.abs(f - ilk).max(-1), (0, 0), 1.6))
            i += 1
        if ilk is None: M.append(np.zeros((184, 344), np.float32)); print(ad, "yok"); continue
        h, w = ust.shape[0] // 2, ust.shape[1] // 2; m = np.max([ust[:h, :w], ust[:h, w:], ust[h:, :w], ust[h:, w:]], 0); e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
        k = cv2.morphologyEx((m > .020).astype(np.uint8), cv2.MORPH_OPEN, e(5)); k = cv2.dilate(cv2.morphologyEx(k, cv2.MORPH_CLOSE, e(21)), e(27)).astype(np.float32); M.append(cv2.resize(cv2.GaussianBlur(k, (0, 0), 5), (344, 184), interpolation=cv2.INTER_AREA)); print(ad, "% ", round(float((k > .5).mean() * 100), 1))
    Image.fromarray((np.concatenate(M, 0) * 255 + .5).astype("uint8")).convert("RGB").save(f"{C}/maske.webp", quality=92, method=6)
if sys.argv[1] == "klip":
    # klip: durağan yerler tam karenin kendisidir, hareket eden yer o karenin çizimidir (fark eklenirse eski duruşun izi kalır). Saniyede 6 çizilen kare, dört ışık katmanı için ortak bulunan optik akışla 24'e çıkar
    import subprocess, cv2; from concurrent.futures import ThreadPoolExecutor
    K, ad, C, V = sys.argv[2:6]; D = json.load(open(V)); mod = "mola" if ad == "mola" else "ders"; x0, y0, x1, y1 = D["kirp"][mod]; h, w = y1 - y0, x1 - x0; O = [D["olcek"][f"{mod}-{k}"] for k in KAT]; N = D["fps"] * D["sn"]; AR = 24 // D["fps"]; cv2.setNumThreads(1)
    def yum(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    def kare(i):
        R = oku(f"{K}/{ad}/{ad}-{i:03d}.exr"); a = [R[k] for k in KAT]
        if a[0].shape[1] == 1920: a = [q[y0:y1, x0:x1] for q in a]
        return np.concatenate([kod(q, m) for q, m in zip(a, O)], -1).astype(np.float32)
    P = oku(f"{K}/{mod}.exr"); E0 = np.concatenate([kod(np.maximum(cv2.resize(np.nan_to_num(P[k]), (1920, 1080), interpolation=cv2.INTER_AREA), 0)[y0:y1, x0:x1], m) for k, m in zip(KAT, O)], -1).astype(np.float32)
    with ThreadPoolExecutor(4) as H:
        L = list(H.map(kare, range(N))); F0 = L[0]; assert F0.shape == E0.shape, (F0.shape, E0.shape)
        def temiz(f): d = f - F0; m = yum(.010, .024, cv2.GaussianBlur(np.abs(d).max(-1), (0, 0), 2.2)); m = np.maximum(m, cv2.GaussianBlur(m, (0, 0), 5)); m = m[..., None]; return np.clip(E0 * (1 - m) + f * m, 0, 1), float((m > .5).mean())
        T = list(H.map(temiz, L)); oran = max(q[1] for q in T); T = [q[0] for q in T]; G = [(np.clip(t[..., :3] * .5 + t[..., 3:6] * .3 + t[..., 9:12] * .2, 0, 1).mean(-1) * 255).astype(np.uint8) for t in T]; XY = np.stack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)), -1)
        def akis(i): d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); a, b = G[i], G[(i + 1) % N]; return cv2.GaussianBlur(d.calc(a, b, None), (0, 0), 1.5), cv2.GaussianBlur(d.calc(b, a, None), (0, 0), 1.5)
        A = list(H.map(akis, range(N)))
        def ara(j):
            i, k = divmod(j, AR); t = k / AR; a, b = T[i], T[(i + 1) % N]
            if not k: e = a
            else: fa, fb = A[i]; bk = lambda im, m: np.concatenate([cv2.remap(im[..., q:q + 3], m, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q in (0, 3, 6, 9)], -1); e = bk(a, XY - t * fa) * (1 - t) + bk(b, XY - (1 - t) * fb) * t
            im = np.concatenate([np.concatenate([e[..., 0:3], e[..., 3:6]], 1), np.concatenate([e[..., 6:9], e[..., 9:12]], 1)], 0); return (im * 255 + .5).astype(np.uint8).tobytes()
        os.makedirs(C, exist_ok=True); f = f"{C}/{ad}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{2 * h}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", sys.argv[6] if len(sys.argv) > 6 else "20", "-g", "240", "-x264-params", "aq-mode=3:deblock=0,0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", f], stdin=subprocess.PIPE)
        for q in range(0, N * AR, 16):
            for b in H.map(ara, range(q, min(N * AR, q + 16))): p.stdin.write(b)
        p.stdin.close(); assert p.wait() == 0
    print(ad, f"{2 * w}x{2 * h}", round(os.path.getsize(f) / 1e6, 2), "MB, hareketli alan en çok %", round(oran * 100, 1))
