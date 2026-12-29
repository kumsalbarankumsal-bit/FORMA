"""Salon çizimleri → uygulamanın okuduğu dosyalar.
   salon_paket.py plaka <çizim klasörü> <public/salon> <src/dunya/veri/salon.json>   iki tam kare, pencere maskesi, derinlik
   salon_paket.py klip  <çizim klasörü> <klip> <ara klasör> <json>                   bir klibin kareleri (2x2 döşeme: lamba, gok / sabah, ikindi)"""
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
