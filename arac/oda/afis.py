"""Son EXR'lerden sayısız, yazısız fotoğraflar: giriş, afiş ve kutlama ekranlarının arkası. bv python: afis.py <mekan/son> <son> <public/afis> [ad ...]"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bak import oku; from film import ton, parla, sekiz; from PIL import Image
M, S, C = sys.argv[1:4]; os.makedirs(C, exist_ok=True)
# ad: (karışım, pozlama)
T = {"salon": ([("zirve_taban", 1.), ("zirve_isik", .75)], .62), "gece": ([("gece_taban", 1.), ("gece_isik", .10)], .85), "soyunma": ([("soyunma_taban", 1.), ("soyunma_isik", .8)], .8), "koridor": ([("koridor_taban", 1.), ("koridor_isik", .9)], .8), "saha": ([("@../saha/k0000", 1.)], .72), "tribun": ([("@dis_projektor", 1.), ("@dis_dolu", 1.), ("@dis_gece", 1.)], .34), "tunel": ([("@../yol/k0104", 1.)], .9)}
for ad in (sys.argv[4:] or T):
    k, p = T[ad]; f = [(f"{S}/{n[1:]}.exr" if n[0] == "@" else f"{M}/{n}.exr", a) for n, a in k]
    if not all(os.path.exists(q) for q, _ in f): print("yok", ad); continue
    a = sum(np.nan_to_num(np.maximum(oku(q)[..., :3], 0)) * w for q, w in f); im = Image.fromarray(sekiz(ton(parla(a, p), p))); w, h = im.size
    if w > 1.7 * h: e = round(h * 1.6); im = im.crop(((w - e) // 2, 0, (w + e) // 2, h)); w, h = im.size
    b = min(1, 2720 / max(w, h * 1.6)); im = im.resize((round(w * b), round(h * b)), Image.LANCZOS); im.save(f"{C}/{ad}.jpg", quality=80, optimize=True, progressive=True); print(ad, im.size, os.path.getsize(f"{C}/{ad}.jpg") // 1024, "KB", round(float(np.asarray(im).mean()), 1))
