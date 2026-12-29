"""Peron EXR'si → public/tren/peron.webp. python peron_pisir.py <hepsi.exr> <çıktı.webp> [en] [poz]
   Gök saydam gelir; burada yıldızlı kış göğü konur, sonra ışık taşması, film eğrisi, ince gren (bina_pisir.py ile aynı el)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np; from bina_pisir import oku, yaz, bulan
def gok(h, w):
    r = np.random.default_rng(11); y = np.linspace(0, 1, h)[:, None, None]; u, o = np.array([.0045, .0085, .022]), np.array([.030, .034, .058]); g = np.repeat(u + (o - u) * np.clip(y / .56, 0, 1) ** 1.7, w, 1); n = 430; Y = (r.random(n) ** 1.3 * h * .5).astype(int); X = r.integers(0, w, n); s = np.zeros((h, w), "f4"); s[Y, X] = r.random(n) ** 5 * 1.6 + .05; return (g + (s + .8 * bulan(s, .8))[..., None] * np.array([.9, .95, 1.1])).astype("f4")
if __name__ == "__main__":
    a = oku(sys.argv[1]); en = int(sys.argv[3]) if len(sys.argv) > 3 else a.shape[1]; poz = float(sys.argv[4]) if len(sys.argv) > 4 else 2.; c = np.maximum(a[..., :3], 0) * poz + (1 - np.clip(a[..., 3:4], 0, 1)) * gok(*a.shape[:2]); yaz(c, sys.argv[2], en, 84, 1., .12, golge=.8)
