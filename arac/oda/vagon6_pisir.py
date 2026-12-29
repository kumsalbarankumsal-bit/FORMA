"""Altı vagonun EXR'leri → public/tren/v-*.webp. python vagon6_pisir.py <girdi klasörü> <çıktı klasörü> <ad> [en] [kalite]
   Pencerenin dışı burada çizilir (yıldızlar, samanyolu, sırtlar), sonra ışık taşması, film eğrisi, ince gren. harita: tavandaki ve küredeki eski harita (önce bu çalışır)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image, ImageFilter, ImageDraw
kis = lambda v, a=0., b=1.: np.clip(v, a, b); yum = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(kis((x - a) / (b - a)))
def bulan(a, s):
    """ayrık Gauss bulanıklığı (kenarlar uzatılır)"""
    if s <= 0: return a
    r = max(1, int(s * 3)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); o = a.astype("f4")
    for e in (0, 1): p = np.pad(o, [(r, r) if i == e else (0, 0) for i in range(o.ndim)], "edge"); o = sum(w * np.take(p, np.arange(j, j + o.shape[e]), axis=e) for j, w in enumerate(k)).astype("f4")
    return o
def gur(h, w, olc, tohum, kat=5):
    r = np.random.default_rng(tohum); o = np.zeros((h, w), "f4"); g = 1.; t = 0
    for i in range(kat): n = max(2, int(olc * 2 ** i)); a = r.random((max(2, round(n * h / w)) + 1, n + 1), "f4"); o += g * np.asarray(Image.fromarray(a, "F").resize((w, h), Image.BICUBIC)); t += g; g *= .55
    return o / t
# ── eski dünya haritası ── kıyı ve yükseklik public/dunya/yuzey.png'den; tarama ve deniz çizgileri burada kazınır
def harita(kok, cik):
    im = Image.open(kok + "/public/dunya/yuzey.png").convert("RGB"); W, H = 3600, 1800; im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im).astype("f4") / 255; yuk, su = a[..., 0], (a[..., 1] > .5).astype("f4"); ub = bulan(su, 2.); kiyi = np.abs(ub - .5) < .30; uz = sum(bulan(su, s) for s in (6, 16)) / 2; den = (ub > .5)
    kag = np.array([.86, .77, .58]) * (.86 + .22 * gur(H, W, 5, 3)[..., None]); kag *= (.94 + .10 * gur(H, W, 90, 5, 3)[..., None]); r = kag.copy(); r[den] *= np.array([.68, .80, .80]); cz = den & ((np.abs(uz - .78) < .012) | (np.abs(uz - .90) < .008) | (np.abs(uz - .97) < .005)); r[cz] *= .72
    gy, gx = np.gradient(bulan(yuk, 1.6)); egim = kis((gx * .8 + gy * .6) * 42, -1, 1); r *= (1 + .34 * egim * (~den))[..., None]; r *= (1 - .30 * kis(yuk * 2.2 - .15) * (~den))[..., None]; r[kiyi] = r[kiyi] * .28 + np.array([.10, .055, .025]) * .5
    i = Image.fromarray((kis(r) * 255).astype("uint8")); d = ImageDraw.Draw(i)
    for k in range(0, 360, 15): d.line([(k * 10, 0), (k * 10, H)], fill=(128, 98, 62), width=2 if k % 45 else 5)
    for k in range(0, 180, 15): d.line([(0, k * 10), (W, k * 10)], fill=(128, 98, 62), width=2 if k % 45 else 5)
    i.save(cik + "/kure6.png"); # tavan: Avrupa ve Akdeniz ortada, iki yana dünya; tavan boyunca uzanır
    t = i.crop((1180, 200, 2680, 1260)); t = t.rotate(90, expand=True).resize((1600, 3400), Image.LANCZOS); b = np.asarray(t).astype("f4") / 255; h, w = b.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; kn = np.minimum(np.minimum(xx, w - xx) / w * 2.2, 1); b *= (.72 + .28 * kn)[..., None]; Image.fromarray((kis(b) * 255).astype("uint8")).save(cik + "/harita6.png")
# ── pencerenin dışı ── doğrusal ışık
def gok(h, w, tohum, ufuk=.62, yildiz=1., tur="dag"):
    r = np.random.default_rng(tohum); yy, xx = np.mgrid[0:h, 0:w].astype("f4"); v = yy / h; t = kis(v / ufuk); ust, alt = np.array([.0040, .0075, .024]), np.array([.030, .050, .105]); g = ust + (alt - ust) * (t ** 2.4)[..., None]
    # samanyolu: eğik bant, içi bulutlu
    a = .62; u = (xx / w - .50) * np.cos(a) * w / h + (v - .30) * np.sin(a); d = -(xx / w - .50) * np.sin(a) * w / h + (v - .30) * np.cos(a); b1, b2 = gur(h, w, 7, tohum + 1, 6), gur(h, w, 16, tohum + 2, 6); bant = np.exp(-(d / (.16 + .05 * b1)) ** 2); toz = kis(1 - 2.6 * np.exp(-((d + .015 - .05 * (b1 - .5)) / .042) ** 2) * yum(.42, .62, b2)); g += (bant * kis(b1 * 1.7 - .35) * toz * (1 - t ** 3))[..., None] * np.array([.052, .056, .078]) * 1.25
    # yıldızlar: çoğu iğne ucu, birkaçı parlak
    n = int(w * h / 210 * yildiz); X, Y = r.random(n) * w, r.random(n) * h * ufuk * 1.02; yog = bant[np.minimum(h - 1, Y.astype(int)), np.minimum(w - 1, X.astype(int))]; ok = r.random(n) < .34 + .66 * yog; X, Y = X[ok], Y[ok]; P = .035 + .9 * r.random(len(X)) ** 9 * 1.5; renk = np.array([.86, .92, 1.]) + (r.random((len(X), 1)) - .5) * np.array([.35, .05, -.25]); s = np.zeros((h, w, 3), "f4")
    for x, y, p, c in zip(X, Y, P, renk):
        i, j = int(x), int(y); fx, fy = x - i, y - j
        for dx, dy, k in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            if i + dx < w and j + dy < h: s[j + dy, i + dx] += p * k * c * 2.1
    s = bulan(s, w / 1700.) * 1.5 + bulan(s, w / 420.) * 1.3; g += s * (1 - .8 * t ** 4)[..., None]
    if tur == "dag":
        for k, (yk, buy, ren, th) in enumerate(((ufuk - .035, .085, (.0150, .0250, .052), 11), (ufuk + .015, .070, (.0070, .0120, .026), 23), (ufuk + .075, .050, (.0028, .0046, .010), 37))):
            c = gur(4, w, 5 + 4 * k, tohum + th, 7)[2]; c = (c - c.min()) / (np.ptp(c) + 1e-6); sirt = (yk - buy * (c - .35)) * h; m = kis((yy - sirt[None, :]) / 1.2 + .5); g = g * (1 - m)[..., None] + np.array(ren) * m[..., None] * (1 + .5 * np.exp(-(yy - sirt[None, :]) / (h * .03)))[..., None]
        for _ in range(26): x, y = r.normal(.60, .10) * w, (ufuk + .075 + r.random() * .06) * h; q = np.exp(-(((xx - x) / (w * .0011)) ** 2 + ((yy - y) / (w * .0011)) ** 2)); g += (q * (.5 + r.random()))[..., None] * np.array([1.5, .80, .30])
    return g
def ay(g, x, y, r, guc=2.4):
    h, w = g.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype("f4"); d = np.hypot(xx - x * w, yy - y * h) / (r * w); m = kis((1 - d) * r * w * .8 + .5); l = kis(.62 + .5 * ((xx - x * w) * -.6 + (yy - y * h) * -.5) / (r * w)); b = gur(h, w, 60, 5, 5); return g * (1 - m)[..., None] + (m * guc * l * (.72 + .5 * b))[..., None] * np.array([.86, .93, 1.]) + (np.exp(-kis(d - 1, 0, 99) / 1.6) * .10 + np.exp(-kis(d - 1, 0, 99) / 6) * .028)[..., None] * np.array([.55, .72, 1.]) * guc / 2.4
AYAR = {  # poz, ışık taşması, vinyet, gren, renk çarpanı
    "gozlem": dict(poz=1.35, tas=.10, vin=.30, dis=lambda h, w: gok(h, w, 5, .66)), "telgraf": dict(poz=1.25, tas=.10, vin=.34), "posta": dict(poz=1.15, tas=.12, vin=.30), "kitap": dict(poz=1.25, tas=.11, vin=.32, dis=lambda h, w: ay(gok(h, w, 9, 1.2, 1., ""), .515, .405, .024)), "yatak": dict(poz=1.35, tas=.09, vin=.34, dis=lambda h, w: ay(gok(h, w, 14, .52, 1.), .335, .205, .030, 3.)), "kurye": dict(poz=1.2, tas=.13, vin=.36)}
def egri(x): a, b, c, d, e = 2.51, .03, 2.43, .59, .14; x = np.maximum(x, 0) * .62; return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
def pisir(gir, cik, ad, en=1200, kal=88, poz=None):
    from bak import oku; A = AYAR[ad]; a = oku(f"{gir}/v6-{ad}.exr"); h, w = a.shape[:2]; c, al = np.maximum(a[..., :3], 0), kis(a[..., 3:4])
    if "dis" in A: c = c + (1 - al) * A["dis"](h, w)
    c = c * (poz or A["poz"]); t = np.minimum(c, 6.); c = c * (1 - A["tas"]) + A["tas"] * (.5 * bulan(t, w / 160.) + .3 * bulan(t, w / 48.) + .2 * bulan(t, w / 16.)) * 1.5; yy, xx = np.mgrid[0:h, 0:w].astype("f4"); d = np.hypot((xx / w - .5) * 1.25, (yy / h - .5) * 1.05); c *= (1 - A["vin"] * yum(.34, .84, d))[..., None]
    o = egri(c) ** (1 / 2.2); g = np.random.default_rng(3).normal(0, 1, (h, w, 1)).astype("f4"); o = o + g * .006 * (1 - o); i = Image.fromarray((kis(o) * 255 + .5).astype("uint8"));
    if w != en: i = i.resize((en, round(en / 1.9)), Image.LANCZOS)
    i.save(f"{cik}/v-{ad}.webp", quality=kal, method=6); print(ad, i.size, os.path.getsize(f"{cik}/v-{ad}.webp") // 1024, "KB")
if __name__ == "__main__":
    if sys.argv[1] == "harita": harita(sys.argv[2], sys.argv[3])
    else: pisir(sys.argv[1], sys.argv[2], sys.argv[3], *[int(q) for q in sys.argv[4:6]])
