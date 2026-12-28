"""Rakiplerin marşları · her rakibin huyu müziğinden anlaşılır. Hepsi burada bestelenir ve bilgisayarda çalınır.
Çalıştır:  python3 arac/muzik/rakip.py <çıktı klasörü> [erteleme unutma dikkat zaman tek belirsiz yedi soniki sinav]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from radyo import *
from besteci import _pi, ustalik, yaz
P = lambda s: s.replace("|", " ")
def cal(ad):
    b = Bant(16, False); ins = lambda s=.008: rg.normal(0, s)
    def pr(l, a, s, v, gir=.04, cik=.22, zarf=(.75, 1, .92, .78), n=4, eg=.60, gen=.5): b_ = topluluk(a, s, l, n, eg, gir, cik, sent=4, vib=5, gen=gen, hava=0, kayma=16, zarf=zarf); return b_ * v
    def ez(T, V, m, l, v, ok=0, dol=.93, **k): [b.koy(T + t * V + ins(), pr(l, midi(a) + ok, s * V * dol, v, **k)) for t, s, a in oku(P(m))]
    def ak(T, sn, l, v, gir=.10, yay=1., pir=.8, koro=0.):
        for x in l.split():
            if pir: b.koy(T + ins(), pr(KORNO, x, sn * .95, v * pir, gir, .4))
            if yay: b.koy(T - .04, topluluk(x, sn, YAYLI if midi(x) < 60 else KEMAN, 8, .66, gir * 1.6, .45, vib=9, gen=.85), v * .85 * yay)
            if koro: b.koy(T - .03, topluluk(x, sn, SES_O, 20, .86, gir * 2, .5, sent=18, vib=7, sacil=.04, gen=.96, hava=.04), v * koro)
    dv = lambda t, g, f=58, v=.62: b.koy(t + ins(.003), davul(f, 1.5, g), v); tr = lambda t, g: b.koy(t + ins(.003), tramp(g), .42, .15); zl = lambda t, g, sn=.05, hz=5200: b.koy(t, zil(sn, hz, .002), g, -.25)
    if ad == "erteleme":   # yorgun bir vals: ezgi her ölçüde geç kalır, son nota neredeyse hiç gelmez
        V = 60 / 92
        for i, (k, l) in enumerate((("G2", "D3 G3 Bb3"), ("D2", "D3 F#3 C4"), ("Eb2", "Eb3 G3 Bb3"), ("D2", "D3 F#3 A3"))):
            b.koy(i * 3 * V, pr(KORNO, k, V * .8, .95, .03, .2, n=5)); dv(i * 3 * V, .6); [(ak((i * 3 + q) * V + .03, V * .45, l, .24, .03, .6), zl((i * 3 + q) * V + .03, .10)) for q in (1, 2)]
        ez(.09, V, "-:1 G3:.5 A3:.5 Bb3:1 | -:1 A3:.5 G3:.5 F#3:1 | -:1 G3:.5 Bb3:.5 D4:1 | -:1 C4:.75 A3:.75 F#3:.5", TAHTA, .95, n=2, eg=.8); ez(.09, V, "-:1 G3:.5 A3:.5 Bb3:1 | -:1 A3:.5 G3:.5 F#3:1 | -:1 G3:.5 Bb3:.5 D4:1 | -:1 C4:.75 A3:.75 F#3:.5", KORNO, .40, -12)
        b.koy(14.3 * V, pr(KORNO, "G2", 1.5, 1., .06, .7, n=5)); b.koy(14.3 * V, pr(TAHTA, "G3", 1.5, .7, .06, .7, n=2)); dv(14.3 * V, .8)
    elif ad == "unutma":   # aynı cümle dört kez başlar, her seferinde bir parçası eksilir
        V = 60 / 80
        for j, m in enumerate(("E5:1 G5:1 F#5:1 B4:1", "E5:1 G5:1 F#5:1 -:1", "E5:1 G5:1 -:2", "E5:1.6 -:2.4")):
            g = 1 - j * .2; ez(j * 4 * V, V, m, FLUT, .66 * g, n=2, eg=1.05, dol=1.); [b.koy(j * 4 * V + t * V, piyano(a, 1.6 * V, .42 * g), .8) for t, s, a in oku(m)]; ak(j * 4 * V, 3.8 * V, ("E3 B3 G4", "C3 G3 E4", "A2 E3 C4", "B2 F#3")[j], .34 * g, .5, 1., .25, .6)
    elif ad == "dikkat":   # parlak ve aceleci bir geçit marşı, tam zirvede yanlış notaya basar
        V = 60 / 126; m1 = "D4:.75 D4:.25 F4:.5 A4:.5 D5:1 A4:1 | Bb4:.5 A4:.5 G4:.5 F4:.5 E4:1 A4:1"; m2 = "D4:.75 D4:.25 F4:.5 A4:.5 D5:1 F5:1 | E5:.5 D5:.5 C#5:.5 Eb5:1.1 -:.4 A4:.5 A4:.5"
        ez(0, V, m1 + " | " + m2 + " | D5:2", TROMP, .80, n=4); ez(0, V, m1 + " | " + m2 + " | D5:2", TROMP, .42, -5, n=3)
        for i, l in enumerate(("D3 A3 F4", "A2 E3 G3 C#4", "D3 A3 F4", "A2 E3 G3 C#4", "D3 A3 D4 F4")):
            for q in range(4 if i < 4 else 1): ak((i * 4 + q) * V, V * (.45 if i < 4 else 2), l if q % 2 else l.split()[0], .34, .03, .5); dv((i * 4 + q) * V, .85 if q % 2 == 0 else .4)
            if i < 4: [tr((i * 4 + q) * V, g) for q, g in ((0, .5), (.5, .35), (.75, .35), (1, .7), (1.5, .4), (2, .5), (2.5, .35), (2.75, .35), (3, .7), (3.25, .4), (3.5, .4), (3.75, .4))]
        b.koy(14.6 * V, carpma(1.2), .20); b.koy(16 * V, carpma(3), .20)
    elif ad == "zaman":   # saat tıkırtısı üstünde koşan yaylılar, gittikçe hızlanır
        t, V = 0., 60 / 116
        for i in range(8):
            l = ("A2 A3", "A2 A3", "F2 A3", "F2 A3", "D3 F3", "D3 F3", "E3 G#3", "E3 B3")[i]; ez(t, V, ("A4:.25 -:.25 A4:.25 C5:.25 B4:.25 A4:.25 G#4:.5", "A4:.25 -:.25 A4:.25 C5:.25 E5:.5 D5:.25 C5:.25")[i % 2], KEMAN, .72, n=8, eg=.62, gen=.8, gir=.015, cik=.10)
            if i > 1: ez(t, V, ("E4:1 C4:1", "D4:1 C4:1", "D4:1 F4:1", "A4:1 F4:1", "G#4:1 B4:1", "E5:2")[i - 2], TROMP, .62)
            [(ak(t + q * V, V * .3, l, .32, .02, .7), dv(t + q * V, .7)) for q in (0, 1)]; [zl(t + q * V / 2, .36 if q % 2 == 0 else .22, .012, 3600) for q in range(4)]; t += 2 * V; V *= .945
        ak(t, .5, "A2 E3 A3 C4", .6, .02, 1.); dv(t, 1.2); b.koy(t, carpma(2.5), .2)
    elif ad == "tek":   # orkestra ne çalarsa çalsın kornolar aynı notada direnir
        V = 60 / 104; ez(0, V, "D4:.75 D4:.25 D4:1 D4:1 D4:1 | D4:.75 D4:.25 D4:1 D4:2 | D4:.75 D4:.25 D4:1 D4:1 D4:1 | D4:3", KORNO, 1.05, n=6)
        for i, l in enumerate(("D3 A3 F4", "Bb2 F3 F4", "G2 D3 G4", "D2 D3 A3 F#4")): ak(i * 4 * V, 3.7 * V, l, .40, .10, 1., .3); dv(i * 4 * V, 1.); dv((i * 4 + 2) * V, .7); [tr((i * 4 + q) * V, .45) for q in (1, 3, 3.5)]
    elif ad == "belirsiz":   # hiçbir akor çözülmez, ezgi soruyla biter
        V = 60 / 66
        for i, l in enumerate(("C3 E3 G#3 D4", "D3 F#3 A#3 E4", "Bb2 E3 G#3 C4", "C3 F#3 A#3 E4")): ak(i * 3 * V, 3.1 * V, l, .34, .9, 1., .35, .7)
        ez(V, V, "G#4:1.5 A#4:.5 -:1 | F#4:1 E4:1.5 -:.5 | D4:1 G#4:1 A#4:1 | F#5:2.4", TAHTA, .62, n=2, eg=.85, gir=.10, cik=.5); [dv(i * 3 * V + .6 * V, .4, 48) for i in range(4)]
    elif ad == "yedi":   # yedi vuruşluk, ağırbaşlı ve parlak
        V = 60 / 112; ez(0, V, "D4:1 F#4:1 A4:1 | D5:1.5 C#5:.5 B4:1 A4:1 | B4:1 A4:1 F#4:1 | G4:1.5 A4:.5 E4:2 | D4:1 F#4:1 A4:1 | D5:1 E5:1 F#5:4", TROMP, .74, n=4); ez(0, V, "D4:1 F#4:1 A4:1 | D5:1.5 C#5:.5 B4:1 A4:1 | B4:1 A4:1 F#4:1 | G4:1.5 A4:.5 E4:2 | D4:1 F#4:1 A4:1 | D5:1 E5:1 F#5:4", KORNO, .62, -12, n=5)
        for t, s, l in ((0, 3, "D3 A3 D4"), (3, 4, "B2 F#3 D4"), (7, 3, "G2 D3 B3"), (10, 4, "A2 E3 C#4"), (14, 3, "D3 A3 D4"), (17, 2, "A2 E3 C#4"), (19, 4, "D2 D3 A3 F#4 A4")): ak(t * V, s * V * .97, l, .38, .06, 1., .4, .5 if t >= 14 else 0); dv(t * V, .95); t < 19 and dv((t + 2) * V, .5)
        b.koy(17 * V, kabar(2 * V), .12); b.koy(19 * V, carpma(4), .24)
    elif ad == "soniki":   # uzun süre yalnız trampet, son iki ölçüde bütün bando birden
        V = 60 / 120; [tr(j * V / 4, .10 + .30 * (j / 40) ** 2 + (.10 if j % 4 == 0 else 0)) for j in range(40)]; ak(0, 9.6 * V, "A2", .30, 2., 1., .2); b.koy(10 * V - 1.8, kabar(1.8), .15)
        ez(10 * V, V, "E4:.5 A4:.5 B4:.5 C5:.5 E5:1 D5:.5 C5:.5 | B4:.5 C5:.5 D5:.5 G#4:.5 A4:3", TROMP, .86, n=5); ez(10 * V, V, "E4:.5 A4:.5 B4:.5 C5:.5 E5:1 D5:.5 C5:.5 | B4:.5 C5:.5 D5:.5 G#4:.5 A4:3", KORNO, .7, -12, n=5)
        for q, l in ((0, "A2 E3 A3 C4"), (2, "F2 C3 A3 C4"), (4, "E2 E3 G#3 B3"), (6, "A2 E3 A3 C4 E4")): ak((10 + q) * V, V * (1.9 if q < 6 else 3), l, .50, .03, 1.); dv((10 + q) * V, 1.2); dv((11 + q) * V, .7)
        b.koy(10 * V, carpma(3), .28); b.koy(16 * V, carpma(3), .24)
    elif ad == "sinav":   # ağır bir koral: önce minör, son akorda açılır
        V = 60 / 76
        for t, s, l in ((0, 2, "C3 G3 Eb4 G4"), (2, 2, "Ab2 Eb3 C4 Ab4"), (4, 2, "F2 F3 C4 Ab4"), (6, 2, "G2 D3 B3 G4"), (8, 4.5, "C2 C3 G3 E4 C5")): ak(t * V, s * V * .98, l, .44, .12, 1., .9, .7); dv(t * V, 1.05, 54, .7); dv((t + 1.5) * V, .45, 54); dv((t + 1.75) * V, .5, 54)
        ez(0, V, "G4:1.5 G4:.5 | Ab4:1.5 G4:.5 | F4:1 Eb4:1 | D4:2 | E4:4.2", KORNO, .7, n=6); b.koy(8 * V - 2., kabar(2.), .10); b.koy(8 * V, carpma(4), .20)
    y = b.bitir(STAT, .34); n = len(y); e = np.abs(y).max(1); son = n - np.argmax(e[::-1] > 2e-3 * e.max()); y = y[:son]; r = min(len(y) // 4, int(.8 * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 2; return y
if __name__ == "__main__":
    kl = sys.argv[1]; os.makedirs(kl, exist_ok=True)
    for ad in sys.argv[2:] or ("erteleme", "unutma", "dikkat", "zaman", "tek", "belirsiz", "yedi", "soniki", "sinav"): yaz(kl, "rakip-" + ad, ustalik(cal(ad), -17), False, 128)
