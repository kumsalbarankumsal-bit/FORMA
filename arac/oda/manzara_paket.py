"""EXR → uygulamanın okuduğu webp'ler. python manzara_paket.py <girdi> <public/tren> <src/dunya/veri> [ad …]
   <ad>-r: gökten gelen ışıkta renk (küp kök, saydamlıkla çarpılmış) · <ad>-g: üstte güneş, altta saydamlık (gri) · <ad>-i: kendi ışığı (yarım boy, küp kök/2)
   Küçük takım (telefon, zayıf ekran kartı): aynı adlar, sonunda 1."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bak import oku; import numpy as np; from PIL import Image
G, C_, V = sys.argv[1:4]; ADLAR = sys.argv[4:]; os.makedirs(C_, exist_ok=True); os.makedirs(V, exist_ok=True); L = np.array([.25, .60, .15])
def kay(a, yol, q, boy=None):
    i = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8")); i = i.resize(boy, Image.LANCZOS) if boy else i; i.save(yol, quality=q, method=6); return os.path.getsize(yol)
vf = os.path.join(V, "manzara.json"); J = json.load(open(vf)) if os.path.exists(vf) else {}
for ad in ADLAR:
    a = oku(f"{G}/{ad}_gok.exr"); g = oku(f"{G}/{ad}_gunes.exr"); ip = f"{G}/{ad}_isik.exr"; h, w = a.shape[:2]; al = np.clip(a[..., 3], 0, 1); r = np.cbrt(np.clip(a[..., :3] * 1.6, 0, 1)); s = np.cbrt(np.clip((g[..., :3] @ L) * 1.1, 0, 1)); T = 0
    st = np.concatenate([s, al], 0)
    for ek, b in (("", 1), ("1", 2)): T += kay(r, f"{C_}/{ad}-r{ek}.webp", 82, (w // b, h // b) if b > 1 else None); T += kay(st, f"{C_}/{ad}-g{ek}.webp", 84, (w // b, 2 * h // b) if b > 1 else None)
    isk = False
    if os.path.exists(ip) and ad != "agac":
        i = oku(ip)[..., :3]
        if i.max() > .2: isk = True; e = np.cbrt(np.clip(i / 6., 0, 1)); T += kay(e, f"{C_}/{ad}-i.webp", 80, (w // 2, h // 2))
    k = f"{G}/{ad}.json"; J[ad] = {"i": int(isk), **(json.load(open(k)) if os.path.exists(k) else J.get(ad, {}))}; J[ad]["o"] = round(w / h, 4); print(ad, w, h, "ışık" if isk else "", T // 1024, "KB")
json.dump(J, open(vf, "w"), separators=(",", ":"))
