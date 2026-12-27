"""Uydu görüntülerinden uygulamanın kullandığı dört dokuyu üretir: python3 arac/dunya-doku.py <three-globe/example> public/dunya"""
import sys; from PIL import Image, ImageFilter; import numpy as np
K, C = sys.argv[1], sys.argv[2]; ac = lambda f, m: Image.open(f"{K}/{f}").convert(m)
gun = ac("img/earth-blue-marble.jpg", "RGB"); gun.save(f"{C}/gun.jpg", quality=90, subsampling=0, optimize=True, progressive=True)
g = np.asarray(ac("img/earth-night.jpg", "RGB")).astype(float); r, b = g[..., 0], g[..., 2]
# yerleşim ışığı kırmızı kanalda; karanın mavi tonu ve buzullar çıkarılır
zemin = np.asarray(Image.fromarray(np.clip(r, 0, 255).astype("uint8")).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(14))).astype(float)
isik = np.clip(r - np.minimum(zemin, 40) - 14, 0, None) * np.clip((r - b * 0.62) / 40, 0, 1); isik = np.clip(isik / 150, 0, 1) ** 0.8; isik[: int(2048 * .085)] = 0; isik[int(2048 * .80):] = 0
Image.fromarray((isik * 255).astype("uint8")).save(f"{C}/isik.jpg", quality=90, optimize=True)
Image.fromarray(np.asarray(ac("clouds/clouds.png", "RGBA"))[..., 3]).save(f"{C}/bulut.jpg", quality=86, optimize=True)
# kırmızı: yükseklik, yeşil: su
y = ac("img/earth-topology.png", "L").resize((2048, 1024)); s = ac("img/earth-water.png", "L").resize((2048, 1024), Image.LANCZOS); Image.merge("RGB", (y, s, s)).save(f"{C}/yuzey.png", optimize=True)
