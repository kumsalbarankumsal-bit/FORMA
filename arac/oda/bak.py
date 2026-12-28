"""EXR → görülebilir JPG (film eğrisi): bak.py girdi.exr çıktı.jpg [pozlama] [arka.jpg]"""
import sys, bpy, numpy as np; from PIL import Image
def oku(f): i = bpy.data.images.load(f); w, h = i.size; a = np.empty(w * h * 4, "f4"); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1]
def egri(x): a, b, c, d, e = 2.51, .03, 2.43, .59, .14; x = np.maximum(x, 0) * .62; return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
if __name__ == "__main__":
    a = oku(sys.argv[1]); p = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; c = a[..., :3] * p + (1 - a[..., 3:4]) * np.array([.01, .02, .05]); Image.fromarray((egri(c) ** (1 / 2.2) * 255).astype("uint8")).save(sys.argv[2], quality=90)
def birlestir(oda, dis, cik, po=1., pd=1.):
    """odayı pencerenin dışındaki kareyle birleştirir (yalnız bakmak için)"""
    from PIL import ImageFilter; a = oku(oda); h, w = a.shape[:2]; d = oku(dis)[..., :3]; dh, dw = d.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; k = 20 / 22; u = ((xx / w - .5) * k + .5) * dw; v = ((yy / h - .5) * k + .5) * dh * 2; u = np.clip(u, 0, dw - 1).astype(int); v = np.clip(v, 0, dh - 1).astype(int); D = d[v, u]; c = a[..., :3] * po + (1 - a[..., 3:4]) * D * pd; Image.fromarray((egri(c) ** (1 / 2.2) * 255).astype("uint8")).save(cik, quality=92)
