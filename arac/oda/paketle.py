"""EXR katmanları → uygulamanın okuduğu WebP + masa.json. bv python: paketle.py <exr klasörü> <masa.json> <derinlik.exr> <public/masa> <src/dunya/veri/masa.json>"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bak import oku; from PIL import Image, ImageFilter
K, J, Z, C, V = sys.argv[1:6]; os.makedirs(C, exist_ok=True); D = json.load(open(J)); O = {}
def yaz(a, ad, en, k=90, kayipsiz=False):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8")); h = round(en * im.size[1] / im.size[0])
    if im.size[0] != en: im = im.resize((en, h), Image.LANCZOS)
    im.save(f"{C}/{ad}", quality=k, method=6, lossless=kayipsiz)
for f in sorted(os.listdir(K)):
    if not f.endswith(".exr") or f[0] == "_": continue
    ad = f[:-4]; a = oku(f"{K}/{f}")
    if ad == "dis_maske": yaz(a[..., 0], "dis_maske-2.webp", 1440, 82); yaz(a[..., 0], "dis_maske-1.webp", 960, 80); continue
    c = np.nan_to_num(np.maximum(a[..., :3], 0)); m = float(np.clip(np.percentile(c.max(-1), 99.97), .02, 14.)); O[ad] = round(m, 4); e = np.cbrt(np.minimum(c / m, 1)); e += (np.random.rand(*e.shape) - .5) / 255; en = a.shape[1]
    yaz(e, f"{ad}-2.webp", en, 88); yaz(e, f"{ad}-1.webp", 1920 if ad.startswith("oda") else 1440, 84)
    if ad == "oda_lamba": yaz(a[..., 3], "cam-2.webp", en, 100, True); yaz(a[..., 3], "cam-1.webp", 1920, 100, True)
z = oku(Z)[..., 0]; im = Image.fromarray((np.clip(z / 2.4, 0, 1) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6)); im.save(f"{C}/derin.webp", quality=92, method=6); D["olcek"] = O; json.dump(D, open(V, "w"), separators=(",", ":")); print(O, round(sum(os.path.getsize(f"{C}/{q}") for q in os.listdir(C)) / 1e6, 1), "MB")
