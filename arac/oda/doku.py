"""Defter sayfası, maç kadrosu ve ışıklı pano dokuları (kendi çizimimiz). vn python: doku.py <çıktı klasörü>"""
import sys, os, random, math; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps; import numpy as np; from fontTools.ttLib import TTFont
C = sys.argv[1]; os.makedirs(C, exist_ok=True); F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../node_modules/@fontsource-variable"); R = random.Random(11); np.random.seed(4)
def yukle(aile, ek="wght"):
    o = []
    for p in ("latin", "latin-ext"):
        f = f"{C}/{aile}-{p}.ttf"
        if not os.path.exists(f): t = TTFont(f"{F}/{aile}/files/{aile}-{p}-{ek}-normal.woff2"); t.flavor = None; t.save(f)
        o.append((f, set(TTFont(f).getBestCmap())))
    return o
def yaz(d, x, y, s, aile, b, renk, ag=600, hiza="l"):
    ft = []
    for f, k in aile:
        q = ImageFont.truetype(f, b)
        try: q.set_variation_by_axes([ag if a["name"] in (b"Weight", "Weight") else a["default"] for a in q.get_variation_axes()])
        except Exception: pass
        ft.append((q, k))
    sec = lambda c: next((q for q, k in ft if ord(c) in k), ft[0][0]); w = sum(sec(c).getlength(c) for c in s); x -= w * {"l": 0, "c": .5, "r": 1}[hiza]
    for c in s: q = sec(c); d.text((x, y), c, font=q, fill=renk, anchor="ls"); x += q.getlength(c)
