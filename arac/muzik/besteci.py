"""FORMA'nın müziği · beste ve çalgılar burada yazılıdır, hiçbir hazır kayıt ya da örnek kullanılmaz.
Çalıştır:  python3 arac/muzik/besteci.py <çıktı klasörü> [parça ...]     (numpy, scipy, ffmpeg ister)
Ana tema dört katman hâlinde yazılır (piyano, yaylı, ritim, koro); uygulama bunları duruma göre açar ve kapar."""
import sys, os, subprocess, re
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100
rg = np.random.default_rng(81)
NOTA = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(a):
    m = re.match(r'([A-G])([#b]?)(-?\d)', a); return NOTA[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)
fr = lambda a: 440 * 2 ** (((midi(a) if isinstance(a, str) else a) - 69) / 12)
db = lambda x: 10 ** (x / 20)
def suz(x, tip, f, n=2): return sosfilt(butter(n, f, tip, fs=SR, output='sos'), x, axis=0)
def oku(s):
    """'A4:1.5 D5:.5 -:1' → [(başlangıç vuruşu, süre, nota)]"""
    t, l = 0.0, []
    for p in s.split():
        if p == '|': continue
        a, v = p.split(':'); v = float(v)
        if a != '-': l.append((t, v, a))
        t += v
    return l

class Bant:
    """stereo kayıt bandı; döngülü ise taşan kuyruk başa eklenir"""
    def __init__(s, sn, dongu): s.n = int(sn * SR); s.k = s.n + int(9 * SR); s.x = np.zeros((s.k, 2)); s.dongu = dongu
    def koy(s, t, y, v=1.0, pan=0.0):
        i = int(round(t * SR))
        if i < 0: y = y[-i:]; i = 0
        if y.ndim == 1: a = (pan + 1) * np.pi / 4; y = np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.2
        n = min(len(y), s.k - i)
        if n > 0: s.x[i:i + n] += y[:n] * v
    def bitir(s, oda, islak):
        y = s.x + islak * np.stack([fftconvolve(s.x[:, k], oda[:, k])[:s.k] for k in (0, 1)], 1)
        if s.dongu: z = y[:s.n].copy(); z[:s.k - s.n] += y[s.n:]; return z
        return y

def oda_yap(sn, parlak=5200, on=0.018):
    n = int(sn * 1.25 * SR); t = np.arange(n) / SR; y = np.zeros((n, 2))
    for lo, hi, k in ((60, 250, 1.12), (250, 900, 1.0), (900, 2600, .82), (2600, parlak, .55), (parlak, 14000, .30)):
        g = rg.standard_normal((n, 2)); y += suz(g, 'bandpass', (lo, hi)) * np.exp(-6.9 * t / (sn * k))[:, None] * {60: .8, 250: 1, 900: .8, 2600: .5}.get(lo, .28)
    y *= np.minimum(1, t / 0.03)[:, None] ** 0.5; d = int(on * SR); y = np.vstack([np.zeros((d, 2)), y])
    for _ in range(14): i = int(rg.uniform(.008, .07) * SR); y[i, rg.integers(2)] += rg.uniform(.2, .7) * (-1) ** rg.integers(2) * 6
    return y / np.sqrt((y ** 2).sum(0)).mean()

# ── çalgılar ──
_pi = {}
def piyano(a, sure, guc):
    m = midi(a) if isinstance(a, str) else a; b = round(guc * 6); key = (m, b)
    if key not in _pi:
        f = fr(m); g = b / 6; T = np.clip(7.5 - (m - 40) * 0.075, 2.2, 8); n = int(T * SR); t = np.arange(n) / SR; y = np.zeros((n, 2)); B = 0.00028 * 2 ** ((m - 60) / 14)
        K = int(min(34, 13500 / f))
        for k in range(1, K + 1):
            fk = f * k * np.sqrt(1 + B * k * k); v = abs(np.sin(np.pi * k * 0.121)) * np.exp(-k * (0.36 - 0.22 * g) * (f / 330) ** 0.55) / k ** 0.35
            if v < 2e-4: continue
            d1 = (0.55 + 0.9 * k ** 0.75 * (f / 260) ** 0.6); d2 = d1 * 0.22
            z = 0.72 * np.exp(-d1 * t) + 0.28 * np.exp(-d2 * t)
            for j, de in enumerate((-0.35, 0.05, 0.42)):
                p = rg.uniform(0, 6.28); w = np.sin(2 * np.pi * fk * 2 ** (de / 1200) * t + p) * z * v
                y[:, 0] += w * (0.46 - 0.1 * (j - 1)); y[:, 1] += w * (0.46 + 0.1 * (j - 1))
        g1 = rg.standard_normal(n) * np.exp(-t * 95); y += (suz(g1, 'bandpass', (140, 1100)) * (0.10 + 0.22 * g))[:, None]
        y *= np.minimum(1, t / (0.0055 - 0.003 * g))[:, None]; _pi[key] = y / 2.6
    y = _pi[key]; n = min(len(y), int((sure + 0.5) * SR)); z = y[:n].copy(); r = min(n, int(0.42 * SR)); z[-r:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r)))[:, None]; return z * (0.35 + 0.65 * guc)

