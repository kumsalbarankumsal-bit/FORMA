"""Kulüp binasının küçük basılı işleri: kartlar, afiş, gazete, köprü resmi, sırt yazıları. Hepsi kendi çizimimiz. python bina_doku.py <klasör>"""
import sys, os, math, random; from PIL import Image, ImageDraw, ImageFilter; import numpy as np
C = sys.argv[1]; os.makedirs(C, exist_ok=True); R = random.Random(12); np.random.seed(5)
def gur(w, h, k, s): a = Image.fromarray((np.random.rand(max(2, h // k), max(2, w // k)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC); return (np.asarray(a).astype(float) / 255 - .5) * s
def bas(im, ad, kir=.05): a = np.asarray(im.convert("RGB")).astype(float) / 255; h, w = a.shape[:2]; a = a * (1 + gur(w, h, 2, kir) + gur(w, h, 60, kir * 1.4))[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(f"{C}/{ad}.png")
def gec(w, h, a, b, yon=1): t = np.linspace(0, 1, h if yon else w); g = np.outer(t, np.ones(w)) if yon else np.outer(np.ones(h), t); return Image.fromarray((np.array(a)[None, None] * (1 - g[..., None]) + np.array(b)[None, None] * g[..., None]).astype("uint8"))
def forma(d, x, y, s, r, r2):
    p = [(-.33, -.40), (-.13, -.48), (.13, -.48), (.33, -.40), (.54, -.12), (.37, .0), (.29, -.12), (.31, .50), (-.31, .50), (-.29, -.12), (-.37, .0), (-.54, -.12)]; d.polygon([(x + a * s, y + b * s) for a, b in p], fill=r); d.polygon([(x - .13 * s, y - .48 * s), (x + .13 * s, y - .48 * s), (x, y - .36 * s)], fill=r2); d.rectangle((x - .05 * s, y - .30 * s, x + .05 * s, y + .50 * s), fill=r2)
# ── kartlar: sekiz ayrı renk düzeni, yüzsüz ──
PAL = [((156, 24, 38), (246, 206, 96)), ((22, 54, 110), (214, 226, 240)), ((18, 92, 70), (240, 226, 180)), ((236, 158, 44), (40, 26, 20)), ((60, 34, 96), (232, 190, 250)), ((28, 32, 40), (226, 184, 92)), ((190, 74, 32), (252, 236, 206)), ((14, 108, 128), (238, 246, 240))]
for i, (a, b) in enumerate(PAL):
    w, h = 300, 420; im = gec(w, h, tuple(min(255, int(q * 1.35 + 18)) for q in a), tuple(int(q * .55) for q in a)); d = ImageDraw.Draw(im)
    if i % 4 == 0: [d.polygon([(w / 2, h * .44), (w / 2 + 420 * math.cos(q), h * .44 + 420 * math.sin(q)), (w / 2 + 420 * math.cos(q + .11), h * .44 + 420 * math.sin(q + .11))], fill=tuple(int(q_ * 1.0) for q_ in a)) for q in np.arange(0, 6.28, .26)]
    elif i % 4 == 1: [d.line([(-40 + k * 34, h), (120 + k * 34, 0)], fill=tuple(min(255, int(q * 1.7 + 14)) for q in a), width=11) for k in range(12)]
    elif i % 4 == 2: [d.ellipse((w / 2 - r, h * .42 - r, w / 2 + r, h * .42 + r), outline=tuple(min(255, int(q * 1.8 + 18)) for q in a), width=6) for r in range(26, 300, 26)]
    else: [d.rectangle((k * 50, 0, k * 50 + 24, h), fill=tuple(int(q * .80) for q in a)) for k in range(6)]
    forma(d, w / 2, h * .44, 172, b, tuple(int(q * .7) for q in a)); d.rectangle((0, h * .78, w, h), fill=tuple(int(q * .30) for q in a)); d.rectangle((40, h * .83, w - 40, h * .855), fill=b); d.rectangle((78, h * .895, w - 78, h * .912), fill=tuple(int(q * .75) for q in b)); d.rectangle((3, 3, w - 4, h - 4), outline=b, width=7); [d.ellipse((24 + k * 22, 24, 38 + k * 22, 38), fill=b) for k in range(1 + i % 5)]; bas(im, f"kart{i}", .04)
# ── etkinlik afişi: gece, saha, top ──
w, h = 700, 1000; im = gec(w, h, (12, 26, 62), (206, 86, 40)); d = ImageDraw.Draw(im); d.ellipse((140, 250, 560, 670), fill=(248, 200, 104)); [d.rectangle((0, 420 + k * 34, w, 430 + k * 34), fill=(206, 86 + k * 2, 44)) for k in range(8)]; d.polygon([(0, 640), (190, 470), (330, 610), (470, 440), (700, 650), (700, 760), (0, 760)], fill=(20, 22, 44)); d.polygon([(0, 1000), (0, 730), (700, 730), (700, 1000)], fill=(16, 82, 48)); [d.polygon([(350 + (k - 3) * 40, 730), (350 + (k - 2.5) * 40, 730), (350 + (k - 2.5) * 180, 1000), (350 + (k - 3) * 180, 1000)], fill=(22, 98, 58)) for k in range(7)]; d.ellipse((290, 770, 410, 890), fill=(244, 240, 228)); d.regular_polygon((350, 830, 24), 5, fill=(24, 26, 34)); [d.line([(350 + 24 * math.cos(a), 830 + 24 * math.sin(a)), (350 + 58 * math.cos(a), 830 + 58 * math.sin(a))], fill=(24, 26, 34), width=6) for a in [(-.5 + .4 * k) * math.pi for k in range(5)]]; d.rectangle((60, 70, 640, 112), fill=(248, 226, 180)); d.rectangle((60, 130, 430, 156), fill=(248, 226, 180)); bas(im, "afis")
# ── köprü gece: iki yaka, ışıklı halatlar ──
w, h = 1400, 700; im = gec(w, h, (10, 20, 52), (120, 66, 74)); d = ImageDraw.Draw(im); rr = random.Random(4)
for k in range(260): x, y = rr.random() * w, rr.random() * h * .4; d.point((x, y), fill=(210, 210, 230))
def tepe(y0, r, t): d.polygon([(0, h)] + [(x, y0 - 46 * math.sin(x / 190 + t) - 20 * math.sin(x / 61 + t * 3) - (0 if 330 < x < 1070 else 50)) for x in range(0, w + 20, 20)] + [(w, h)], fill=r)
tepe(470, (24, 26, 52), 1.); tepe(510, (14, 16, 34), 2.4); d.rectangle((0, 540, w, h), fill=(16, 26, 56))
for k in range(420):
    x = rr.random() * w; y = rr.uniform(430, 536)
    if x < 360 or x > 1040: d.rectangle((x, y, x + 3, y + 4), fill=rr.choice([(255, 206, 120), (255, 180, 90), (230, 230, 220)]))
for s in (390, 1010): d.rectangle((s - 9, 210, s + 9, 556), fill=(232, 222, 206)); d.rectangle((s - 14, 300, s + 14, 310), fill=(232, 222, 206))
d.rectangle((0, 448, w, 458), fill=(236, 214, 176)); ha = lambda x: 446 - 232 * ((x - 700) / 310) ** 2 if abs(x - 700) < 310 else 446 - 232 * max(0, 1 - (abs(x - 700) - 310) / 300)
[d.line([(x, ha(x)), (x + 10, ha(x + 10))], fill=(255, 214, 140), width=5) for x in range(80, 1320, 10)]; [d.line([(x, ha(x)), (x, 448)], fill=(200, 170, 130), width=2) for x in range(120, 1290, 26)]; [d.line([(x, 560), (x + rr.uniform(-4, 4), 560 + rr.uniform(20, 120))], fill=(220, 160, 96), width=4) for x in list(range(90, 1320, 44))]; bas(im.filter(ImageFilter.GaussianBlur(.7)), "kopru")
# ── gazete: başlık çubukları, sütunlar, tek resim ──
for i in range(3):
    w, h = 520, 720; im = Image.new("RGB", (w, h), (232, 224, 204)); d = ImageDraw.Draw(im); rr = random.Random(20 + i); d.rectangle((30, 28, w - 30, 74), fill=(26, 26, 30) if i != 1 else (150, 26, 34)); d.rectangle((30, 100, w - 30 - i * 60, 134), fill=(34, 34, 38)); d.rectangle((30, 146, w - 130, 176), fill=(34, 34, 38)); a, b = ((40, 70, 120), (200, 190, 160)) if i == 0 else ((30, 90, 56), (220, 200, 120)) if i == 1 else ((90, 40, 40), (230, 210, 190)); d.rectangle((30, 200, 330, 420), fill=a); d.ellipse((130, 250, 230, 350), fill=b)
    for c in range(3):
        for k in range(46):
            x = 30 + c * 160; y = 436 + k * 6 if c < 2 else 200 + k * 11
            if y < h - 26: d.line([(x, y), (x + (140 if rr.random() > .14 else rr.uniform(40, 120)), y)], fill=(120, 116, 108), width=2)
    bas(im, f"gazete{i}", .07)
# ── stat planı: krem kâğıt, lacivert çizgi (turnuva tablosu da burada) ──
w, h = 900, 640; im = Image.new("RGB", (w, h), (18, 24, 34)); d = ImageDraw.Draw(im); cz = (238, 214, 160)
for yon in (0, 1):
    X = lambda x: x if yon == 0 else w - x
    for k in range(4): y = 80 + k * 140; d.line([(X(60), y), (X(190), y)], fill=cz, width=7); d.line([(X(60), y + 70), (X(190), y + 70)], fill=cz, width=7); d.line([(X(190), y), (X(190), y + 70)], fill=cz, width=7); d.line([(X(190), y + 35), (X(290), y + 35)], fill=cz, width=7)
    for k in range(2): y = 115 + k * 280; d.line([(X(290), y), (X(290), y + 140)], fill=cz, width=7); d.line([(X(290), y + 70), (X(370), y + 70)], fill=cz, width=7)
    d.line([(X(370), 185), (X(370), 465)], fill=cz, width=7); d.line([(X(370), 325), (X(420), 325)], fill=cz, width=7)
d.ellipse((410, 285, 490, 365), outline=cz, width=9); bas(im, "eslesme", .05)
# ── plak kapakları ──
w = 900; im = Image.new("RGB", (w, 300)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 300, 300), fill=(214, 92, 44)); d.ellipse((60, 60, 240, 240), fill=(248, 220, 160)); d.rectangle((300, 0, 600, 300), fill=(20, 62, 88)); [d.arc((330 + k * 16, 40 + k * 16, 570 - k * 16, 280 - k * 16), 180, 360, fill=(240, 180, 80), width=7) for k in range(7)]; d.rectangle((600, 0, 900, 300), fill=(232, 220, 196)); [d.rectangle((630 + k * 42, 250 - (k * 53) % 190, 656 + k * 42, 250), fill=(150, 32, 44)) for k in range(6)]; bas(im, "plak")
# ── fotoğraflar: manzaralar (kimse yok) ──
w, h = 300, 220
for i, (a, b, c) in enumerate((((250, 190, 120), (90, 110, 160), (30, 40, 60)), ((130, 190, 220), (230, 236, 230), (40, 96, 70)), ((36, 40, 80), (220, 110, 90), (20, 20, 34)), ((240, 226, 190), (180, 150, 110), (90, 60, 44)), ((90, 150, 170), (240, 210, 160), (24, 60, 84)))):
    im = gec(w, h, b, a); d = ImageDraw.Draw(im); d.ellipse((190 - i * 26, 50, 232 - i * 26, 92), fill=(255, 244, 214)); d.polygon([(0, 220), (0, 150), (70 + i * 14, 96), (150, 158), (220, 110 + i * 6), (300, 160), (300, 220)], fill=c); bas(im, f"foto{i}", .05)
# ── bakım takvimi ve haftanın çizelgesi: boş kareler ──
w, h = 900, 640; im = Image.new("RGB", (w, h), (238, 232, 216)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 76), fill=(150, 30, 40)); [d.line([(20 + k * 123, 96), (20 + k * 123, h - 20)], fill=(150, 146, 136), width=3) for k in range(8)]; [d.line([(20, 96 + k * 104.8), (881, 96 + k * 104.8)], fill=(150, 146, 136), width=3) for k in range(6)]; rr = random.Random(3)
for k in range(35):
    x, y = 20 + (k % 7) * 123, 96 + (k // 7) * 104.8; d.rectangle((x + 9, y + 9, x + 26, y + 26), fill=(90, 90, 96))
    if rr.random() < .42: d.rectangle((x + 18, y + 52, x + 106, y + 84), fill=rr.choice([(220, 150, 40), (40, 120, 90), (60, 90, 150), (180, 60, 60)]))
bas(im, "takvim", .05); print("doku tamam", len(os.listdir(C)))
