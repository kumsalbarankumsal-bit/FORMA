"""Kompartıman EXR'leri → public/tren/vagon-*.webp ve src/dunya/veri/tren.json. python vagon_paket.py <girdi> <public/tren> <src/dunya/veri>
   lamba, gun: küp kök renk · gec: üç geçen ışığın parlaklığı (R sol, G orta, B sağ) · cam: üstte saydamlık (1 = duvar), altta 1/uzaklık"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bak import oku; import numpy as np; from PIL import Image
G, C_, V = sys.argv[1:4]; os.makedirs(C_, exist_ok=True); L = np.array([.25, .60, .15]); J = json.load(open(f"{G}/tren.json")); T = 0
def yaz(a, ad, q, en=None):
    global T
    i = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))
    if en and i.size[0] > en: i = i.resize((en, round(i.size[1] * en / i.size[0])), Image.LANCZOS)
    i.save(f"{C_}/{ad}.webp", quality=q, method=6); T += os.path.getsize(f"{C_}/{ad}.webp")
R = {k: oku(f"{G}/tren_{k}.exr") for k in ("lamba", "gun", "gec0", "gec1", "gec2")}; J["olcek"] = {}
for k in ("lamba", "gun"):
    m = float(np.percentile(R[k][..., :3], 99.93)); J["olcek"][k] = round(m, 4); e = np.cbrt(np.clip(R[k][..., :3] / m, 0, 1)); yaz(e, f"vagon-{k}-2", 86); yaz(e, f"vagon-{k}-1", 84, 1280)
g = np.stack([R[f"gec{i}"][..., :3] @ L for i in range(3)], 2); m = float(np.percentile(g, 99.95)); J["olcek"]["gec"] = round(m, 4); yaz(np.cbrt(np.clip(g / m, 0, 1)), "vagon-gec", 84, 1280)
al = np.clip(R["gun"][..., 3], 0, 1); mp = f"{G}/tren_maske.exr"; d = oku(mp)[..., 2] if os.path.exists(mp) else np.zeros((al.shape[0] // 2, al.shape[1] // 2)); h, w = d.shape; ai = np.asarray(Image.fromarray((al * 255).astype("uint8")).resize((w * 2, h * 2), Image.LANCZOS)) / 255.; di = np.asarray(Image.fromarray((np.clip(d / 2.5, 0, 1) * 255).astype("uint8")).resize((w * 2, h * 2), Image.BICUBIC)) / 255.; st = np.concatenate([ai, di], 0); yaz(st, "vagon-cam", 88)
json.dump(J, open(f"{V}/tren.json", "w"), separators=(",", ":")); print(J, T // 1024, "KB")