def tablo(f, govde, egim):
    """tek devirlik dalga: çalgının gövdesi harmoniklere işlenir"""
    K = max(1, int(15000 / f)); k = np.arange(1, K + 1); h = govde(k * f) / k ** egim; s = np.zeros(2049, complex); m = min(K, 1000); s[1:m + 1] = h[:m] * np.exp(1j * rg.uniform(0, 6.28, m)); y = np.fft.irfft(s, 4096); return y / np.sqrt((y ** 2).mean())
tepe = lambda l: (lambda f: sum(g * np.exp(-((np.log2(np.maximum(f, 20) / c)) / w) ** 2) for c, g, w in l) + 0.05)
YAYLI = tepe([(290, 1.0, .7), (520, .9, .5), (1100, .75, .6), (2400, .6, .6), (4200, .22, .7)])
KEMAN = tepe([(460, .9, .6), (900, .8, .5), (1300, .7, .5), (2900, .85, .6), (4800, .3, .7)])
KORNO = tepe([(340, 1.0, .75), (720, .7, .5), (1400, .30, .6), (2600, .12, .7)])
SES_O = tepe([(420, 1.0, .33), (780, .8, .28), (2500, .16, .35), (3300, .10, .4)])
SES_A = tepe([(650, 1.0, .33), (1080, .85, .25), (2500, .30, .3), (3400, .16, .4)])
def yavas(n, hz):
    m = max(4, int(n / SR * hz) + 4); return np.interp(np.linspace(0, m - 1, n), np.arange(m), rg.standard_normal(m))
def topluluk(a, sure, govde, sayi=8, egim=0.75, giris=0.28, cikis=0.45, sent=7, vib=11, vibhz=5.4, sacil=0.018, gen=0.7, hava=0.02, kayma=0, isima=0.35, zarf=None):
    """aynı notayı çalan bir grup: her birinin perdesi, titremesi, girişi ve yeri biraz farklıdır"""
    f = fr(a); n = int((sure + cikis + 0.1) * SR); y = np.zeros((n, 2)); t = np.arange(n) / SR
    for i in range(sayi):
        ge = abs(rg.normal(0, sacil)); g1 = giris * rg.uniform(.8, 1.25); c1 = cikis * rg.uniform(.8, 1.1)
        e = np.clip((t - ge) / g1, 0, 1); e = e * e * (3 - 2 * e); ç = np.clip((t - ge - sure) / c1, 0, 1); e = e * (1 - ç) ** 1.6
        if zarf is not None: e = e * np.interp(t / max(sure, .01), np.linspace(0, 1, len(zarf)), zarf)
        v = vib * rg.uniform(.6, 1.3) * np.clip((t - 0.25) / 0.6, 0, 1); q = rg.normal(0, sent) + yavas(n, 2.2) * sent * 0.35 + v * np.sin(2 * np.pi * vibhz * rg.uniform(.9, 1.1) * t + rg.uniform(0, 6.28)) - kayma * np.exp(-(t - ge).clip(0) * 14)
        ph = np.cumsum(f * 2 ** (q / 1200)) / SR + rg.uniform(); ix = (ph % 1) * 4096; i0 = ix.astype(int); fz = ix - i0
        T1 = tablo(f, govde, egim + 0.9); T2 = tablo(f, govde, egim); par = np.clip(e * (1 - isima) + isima * e * e, 0, 1); w = (T1[i0] * (1 - fz) + T1[(i0 + 1) & 4095] * fz) * (1 - par) + (T2[i0] * (1 - fz) + T2[(i0 + 1) & 4095] * fz) * par
        w *= e * (1 + 0.10 * yavas(n, 4)); p = (rg.uniform(-gen, gen) + 1) * np.pi / 4; y[:, 0] += w * np.cos(p); y[:, 1] += w * np.sin(p)
        if hava and i < 3: h = suz(rg.standard_normal(n), 'bandpass', (1800, 7000)) * e * hava; y[:, i % 2] += h * 3
    return y / np.sqrt(sayi) * 0.5
