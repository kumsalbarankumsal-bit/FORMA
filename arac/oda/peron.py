"""PERON · mola yeri: gece peronu, bekleyen tren, istasyon saati, kalkış tabelası. python peron.py <iş> <çıktı.exr|json> [en] [örnek]
   iş: lamba (sundurma lambaları, bekleme salonu) · vagon (bekleyen trenin içi) · gok (gökten gelen beyaz ışık) · isaret (kalkış lambası) · hepsi (bakmak için) · maske (R yol boyu, G 1/uzaklık) · veri (json)
   Ray sola kıvrılır: bekleyen dört vagon da perondan görünür. Gök saydam bırakılır; göğü, buharı, karı, akrebi ve yazıları uygulama canlı çizer (src/dunya/sahne/peron.js)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import mekan as MK
from mekan import goz, nk
G = {k: [] for k in ("lamba", "vagon", "gok", "isaret")}; PAR = {k: [] for k in G}
def isik(g, *o): G[g] += list(o); return o[0]
def parla(ad, renk, guc, g): m = isiyan(ad, renk, guc); PAR[g].append((m, guc)); return m
R_, S0, XC = 78., 7., 3.62           # rayın yarıçapı, kıvrımın başladığı yer, trenin ekseni (kameraya göre sağda)
KEN, CEP = -1.78, -10.6              # peronun kenarı ve istasyon cephesi (trenin eksenine göre)
VB, VA = 14.4, .5                    # vagon boyu, vagon arası
V0 = -8.3                            # ilk vagonun arkası
def eg(s, x=0., z=0.):
    """yol boyunca s, eksenden x (sağ +), peron yüzünden z → dünya konumu"""
    t = max(0., s - S0) / R_; return (XC + x, s, z) if s <= S0 else (XC - R_ + (R_ + x) * math.cos(t), S0 + (R_ + x) * math.sin(t), z)
def yon(s): return max(0., s - S0) / R_
def serit(ad, prof, s0, s1, mal, ds=.6, uvk=1., yum=False, kapali=False):
    """kesiti (x, z) ray boyunca süpürür; UV: (kesit boyu, yol) metre"""
    n = max(2, int((s1 - s0) / ds) + 1); m = len(prof); v, uv, f = [], [], []; L = [0.]
    for a, b in zip(prof, prof[1:]): L.append(L[-1] + math.dist(a, b))
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1)
        for j, (x, z) in enumerate(prof): v.append(eg(s, x, z)); uv.append((L[j] * uvk, s * uvk))
    for i in range(n - 1):
        for j in range(m - 1 + (1 if kapali else 0)): a, b = i * m + j, i * m + (j + 1) % m; f.append((a, b, b + m, a + m))
    return nesne(ad, v, f, mal, yum, uv)
def koy(o, s, x=0., z=0., don=0.):
    """nesneyi yola göre yerleştirir: yerel X yolun gerisine, yerel Y trene (sağa) bakar"""
    o.location = eg(s, x, z); o.rotation_euler = (0, 0, yon(s) - math.pi / 2 + don); return o
def toplu(ad, parcalar):
    """parçaları bir boşluğa bağlar"""
    e = bos(ad, (0, 0, 0)); [bag(p, e) for p in parcalar]; return e
def kopyala(e, ad):
    y = bos(ad, (0, 0, 0))
    for o in e.children_recursive:
        if o.parent is not e: continue
        c = o.copy(); c.parent = y; C.scene.collection.objects.link(c)
        for g in G:
            if o in G[g]: G[g].append(c)
    return y
# ── malzemeler ──
def malzeme():
    global lac, krem, pir, dem, sun, tahta, cam, siy, tugla, tas, kap, deriK, ceviz, zem, kenar, sari, cakil, catm, emaye, ray, kagitk
    lac = boya("lac", (.017, .038, .066), .20, .06, 26, .03, (.06, .06, .06), .85); krem = boya("kremv", (.58, .49, .35), .28, .08, 30, .04, (.25, .2, .15), .6); pir = metal("pir", (.72, .48, .19), .24, .5, .2, 60); dem = boya("dem", (.045, .040, .035), .55, .2, 30); sun = boya("sun", (.030, .078, .062), .36, .2, 18, .10, (.10, .09, .07), .45); siy = boya("siy", (.010, .010, .011), .42, .1, 60); catm = boya("catm", (.055, .058, .062), .62, .35, 9, .1, (.12, .11, .10)); emaye = boya("emaye", (.012, .034, .060), .22, .03, 20, .06, (.2, .2, .2), .8)
    tahta = ahsap("tahta", (.050, .034, .022), (.150, .110, .072), (.235, .180, .120), tahta=.16); ceviz = ahsap("cevizv", (.030, .014, .007), (.115, .056, .026), (.215, .120, .060), tahta=6.); deriK = deri("derikv", (.150, .036, .020), .42); cam = camduz("camv"); kagitk = kagit("kagitk")
    m = M("zem"); u = m.kor((1, 1, 1), "UV"); br = m.n("TexBrick"); m.l(u, br.inputs[0]); br.offset = 0.; br.inputs["Scale"].default_value = 1.; br.inputs["Brick Width"].default_value = .60; br.inputs["Row Height"].default_value = .60; br.inputs["Mortar Size"].default_value = .006; br.inputs["Mortar Smooth"].default_value = .4; br.inputs["Color1"].default_value = (.105, .098, .090, 1); br.inputs["Color2"].default_value = (.070, .066, .062, 1); br.inputs["Mortar"].default_value = (.018, .017, .016, 1)
    g = m.gur(u, .55, 7, .62, .4); g2 = m.gur(u, 9., 8, .7); isl = m.ramp(g, (.44, 0.), (.60, 1.)); r = m.kar(.7, br.outputs[0], m.ramp(g2, (.3, .62), (.7, 1.25)), "MULTIPLY"); r = m.kar(m.mat("MULTIPLY", isl, .55), r, (.030, .029, .028)); zem = m.set(renk=r, puruz=m.kar(isl, m.ramp(g2, (.3, .24), (.72, .46)), .045), normal=m.kab(g2, .10, .004, m.kab(br.outputs[1], -.5, .004)), yansi=.6)
    kenar = boya("kenar", (.36, .34, .30), .7, .5, 7, .25, (.16, .15, .14)); sari = boya("sari", (.52, .36, .055), .5, .3, 12, .30, (.10, .09, .08)); m = M("cakil"); u = m.kor((1, 1, 1)); vo = m.vor(u, 16.); cakil = m.set(renk=m.ramp(vo, (.0, (.055, .050, .046)), (.7, (.016, .015, .014))), puruz=.95, normal=m.kab(vo, .9, .03)); ray = metal("ray", (.42, .40, .38), .25)
    m = M("tuglap"); u = m.kor((1, 1, 1), "UV", (0, 0, math.pi / 2)); br = m.n("TexBrick"); m.l(u, br.inputs[0]); br.inputs["Scale"].default_value = 1.; br.inputs["Brick Width"].default_value = .24; br.inputs["Row Height"].default_value = .075; br.inputs["Mortar Size"].default_value = .006; br.inputs["Color1"].default_value = (.235, .078, .046, 1); br.inputs["Color2"].default_value = (.145, .050, .032, 1); br.inputs["Mortar"].default_value = (.17, .14, .11, 1); g = m.gur(m.kor((1, 1, 1)), 1.3, 7, .7); tugla = m.set(renk=m.kar(.7, br.outputs[0], m.ramp(g, (.3, .55), (.7, 1.3)), "MULTIPLY"), puruz=.86, normal=m.kab(br.outputs[1], -.6, .008)); tas = boya("tasp", (.34, .31, .27), .85, .7, 5, .25, (.17, .16, .14)); kap = boya("kapp", (.040, .100, .080), .36, .15, 14, .08, (.10, .10, .09), .4)
# ── peron, sundurma, cephe ──
def peron():
    serit("zemin", [(CEP - .1, 0), (KEN - .62, 0)], -3, 92, zem); serit("saris", [(KEN - .62, .001), (KEN - .40, .001)], -3, 92, sari); serit("zeminb", [(KEN - .40, 0), (KEN - .30, 0)], -3, 92, zem); serit("kenar", [(KEN - .30, .004), (KEN - .02, .004), (KEN, -.02), (KEN, -.16), (KEN - .10, -.20), (KEN - .10, -1.25)], -3, 92, kenar)
    for i in range(96): s = -2.5 + i; koy(kutu("kd%d" % i, (.010, .30, .012), (0, 0, 0), siy, 0), s, KEN - .155, .0)
    serit("yatak", [(KEN - .2, -1.22), (12., -1.22)], -4, 100, cakil, 1.5); [serit("ray%d" % q, [(q * .75 - .035, -1.05), (q * .75 + .035, -1.05), (q * .75 + .035, -1.2)], -4, 100, ray) for q in (-1, 1)]; [serit("rayk%d" % q, [(5.2 + q * .75 - .035, -1.05), (5.2 + q * .75 + .035, -1.05), (5.2 + q * .75 + .035, -1.2)], -4, 100, ray) for q in (-1, 1)]
    # sundurma: tahta tavan, kirişler, dökme demir direkler, saçak
    KS = KEN - .55; serit("tavan", [(CEP, 4.02), (KS, 3.86)], -3, 74, tahta); serit("cati", [(CEP, 4.16), (KS + .10, 4.00), (KS + .10, 3.86)], -3, 74, catm)
    for x, z, h in ((KS, 3.80, .22), (-6.2, 3.86, .20), (CEP + .15, 3.94, .16)): serit("kir%.1f" % x, [(x - .06, z + .06), (x - .06, z - h), (x + .06, z - h), (x + .06, z + .06)], -3, 74, sun)
    for i in range(39): s = -2.5 + i * 2.; x0, x1 = CEP + .1, KS - .05; o = kutu("mer%d" % i, (.07, x1 - x0, .13), (0, 0, 0), sun, .006); koy(o, s, (x0 + x1) / 2, 3.86); o.rotation_euler = (math.radians(1.13), 0, yon(s) - math.pi / 2)
    v, f = [], []
    for i in range(int(76 / .16)):
        s = -2.6 + i * .16; h = .19 + .085 * (i % 2); P = [(s, 0), (s + .150, 0), (s + .150, -h), (s + .075, -h - .055), (s, -h)]; n = len(v)
        for dx in (.075, .100): v += [eg(a, KS + dx, 3.80 + b) for a, b in P]
        f += [tuple(range(n, n + 5)), tuple(range(n + 9, n + 4, -1))] + [(n + a, n + (a + 1) % 5, n + 5 + (a + 1) % 5, n + 5 + a) for a in range(5)]
    nesne("sacak", v, f, sun, False); serit("sacakust", [(KS + .11, 3.84), (KS + .11, 3.74), (KS + .06, 3.74)], -3, 74, sun)
    dg = torna("direk", yumusak([(.27, 0), (.27, .10), (.18, .22), (.135, .48), (.155, .54), (.115, .62), (.088, 2.95), (.13, 3.05), (.10, 3.12), (.17, 3.32), (.17, 3.40)], 3), sun, n=32)
    kol = [boru("dk%d%d" % (a, b), [(a * .02, b * .02, 2.98), (a * .42, b * .42, 3.22), (a * .88, b * .88, 3.70)], .032, sun) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [boru("dh%d%d" % (a, b), [(a * (.30 + .14 * math.cos(q)), b * (.30 + .14 * math.cos(q)), 3.42 + .14 * math.sin(q)) for q in [i * 6.283 / 14 for i in range(14)]], .013, sun, True) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    d = toplu("direkt", [dg] + kol + [kutu("dks", (.42, .42, .10), (0, 0, 3.62), sun, .02)])
    for i in range(12): koy(d if i == 0 else kopyala(d, "direkt%d" % i), 3.9 + i * 6., -6.2)
    # lambalar: sundurmanın ortasında, altı metrede bir
    bz = 3.02; ml = parla("ampulm", (1., .72, .42), 34., "lamba"); ic = boya("lambic", (.62, .60, .54), .35, .05, 40, 0, vernik=.6); L = [boru("lz", [(0, 0, 3.9), (0, 0, bz + .30)], .012, dem), torna("ls", yumusak([(.03, .34), (.05, .30), (.07, .20), (.20, .10), (.27, .0)], 3), sun, (0, 0, bz), n=48), torna("lsi", yumusak([(.262, .0), (.19, .092), (.06, .19)], 3), ic, (0, 0, bz - .003), n=48), torna("la", [(.0001, -.075), (.045, -.065), (.072, -.03), (.066, .02), (.035, .07), (.03, .12)], ml, (0, 0, bz + .02), n=28)]; e = toplu("lamba", L)
    for i in range(12):
        s = 1.6 + i * 6.; koy(e if i == 0 else kopyala(e, "lamba%d" % i), s, -4.15); l = alan("lmi%d" % i, eg(s, -4.15, bz - .07), eg(s, -4.15, 0), .16, .16, 62., kelvin(2750)); l.visible_camera = False; l.visible_glossy = False; isik("lamba", l)
def cephe():
    serit("duvar", [(CEP, 0), (CEP, 4.3)], -4, 76, tugla, .8); serit("subas", [(CEP + .06, .0), (CEP + .06, .52), (CEP, .58)], -4, 76, tas)
    A = parla("salon", (1., .60, .28), 2.3, "lamba"); A2 = parla("salon2", (1., .66, .36), 1.5, "lamba")
    def kem(ad, w, z0, h, m, y):
        r = w / 2; K = 22; v = [(-r, y, z0), (r, y, z0)] + [(r * math.cos(math.pi * i / K), y, z0 + h + r * math.sin(math.pi * i / K)) for i in range(K + 1)]; return nesne(ad, v, [tuple(range(len(v)))], m, False)
    r = .80; pen = [kem("p0", 2.0, .92, 1.62, tas, .03), kem("p1", 1.6, 1.0, 1.60, A, .045)] + [kutu("pc%.2f" % x, (.05, .05, 2.4 - abs(x) * .55), (x, .075, 2.2 - abs(x) * .27), kap, .005) for x in (-.40, 0, .40)] + [kutu("pd%.1f" % z, (1.6, .05, .05), (0, .075, z), kap, .005) for z in (1.55, 2.1, 2.6)] + [boru("pk", [(r * math.cos(a), .075, 2.60 + r * math.sin(a)) for a in [math.pi * j / 22 for j in range(23)]], .045, kap), kutu("ps", (2.15, .26, .10), (0, .10, .95), tas, .02)] + [kutu("pp%d" % q, (.06, .06, 1.6), (q * .80, .075, 1.8), kap, .005) for q in (-1, 1)]
    P = toplu("pencerep", pen); kp = [kutu("k0", (2.5, .10, 3.1), (0, .05, 1.55), tas, .02), kutu("k1", (2.1, .08, 2.85), (0, .09, 1.42), kap, .02)] + [kutu("kw%.1f" % x, (.72, .03, 1.55), (x, .135, 1.85), A2, .01) for x in (-.50, .50)] + [kutu("ky%.2f" % x, (.035, .04, 1.55), (x, .15, 1.85), kap, 0) for x in (-.74, -.26, .26, .74)] + [kutu("kh%.1f%.1f" % (x, z), (.72, .04, .035), (x, .15, z), kap, 0) for x in (-.5, .5) for z in (1.6, 2.15)] + [boru("kt%d" % q, [(q * .07, .16, 1.0), (q * .07, .20, 1.05), (q * .07, .20, 1.35), (q * .07, .16, 1.40)], .012, pir) for q in (-1, 1)]; Kp = toplu("kapip", kp); ap = [boru("a0", [(0, .02, 2.95), (0, .20, 3.10), (0, .32, 2.98)], .018, dem), torna("a1", yumusak([(.03, .12), (.06, .08), (.15, 0)], 3), kap, (0, .32, 2.82), n=32), torna("a2", [(.0001, -.03), (.035, -.01), (.03, .03), (.0001, .05)], parla("aplikm", (1., .70, .38), 30., "lamba"), (0, .32, 2.86), n=20)]; Ap = toplu("aplikp", ap)
    n = [0, 0, 0]
    for i in range(25):
        s = -.6 + i * 3.05; tur = 1 if i in (3, 9, 15) else 0; e = (P, Kp)[tur]; koy(e if n[tur] == 0 else kopyala(e, "cg%d" % i), s, CEP); n[tur] += 1
        if i % 2 == 0 and i < 18: q = s + 1.52; koy(Ap if n[2] == 0 else kopyala(Ap, "ap%d" % i), q, CEP); n[2] += 1; l = alan("api%d" % i, eg(q, CEP + .34, 2.80), eg(q, CEP + .2, .5), .1, .1, 16., kelvin(2600)); l.visible_camera = False; isik("lamba", l)
# ── tren ──
def perdem(ad, yn, x, mal):
    n, m = 26, 10; v = []; f = []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1): u = i / n; en = .30 - .14 * math.exp(-((t - .62) / .2) ** 2); v.append((x + yn * (u * en), -1.30 + .018 * math.sin(u * 30) * (1 - .4 * t), 1.84 - t * .92))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1))
    return nesne(ad, v, f, mal)
def vagon(ad, acik=False):
    """yerel X boyunca; peron tarafı -Y. Taban z = .10. acik: önde (yerel -X ucunda) kapısı açık"""
    H, o = VB / 2, []; Y = -1.45; kx = H - 1.05; pw, z0, z1 = 1.30, .92, 1.80; n = 6; xs = [-H + 2.95 + i * (VB - 5.9) / (n - 1) for i in range(n)]
    def duv(x0, x1, a, b, mal, y=Y, kal=.06): return kutu("%sw%.2f_%.2f" % (ad, x0, a), (x1 - x0, kal, b - a), ((x0 + x1) / 2, y + kal / 2, (a + b) / 2), mal, 0)
    kh = .46; dz1 = 2.12; ic0, ic1 = -kx + kh, kx - kh     # kapı yarı eni, kapı üstü, iki kapı arası
    for a, b, mal in ((.02, .80, lac), (.80, z0, krem), (z1, 1.93, krem), (1.93, 2.42, lac)): o.append(duv(ic0, ic1, a, b, mal))
    kn = [ic0] + [q for x in xs for q in (x - pw / 2, x + pw / 2)] + [ic1]; o += [duv(kn[i], kn[i + 1], z0, z1, krem) for i in range(0, len(kn), 2)]
    for q in (-1, 1):
        a, b = sorted((q * (kx + kh), q * H)); o += [duv(a, b, .02, 2.42, lac), duv(*sorted((q * (kx - kh), q * (kx + kh))), dz1, 2.42, lac)]
        if acik and q < 0: continue
        o += [kutu(ad + "kp%d" % q, (2 * kh - .03, .05, dz1 - .12), (q * kx, Y + .055, (dz1 + .12) / 2), lac, .012), kutu(ad + "kw%d" % q, (.50, .03, .74), (q * kx, Y + .028, 1.52), parla(ad + "kwm%d" % q, (1., .64, .32), 1.5, "vagon"), .03), boru(ad + "kwc%d" % q, [(q * kx + a * .27, Y + .015, 1.52 + b * .39) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .012, pir, True), boru(ad + "kk%d" % q, [(q * kx + .34, Y + .02, .98), (q * kx + .34, Y - .03, 1.0), (q * kx + .34, Y - .03, 1.12), (q * kx + .34, Y + .02, 1.14)], .010, pir)]
        o[-2].data.splines[0].order_u = 2
    o += [kutu(ad + "cz%.2f" % z, (VB, .012, .022), (0, Y - .004, z), pir, .003) for z in (.80, 1.93)] if not acik else [kutu(ad + "cz%.2f%d" % (z, i), (b - a, .012, .022), ((a + b) / 2, Y - .004, z), pir, .003) for z in (.80, 1.93) for i, (a, b) in enumerate(((-H, -kx - kh), (-kx + kh, H)))]
    # tavan: kavisli çatı, oluk, havalandırma
    K = 20; pr = [(1.47 * math.cos(math.pi - math.pi * i / K), 2.42 + .56 * math.sin(math.pi * i / K) ** .8) for i in range(K + 1)]; v = [(x, y, z) for x in (-H, H) for y, z in pr]; m = K + 1; o.append(nesne(ad + "cati", v, [(i, i + 1, m + i + 1, m + i) for i in range(K)] + [tuple(range(m))[::-1], tuple(range(m, 2 * m))], catm)); o.append(kutu(ad + "oluk", (VB, .05, .05), (0, Y - .01, 2.42), catm, .01)); o += [silindir(ad + "hv%d" % i, .15, .12, catm, (x, 0, 2.95), pah=.03, n=24) for i, x in enumerate((-5, -2.5, 0, 2.5, 5))]
    # gövdenin öbür yüzü, taban, etek, uçlar
    o += [kutu(ad + "arka", (VB, .06, 2.4), (0, 1.42, 1.22), lac, 0), kutu(ad + "tab", (VB, 2.84, .10), (0, 0, .05), siy, 0), kutu(ad + "etek", (VB - .3, 2.5, .55), (0, 0, -.28), siy, .02), kutu(ad + "tavi", (VB - .1, 2.8, .04), (0, 0, 2.36), krem, 0)] + [kutu(ad + "uc%d" % q, (.05, 2.8, 2.36), (q * (H - .025), 0, 1.2), siy, 0) for q in (-1, 1)] + [kutu(ad + "bas%d" % q, (1.1, .32, .035), (q * kx, Y - .15, -.10), dem, .006) for q in (-1, 1)]
    for x in (-H + 2.6, H - 2.6): o += [silindir(ad + "tk%.1f%d" % (x, d), .44, .12, ray, (x + d * 1.15, -.98, -.62), (math.pi / 2, 0, 0), .02, 36) for d in (-1, 1)]
    # içerisi: ara duvarlar, koltuklar, masa lambaları, perdeler
    o += [kutu(ad + "icd", (VB - 2.6, .04, 2.2), (0, .55, 1.2), ceviz, 0), kutu(ad + "ich", (VB - 2.6, 2., .02), (0, -.45, .11), deriK, 0)]; per = boya("perdev", (.012, .080, .074), .85, .3, 60); bas = parla("abajur", (1., .52, .20), 5.2, "vagon")
    for i, x in enumerate(xs):
        c = nesne("%scam%d" % (ad, i), [(x - pw / 2, Y + .02, z0), (x + pw / 2, Y + .02, z0), (x + pw / 2, Y + .02, z1), (x - pw / 2, Y + .02, z1)], [(0, 1, 2, 3)], cam, False); o.append(c)
        ce = boru("%sce%d" % (ad, i), [(x + a * pw / 2, Y + .004, (z0 + z1) / 2 + b * (z1 - z0) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .020, pir, True); ce.data.splines[0].order_u = 2; o.append(ce); o.append(kutu("%sar%d" % (ad, i), (pw, .02, .022), (x, Y + .012, 1.56), pir, .003))
        o += [perdem("%sp%d%d" % (ad, i, q), -q, x + q * pw / 2, per) for q in (-1, 1)]; o.append(kutu("%sms%d" % (ad, i), (.50, .55, .03), (x, -1.08, .90), ceviz, .006))
        for q in (-1, 1): o += [kutu("%skt%d%d" % (ad, i, q), (.16, 1.3, 1.05), (x + q * .74, -.62, 1.02), deriK, .06), kutu("%skb%d%d" % (ad, i, q), (.13, .9, .30), (x + q * .73, -.62, 1.66), krem, .04)]
        o += [torna("%sab%d" % (ad, i), yumusak([(.035, .215), (.055, .20), (.095, .06)], 2), bas, (x + .02, -1.10, .915 + .07), n=30), torna("%saa%d" % (ad, i), [(.05, 0), (.05, .012), (.010, .02), (.010, .16)], pir, (x + .02, -1.10, .915), n=20)]
        l = alan("%sli%d" % (ad, i), (x, -.55, 2.28), (x, -1.0, .6), .7, .7, 15., kelvin(2650)); l.visible_camera = False; l.visible_glossy = False; isik("vagon", l); o.append(l); l = alan("%sla%d" % (ad, i), (x + .02, -1.10, 1.24), (x + .02, -1.4, .4), .09, .09, 3.4, kelvin(2500), "POINT"); l.visible_camera = False; l.visible_glossy = False; isik("vagon", l); o.append(l)
    if acik:   # açık kapı: aralık, iç kapı, tutamaklar, basamak, küçük lale lamba
        x = -kx; o += [kutu("ak0", (.04, 1.2, 2.3), (x - kh - .02, -.85, 1.2), ceviz, 0), kutu("ak1", (.04, 1.2, 2.3), (x + kh + .02, -.85, 1.2), ceviz, 0), kutu("ak2", (1.0, .04, 2.3), (x, -.05, 1.2), ceviz, 0), kutu("ak3", (1.0, 1.4, .02), (x, -.75, .112), boya("pasp", (.10, .030, .022), .9, .4, 200), 0), kutu("akl", (.055, .62, 1.95), (x - kh + .05, -1.02, 1.12), lac, .010), kutu("aklc", (.02, .34, .70), (x - kh + .085, -1.02, 1.52), krem, .01)]
        o += [kutu("ice", (.62, .03, 1.90), (x, -.09, 1.08), krem, .01), kutu("icw", (.42, .02, .86), (x, -.108, 1.46), parla("icwm", (1., .62, .30), 1.5, "vagon"), .01)] + [boru("tu%d" % q, [(x + q * (kh + .09), Y + .01, .62), (x + q * (kh + .09), Y - .055, .66), (x + q * (kh + .09), Y - .055, 1.72), (x + q * (kh + .09), Y + .01, 1.76)], .016, pir) for q in (-1, 1)] + [kutu("esik", (.96, .16, .03), (x, Y + .02, .115), pir, .006), kutu("cerk", (1.02, .02, .05), (x, Y - .005, dz1 + .02), pir, .004)] + [kutu("cery%d" % q, (.05, .02, 2.0), (x + q * (kh + .02), Y - .005, 1.12), pir, .004) for q in (-1, 1)]
        o += [torna("lale", yumusak([(.02, .10), (.05, .07), (.075, 0)], 3), parla("lalem", (1., .62, .32), 9., "vagon"), (x, -.55, 2.20), n=32)]; l = alan("kapii", (x, -.62, 2.18), (x, -1.9, 0), .20, .20, 34., kelvin(2650)); l.visible_camera = False; l.visible_glossy = False; isik("vagon", l); o.append(l); l = alan("kapii2", (x + .1, -.35, 1.9), (x, -2.6, .1), .5, .5, 30., kelvin(2600)); l.visible_camera = False; l.visible_glossy = False; isik("vagon", l); o.append(l)
        # kapının yanındaki emaye levha (yazısı canlı)
        o += [kutu("kl", (.50, .014, .30), (LEV[0], Y - .010, LEV[2]), emaye, .006), kutu("klc", (.53, .010, .33), (LEV[0], Y - .006, LEV[2]), pir, .004)]
    return toplu(ad, o)
LEV = (-VB / 2 + 1.05 + .46 + .42, -1.45, 1.36)
def lok(ad="lok"):
    H = 7.2; pr = [(-H, .0), (H - .2, .0), (H, .45), (H, 1.05), (H - 1.1, 2.35), (H - 1.9, 2.72), (-H + .1, 2.72), (-H, 2.55)]; v = [(x, y, z) for y in (-1.45, 1.45) for x, z in pr]; n = len(pr); b = nesne(ad + "g", v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], lac, False); q = b.modifiers.new("b", "BEVEL"); q.width = .10; q.segments = 4
    return toplu(ad, [b, kutu(ad + "s", (2 * H - .1, 2.93, .30), (-.05, 0, .92), krem, .01), kutu(ad + "p", (.95, 2.94, .62), (H - 2.5, 0, 1.95), parla("lokp", (1., .66, .36), 1.2, "vagon"), .03), kutu(ad + "a", (2 * H - .8, 2.4, .7), (0, 0, -.35), siy, .02)] + [kutu(ad + "i%d" % i, (1.0, .03, .8), (-H + 1.2 + i * 1.5, -1.465, 1.85), siy, .01) for i in range(5)])
def tren():
    a = vagon("va", True); koy(a, V0 + VB / 2, 0, 0); b = vagon("vb")
    for i in range(1, 4): s = V0 + VB / 2 + i * (VB + VA); koy(b if i == 1 else kopyala(b, "vb%d" % i), s)
    for i in range(1, 5): s = V0 + i * (VB + VA) - VA / 2; koy(kutu("koruk%d" % i, (VA + .1, 1.5, 2.1), (0, 0, 0), siy, .03), s, 0, 1.2)
    e = lok(); koy(e, V0 + 4 * (VB + VA) + 7.2); e.rotation_euler.z += math.pi; e.scale.y = -1
# ── peronun eşyaları ──
SAAT, SAP = (-.62, 5.15, 2.86), .43
TAB = (-3.02, 7.35, 2.78, 2.72, 1.12)       # x, y, z, en, boy
TBL = (-1.28, 12.6, 2.98, 2.05, .46)
LAM = (.14, 5.10, 2.62)
def bakan(e, yer):
    """yüzünü kameraya doğru çevirir (yalnız yatayda, yarı yarıya)"""
    e.location = yer; e.rotation_euler = (0, 0, math.atan2(yer[0], yer[1]) * -.55); return e
def esyalar():
    kd = boya("kadran", (.80, .77, .68), .35, .03, 40, 0, vernik=.5); kdm = M("kadranm").set(renk=(.80, .77, .68), puruz=.35, isik=(1., .90, .72), isikg=.55); PAR["lamba"].append((kdm, .55)); r = SAP
    p = [silindir("sg", r + .055, .20, dem, (0, .10, 0), (math.pi / 2, 0, 0), .03, 80), silindir("sk", r, .03, kdm, (0, -.095, 0), (math.pi / 2, 0, 0), .003, 80), torna("sc", yumusak([(r + .004, .0), (r + .030, .010), (r + .050, .0)], 2), pir, (0, -.100, 0), (math.pi / 2, 0, 0), 80)] + [kutu("sr%d" % i, ((.012, .034)[i % 5 == 0], .006, (.035, .085)[i % 5 == 0]), ((r - (.045, .068)[i % 5 == 0]) * math.sin(a), -.128, (r - (.045, .068)[i % 5 == 0]) * math.cos(a)), siy, 0, (0, a, 0)) for i in range(60) for a in (i * math.pi / 30,)] + [boru("sz%d" % q, [(q * .20, 0, r + .02), (q * .20, 0, 3.86 - SAAT[2])], .016, dem) for q in (-1, 1)] + [kutu("szu", (.62, .10, .07), (0, 0, 3.80 - SAAT[2]), sun, .01)]
    bakan(toplu("saat", p), SAAT)
    # kalkış lambası: saatin sağında küçük kutu, iki mercek (ışığı canlı)
    m1, m2 = boya("mercekk", (.10, .012, .010), .10, .02, 40, 0, vernik=.9), boya("merceky", (.008, .060, .028), .10, .02, 40, 0, vernik=.9); p = [kutu("ig", (.20, .14, .40), (0, 0, 0), dem, .02), boru("iz", [(0, 0, .20), (0, 0, 3.86 - LAM[2])], .013, dem)] + [torna("im%d" % i, yumusak([(.0001, .022), (.040, .016), (.062, 0)], 3), m, (0, -.072, z), (math.pi / 2, 0, 0), 40) for i, (m, z) in enumerate(((m1, .09), (m2, -.09)))] + [torna("is%d" % i, [(.066, .0), (.070, .055), (.074, .055), (.074, .0)], dem, (0, -.070, z), (math.pi / 2, 0, 0), 40) for i, z in enumerate((.09, -.09))]
    bakan(toplu("isaret", p), LAM); l = alan("isarl", (LAM[0] + .02, LAM[1] - .16, LAM[2] - .09), (LAM[0] - .1, LAM[1] - 2.2, .2), .10, .10, 60., (1, 1, 1)); l.visible_camera = False; l.visible_glossy = True; isik("isaret", l)
    # kalkış tabelası (yaprakları canlı): çerçeve, siperlik, askılar
    x, y, z, en, boy = TAB; p = [kutu("tg", (en + .16, .24, boy + .16), (0, .13, 0), dem, .02), kutu("ty", (en, .02, boy), (0, 0, 0), siy, .002), kutu("tu", (en + .24, .34, .05), (0, .06, boy / 2 + .11), sun, .012)] + [kutu("tk%d" % i, (w, .05, h), (a, -.012, b), pir, .004) for i, (w, h, a, b) in enumerate(((en + .05, .022, 0, boy / 2 + .012), (en + .05, .022, 0, -boy / 2 - .012), (.022, boy + .05, en / 2 + .012, 0), (.022, boy + .05, -en / 2 - .012, 0)))] + [boru("ta%d" % q, [(q * en * .36, .10, boy / 2 + .1), (q * en * .36, .10, 3.95 - z)], .018, dem) for q in (-1, 1)]
    bakan(toplu("tabela", p), (x, y, z)); x, y, z, en, boy = TBL; p = [kutu("ng", (en, .06, boy), (0, 0, 0), emaye, .012), kutu("nc", (en + .07, .05, boy + .07), (0, .012, 0), krem, .012)] + [boru("na%d" % q, [(q * en * .40, .01, boy / 2), (q * en * .40, .01, 3.95 - z)], .012, dem) for q in (-1, 1)]; bakan(toplu("adlevha", p), (x, y, z))
    # bank: üstünde deri çanta, ince belli çay
    B = [kutu("bo%d" % i, (2.0, .085, .04), (0, -.21 + i * .105, .46), tahta, .01) for i in range(5)] + [kutu("bs%d" % i, (2.0, .035, .085), (0, .27 + i * .018, .62 + i * .115), tahta, .01) for i in range(4)] + [boru("ba%d" % q, [(q * .82, -.24, 0), (q * .82, -.22, .42), (q * .82, .20, .44), (q * .82, .26, .55), (q * .82, .36, 1.02)], .024, dem) for q in (-1, 1)] + [boru("bk%d" % q, [(q * .82, .30, 0), (q * .82, .22, .24), (q * .82, .20, .44)], .022, dem) for q in (-1, 1)]
    dc = deri("cantad", (.135, .058, .022), .42); B += [kutu("ca", (.46, .16, .32), (.52, .02, .645), dc, .035), kutu("cak", (.475, .175, .17), (.52, .016, .735), deri("cantad2", (.105, .042, .016), .42), .03), boru("cas", [(.36, .02, .80), (.40, .02, .90), (.64, .02, .90), (.68, .02, .80)], .012, dc)] + [kutu("cat%d" % q, (.035, .012, .05), (.52 + q * .13, -.075, .665), pir, .004) for q in (-1, 1)]
    ck = [(.0001, .010), (.019, .0105), (.0225, .014), (.0215, .030), (.0185, .050), (.0190, .062), (.0235, .080), (.0285, .096)]; T = (-.36, -.06, .482); B += [torna("tb", yumusak([(.0001, .004), (.044, .007), (.057, .013), (.044, .0095), (.0001, .0062)], 2), boya("porselenp", (.72, .70, .66), .12, .01, 20, 0, vernik=.8), T, n=48), torna("cb", yumusak(ck, 4) + [(q - .0014, w) for q, w in reversed(yumusak(ck, 4)) if w > .012], camsi("bardakp", (1, 1, 1), 0., 1.47), T, n=48), torna("cc", [(.0001, .0135), (.0195, .0138), (.0200, .030), (.0170, .050), (.0174, .062), (.0210, .0775), (.0001, .0775)], M("cayp").set(renk=(.42, .075, .010), puruz=0., gecir=.92, ior=1.33), T, n=40)]
    e = toplu("bank", B); e.location = BANK[:3]; e.rotation_euler = (0, 0, BANK[3])
BANK = (-3.05, 5.6, 0., math.radians(52))
def kur():
    MK.sahne(); malzeme(); peron(); cephe(); tren(); esyalar()
    w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (1, 1, 1, 1); w.inputs[1].default_value = 0.
    goz(GOZ[0], GOZ[1], GOZ[2], 11., 6.); bpy.context.view_layer.update()
GOZ = ((0., 0., 1.60), (.28, 6., 1.78), 23.5)
def veri():
    A = lambda e, P: [c for p in P for c in nk(tuple(bpy.data.objects[e].matrix_world @ Vector(p)))]; k4 = lambda en, boy, y: [(-en / 2, y, -boy / 2), (en / 2, y, -boy / 2), (en / 2, y, boy / 2), (-en / 2, y, boy / 2)]
    r = SAP; O = {"saat": nk(tuple(bpy.data.objects["saat"].matrix_world @ Vector((0, -.13, 0)))) , "saatx": A("saat", [(r, -.13, 0), (0, -.13, r)]), "tabela": A("tabela", k4(TAB[3], TAB[4], -.012)), "ad": A("adlevha", k4(TBL[3], TBL[4], -.032)), "levha": A("va", [(LEV[0] + q * .235, -1.45 - .018, LEV[2] + w * .135) for q, w in ((1, -1), (-1, -1), (-1, 1), (1, 1))]), "mercek": A("isaret", [(0, -.09, .09), (0, -.09, -.09), (.062, -.09, .09)])}
    H = VB / 2; x = -H + 1.05; O["kapi"] = A("va", [(x + .5, -1.47, .1), (x - .5, -1.47, .1), (x - .5, -1.47, 2.14), (x + .5, -1.47, 2.14)]); L = []
    for i in range(12): L.append(nk(eg(1.6 + i * 6., -4.15, 3.02), True))
    O["lamba"] = [q for q in L if q[2] > 0]; O["isaretuc"] = nk(eg(V0 + 4 * (VB + VA) + 15.5, -2.6, 3.1), True); O["cay"] = nk(tuple(bpy.data.objects["bank"].matrix_world @ Vector((-.36, -.06, .59))), True); O["baca"] = [nk(eg(s, -1.5, -.25), True) for s in (6.4, 13.5, 21.3, 29., 36.2)]
    O["kamera"] = {"f": round(bpy.context.scene.camera.data.lens / 36., 5), "ufuk": nk(tuple(Vector(GOZ[0]) + Vector((GOZ[1][0] - GOZ[0][0], GOZ[1][1] - GOZ[0][1], 0)) * 1e5))}; return O
def yak(is_):
    for g, l in G.items():
        ac = is_ == g or is_ == "hepsi"
        for o in l: o.hide_render = not ac
        for m, guc in PAR[g]: [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = guc if ac else 0.
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1. if is_ == "gok" else .012 if is_ == "hepsi" else 0.
def maske(cik, en):
    """R: yol boyu s / 80 · G: 1 / uzaklık · B: tren mi"""
    S = bpy.context.scene; MK.ayar(en, 16); S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = 0; S.camera.data.dof.use_dof = False; f = S.render.image_settings; f.color_depth = "32"; f.color_mode = "RGBA"; S.render.film_transparent = True; S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t = m.node_tree; t.nodes.clear(); N = lambda q, **k: (lambda d: ([setattr(d, a, b) for a, b in k.items()], d)[1])(t.nodes.new("ShaderNode" + q)); c = N("CameraData"); dv = N("Math", operation="DIVIDE"); dv.inputs[0].default_value = 1.; t.links.new(c.outputs["View Z Depth"], dv.inputs[1]); ge = N("NewGeometry"); sp = N("SeparateXYZ"); t.links.new(ge.outputs["Position"], sp.inputs[0])
        def mt(op, a, b): d = N("Math", operation=op); [(t.links.new(v, d.inputs[i]) if not isinstance(v, (int, float)) else setattr(d.inputs[i], "default_value", v)) for i, v in enumerate((a, b))]; return d.outputs[0]
        a = mt("ARCTAN2", mt("SUBTRACT", sp.outputs[1], S0), mt("SUBTRACT", sp.outputs[0], XC - R_)); s = mt("ADD", mt("MULTIPLY", mt("MAXIMUM", a, 0.), R_), mt("MINIMUM", sp.outputs[1], S0)); cm = N("CombineColor"); t.links.new(mt("DIVIDE", mt("ADD", s, 10.), 90.), cm.inputs[0]); t.links.new(dv.outputs[0], cm.inputs[1]); e = N("Emission"); t.links.new(cm.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], N("OutputMaterial").inputs[0])
    for g in G: [setattr(o, "hide_render", True) for o in G[g] if o.type == "LIGHT"]
    S.render.filepath = cik; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    t = time.time(); is_, cik = sys.argv[1:3]; en = int(sys.argv[3]) if len(sys.argv) > 3 else 960; orn = int(sys.argv[4]) if len(sys.argv) > 4 else 24; kur(); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1600, 1000; bpy.context.view_layer.update(); print("KURULDU", round(time.time() - t, 1))
    if is_ == "veri": O = veri(); json.dump(O, open(cik, "w"), separators=(",", ":")); print(O)
    elif is_ == "maske": maske(cik, en)
    else:
        MK.ayar(en, orn); yak(is_); S.render.film_transparent = True; S.cycles.film_transparent_glass = False; S.cycles.max_bounces = 7; S.cycles.transparent_max_bounces = 16; S.cycles.sample_clamp_indirect = 3.; S.cycles.sample_clamp_direct = 40.; r_ = S.render; r_.image_settings.color_mode = "RGBA"; KS = os.environ.get("KESIT")
        if KS: r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = map(float, KS.split(","))
        r_.filepath = cik; bpy.ops.render.render(write_still=True)
    print("SÜRE", round(time.time() - t, 1))
