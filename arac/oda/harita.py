"""Trenin geçtiği yerin arazisi: NASA renk ve yükseklik haritasından 1 derecelik kaba bir ızgara çıkarır.
Kullanım: python harita.py <public/dunya> <src/dunya/veri/arazi.json>
Harfler: d deniz · o ova · r orman · v dağ · c çöl · b bozkır · t sıcak orman · k karlı düzlük. Satırlar kuzeyden güneye, uzunluk kodlu."""
import json, sys
import numpy as np
from PIL import Image
K, C = sys.argv[1], sys.argv[2]
g = np.asarray(Image.open(K + "/gun.jpg").convert("RGB").resize((2048, 1024), Image.BOX)).astype(float) / 255
y = np.asarray(Image.open(K + "/yuzey.png").convert("RGB").resize((2048, 1024), Image.BOX)).astype(float) / 255
def kucult(a):
    i = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); return np.asarray(i.resize((360, 180), Image.BOX)).astype(float) / 255
su, yuk = kucult(y[..., 1]), kucult(y[..., 0]); kara = 1 - y[..., 1:2]
# renk yalnız karadan ortalanır, kıyı mavisi karışmasın
r, gg, b = [kucult(g[..., k] * kara[..., 0]) / np.maximum(1e-3, 1 - su) for k in range(3)]
gyuk = np.asarray(Image.fromarray((y[..., 0] * 255).astype(np.uint8)).resize((720, 360), Image.BOX)).astype(float) / 255
en = np.zeros((180, 360))
for dy in (0, 1):
    for dx in (0, 1): en = np.maximum(en, gyuk[dy::2, dx::2])
az = np.ones((180, 360)); 
for dy in (0, 1):
    for dx in (0, 1): az = np.minimum(az, gyuk[dy::2, dx::2])
L = []
for j in range(180):
    en_ = 89.5 - j; s = ""
    for i in range(360):
        R, G, B = r[j, i], gg[j, i], b[j, i]; parlak = (R + G + B) / 3
        if su[j, i] > .55: s += "d"; continue
        if parlak > .60 and B > .52: s += "k" if abs(en_) > 44 or yuk[j, i] > .4 else "c"; continue
        if yuk[j, i] > .30 or en[j, i] - az[j, i] > .085: s += "v"; continue
        if parlak > .50 and R > B * 1.22: s += "c"; continue
        if parlak > .36: s += "b"; continue
        yesil = G - R
        if abs(en_) < 23.5 and yesil > -.02: s += "t"; continue
        if parlak < .235 and yesil > -.025: s += "r"; continue
        s += "o" if parlak < .33 or yesil > 0 else "b"
    L.append(s)
def rle(s):
    o, i = "", 0
    while i < len(s):
        k = i
        while k < len(s) and s[k] == s[i]: k += 1
        o += (str(k - i) if k - i > 1 else "") + s[i]; i = k
    return o
json.dump({"s": [rle(x) for x in L]}, open(C, "w"), separators=(",", ":")); print(sum(len(rle(x)) for x in L))
R_ = {"d": (20, 40, 80), "o": (120, 160, 70), "r": (40, 90, 40), "v": (140, 110, 90), "c": (230, 200, 130), "b": (190, 170, 110), "t": (20, 130, 60), "k": (240, 240, 250)}
if len(sys.argv) > 3: Image.fromarray(np.array([[R_[c] for c in x] for x in L], np.uint8)).resize((1440, 720), 0).save(sys.argv[3])
