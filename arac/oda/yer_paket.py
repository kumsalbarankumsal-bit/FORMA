"""Mekân katmanları → uygulamanın okuduğu WebP + json. bv python: yer_paket.py <ad> <exr klasörü> <public/yer> <src/dunya/veri> [taslak.exr]
   Maske dokusu üst üste üç bölümdür: boyanan kumaş, şeritler, 1/uzaklık."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bak import oku; from PIL import Image, ImageFilter
ad, K, C, V = sys.argv[1:5]; tas = sys.argv[5] if len(sys.argv) > 5 else None; os.makedirs(C, exist_ok=True); D = json.load(open(f"{K}/{ad}.json")); O = {}
def yaz(a, f, en, k):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8")); h = round(en * im.size[1] / im.size[0]); im = im if im.size[0] == en else im.resize((en, h), Image.LANCZOS); im.save(f"{C}/{f}", quality=k, method=6)
for i, k in enumerate(("taban", "isik")):
    f = f"{K}/{ad}_{k}.exr"; ger = os.path.exists(f)
    if not ger and not tas: sys.exit("yok: " + f)
    c = np.nan_to_num(np.maximum(oku(f if ger else tas)[..., :3], 0)); c = c if ger else c * (.22, .62)[i]; m = float(np.clip(np.percentile(c.max(-1), 99.97), .02, 14.)); O[k] = round(m, 4); e = np.cbrt(np.minimum(c / m, 1)); e += (np.random.rand(*e.shape) - .5) / 255; en = e.shape[1]
    yaz(e, f"{ad}_{k}-2.webp", en, 93); yaz(e, f"{ad}_{k}-1.webp", min(en, 1920), 87)
duz_ = ad == "gece"  # tek düzlemlik görüntü: derinlik ve boya yok
if duz_: D["isik"] = [[.5, .5, 1.]]; D["odak"] = 0.; D["kutu"] = []
a = np.zeros((8, 8, 3)) if duz_ else oku(f"{K}/{ad}_maske.exr"); dz = .001 if duz_ else float(np.percentile(a[..., 2], 99.9)); w, h = 1280, 800; t = Image.new("L", (w, h * 3))
for i, k in enumerate((a[..., 0], a[..., 1], a[..., 2] / dz)):
    im = Image.fromarray((np.clip(k, 0, 1) * 255).astype("uint8"))
    if i == 2: im = im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.))
    t.paste(im.resize((w, h), Image.LANCZOS), (0, h * i))
t.save(f"{C}/{ad}_maske.webp", quality=92, method=6); D["dz"] = round(dz, 4); D["olcek"] = O; json.dump(D, open(f"{V}/{ad}.json", "w"), separators=(",", ":")); print(ad, O, D["dz"], D.get("odak"), round(sum(os.path.getsize(f"{C}/{q}") for q in os.listdir(C) if q.startswith(ad)) / 1e6, 2), "MB")