def davul(f=62, sn=1.4, guc=1.0, deri=1.0):
    n = int(sn * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for o, v, d in ((1, 1, 3.4), (1.59, .7, 5.5), (2.14, .55, 7), (2.65, .4, 9), (3.5, .28, 13), (4.6, .2, 17), (5.9, .13, 24)):
        y += v * np.sin(2 * np.pi * np.cumsum(f * o * (1 + 0.55 * np.exp(-t * 34))) / SR + rg.uniform(0, 1)) * np.exp(-t * d)
    y += suz(rg.standard_normal(n) * np.exp(-t * 60), 'bandpass', (300, 3200)) * 1.5 * deri; return np.tanh(y * 0.8 * guc) * guc
def alkis1(kisi=34, sac=0.017):
    n = int(0.42 * SR); y = np.zeros((n, 2)); t = np.arange(2200) / SR
    for _ in range(kisi):
        c = rg.uniform(850, 2300); b = suz(rg.standard_normal(2200) * np.exp(-t * rg.uniform(120, 230)), 'bandpass', (c * .7, c * 1.5)); i = int(np.clip(rg.normal(0.05, sac), 0, .3) * SR); p = rg.uniform(.1, 1.47); y[i:i + 2200, 0] += b * np.cos(p); y[i:i + 2200, 1] += b * np.sin(p)
    return y / np.sqrt(kisi) * 2.4
def zil(sn=0.09, hz=6500, gir=0.012):
    n = int(sn * 3 * SR); t = np.arange(n) / SR; return suz(rg.standard_normal(n), 'highpass', hz) * np.minimum(1, t / gir) * np.exp(-np.maximum(0, t - gir) / sn * 2.3)
def carpma(sn=4.0):
    n = int(sn * SR); t = np.arange(n) / SR; y = np.zeros((n, 2))
    for c, d in ((900, 1.6), (2400, 1.2), (5200, 1.0), (9000, 1.5)): y += suz(rg.standard_normal((n, 2)), 'bandpass', (c * .6, min(c * 1.7, 18000))) * np.exp(-t * d)[:, None]
    return y * np.minimum(1, t / 0.004)[:, None] * 0.5
def kabar(sn, tepe_f=7000):
    n = int(sn * SR); t = np.linspace(0, 1, n); y = np.zeros((n, 2))
    for c in (500, 1500, 4000, tepe_f): y += suz(rg.standard_normal((n, 2)), 'bandpass', (c * .6, c * 1.6)) * (t ** (2 + c / 2500))[:, None]
    return y * 0.5

SALON = oda_yap(2.6); STAT = oda_yap(3.8, 4200, 0.05); YAKIN = oda_yap(1.5, 6500, 0.01)

# ── ana tema ── re majör, 96 vuruş, 32 ölçü
A1 = "A4:1.5 D5:.5 E5:1 F#5:1 | E5:1.5 D5:.5 B4:2 | G4:1.5 B4:.5 D5:1 E5:1 | C#5:3 A4:1 | A4:1.5 D5:.5 E5:1 F#5:1 | A5:1.5 G5:.5 F#5:1 D5:1 | E5:1.5 F#5:.5 G5:1 E5:1 | D5:4"
B1 = "F#5:1.5 E5:.5 D5:2 | B4:1 D5:1 G5:2 | F#5:1.5 D5:.5 A4:2 | C#5:1 E5:1 A5:2 | G5:1.5 F#5:.5 E5:1 B4:1 | F#5:1.5 E5:.5 D5:1 B4:1 | G5:1 A5:1 B5:1 A5:1 | A5:3 -:1"
AK = {'D': 'D3 F#3 A3 D4', 'Bm': 'B2 F#3 B3 D4', 'G': 'G2 D3 B3 D4', 'A': 'A2 E3 A3 C#4', 'DF': 'F#2 D3 A3 D4', 'Em': 'E2 E3 G3 B3', 'EmA': 'A2 E3 G3 C#4', 'BmD': 'D3 F#3 B3 D4', 'As': 'A2 E3 A3 D4', 'Gm': 'G2 D3 G3 B3', 'D9': 'D3 A3 E4 F#4', 'Bm9': 'B2 F#3 C#4 D4', 'G7': 'G2 D3 F#3 B3', 'A6': 'A2 E3 B3 C#4'}
AA = ['D', 'Bm', 'G', 'A', 'D', 'DF', 'EmA', 'D']; BB = ['Bm', 'G', 'DF', 'A', 'Em', 'BmD', 'G', 'As']
FORM = AA + AA + BB + AA
def tema(hiz=96):
    V = 60 / hiz; O = 4 * V; sn = 32 * O; pi, ya, ri, ko = (Bant(sn, True) for _ in range(4)); ins = lambda s=0.008: rg.normal(0, s)
    # piyano
    for b, bol in enumerate((A1, A1, B1, A1)):
        for t, v, a in oku(bol):
            T = (b * 32 + t) * V; g = (.52, .60, .66, .78)[b] + rg.uniform(-.05, .05); pi.koy(T + ins(), piyano(a, v * V * 1.05, g), .95)
            if b == 3 or (b == 2 and v >= 2): pi.koy(T + ins(), piyano(midi(a) - 12, v * V, g - .12), .7)
            if b == 3 and v >= 1: pi.koy(T + ins(), piyano(midi(a) + 12, v * V, g - .3), .35)
    for i, k in enumerate(FORM):
        n = AK[k].split(); b = i // 8; T = i * O
        if b == 0: l = [(0, n[0], 1.9, .46), (1, n[2], .9, .30), (1.5, n[3], .5, .32), (2, n[1], 1.9, .36), (3, n[2], .9, .28)]
        elif b == 1: l = [(0, n[0], 1.9, .52)] + [(j / 2, n[[0, 1, 2, 3, 2, 1, 2, 3][j]], .8, .30 + .05 * (j == 4)) for j in range(1, 8)]
        elif b == 2: l = [(0, n[0], 3.8, .62)] + [(j, x, .8, .36 + .08 * (j in (0, 3))) for j in (0, 1.5, 3) for x in n[1:]]
        else: l = [(0, n[0], 1.9, .70), (0, midi(n[0]) - 12, 1.9, .55), (2, n[0], 1.9, .5)] + [(j / 2, n[[0, 2, 3, 2, 1, 2, 3, 2][j]], .8, .40) for j in range(1, 8)]
        for t, a, v, g in l: pi.koy(T + t * V + ins(), piyano(a, v * V, g + rg.uniform(-.04, .04)), .62)
    # yaylılar
    for i, k in enumerate(FORM):
        n = AK[k].split(); b = i // 8; T = i * O; v = (.20 if i >= 4 else .0, .30, .44, .50)[b]
        if v: 
            for j, x in enumerate(n): ya.koy(T - .10, topluluk(x, O * .98, YAYLI, 7 if j else 5, .72, .38, .5, vib=8, gen=.8), v * (1.15 if j == 0 else .8))
            if b >= 2: ya.koy(T - .05, topluluk(midi(n[0]) - 12, O * .95, YAYLI, 4, .55, .2, .4, vib=4, gen=.25), v * 1.0)
    KARSI = "F#4:4 | D4:2 F#4:2 | D4:2 G4:2 | E4:2 C#4:2 | F#4:4 | A4:2 F#4:2 | G4:2 A4:1 G4:1 | F#4:4"
    for b, bol, v, ok in ((1, KARSI, .50, 0), (2, B1, .52, 0), (3, A1, .58, 0), (3, A1, .34, 12), (3, KARSI, .40, 0)):
        for t, s, a in oku(bol): ya.koy((b * 32 + t) * V - .06, topluluk(midi(a) + ok, s * V * 1.02, KEMAN if bol != KARSI else YAYLI, 9, .62, .13 if s < 1.2 else .22, .22, vib=14, kayma=18, gen=.75), v)
    # ritim: ayak, tribün alkışı, büyük davul, zincir gibi yürüyen bas
    for i, k in enumerate(FORM):
        T = i * O; b = i // 8; g = (.62, .78, .9, 1.0)[b]; kok = midi(AK[k].split()[0]); kok = kok - 12 if kok > 45 else kok
        for t, v in ((0, 1.0), (1.5, .62), (2.5, .74)) + (((3.75, .45),) if i % 2 else ()): ri.koy(T + t * V + ins(.004), davul(58 + 3 * (t == 1.5), 1.2, .9 * v * g + .1), .55, rg.uniform(-.1, .1))
        for t in (1, 3): ri.koy(T + t * V + ins(.005), alkis1(26 + 8 * b, .013 + .003 * b), .62 * g)
        for j in range(8): ri.koy(T + j * V / 2 + ins(.004), zil(.055, 7000), (.10 if j % 2 else .055) * g, .35 if j % 2 else -.35)
        for j in range(8): ri.koy(T + j * V / 2 + ins(.004), topluluk(kok + (12 if j in (3, 6) else 0), V * .30, YAYLI, 4, .5, .012, .10, vib=0, hava=.05, gen=.3), .50 * g * (1.15 if j in (0, 3, 6) else .8))
        if i % 8 == 7:
            for j in range(6): ri.koy(T + (2.5 + j * .25) * V, davul(96 - j * 7, .8, .45 + .08 * j), .42, -.5 + .2 * j)
            ri.koy(T + O - 2.0, kabar(2.0), .10)
        if i % 8 == 0 and i: ri.koy(T, carpma(3.5), .16)
    # koro: tribün temayı sözsüz söyler, kornolar altını tutar
    for b, bol, v, kisi in ((1, A1, .55, 26), (2, B1, .66, 30), (3, A1, .95, 40)):
        for t, s, a in oku(bol):
            for ok, w in ((-12, 1.0), (0, .30 if b == 3 else 0)):
                if w: ko.koy((b * 32 + t) * V - .03, topluluk(midi(a) + ok, s * V * .94, SES_O if s < 2 else SES_A, kisi if ok else 12, .85, .10, .20, sent=21, vib=7, vibhz=4.8, sacil=.045, gen=.98, hava=.05, kayma=70), v * w)
    for i, k in enumerate(FORM):
        b = i // 8; n = AK[k].split()
        if b == 0 and i < 4: continue
        for x in n[1:]: ko.koy(i * O, topluluk(x, O * .92, KORNO, 3, .75, .11, .3, sent=4, vib=3, gen=.5, hava=0, kayma=25, zarf=(.75, 1, .8, .7)), (.22, .30, .42, .46)[b])
    KOR = "-:4 | -:2 F#4:1 G4:1 | A4:2 G4:2 | E4:4 | -:4 | -:2 A4:1 B4:1 | C#5:2 B4:1 A4:1 | A4:4"
    for b in (2, 3):
        for t, s, a in oku(KOR): ko.koy((b * 32 + t) * V, topluluk(a, s * V * .95, KORNO, 4, .6, .06, .2, sent=4, vib=4, gen=.45, hava=0, kayma=30), .50)
    return {'tema-piyano': pi.bitir(SALON, .30), 'tema-yayli': ya.bitir(SALON, .50), 'tema-ritim': ri.bitir(STAT, .28), 'tema-koro': ko.bitir(STAT, .62)}

def gece(hiz=60):
    """aynı ezgi, ışıklar sönünce: tek piyano, altında ince bir nefes"""
    V = 60 / hiz; O = 4 * V; F = ['D9', 'Bm9', 'G7', 'A6', 'D9', 'G7', 'Em', 'A6', 'Bm9', 'G7', 'D9', 'A6', 'G7', 'Bm9', 'G7', 'D9']; b = Bant(16 * O, True)
    E = "-:1 A4:1 D5:1 E5:1 | F#5:3 E5:1 | D5:2 B4:2 | -:1 C#5:1 E5:2 | -:1 A4:1 D5:1 F#5:1 | A5:2 G5:1 F#5:1 | E5:3 G4:1 | A4:4 | -:1 D5:1 F#5:1 E5:1 | D5:2 B4:2 | A4:2 F#4:2 | E4:3 A4:1 | B4:2 D5:1 E5:1 | F#5:3 D5:1 | E5:2 C#5:1 B4:1 | A4:4"
    for t, s, a in oku(E): b.koy(t * V + rg.normal(0, .014), piyano(a, s * V * 1.3, .36 + rg.uniform(-.05, .05)), .95)
    for i, k in enumerate(F):
        n = AK[k].split()
        for t, a, v, g in ((0, n[0], 3.9, .30), (.5, n[1], 3, .20), (1.5, n[2], 2.4, .20), (2.5, n[3], 1.6, .18)): b.koy((i * 4 + t) * V + rg.normal(0, .012), piyano(a, v * V, g), .75)
        for j, x in enumerate(n): b.koy(i * O - .6, topluluk(x, O, YAYLI, 5, 1.05, 1.3, 1.6, vib=5, gen=.9), .17 if j else .22)
    return b.bitir(SALON, .55)

def gerilim(hiz=104):
    """sınava az kala: yerinde duramayan yaylılar, kalp gibi davul"""
    V = 60 / hiz; O = 4 * V; F = ['Bm', 'Bm', 'G', 'G', 'Em', 'Em', 'A', 'As', 'Bm', 'Bm', 'G', 'DF', 'Em', 'G', 'A', 'As']; b = Bant(16 * O, True)
    for i, k in enumerate(F):
        n = AK[k].split(); T = i * O; g = .55 + .45 * (i % 8) / 7; kok = midi(n[0]); kok = kok + 12 if kok < 43 else kok
        for j in range(16): b.koy(T + j * V / 4, topluluk(kok + (0, 0, 7, 0, 12, 0, 7, 0)[j % 8], V * .15, YAYLI, 4, .55, .008, .07, vib=0, hava=.07, gen=.35), (.44 if j % 4 == 0 else .27) * g)
        for t, v in ((0, .85), (.42, .6), (2, .8), (2.42, .55)): b.koy(T + t * V, davul(54, 1.1, v), .50)
        for x in n[2:]: b.koy(T, topluluk(midi(x) + 12, O, KEMAN, 7, .7, .5, .4, vib=0, zarf=tuple(.5 + .5 * abs(np.sin(j * 1.57 * 11)) for j in range(60)), hava=.04, gen=.9), .16 * g)
        b.koy(T - .05, topluluk(midi(n[0]), O, YAYLI, 5, .6, .3, .4, vib=4, gen=.4), .36 * g)
        if i % 8 >= 6: b.koy(T, topluluk(n[3], O * .95, KORNO, 4, .55, .2, .3, vib=3, zarf=(.3, .6, 1), gen=.5), .42)
        if i % 8 == 7: b.koy(T + O - 2.2, kabar(2.2), .13)
    return b.bitir(SALON, .42)

def ani(ad):
    """kısa işaretler: gol, zafer, seviye, ödül, açılış…"""
    V = 60 / 96; b = Bant({'gol': 7, 'zafer': 10, 'yenilgi': 6, 'yukselme': 4.5, 'odul': 2.6, 'acilis': 9, 'mac': 4.6, 'gunsonu': 6, 'dogru': 1.2, 'hata': 1.4, 'uyari': 2.4, 'haber': 1.6}[ad], False); s = {'gol': STAT, 'zafer': STAT, 'mac': STAT}.get(ad, SALON)
    akor = lambda T, l, sn, v, gir=.05, kor=0, yay=1, z=None: [(b.koy(T, topluluk(x, sn, KORNO, 4, .5, gir, .5, sent=4, vib=4, gen=.6, hava=0, kayma=25, zarf=z), v), yay and b.koy(T, topluluk(x, sn, KEMAN if midi(x) > 60 else YAYLI, 8, .6, gir * 1.5, .6, gen=.85, zarf=z), v * .9), kor and b.koy(T, topluluk(x, sn, SES_A, 22, .8, gir * 2, .6, sent=20, vib=7, sacil=.04, gen=.98, hava=.05, zarf=z), v * kor)) for x in l.split()]
    if ad == 'gol':
        b.koy(0, davul(56, 1.6, 1.2), .8); b.koy(0, carpma(5), .30)
        for t, a, v in ((0, 'A3', .5), (.5, 'D4', .5), (1, 'F#4', .5), (1.5, 'A4', 1.5), (3, 'G4', .5), (3.5, 'A4', .5), (4, 'D5', 4.4)): akor(t * V, a, v * V, .75, .03); b.koy(t * V, topluluk(a, v * V, SES_A, 30, .8, .08, .25, sent=20, vib=7, sacil=.035, gen=.98, hava=.05, kayma=60), .8)
        akor(0, 'D3 F#3 A3', 1.4 * V, .40); akor(1.5 * V, 'G2 D3 B3 D4', 1.4 * V, .42); akor(3 * V, 'A2 E3 C#4 E4', .95 * V, .44); akor(4 * V, 'D2 D3 A3 F#4 A4', 4 * V, .50, .04, .5)
        for t, g in ((1.5, .8), (3, .7), (3.5, .75), (4, 1.2), (5, .7), (5.5, .75), (6, 1.1)): b.koy(t * V, davul(60, 1.4, g), .62)
        for t in (2, 5, 7): b.koy(t * V, alkis1(40), .7)
        b.koy(4 * V, carpma(4.5), .26)
    elif ad == 'zafer':
        for t, s1, a in oku("E5:1.5 F#5:.5 G5:1 E5:1 | D5:1.5 E5:.5 F#5:1 A5:1 | D5:5"): akor(t * V, a, s1 * V, .62, .05); b.koy(t * V, topluluk(midi(a) - 12, s1 * V, SES_A, 36, .8, .09, .25, sent=20, vib=7, sacil=.04, gen=.98, hava=.05, kayma=60), 1.0)
        for T, l, n in ((0, 'G2 D3 G3 B3', 2), (2, 'A2 E3 A3 C#4', 2), (4, 'B2 F#3 B3 D4', 2), (6, 'A2 E3 G3 C#4', 2), (8, 'D2 D3 A3 D4 F#4', 5)): akor(T * V, l, n * V * .97, .42); b.koy(T * V, davul(58, 1.5, .95), .66)
        for t in (1, 3, 5, 7, 9, 11): b.koy(t * V, alkis1(44), .7)
        b.koy(0, carpma(4), .2); b.koy(8 * V, carpma(5), .3); [b.koy((7 + j * .125) * V, davul(84, .6, .3 + j * .07), .4) for j in range(8)]
    elif ad == 'yenilgi':
        for T, l in ((0, 'B2 F#3 B3 D4'), (3, 'G2 D3 G3 B3'), (6, 'E2 B2 G3 B3')): [b.koy(T * V, topluluk(x, 2.9 * V, YAYLI, 7, .85, .35, .9, vib=7), .42) for x in l.split()]
        for t, s1, a in oku("F#4:1.5 E4:.5 D4:1 | B3:1.5 D4:.5 E4:1 | B3:4"): b.koy(t * V, piyano(a, s1 * V * 1.5, .5), 1.0)
    elif ad == 'yukselme':
        for j, a in enumerate('D4 E4 F#4 A4 B4 D5 E5 F#5'.split()): b.koy(j * .085, topluluk(a, .11, KEMAN, 7, .6, .02, .14, gen=.8), .5); b.koy(j * .085, piyano(a, .5, .6), .7)
        akor(.70, 'D3 A3 F#4 A4 D5', 2.2, .52, .04, .35); b.koy(.70, davul(60, 1.6, 1.0), .7); b.koy(.70, carpma(3.6), .16)
    elif ad == 'odul':
        for j, a in enumerate('D4 A4 D5 F#5 A5'.split()): b.koy(j * .075, piyano(a, 1.8, .62 - j * .03), .95)
        for x in 'D4 F#4 A4 E5'.split(): b.koy(.05, topluluk(x, .9, KEMAN, 6, .8, .30, .9, gen=.9), .28)
    elif ad == 'acilis':
        for x in 'D2 D3 A3'.split(): b.koy(0, topluluk(x, 6.4, YAYLI, 7, .7, 2.4, 1.6, vib=5, gen=.8), .46)
        for x in 'F#4 A4 D5'.split(): b.koy(2.2, topluluk(x, 4.2, KEMAN, 8, .7, 2.0, 1.6, gen=.9), .34)
        for t, s1, a in oku("A3:1.5 D4:.5 E4:1 F#4:3"): b.koy(2.4 + t * V, topluluk(a, s1 * V, KORNO, 5, .55, .08, .5, vib=4, gen=.5, hava=0, kayma=28), .82)
        b.koy(2.4, davul(54, 1.8, .7), .6); b.koy(4.27, davul(54, 1.8, .95), .7); b.koy(2.27, kabar(2.0), .10); b.koy(4.27, carpma(4.4), .14); b.koy(4.27, topluluk('D4', 2.6, SES_A, 30, .8, .3, 1.4, sent=20, vib=7, sacil=.05, gen=.98, hava=.05), .55)
    elif ad == 'mac':
        for t, g in ((0, .9), (.75, .7), (1.5, .9), (2, .7), (2.5, .8), (3, 1.0), (3.25, .8), (3.5, .9), (3.75, 1.0), (4, 1.25)): b.koy(t * V, davul(60, 1.4, g), .66)
        akor(0, 'D3 A3', 3.8 * V, .40, .5, 0, 1, (.4, .7, 1)); akor(4 * V, 'D2 D3 A3 D4 F#4', 1.7 * V, .52, .03, .5); b.koy(4 * V - 1.6, kabar(1.6), .16); b.koy(4 * V, carpma(3.6), .24)
    elif ad == 'dogru': [b.koy(j * .09, piyano(a, .9, .55), 1.0) for j, a in enumerate(('A4', 'D5', 'F#5'))]
    elif ad == 'hata': [b.koy(j * .15, piyano(a, .9, .48), 1.0) for j, a in enumerate(('E4', 'C4', 'A3'))]
    elif ad == 'haber': [b.koy(j * .13, piyano(a, 1.2, .5), .9) for j, a in enumerate(('F#4', 'B4'))]; [b.koy(.05, topluluk(x, .5, YAYLI, 5, .8, .15, .6, gen=.8), .20) for x in ('D4', 'F#4')]
    elif ad == 'uyari':
        for t, a, v in ((0, 'D4', .22), (.25, 'D4', .22), (.5, 'A4', .8)): b.koy(t, topluluk(a, v, KORNO, 5, .45, .025, .25, vib=3, gen=.5, hava=0, kayma=25), 1.0); b.koy(t, topluluk(midi(a) - 12, v, KORNO, 4, .5, .025, .25, vib=3, gen=.5, hava=0), .7)
        b.koy(0, davul(60, 1, .7), .5); b.koy(.5, davul(60, 1.2, .9), .6)
    elif ad == 'gunsonu':
        for t, s1, a in oku("E5:1.5 F#5:.5 G5:1 E5:1 | D5:4"): b.koy(t * V * 1.15, piyano(a, s1 * V * 1.6, .46), 1.0)
        for T, l in ((0, 'A2 E3 G3 C#4'), (4, 'D3 A3 F#4')): [b.koy(T * V * 1.15 + .02 * j, piyano(x, 3.6 * V, .34), .8) for j, x in enumerate(l.split())]; [b.koy(T * V * 1.15 - .1, topluluk(x, 3.7 * V, YAYLI, 6, .9, .6, 1.2, gen=.9), .24) for x in l.split()]
    y = b.bitir(s, .42); n = len(y); e = np.abs(y).max(1); son = n - np.argmax(e[::-1] > 1e-3 * e.max()); y = y[:son]; r = min(len(y) // 4, int(.5 * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 2; return y

def ustalik(y, hedef, tavan=-1.0):
    """hafif sıkıştırma ve düzey: küçük hoparlörde gövde kalsın"""
    y = suz(y, 'highpass', 32); k = suz(y, 'highpass', 180); r = np.sqrt((k ** 2).mean()); y = y * db(hedef) / r
    z = np.sqrt(np.convolve((y ** 2).mean(1), np.ones(2205) / 2205, 'same')) + 1e-9; g = np.minimum(1, (db(hedef + 5) / z) ** .45); g = np.convolve(g, np.hanning(4411) / np.hanning(4411).sum(), 'same'); y = y * g[:, None]
    t = db(tavan); a = np.abs(y); return np.where(a > t * .7, np.sign(y) * (t * .7 + t * .3 * np.tanh((a - t * .7) / (t * .3))), y)
PAY = 0.30   # döngülerin iki ucundaki pay: kodlayıcı gecikmesi ek yerinde duyulmaz
def yaz(kl, ad, y, dongu, kbps):
    if dongu: p = int(PAY * SR); y = np.vstack([y[-p:], y, y[:p]])
    h = f'{kl}/{ad}.wav'
    from scipy.io import wavfile; wavfile.write(h, SR, (np.clip(y, -1, 1) * 32767).astype('int16'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', h, '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-map_metadata', '-1', f'{kl}/{ad}.mp3'], check=True)
    print(f'{ad}: {len(y) / SR:.1f} sn, {os.path.getsize(f"{kl}/{ad}.mp3") // 1024} KB, tepe {20 * np.log10(np.abs(y).max()):.1f} dB', flush=True)
if __name__ == '__main__':
    kl = sys.argv[1]; ist = sys.argv[2:]; os.makedirs(kl, exist_ok=True); var = lambda a: not ist or a in ist
    if var('tema'):
        for k, y in tema().items(): # her kat laptop hoparlöründe duyulan bandına göre ayrı ayarlanır
            y = suz(y, 'highpass', 32); y = y * db({'tema-piyano': -23, 'tema-yayli': -25, 'tema-ritim': -23, 'tema-koro': -25}[k]) / np.sqrt((suz(y, 'highpass', 220, 4) ** 2).mean()); a = np.abs(y); y = np.where(a > .55, np.sign(y) * (.55 + .38 * np.tanh((a - .55) / .38)), y); yaz(kl, k, y, True, 112)
    if var('gece'): yaz(kl, 'gece', ustalik(gece(), -23), True, 112)
    if var('gerilim'): yaz(kl, 'gerilim', ustalik(gerilim(), -20), True, 112)
    for a in ('gol', 'zafer', 'yenilgi', 'yukselme', 'odul', 'acilis', 'mac', 'gunsonu', 'dogru', 'hata', 'uyari', 'haber'):
        if var(a): yaz(kl, 'ani-' + a, ustalik(ani(a), {'gol': -15, 'zafer': -16, 'mac': -16, 'yukselme': -17}.get(a, -19)), False, 128)
