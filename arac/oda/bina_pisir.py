"""Bina EXR'leri → public/bina/*.webp. python bina_pisir.py genel <hepsi.exr> <gece.exr> <çıktı klasörü> [en]   |   oda <klasör> <çıktı klasörü> [en] [oda…]
   Işık toplanır: odaların ışığı = hepsi - gece; karanlık bina onun onda birini taşır. Sonra ışık taşması, film eğrisi, ince gren."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image; from bak import oku
kis = lambda v, a=0., b=1.: np.clip(v, a, b)
def bulan(a, s):
    r = max(1, int(s * 3)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); o = a.astype("f4")
    for e in (0, 1): p = np.pad(o, [(r, r) if i == e else (0, 0) for i in range(o.ndim)], "edge"); o = sum(w * np.take(p, np.arange(j, j + o.shape[e]), axis=e) for j, w in enumerate(k)).astype("f4")
    return o
def egri(x): a, b, c, d, e = 2.51, .03, 2.43, .59, .14; x = np.maximum(x, 0) * .62; return kis((x * (a * x + b)) / (x * (c * x + d) + e))
def tas(c, m):
    """ışık taşması: küçültülmüş karede bulanıklık, hızlı"""
    h, w = c.shape[:2]; t = np.minimum(c, 5.); kw = 640; k = np.stack([np.asarray(Image.fromarray(t[..., i], "F").resize((kw, round(kw * h / w)), Image.BOX)) for i in range(3)], -1); b = .5 * bulan(k, 3.) + .3 * bulan(k, 9.) + .2 * bulan(k, 26.); b = np.stack([np.asarray(Image.fromarray(b[..., i].astype("f4"), "F").resize((w, h), Image.BICUBIC)) for i in range(3)], -1); return c * (1 - m) + b * m * 1.5
def yaz(c, yol, en, kal, poz, m, gren=.006, golge=.0):
    c = tas((c * poz).astype("f4"), m); o = egri(c + golge * np.array([.010, .012, .020])) ** (1 / 2.2); o = o + np.random.default_rng(3).normal(0, 1, o.shape[:2] + (1,)).astype("f4") * gren * (1 - o); i = Image.fromarray((kis(o) * 255 + .5).astype("uint8"))
    if i.width != en: i = i.resize((en, round(en / 1.6)), Image.LANCZOS)
    i.save(yol, quality=kal, method=6); print(os.path.basename(yol), i.size, os.path.getsize(yol) // 1024, "KB"); return i
POZ = dict(yonetim=2.3, muze=2.1, kutuphane=2.0, dinlenme=2.1, taktik=1.75, analiz=1.8, kasa=2.0, hocalar=2.3, soyunma=1.8, tunel=1.75, pano=1.9, magaza=1.9)
if __name__ == "__main__":
    A = sys.argv
    if A[1] == "genel":
        H, G = [np.maximum(oku(q)[..., :3], 0) for q in A[2:4]]; en = int(A[5]) if len(A) > 5 else H.shape[1]; h, w = H.shape[:2]; R = np.maximum(H - G, 0); y = (np.arange(h) / h)[:, None, None]; pay = .085 + .50 * kis((y - .842) / .02); yaz(G * 1.05 + R * pay * 2.3, A[4] + "/gece.webp", en, 86, 1., .10, golge=1.); yaz(G * 1.05 + R * 2.3, A[4] + "/acik.webp", en, 84, 1., .12, golge=1.)
    else:
        en = int(A[4]) if len(A) > 4 else 1600; L = A[5:] or list(POZ)
        for ad in L:
            c = np.maximum(oku(f"{A[2]}/{ad}.exr")[..., :3], 0); i = yaz(c, f"{A[3]}/o-{ad}.webp", en, 85, POZ[ad], .10, golge=.8); i.resize((480, 300), Image.LANCZOS).save(f"{A[3]}/k-{ad}.webp", quality=80, method=6)
