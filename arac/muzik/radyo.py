"""FORMA'nın marşı ve radyosu · hepsi burada bestelenir ve bilgisayarda çalınır, hazır kayıt ya da örnek yoktur.
Çalıştır:  python3 arac/muzik/radyo.py <çıktı klasörü> [mars avrupa asya kuzey guney afrika okyanus ...]
Marş sekiz katmandır: Zirve salonunda dolan koltuklar katmanları sırayla açar. Radyoda her kıtanın kendi istasyonu vardır."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from besteci import *
from besteci import _pi
TAHTA = tepe([(520, .9, .6), (1050, 1.0, .5), (1600, .45, .5), (3000, .28, .6)]); FLUT = tepe([(600, 1.0, .9), (1200, .35, .6), (2600, .12, .6)]); TROMP = tepe([(700, .8, .8), (1300, 1.0, .6), (2400, .75, .6), (4300, .35, .7)]); CELLO = tepe([(170, .8, .6), (330, 1.0, .5), (640, .6, .5), (1300, .5, .6), (2600, .25, .7)])
# ── marş ── re majör, 72 vuruş, 16 ölçü
MA = "F#4:1.5 G4:.5 A4:2 | E4:1.5 F#4:.5 E4:1 A4:1 | B4:1.5 A4:.5 F#4:2 | D4:1 G4:1 B4:2 | A4:1.5 B4:.5 D5:2 | B4:1 A4:1 G4:2 | G4:1.5 F#4:.5 E4:1 B4:1 | A4:4 | D5:1.5 E5:.5 F#5:2 | E5:1 C#5:1 A4:2 | B4:1.5 C#5:.5 D5:1 B4:1 | A4:3 F#4:1 | G4:1.5 A4:.5 B4:1 E5:1 | D5:1 F#5:1 E5:1 C#5:1 | B4:1 D5:1 C#5:1.5 E5:.5 | D5:4"
MU = [["D"], ["AC"], ["Bm"], ["G"], ["DF"], ["G"], ["Em"], ["A"], ["D"], ["Fm"], ["G"], ["DF"], ["Em"], ["Bm", "A"], ["G", "A"], ["D"]]
MK = {"D": "D3 A3 D4 F#4", "AC": "C#3 A3 C#4 E4", "Bm": "B2 F#3 B3 D4", "G": "G2 D3 G3 B3", "DF": "F#2 D3 A3 D4", "Em": "E2 B2 E3 G3", "A": "A2 E3 A3 C#4", "Fm": "F#2 C#3 F#3 A3"}
K2 = "A3:4 | A3:2 C#4:2 | D4:2 B3:2 | B3:2 D4:2 | F#4:4 | D4:2 E4:2 | E4:2 G4:2 | E4:4 | F#4:4 | E4:2 F#4:2 | G4:2 F#4:2 | F#4:2 D4:2 | B3:2 G4:2 | F#4:2 A4:2 | G4:2 G4:2 | F#4:4"
def mars(hiz=72):
    V = 60 / hiz; O = 4 * V; sn = 16 * O; ad = ("piyano", "cello", "viyola", "keman", "tahta", "korno", "trompet", "koro"); B = {a: Bant(sn, True) for a in ad}; ins = lambda s=.010: rg.normal(0, s); E = oku(MA); I = oku(K2)
    ak = [(i * O + j * O / len(l), O / len(l), MK[k].split()) for i, l in enumerate(MU) for j, k in enumerate(l)]
    for t, s, a in E: B["piyano"].koy(t * V + ins(), piyano(a, s * V * 1.1, .50 + .12 * (t >= 32) + rg.uniform(-.05, .05)), .95)
    for t, s, n in ak:
        l = [(0, n[0], s, .42)] + [(j * V / 2, n[[0, 1, 2, 3, 2, 1, 2, 1][j]], V * 1.1, .24 + .05 * (j == 4)) for j in range(1, int(round(s / V * 2)))]
        for q, a, v, g in l: B["piyano"].koy(t + q + ins(), piyano(a, v, g + rg.uniform(-.03, .03)), .62)
        # çello: temel ses ve yürüyen iç çizgi
        B["cello"].koy(t - .08, topluluk(n[0], s * .98, CELLO, 6, .68, .22, .4, vib=9, gen=.35), .62); B["cello"].koy(t - .08, topluluk(n[1], s * .98, CELLO, 5, .72, .26, .4, vib=9, gen=.4), .40)
        for x in n[2:]: B["viyola"].koy(t - .06, topluluk(x, s * .98, YAYLI, 7, .74, .30, .45, vib=9, gen=.8), .40)
        for x, g in ((n[2], .9), (n[3], .8)): B["korno"].koy(t - .02, topluluk(x, s * .95, KORNO, 4, .62, .12, .35, sent=4, vib=3, gen=.5, hava=0, kayma=20, zarf=(.7, 1, .9, .75)), .40 * g)
    for t, s, a in I:
        B["viyola"].koy(t * V - .06, topluluk(a, s * V, YAYLI, 8, .66, .2, .3, vib=12, gen=.6), .50); B["tahta"].koy(t * V - .02, topluluk(midi(a) + 12, s * V * .96, TAHTA, 2, .8, .07, .18, sent=3, vib=9, vibhz=5.1, gen=.3, hava=.02), .30)
    for t, s, a in E:
        u = t >= 32; B["keman"].koy(t * V - .06, topluluk(midi(a) + (12 if u else 0), s * V * 1.02, KEMAN, 11, .62, .16 if s < 1.2 else .24, .26, vib=14, kayma=16, gen=.8), .52)
        if u: B["keman"].koy(t * V - .06, topluluk(a, s * V * 1.02, KEMAN, 8, .66, .18, .26, vib=13, gen=.6), .34)
        B["tahta"].koy(t * V - .01, topluluk(midi(a) + 12, s * V * .97, FLUT, 2, 1.1, .05, .14, sent=3, vib=12, vibhz=5.6, gen=.35, hava=.10), .42)
        if u: B["trompet"].koy(t * V, topluluk(a, s * V * .92, TROMP, 3, .62, .035, .16, sent=4, vib=5, gen=.35, hava=0, kayma=14, zarf=(.8, 1, .92, .8)), .46)
        for ok, w, kisi in ((-12, 1., 30), (0, .62, 24)): B["koro"].koy(t * V - .04, topluluk(midi(a) + ok, s * V * .97, SES_O if s < 2 else SES_A, kisi, .86, .14, .28, sent=19, vib=8, vibhz=4.9, sacil=.04, gen=.98, hava=.04, kayma=45), (.80 if u else .62) * w)
    for t, s, n in ak: B["koro"].koy(t - .05, topluluk(n[1], s * .96, SES_O, 18, .9, .2, .3, sent=17, vib=6, vibhz=4.7, sacil=.05, gen=.95, hava=.03), .40)
    # trompetin yanında timpani ve sancak trampeti
    for i in range(16):
        n = MK[MU[i][0]].split()[0]; f = fr(n); f = f / 2 if f > 95 else f; y = lambda g, q=1.: davul(f, 1.7, g, .5); u = i >= 8
        for q, g in ((0, .85), (2, .5)) + (((3, .4), (3.5, .5)) if i % 4 == 3 else ()): B["trompet"].koy(i * O + q * V + ins(.004), y(g * (1. if u else .7)), .60, .12)
        if i % 8 == 7: [B["trompet"].koy(i * O + 2 * V + j * V / 8, y(.12 + .05 * j), .40, .12) for j in range(16)]; B["trompet"].koy(i * O + O - 2.2, kabar(2.2), .09)
        if i in (0, 8): B["trompet"].koy(i * O, carpma(4.), .13)
        if u: [B["trompet"].koy(i * O + q * V + ins(.003), zil(.05, 2600, .002), .26 * g, -.2) for q, g in ((0, 1), (.5, .4), (.75, .4), (1, .8), (1.5, .45), (2, 1), (2.5, .4), (2.75, .4), (3, .8), (3.25, .4), (3.5, .6), (3.75, .4))]
    return {f"mars-{i + 1}": B[a].bitir(STAT if a in ("koro", "trompet") else SALON, {"piyano": .30, "koro": .62, "trompet": .40, "tahta": .42}.get(a, .52)) for i, a in enumerate(ad)}
# ── radyo çalgıları ──
def tel(a, sure, guc=.7, sert=.5, tin=None, kapa=.0, govde=((110, .5), (220, .7), (400, .5))):
    """çekilen tel: gecikme halkası, parmağın yeri ve gövdenin sesiyle"""
    f = fr(a); n = int((sure + .35) * SR); N = SR / f - .22; Ni = int(N); fz = N - Ni; g = .9965 ** (1 / max(.35, (f / 220) ** .55)); g = g - kapa * .03; x = suz(rg.standard_normal(Ni + 2), 'lowpass', min(18000, 1400 + 9000 * sert * guc)); x -= x.mean(); p = max(1, int(Ni * .17)); x = x - np.roll(x, p) * .8; y = np.zeros(n); y[:Ni + 2] = x
    par = Ni + 1; i = Ni + 2
    while i < n: # blok blok halka
        m = min(par - 1, n - i); a0 = y[i - Ni - 1:i - Ni - 1 + m]; a1 = y[i - Ni:i - Ni + m]; w = a0 * fz + a1 * (1 - fz); w2 = np.empty(m); w2[1:] = w[:-1]; w2[0] = y[i - 1] if m else 0; b = .5 - .18 * sert; y[i:i + m] = g * (w * (1 - b * .5) + w2 * b * .5); i += m
    for c, v in govde: y[:n] += suz(y[:n], 'bandpass', (c * .8, c * 1.25)) * v * .5
    y /= np.abs(y).max() + 1e-9; r = min(n, int(.12 * SR)); q = int(sure * SR); e = np.ones(n); e[q:q + r] = np.linspace(1, 0, r) if q + r <= n else np.linspace(1, 0, r)[:n - q]; e[q + r:] = 0; return y * e * guc
def rodes(a, sure, guc=.5):
    """elektrikli piyano: çatal ve çan"""
    f = fr(a); n = int((sure + .4) * SR); t = np.arange(n) / SR; ic = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 22) * .22 * guc; md = np.sin(2 * np.pi * f * t) * (1.1 * guc + .2) * np.exp(-t * 2.4); y = np.sin(2 * np.pi * f * t + md + ic) * np.exp(-t * (1. + f / 700)); tr = .5 + .5 * np.sin(2 * np.pi * 4.6 * t + 1); r = int(.09 * SR); q = int(sure * SR); e = np.minimum(1, t / .004); e[q:] *= np.exp(-(t[q:] - sure) * 16); y *= e * guc; return np.stack([y * (.75 + .5 * tr), y * (1.25 - .5 * tr)], 1) * .7
def tekme(g=1., f=52): n = int(.38 * SR); t = np.arange(n) / SR; return np.tanh((np.sin(2 * np.pi * np.cumsum(f * (1 + 2.6 * np.exp(-t * 42))) / SR) * np.exp(-t * 11) + suz(rg.standard_normal(n), 'lowpass', 3000) * np.exp(-t * 260) * .5) * 1.4) * g
def tramp(g=1., f=185, tel_=1., firca=False):
    n = int(.34 * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * f * t) * np.exp(-t * 26) * .5 + np.sin(2 * np.pi * f * 1.6 * t) * np.exp(-t * 34) * .3; h = suz(rg.standard_normal(n), 'bandpass', (1300, 8500)) * np.exp(-t * (15 if not firca else 11)) * tel_
    if firca: h *= np.minimum(1, t / .035)
    return (y * (0.2 if firca else 1) + h * .8) * g
def konga(f=210, g=.7, acik=True): n = int(.42 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(f * (1 + .10 * np.exp(-t * 60))) / SR) * np.exp(-t * (9 if acik else 34)) + suz(rg.standard_normal(n), 'bandpass', (700, 3200)) * np.exp(-t * 150) * .7) * g
def celik(a, sure, guc=.5): return tel(a, sure, guc, .95, govde=((900, .3), (2400, .3)))
def synt(a, sure, guc=.5, kes=2600, giris=.01, cikis=.12, ses=3, sent=9):
    f = fr(a); n = int((sure + cikis) * SR); t = np.arange(n) / SR; y = np.zeros((n, 2)); K_ = int(min(60, 14000 / f)); k = np.arange(1, K_ + 1); h = (1 / k) / np.sqrt(1 + (k * f / kes) ** 4); s = np.zeros(2049, complex); s[1:K_ + 1] = -1j * h; T = np.fft.irfft(s, 4096); T /= np.sqrt((T ** 2).mean())
    for i in range(ses): q = (i - (ses - 1) / 2) / max(1, ses / 2) * sent; ph = f * 2 ** (q / 1200) * t + rg.uniform(); ix = (ph % 1) * 4096; i0 = ix.astype(int); w = T[i0] + (T[(i0 + 1) & 4095] - T[i0]) * (ix - i0); p = (q / max(sent, 1) * .8 + 1) * np.pi / 4; y[:, 0] += w * np.cos(p); y[:, 1] += w * np.sin(p)
    e = np.clip(t / giris, 0, 1) * (1 - np.clip((t - sure) / cikis, 0, 1)) ** 1.5; return y * e[:, None] * guc / np.sqrt(ses) * .5
def dalga_(sn, hz=.09):
    n = int(sn * SR); t = np.arange(n) / SR; y = np.zeros((n, 2))
    for lo, hi, g in ((120, 600, .8), (600, 2600, .7), (2600, 9000, .35)): e = (.5 + .5 * np.sin(2 * np.pi * round(hz * sn) / sn * t + lo * .0006)) ** (1.4 + hi / 5000); y += suz(rg.standard_normal((n, 2)), 'bandpass', (lo, hi)) * e[:, None] * g
    return y
ODA2 = YAKIN
def avrupa(hiz=112):
    """gece treni: sekizlik arpej, sıcak ped, düz davul"""
    V = 60 / hiz; O = 4 * V; b = Bant(24 * O, True); A_ = [("F2", "C4 F4 A4 E5"), ("F2", "C4 F4 A4 E5"), ("D2", "D4 F4 A4 C5"), ("D2", "D4 F4 A4 C5"), ("A#1", "D4 F4 A#4 C5"), ("C2", "E4 G4 A#4 D5"), ("A1", "C4 E4 G4 C5"), ("C2", "E4 G4 C5 D5")]; M = "-:4 | -:2 C5:1 D5:1 | F5:3 E5:1 | D5:2 A4:2 | A#4:1.5 C5:.5 D5:2 | C5:3 G4:1 | A4:2 C5:1 E5:1 | D5:4"
    for i in range(24):
        kok, ns = A_[i % 8]; n = ns.split(); T = i * O; g = min(1, .45 + i / 14) if i < 16 else 1.
        for j in range(16): b.koy(T + j * V / 4, synt(midi(n[(0, 2, 1, 3, 2, 1, 3, 2)[j % 8]]) + (12 if j % 8 == 3 else 0), V * .17, .34 + .12 * (j % 4 == 0), 1500 + 1500 * np.sin(np.pi * (i % 8 + j / 16) / 8), .004, .16, 2, 6), .42, (.45 if j % 2 else -.45))
        for x in n: b.koy(T - .2, synt(midi(x) - 12, O, .30, 900, .5, .7, 5, 14), .26 * g)
        for j in range(8): b.koy(T + j * V / 2 + rg.normal(0, .002), synt(midi(kok) + (12 if j in (3, 7) else 0), V * .36, .8, 520, .006, .06, 2, 4), .55)
        if i >= 4:
            for j in range(4): b.koy(T + j * V, tekme(.8, 50), .72); b.koy(T + (j + .5) * V, zil(.05, 7600, .002), .20)
            for j in (1, 3): b.koy(T + j * V, tramp(.5, 190, .8), .42, .05)
            for j in range(16): b.koy(T + j * V / 4, zil(.028, 9000, .002), .07 if j % 2 else .11, .3)
    for r in (8, 16):
        for t, s, a in oku(M): b.koy((r * 4 + t) * V, topluluk(a, s * V * .98, KEMAN, 7, .7, .14, .3, vib=11, gen=.7), .46 if r == 8 else .56); b.koy((r * 4 + t) * V, rodes(midi(a) + (12 if r == 16 else 0), s * V, .42), .34)
    return b.bitir(ODA2, .30)
def asya(hiz=104):
    """şehir ışıkları: elektrikli piyano, sekmeli bas, temiz gitar"""
    V = 60 / hiz; O = 4 * V; b = Bant(24 * O, True); A_ = [("D2", "F#4 A4 C#5 E5"), ("C#2", "F4 B4 C#5 G#5"), ("F#2", "E4 A4 C#5 G#5"), ("B1", "D4 F#4 A4 C#5"), ("E2", "D4 G4 B4 F#5"), ("A1", "C#4 G4 B4 E5"), ("D2", "F#4 A4 C#5 E5"), ("D2", "E4 A4 C#5 F#5")]; M = "F#5:1.5 E5:.5 C#5:1 A4:1 | B4:2 G#4:2 | A4:1.5 B4:.5 C#5:1 E5:1 | D5:3 C#5:1 | B4:1.5 D5:.5 F#5:1 E5:1 | C#5:2 B4:1 A4:1 | F#5:2 E5:2 | A5:4"; sw = .06 * V
    for i in range(24):
        kok, ns = A_[i % 8]; n = ns.split(); T = i * O; k = midi(kok)
        for q, s, g in ((0, 1.3, .55), (1.5, .4, .36), (2.5, 1.2, .46)): [b.koy(T + q * V + j * .006 + rg.normal(0, .004), rodes(x, s * V, g + rg.uniform(-.04, .04)), .40) for j, x in enumerate(n)]
        for q, d, s in ((0, 0, .6), (.75, 12, .15), (1.5, 0, .3), (2, 7, .4), (2.75, 12, .15), (3, 10, .3), (3.5, 12, .25)): b.koy(T + q * V, tel(k + 12 * (k < 28) + d, s * V, .8, .55, govde=((70, 1.), (140, .8))), .74)
        if i >= 2:
            for q, g in ((0, 1), (1.75, .5), (2.5, .85)): b.koy(T + q * V, tekme(.75 * g, 56), .74)
            for q in (1, 3): b.koy(T + q * V, tramp(.62, 200, .9), .55, .04)
            for j in range(16): b.koy(T + j * V / 4 + (sw if j % 2 else 0), zil(.030 if j != 14 else .12, 8200, .002), (.17 if j % 4 == 2 else .08), .28)
        if i >= 8:
            for q in (.5, 1.25, 2.25, 3.5): [b.koy(T + q * V + j * .004, celik(midi(x), .09, .5), .20, .5) for j, x in enumerate(n[1:])]
    for r, w in ((8, 1), (16, 1)):
        for t, s, a in oku(M): b.koy((r * 4 + t) * V, topluluk(a, s * V * .95, FLUT, 2, 1.0, .05, .16, sent=3, vib=12, gen=.2, hava=.07), .60); r == 16 and b.koy((r * 4 + t) * V, rodes(midi(a) + 12, s * V, .5), .34)
    return b.bitir(ODA2, .28)
def kuzey(hiz=82):
    """gece yarısı şehir: aksayan davul, sıcak akorlar, tek başına piyano"""
    V = 60 / hiz; O = 4 * V; b = Bant(20 * O, True); A_ = [("D#2", "G3 A#3 D4 F4"), ("G#1", "G3 C4 D#4 G4"), ("C2", "G3 A#3 D#4 F4"), ("A#1", "F3 G#3 D4 G4")]; M = "-:1 A#4:.5 C5:.5 D5:1 F5:1 | D#5:1.5 C5:.5 G4:2 | -:.5 A#4:.5 C5:1 D#5:1.5 D5:.5 | C5:1 A#4:3 | -:1 F5:.5 G5:.5 F5:1 D5:1 | C5:1.5 D#5:.5 G5:2 | F5:1 D#5:1 C5:1 A#4:1 | A#4:4"; sw = .11 * V
    for i in range(20):
        kok, ns = A_[i % 4]; n = ns.split(); T = i * O; k = midi(kok)
        for q, s, g in ((0, 1.8, .52), (2 + .25, 1.4, .40)): [b.koy(T + q * V + j * .012 + rg.normal(0, .008), rodes(x, s * V, g), .46) for j, x in enumerate(n)]
        for q, d, s in ((0, 0, 1.1), (1.5, 0, .4), (2, 7, .7), (3.25, 12, .3)): b.koy(T + q * V + rg.normal(0, .006), tel(k + 12 * (k < 31) + d, s * V, .85, .30, govde=((60, 1.2), (120, .9))), .84)
        if i >= 1:
            for q, g in ((0, 1), (1.5, .55), (2.25, .75)): b.koy(T + q * V + .010, tekme(.8 * g, 54), .84)
            for q in (1, 3): b.koy(T + q * V + .018, tramp(.62, 172, 1.), .60)
            if i % 2: b.koy(T + 3.75 * V, tramp(.22, 172, 1.), .5)
            for j in range(8): b.koy(T + j * V / 2 + (sw if j % 2 else 0), zil(.038, 7200, .003), .19 if j % 2 == 0 else .11, .22)
    for r in (4, 12):
        for t, s, a in oku(M): b.koy((r * 4 + t) * V + rg.normal(.012, .010), piyano(a, s * V * 1.2, .46), .85)
    n = len(b.x); c = suz(rg.standard_normal((n, 2)), 'bandpass', (900, 6500)) * .006; p = np.zeros((n, 2)); ix = rg.integers(0, b.n, 420); p[ix, rg.integers(0, 2, 420)] = rg.uniform(.05, .5, 420); b.x += c + suz(p, 'bandpass', (1200, 7000)) * .20; return b.bitir(ODA2, .26)
def guney(hiz=132):
    """sahil yolu: naylon telli gitar, fırça, sallanan bas"""
    V = 60 / hiz; O = 4 * V; b = Bant(32 * O, True); A_ = [("C3", "E4 A4 B4 D5"), ("C3", "E4 A4 B4 D5"), ("A2", "G4 C5 E5"), ("A2", "G4 C#5 E5"), ("D3", "F4 A4 C5 E5"), ("G2", "F4 A4 B4 E5"), ("E3", "G4 B4 D5"), ("A2", "G4 A#4 C#5")]; M = "E5:3 D5:1 | B4:2 A4:2 | C5:3 E5:1 | G5:2 E5:2 | F5:1.5 E5:.5 C5:2 | A4:1 B4:1 E5:2 | D5:1.5 B4:.5 G4:2 | A4:2 C#5:2"
    rit = (0, 1, 1.5, 2.5, 3.5, 4, 5, 5.5, 6.5, 7)
    for i in range(32):
        kok, ns = A_[(i // 2) % 8] if i < 16 else A_[i % 8]; n = ns.split(); T = i * O; k = midi(kok); y = rit if False else ((0, 1.5, 3) if i % 2 == 0 else (.5, 1.5, 3))
        for q in y: [b.koy(T + q * V + j * .004 + rg.normal(0, .004), tel(midi(x) - 12, (.55 if q != 3 else .9) * V, .46 + rg.uniform(-.05, .05), .30, govde=((105, .9), (210, .9), (420, .5))), .46, -.18) for j, x in enumerate(n)]
        for q, d, s in ((0, 0, 1.3), (1.5, 7, .45), (2, 7, 1.3), (3.5, 0, .45)): b.koy(T + q * V, tel(k - 12 + d - (12 if k + d > 50 else 0), s * V, .8, .22, govde=((60, 1.2), (110, 1.))), .80)
        if i >= 4:
            for j in range(8): b.koy(T + j * V / 2 + rg.normal(0, .003), zil(.040, 5200, .012), .13 if j % 2 == 0 else .20, .35)
            for q in ((0, 1.5, 3) if i % 2 == 0 else (1, 2.5)): b.koy(T + q * V, konga(620, .30, False), .42, .25)
            for q in (0, 2): b.koy(T + q * V, tekme(.42, 58), .50); b.koy(T + (q + 1.75) * V, konga(196, .32), .34, -.3)
            for q in (1, 3): b.koy(T + q * V, tramp(.26, 180, .9, True), .50)
    for r in (8, 16, 24):
        for t, s, a in oku(M): b.koy((r * 4 + t) * V + rg.normal(0, .006), (tel(midi(a), s * V, .72, .42, govde=((120, .7), (240, .8), (480, .5))) if r != 16 else topluluk(a, s * V * .95, FLUT, 2, 1.05, .06, .18, sent=3, vib=13, gen=.2, hava=.09)), .72 if r != 16 else .56, .12) if r != 16 else b.koy((r * 4 + t) * V, topluluk(a, s * V * .95, FLUT, 2, 1.05, .06, .18, sent=3, vib=13, gen=.2, hava=.09), .56)
    return b.bitir(ODA2, .24)
def afrika(hiz=116):
    """liman akşamı: birbirine geçen iki gitar, yürüyen bas, el davulları"""
    V = 60 / hiz; O = 4 * V; b = Bant(24 * O, True); A_ = [("G2", [67, 71, 74]), ("C3", [67, 72, 76]), ("D3", [66, 69, 74]), ("G2", [67, 71, 74])]; g1 = (0, 2, 1, 2, 0, 2, 1, 2, 0, 1, 2, 1, 0, 2, 1, 2); g2 = (2, -1, 1, 0, -1, 2, -1, 1, 2, -1, 0, 1, -1, 2, 1, -1); M = "D5:1 B4:.5 D5:1 G5:1.5 | E5:1 C5:.5 E5:1 G5:1.5 | F#5:1 D5:.5 A4:1 D5:1.5 | B4:1 A4:.5 G4:2.5"
    for i in range(24):
        kok, n = A_[i % 4]; T = i * O; k = midi(kok)
        for j in range(16):
            b.koy(T + j * V / 4 + rg.normal(0, .003), celik(n[g1[j]], V * .22, .52 + .12 * (j % 4 == 0)), .34, -.55)
            if i >= 4 and g2[j] >= 0: b.koy(T + j * V / 4 + rg.normal(0, .003), celik(n[g2[j]] + 12, V * .20, .46), .28, .55)
        for q, d, s in ((0, 0, .45), (.75, 0, .2), (1, 7, .4), (1.75, 9, .2), (2, 12, .45), (2.75, 9, .2), (3, 7, .4), (3.5, 4, .35)): b.koy(T + q * V, tel(k - 12 + d + (12 if k - 12 + d < 31 else 0), s * V, .85, .42, govde=((70, 1.1), (140, .9))), .80)
        if i >= 2:
            for q in range(4): b.koy(T + q * V, tekme(.55, 60), .58)
            for q, f, g, a in ((.5, 260, .5, 1), (.75, 260, .35, 0), (1.5, 196, .55, 1), (2.25, 260, .4, 0), (2.5, 260, .55, 1), (3.25, 196, .4, 1), (3.5, 196, .6, 1), (3.75, 260, .35, 0)): b.koy(T + q * V + rg.normal(0, .003), konga(f, g, bool(a)), .55, .25 if f > 200 else -.2)
            for j in range(16): b.koy(T + j * V / 4, zil(.022, 6400, .006), .17 if j % 4 in (0, 3) else .09, .1)
            for q in (0, .75, 1.5, 2.5, 3): b.koy(T + q * V, konga(1450, .22, False), .30, .4)
    for r in (8, 12, 16, 20):
        for t, s, a in oku(M): b.koy((r * 4 + t) * V, topluluk(a, s * V * .86, TROMP if r >= 16 else TAHTA, 2 if r < 16 else 3, .9, .03, .12, sent=4, vib=7, gen=.25, hava=.01, kayma=12), .40 if r >= 16 else .50); r in (12, 20) and b.koy((r * 4 + t) * V, topluluk(midi(a) - 5 if a[0] in "DG" else midi(a) - 4, s * V * .86, KORNO, 2, .8, .03, .12, sent=4, vib=5, gen=.3, hava=0), .30)
    return b.bitir(ODA2, .24)
def okyanus(hiz=76):
    """gelgit: dalga, geniş yankılı gitar, ağır ped"""
    V = 60 / hiz; O = 4 * V; b = Bant(16 * O, True); A_ = [("E2", "B3 E4 F#4 G#4"), ("A1", "B3 C#4 E4 G#4"), ("C#2", "B3 D#4 E4 G#4"), ("B1", "A3 C#4 E4 F#4")]; M = "G#4:1.5 B4:.5 E5:2 | C#5:3 B4:1 | G#4:1 B4:1 D#5:2 | C#5:4 | E5:1.5 F#5:.5 G#5:2 | E5:2 C#5:2 | B4:1.5 C#5:.5 E5:2 | F#5:4"
    for i in range(16):
        kok, ns = A_[i % 4]; n = ns.split(); T = i * O; k = midi(kok)
        for x in n: b.koy(T - .5, topluluk(x, O * 1.02, YAYLI, 6, 1.0, 1.1, 1.4, vib=5, gen=.95), .22)
        for j in range(8): x = n[(0, 2, 1, 3, 2, 1, 3, 2)[j]]; y = tel(midi(x) + (12 if j % 4 == 3 else 0), V * 1.7, .5, .6, govde=((200, .4), (900, .3))); [b.koy(T + j * V / 2 + d * V * .75, y, .36 * w, p) for d, w, p in ((0, 1, -.2), (1, .42, .6), (2, .20, -.6))]
        for q, s in ((0, 1.9), (2.5, 1.4)): b.koy(T + q * V, tel(k + 12 * (k < 28), s * V, .8, .2, govde=((60, 1.2), (110, .9))), .74)
        if i >= 4: b.koy(T, tekme(.5, 50), .6); b.koy(T + 2 * V, tramp(.30, 160, .8, True), .5); [b.koy(T + j * V / 2, zil(.05, 6000, .015), .10, .3) for j in range(8)]
    for t, s, a in oku(M): [b.koy((r * 4 + t) * V + d * V * .75, tel(midi(a), s * V * 1.1, .72, .55, govde=((200, .5), (800, .4))), .62 * w, p) for r in (4, 8) if not (r == 4 and t >= 16) for d, w, p in ((0, 1, .1), (1, .34, -.6), (2, .16, .6))]
    n = b.n; d = dalga_(b.n / SR); b.x[:n] += d * .050; return b.bitir(SALON, .42)
RAD = {"avrupa": avrupa, "asya": asya, "kuzey": kuzey, "guney": guney, "afrika": afrika, "okyanus": okyanus}
def don(y, hedef): y = suz(y, 'highpass', 36); y = y * db(hedef) / np.sqrt((suz(y, 'highpass', 200, 3) ** 2).mean()); a = np.abs(y); return np.where(a > .55, np.sign(y) * (.55 + .38 * np.tanh((a - .55) / .38)), y)
if __name__ == '__main__':
    kl = sys.argv[1]; ist = sys.argv[2:]; os.makedirs(kl, exist_ok=True); var = lambda a: not ist or a in ist
    if var("mars"):
        for k, y in mars().items(): yaz(kl, k, don(y, {"mars-1": -24, "mars-8": -23, "mars-7": -25}.get(k, -26)), True, 96)
    for a, f in RAD.items():
        if var(a): yaz(kl, "radyo-" + a, don(f(), -21), True, 112)