el, dz, ab = yukle("shantell-sans"), yukle("atkinson-hyperlegible-next"), yukle("anybody", "standard")
def gur(w, h, k, s): a = Image.fromarray((np.random.rand(max(2, h // k), max(2, w // k)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC); return (np.asarray(a).astype(float) / 255 - .5) * s
W, H = 2000, 2688
def sayfa(yon, tohum):
    a = np.ones((H, W)); a += gur(W, H, 1, .035) + gur(W, H, 3, .03) + gur(W, H, 40, .022) + gur(W, H, 260, .05); yy, xx = np.mgrid[0:H, 0:W]; dis = (W - xx) if yon > 0 else xx; ken = np.minimum(np.minimum(dis, yy), H - yy); a -= .20 * np.exp(-ken / 46) * (1 + gur(W, H, 60, 1.6)) + .10 * np.exp(-ken / 230); ic = xx if yon > 0 else W - xx; a -= .10 * np.exp(-ic / 90)
    im = Image.fromarray((np.clip(a, 0, 1.1) / 1.1 * 255).astype("uint8")); g = Image.new("L", (W, H), 255); d = ImageDraw.Draw(g)
    # 5 mm kareli zemin, çok soluk
    k = W / 52.4
    for i in range(1, 53): d.line([(i * k, 0), (i * k, H)], fill=236, width=2)
    for i in range(1, int(H / k) + 1): d.line([(0, i * k), (W, i * k)], fill=236, width=2)
    # arkadaki dolu sayfa ters görünür
    s = Image.new("L", (W, H), 255); sd = ImageDraw.Draw(s); L = ["f(x) = x³ − 6x² + 9x + 2", "f'(x) = 3x² − 12x + 9 = 0", "x = 1  ya da  x = 3", "f''(1) = −6  →  yerel en büyük", "alan: A = x(40 − 2x)", "A' = 40 − 4x = 0,  x = 10", "birimi yaz!", "önce türev, sonra sıfıra eşitle", "teğetin eğimi = f'(a)", "y − f(a) = f'(a)(x − a)", "tekrar: 2, 5, 9. sorular", "uç noktayı da dene"]; rr = random.Random(tohum); y = 300
    while y < H - 260: yaz(sd, 230 + rr.uniform(-14, 14), y, rr.choice(L), el, 82, 40, 420); y += rr.choice((128, 128, 170, 240))
    s = ImageOps.mirror(s).filter(ImageFilter.GaussianBlur(5)).rotate(.5, fillcolor=255); g = Image.fromarray((np.asarray(g).astype(float) * (1 - .055 * (1 - np.asarray(s) / 255.))).astype("uint8"))
    # lekeler: parmak izi, damla
    st = Image.new("L", (W, H), 0); q = ImageDraw.Draw(st)
    for _ in range(9): x, y, r = R.uniform(0, W), R.choice((R.uniform(0, 260), R.uniform(H - 420, H))), R.uniform(8, 34); q.ellipse([x - r, y - r, x + r, y + r * .92], outline=80, width=5, fill=34)
    for _ in range(5): x, y = (W - R.uniform(40, 260) if yon > 0 else R.uniform(40, 260)), R.uniform(H * .5, H - 80); [q.arc([x - r, y - r * 1.3, x + r, y + r * 1.3], 0, 360, fill=30, width=4) for r in range(10, 74, 11)]
    st = np.asarray(st.filter(ImageFilter.GaussianBlur(4))).astype(float) / 255; b = np.asarray(im).astype(float) / 255 * 1.1 * np.asarray(g).astype(float) / 255; b = b[..., None] * (1 - st[..., None] * np.array([.35, .62, .95])); Image.fromarray((np.clip(b / 1.1, 0, 1) * 255).astype("uint8")).save(f"{C}/sayfa_{'sag' if yon > 0 else 'sol'}.png")
sayfa(1, 3); sayfa(-1, 8)
# maç kadrosu: üçe katlanmış, daktilo düzeninde
w, h = 1240, 1754; a = 1 + gur(w, h, 1, .03) + gur(w, h, 50, .05); yy = np.mgrid[0:h, 0:w][0]
for f in (h / 3, 2 * h / 3): a -= .22 * np.exp(-np.abs(yy - f) / 3.) ; a += .05 * np.exp(-np.abs(yy - f - 14) / 16)
k = Image.fromarray((np.clip(a, 0, 1.1) / 1.1 * 255).astype("uint8")).convert("RGB"); d = ImageDraw.Draw(k); yaz(d, 110, 190, "MAÇ KADROSU", ab, 78, (30, 30, 36), 850); d.line([(110, 225), (w - 110, 225)], fill=(40, 40, 46), width=5); yaz(d, 110, 292, "Cumartesi 15.00   ·   Ev sahibi", dz, 40, (60, 60, 66), 480)
for i, m in enumerate("Kaleci|Sağ bek|Stoper|Stoper|Sol bek|Ön libero|Merkez orta saha|Oyun kurucu|Sağ kanat|Santrfor|Sol kanat".split("|")): y = 400 + i * 98; yaz(d, 178, y, str(i + 1), ab, 50, (30, 30, 36), 800, "r"); yaz(d, 230, y, m, dz, 47, (46, 46, 52), 520); d.line([(110, y + 28), (w - 110, y + 28)], fill=(150, 148, 140), width=2)
d.ellipse([200, 880, 700, 1000], outline=(150, 30, 34), width=8); yaz(d, 760, 960, "yeni!", el, 64, (150, 30, 34), 600); yaz(d, 110, 1590, "Saat 13.30'da soyunma odasında olun.", dz, 42, (60, 60, 66), 500); k.save(f"{C}/kadro.png")
# saha kenarı ışıklı pano
n = 20; w, h = 400 * n, 72; p = Image.new("RGB", (w, h)); d = ImageDraw.Draw(p); S = [("BİR BLOK DAHA", (12, 16, 34), (255, 255, 255)), ("MATEMATİK", (150, 88, 0), (255, 246, 220)), ("SAHA SENİN", (120, 8, 18), (255, 235, 230)), ("BİYOLOJİ", (0, 86, 66), (225, 255, 245)), ("YAĞMURDA DA", (12, 16, 34), (255, 210, 90)), ("GLOBAL POLITICS", (52, 34, 120), (238, 232, 255)), ("IŞIKLAR AÇIK", (12, 16, 34), (255, 255, 255)), ("TÜRKÇE", (140, 48, 10), (255, 236, 222)), ("ENGLISH", (130, 20, 70), (255, 230, 242)), ("FRANÇAIS", (34, 92, 14), (236, 255, 224))]
for i in range(n): s, z, y = S[i % 10]; d.rectangle([i * 400, 0, i * 400 + 399, h], fill=z); yaz(d, i * 400 + 200, 53, s, ab, 44 if len(s) < 13 else 34, y, 850, "c")
a = np.asarray(p).astype(float); a[::3] *= .72; Image.fromarray(a.astype("uint8")).save(f"{C}/pano.png")
