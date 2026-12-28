"""TRENİN PENCERESİNDEN GÖRÜNENLER · ağaç, ev, kule, hayvan (tek tek kesilmiş) ve ufuktaki tepeler (yana döngülü şerit).
   python manzara.py <sayfa> <iş> <çıktı.exr|json> [ölçek] [örnek]     sayfa: agac · yapi · nadir · tepe-<ad>
   iş: gok (gökten gelen yumuşak ışık) · gunes (yandan alçak güneş) · isik (pencereler, lambalar) · veri (json: her parçanın yeri ve gerçek boyu)
   Uygulama bu üç ışığı saate göre karıştırır; böylece aynı ağaç öğlen, akşam ve gece doğru görünür."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import numpy as np, mekan as MK
_kutu = kutu
def kutu(ad, b, yer, mal, pah=0, don=(0, 0, 0)):
    o = _kutu(ad, b, yer, mal, pah, don)
    if not pah: o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o
PAR = []; LAM = []; HU = 5.12; PX = 100.   # hücre 5.12 birim, 1 birim 100 piksel
def ag(ad, V, F, mal, ozel=None, yum=False):
    """numpy'dan hızlı örgü; F: (n,3|4)"""
    V = np.asarray(V, "f4"); F = np.asarray(F, "i4"); me = bpy.data.meshes.new(ad); n, k = F.shape; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(n * k); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, "i4")); me.polygons.foreach_set("use_smooth", np.full(n, yum)); me.update(calc_edges=True)
    if ozel is not None: a = me.attributes.new("renk", "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(ozel, "f4").ravel())
    o = bpy.data.objects.new(ad, me); C.scene.collection.objects.link(o); [me.materials.append(m) for m in (mal if isinstance(mal, (list, tuple)) else [mal])]; return o
def yaprakM(ad, a, b, c, sss=.25):
    """yaprak: kümeden kümeye değişen yeşil, ışığı biraz geçirir"""
    m = M(ad); at = m.n("Attribute"); at.attribute_name = "renk"; g = m.n("NewGeometry"); rs = m.ramp(at.outputs["Fac"], (0., a), (.55, b), (1., c)); r = m.kar(.35, rs, m.ramp(g.outputs["Random Per Island"], (0., .55), (1., 1.4)), "MULTIPLY"); m.set(renk=r, puruz=.75, yansi=.25); t = m.n("BsdfTranslucent"); m.l(r, t.inputs[0]); x = m.n("MixShader"); x.inputs[0].default_value = sss; m.l(m.b.outputs[0], x.inputs[1]); m.l(t.outputs[0], x.inputs[2]); m.l(x.outputs[0], m.o.inputs[0]); return m.m
def kart(P, N, en, boy, q):
    """P noktalarına, N yönüne bakan küçük dörtgenler"""
    n = len(P); r = q.normal(size=(n, 3)); T = np.cross(N, r); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; B = np.cross(N, T); e = (en * q.uniform(.6, 1.35, n))[:, None] / 2; b = (boy * q.uniform(.6, 1.35, n))[:, None] / 2; V = np.stack([P - T * e - B * b, P + T * e - B * b, P + T * e + B * b, P - T * e + B * b], 1).reshape(-1, 3); return V, np.arange(4 * n).reshape(-1, 4)
def kutukler(ad, yollar, mal, kose=6):
    """incelen dallar: [(noktalar, r0, r1)]"""
    V, F, s = [], [], 0
    for P, r0, r1 in yollar:
        P = np.asarray(P, float); n = len(P); a = np.arange(kose) * 2 * np.pi / kose
        for i in range(n):
            d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, (.3, 1., .2)); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d, u); r = r0 + (r1 - r0) * i / max(1, n - 1); V.append(P[i] + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
        for i in range(n - 1):
            for k in range(kose): F.append((s + i * kose + k, s + i * kose + (k + 1) % kose, s + (i + 1) * kose + (k + 1) % kose, s + (i + 1) * kose + k))
        s += n * kose
    return ag(ad, np.concatenate(V), F, mal, yum=True)
def ORTAM():
    global kabuk, bkabuk, yesil, koyuy, solgun, igney, zeytin, servi, palm, saman
    kabuk = boya("kabuk", (.085, .062, .044), .9, .8, 30); bkabuk = boya("bkabuk", (.58, .56, .50), .8, .5, 14, .5, (.05, .045, .04)); yesil = yaprakM("yesil", (.030, .060, .014), (.066, .125, .026), (.130, .190, .045)); koyuy = yaprakM("koyuy", (.018, .040, .012), (.036, .075, .020), (.070, .120, .034)); solgun = yaprakM("solgun", (.085, .110, .030), (.150, .170, .050), (.230, .220, .080)); igney = yaprakM("igney", (.012, .030, .018), (.022, .055, .030), (.050, .095, .046), .12); zeytin = yaprakM("zeytin", (.060, .080, .050), (.110, .135, .085), (.190, .210, .145)); servi = yaprakM("serviy", (.012, .030, .012), (.022, .050, .018), (.045, .080, .028), .1); palm = yaprakM("palmy", (.040, .075, .018), (.080, .130, .034), (.150, .190, .060)); saman = boya("saman", (.42, .29, .12), .95, .9, 60)
def yayvan(t, H, ren, gov=.24, tac=(.36, .40), n=34, yap=210, bo=.030, kb=None, sekil=1.):
    """geniş yapraklı ağaç: H boy, tac (yarı en, yarı boy oranı)"""
    q = np.random.default_rng(t); cz = H * (gov + tac[1] * .92); P, D, R_ = [], [], []; yol = [([(0, 0, -.05 * H), (q.normal() * .012 * H, 0, gov * H * .6), (q.normal() * .02 * H, 0, gov * H)], H * .026, H * .017)]
    for i in range(n):
        a, u = q.uniform(0, 6.283), q.uniform(-.75, 1.); s = math.sqrt(max(0, 1 - u * u)) ** sekil; k = q.uniform(.55, .98); c = np.array([math.cos(a) * s * tac[0] * H * k, math.sin(a) * s * tac[0] * H * k, cz + u * tac[1] * H * k]); r = H * q.uniform(.075, .135); m = int(yap * (r / (H * .10)) ** 2); d = q.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = d[:, 2] * .8 + .12; P.append(c + d * r * q.uniform(.55, 1.08, (m, 1))); D.append(d + q.normal(size=(m, 3)) * .55); R_.append(np.full(m, np.clip(.5 + .28 * u + q.normal() * .22, 0, 1)))
        if i % 2 == 0: b = np.array([0, 0, H * (gov + q.uniform(-.02, .22))]); yol.append(([b, (b + c) / 2 + np.array([0, 0, .03 * H]), c], H * .009, H * .002))
    P, D, R_ = np.concatenate(P), np.concatenate(D), np.concatenate(R_); D /= np.linalg.norm(D, axis=1, keepdims=True); V, F = kart(P, D, H * bo, H * bo * 1.2, q); return [ag("yap", V, F, ren, np.repeat(R_, 4))] + ([kutukler("gov", yol, kb or kabuk)] if gov > .05 else [])
def igneli(t, H, en=.23, ren=None, kat=26, sarkma=.35, gov=.06, dol=1.):
    q = np.random.default_rng(t); P, D, R_ = [], [], []; yol = [([(0, 0, -.04 * H), (0, 0, H * .98)], H * .016, H * .002)]
    for k in range(kat):
        z = gov + (1 - gov) * (k / kat) ** .92; r = en * H * (1 - z) ** .82 * q.uniform(.86, 1.12) + .008 * H; nb = int(8 + 9 * (1 - z)); a0 = q.uniform(0, 6.28)
        for b in range(nb):
            a = a0 + b * 6.283 / nb + q.normal() * .12; L = r * q.uniform(.75, 1.12); m = int(max(8, 46 * dol * L / (en * H))); s = q.uniform(.06, 1, m); w = (q.uniform(-1, 1, m)) * L * .17 * (1.12 - s); z_ = z * H + L * (.10 * s - sarkma * s ** 1.6) + q.normal(size=m) * .004 * H; P.append(np.stack([np.cos(a) * L * s - np.sin(a) * w, np.sin(a) * L * s + np.cos(a) * w, z_], 1)); d = np.stack([np.cos(a) * .35 + q.normal(size=m) * .3, np.sin(a) * .35 + q.normal(size=m) * .3, np.full(m, 1.)], 1); D.append(d); R_.append(np.clip(.25 + .75 * s + q.normal(size=m) * .1, 0, 1))
    P, D, R_ = np.concatenate(P), np.concatenate(D), np.concatenate(R_); D /= np.linalg.norm(D, axis=1, keepdims=True); V, F = kart(P, D, H * .012, H * .036, q); return [ag("ign", V, F, ren or igney, np.repeat(R_, 4)), kutukler("gov", yol, kabuk)]
def ince(t, H, r=.10, ren=None, n=5200, gov=.05, uc=1.):
    """kavak ve servi: göğe uzanan"""
    q = np.random.default_rng(t); z = q.uniform(0, 1, n) ** .9; a = q.uniform(0, 6.283, n); R0 = r * H * np.sin(np.pi * np.clip(z * .93 + .07, 0, 1)) ** (.62 * uc) * (1 + .16 * np.sin(a * 3 + z * 14)); k = q.uniform(.62, 1.06, n); P = np.stack([np.cos(a) * R0 * k, np.sin(a) * R0 * k, H * (gov + (1 - gov) * z)], 1); D = np.stack([np.cos(a), np.sin(a), q.uniform(.1, 1.1, n)], 1) + q.normal(size=(n, 3)) * .4; D /= np.linalg.norm(D, axis=1, keepdims=True); V, F = kart(P, D, H * .017, H * .024, q); return [ag("inc", V, F, ren or yesil, np.repeat(np.clip(k - .45 + q.normal(size=n) * .15, 0, 1), 4)), kutukler("gov", [([(0, 0, -.04 * H), (0, 0, H * .7)], H * .014, H * .004)], kabuk)]
def ciplak(t, H, kat=6):
    """kış ağacı: yalnız dallar"""
    q = np.random.default_rng(t); yol = []
    def dal(p, d, L, r, k):
        n = 4; P = [p]; 
        for i in range(n): d = d + q.normal(size=3) * .13 + np.array([0, 0, .06]); d /= np.linalg.norm(d); p = p + d * L / n; P.append(p)
        yol.append((P, r, r * .62))
        if k: 
            for j in range(2 if q.uniform() < .55 else 3): e = d + q.normal(size=3) * (.50 + .05 * (kat - k)); e /= np.linalg.norm(e); dal(p if j else P[-2], e, L * q.uniform(.62, .84), r * .62, k - 1)
    dal(np.array([0., 0, -.03 * H]), np.array([0., 0, 1.]), H * .27, H * .022, kat); return [kutukler("dal", yol, kabuk, 4)]
def palmiye(t, H):
    q = np.random.default_rng(t); u = np.array([H * .10 * q.normal(), 0, H * .80]); g = [np.array([u[0] * (k / 8) ** 1.8, 0, u[2] * k / 8 - .03 * H * (k == 0)]) for k in range(9)]; V, F, R_, s = [], [], [], 0; yol = [(g, H * .022, H * .015)]
    for i in range(20):
        a = i * 2.399 + q.normal() * .1; e = q.uniform(-.25, 1.15); L = H * q.uniform(.26, .34); p, d = u.copy(), np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); S = [p.copy()]
        for k in range(14): p = p + d * L / 14; d = d + np.array([0, 0, -.115]); d /= np.linalg.norm(d); S.append(p.copy())
        yol.append((S, H * .0028, H * .0008)); yan = np.array([-math.sin(a), math.cos(a), 0])
        for k in range(1, 15):
            for y in (-1, 1): l = L * .25 * math.sin(math.pi * (k / 15) ** .7) + .01 * H; b = S[k]; uc = b + yan * y * l * .85 + np.array([math.cos(a), math.sin(a), 0]) * l * .35 + np.array([0, 0, -l * .55]); w = (S[k] - S[k - 1]) * .75; V += [b - w * .5, b + w * .5, uc]; F.append((s, s + 1, s + 2)); s += 3; R_ += [.3 + .5 * (e > .3) + q.normal() * .1] * 3
    return [ag("pal", V, F, palm, R_), kutukler("gov", yol, kabuk)]
def cali(t, H, ren): return yayvan(t, H, ren, .02, (.74, .40), 46, 130, .050)
def sazlik(t, H):
    q = np.random.default_rng(t); V, F, R_ = [], [], []
    for i in range(260): x, y, h, e = q.uniform(-.9, .9) * H, q.uniform(-.3, .3) * H, H * q.uniform(.45, 1.), q.normal() * .10; w = H * .012; s = len(V); V += [(x - w, y, 0), (x + w, y, 0), (x + e * h + w * .2, y, h), (x + e * h - w * .2, y, h)]; F.append((s, s + 1, s + 2, s + 3)); R_ += [q.uniform(0, 1)] * 4
    return [ag("saz", V, F, solgun, R_)]
AGAC = [("mese", 13, lambda: yayvan(1, 13, yesil)), ("ihlamur", 14, lambda: yayvan(2, 14, koyuy, .20, (.28, .42), 36)), ("cinar", 16, lambda: yayvan(3, 16, yesil, .22, (.42, .38), 40)), ("genc", 8, lambda: yayvan(4, 8, solgun, .28, (.28, .34), 22)), ("mese2", 12, lambda: yayvan(5, 12, koyuy, .18, (.40, .38), 36)), ("hus", 13, lambda: yayvan(6, 13, solgun, .26, (.20, .40), 30, 150, .026, bkabuk)), ("kavak", 20, lambda: ince(7, 20, .085, yesil)), ("kavak2", 18, lambda: ince(8, 18, .10, solgun)),
    ("ladin", 18, lambda: igneli(11, 18)), ("ladin2", 15, lambda: igneli(12, 15, .27)), ("koknar", 20, lambda: igneli(13, 20, .19, None, 30, .22)), ("kucukladin", 8, lambda: igneli(14, 8, .30, None, 18)), ("cam", 14, lambda: yayvan(15, 14, igney, .52, (.34, .17), 26, 230, .024)), ("fistik", 15, lambda: yayvan(16, 15, koyuy, .60, (.42, .13), 30, 240, .022)), ("servi", 14, lambda: ince(17, 14, .072, servi, 6000)), ("servi2", 11, lambda: ince(18, 11, .085, servi, 5200)),
    ("ciplak1", 13, lambda: ciplak(21, 13)), ("ciplak2", 12, lambda: ciplak(22, 12)), ("ciplak3", 15, lambda: ciplak(23, 15)), ("ciplak4", 9, lambda: ciplak(24, 9, 5)), ("zeytin", 6, lambda: yayvan(25, 6, zeytin, .22, (.48, .36), 26, 200, .036)), ("palmiye", 12, lambda: palmiye(26, 12)), ("palmiye2", 10, lambda: palmiye(27, 10)), ("elma", 6, lambda: yayvan(28, 6, yesil, .24, (.44, .34), 24, 200, .040)),
    ("cali1", 2.2, lambda: cali(31, 2.2, yesil)), ("cali2", 1.8, lambda: cali(32, 1.8, koyuy)), ("cali3", 1.6, lambda: cali(33, 1.6, solgun)), ("saz", 2.2, lambda: sazlik(34, 2.2)), ("balya", 1.5, lambda: [silindir("balya", .75, 1.3, saman, (-.3, .65, .75), (math.pi / 2, 0, 0), .06, 48)]), ("direk", 9, lambda: direk()), ("cit", 1.4, lambda: cit()), ("fener", 7, lambda: fener())]
def isikM(ad, renk, guc): m = isiyan(ad, renk, guc); PAR.append((m, guc)); return m
def direk():
    a = boya("dirahsap", (.10, .075, .055), .85, .6, 20); s = boya("fincan", (.35, .42, .40), .2); o = [silindir("d", .13, 9.2, a, (0, 0, -.2), pah=.01, n=16)]
    for z in (8.5, 7.9): o.append(kutu("t%.1f" % z, (1.9, .10, .12), (0, 0, z), a, .01)); o += [silindir("f%.1f%.1f" % (z, x), .05, .16, s, (x, 0, z + .06), pah=.01, n=12) for x in (-.8, -.4, .4, .8)]
    return o
def cit():
    a = boya("citahsap", (.17, .14, .11), .9, .6, 20); return [kutu("cd%d" % i, (.12, .10, 1.35), (-2.4 + i * 1.6, 0, .6), a, .01) for i in range(4)] + [kutu("cy%d" % i, (5.0, .05, .11), (0, -.06, .45 + i * .42), a, .01) for i in range(2)]
def fener():
    d = boya("fendemir", (.030, .032, .034), .5); return [silindir("fd", .07, 6.4, d, (0, 0, -.2), pah=.01, n=16), boru("fk", [(0, 0, 6.1), (.1, 0, 6.6), (.7, 0, 6.85), (1.25, 0, 6.75)], .045, d), kutu("fb", (.55, .22, .11), (1.35, 0, 6.70), d, .02), kutu("fl", (.46, .17, .02), (1.35, 0, 6.635), isikM("fenl", (1., .66, .30), 26.), 0)]
# ── yapılar ──
def SIVA():
    global siva, cati, tas, pen, ahs, dogr, beton
    q = random.Random(8); siva = [boya("siva%d" % i, c, .85, .3, 6, .18, tuple(k * .55 for k in c)) for i, c in enumerate(((.62, .56, .44), (.70, .66, .58), (.56, .36, .24), (.60, .48, .30), (.46, .47, .46), (.66, .52, .42)))]; ahs = boya("ahsev", (.14, .085, .050), .85, .5, 12); tas = boya("tas", (.33, .30, .26), .92, .9, 5, .3, (.16, .15, .13)); beton = boya("betone", (.42, .41, .39), .85, .3, 4, .25, (.22, .21, .20)); dogr = boya("dogr", (.050, .042, .034), .6)
    def kiremit(ad, c): m = M(ad); k = m.kor((1, 1, 1)); w = m.n("TexWave", bands_direction="X"); w.inputs["Scale"].default_value = 1.3; m.l(k, w.inputs[0]); w2 = m.n("TexWave", bands_direction="Z"); w2.inputs["Scale"].default_value = 1.; m.l(k, w2.inputs[0]); g = m.gur(k, 2.2, 6, .7); return m.set(renk=m.kar(.8, c, m.ramp(g, (.3, .55), (.7, 1.35)), "MULTIPLY"), puruz=.85, normal=m.kab(w.outputs[1], .9, .06, m.kab(w2.outputs[1], .6, .04)))
    cati = [kiremit("cat0", (.30, .105, .055)), kiremit("cat1", (.22, .085, .050)), kiremit("cat2", (.085, .088, .095)), kiremit("cat3", (.16, .12, .085))]; pen = {}
def pencere(o, x, y, z, w, h, yanik, ren=(1., .60, .26)):
    k = ("p", yanik, ren); 
    if k not in pen: pen[k] = isikM("pen%d" % len(pen), ren, 3.6 * yanik) if yanik else M("penk%d" % len(pen)).set(renk=(.020, .026, .034), puruz=.10, yansi=.6)
    o.append(kutu("pc%.2f%.2f" % (x, z), (w, .05, h), (x, y, z), pen[k], 0)); o.append(kutu("pd%.2f%.2f" % (x, z), (w + .16, .05, .09), (x, y - .03, z - h / 2 - .05), tas, 0)); o.append(kutu("pv%.2f%.2f" % (x, z), (.05, .06, h), (x, y - .01, z), siva[1], 0)); o.append(kutu("pw%.2f%.2f" % (x, z), (w, .06, .05), (x, y - .01, z + h * .12), siva[1], 0))
def besik(o, en, der, h, yuk, mal, cat, sac=.45, yan=False):
    """beşik çatılı gövde; yan: üçgen alın bize bakar"""
    o.append(kutu("gv", (en, der, h), (0, 0, h / 2), mal, 0)); e, d = en / 2, der / 2
    if yan: o.append(nesne("al", [(-e, -d, h), (e, -d, h), (0, -d, h + yuk), (-e, d, h), (e, d, h), (0, d, h + yuk)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], mal, False)); P = lambda s: [(0, -d - sac, h + yuk), (0, d + sac, h + yuk), (s * (e + sac), d + sac, h - sac * yuk / e), (s * (e + sac), -d - sac, h - sac * yuk / e)]
    else: o.append(nesne("al", [(-e, -d, h), (-e, d, h), (-e, 0, h + yuk), (e, -d, h), (e, d, h), (e, 0, h + yuk)], [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4)], mal, False)); P = lambda s: [(-e - sac, 0, h + yuk), (e + sac, 0, h + yuk), (e + sac, s * (d + sac), h - sac * yuk / d), (-e - sac, s * (d + sac), h - sac * yuk / d)]
    for s in (-1, 1): c = nesne("ct%d" % s, P(s), [(0, 1, 2, 3)], cat, False); m = c.modifiers.new("k", "SOLIDIFY"); m.thickness = .16; m.offset = 0; o.append(c)
def ev(t, en, der, h, yuk, sv, ct, yan=False, kat=1, baca=1, eks=None):
    q = random.Random(t); o = []; besik(o, en, der, h, yuk, sv, ct, .45, yan); n = max(2, int(en / 2.1)); y = -der / 2 - .02
    for k in range(kat):
        for i in range(n):
            x = -en / 2 + (i + .5) * en / n; z = h * (k + .56) / kat
            if k == 0 and i == n // 2: o.append(kutu("kapi", (1.0, .06, 2.05), (x, y, 1.02), dogr, .01)); continue
            pencere(o, x, y, z, .92, 1.15, q.choice((0, 0, .7, 1., 1.2)))
    if yan: pencere(o, 0, y, h + yuk * .30, .8, .9, q.choice((0, 1.)))
    if baca: x = en * q.uniform(-.3, .3) * (0.3 if yan else 1); o += [kutu("baca", (.55, .55, 1.6), (x, der * .12, h + yuk * (.9 if not yan else .75)), tas, .02), kutu("bacau", (.70, .70, .14), (x, der * .12, h + yuk * (.9 if not yan else .75) + .82), beton, .02)]
    if eks: eks(o)
    return o
def ahir():
    o = []; besik(o, 14, 9, 4.2, 3.4, boya("ahirk", (.24, .050, .035), .85, .5, 8, .2, (.10, .03, .02)), cati[2], .5, True); o.append(kutu("ahk", (3.2, .1, 3.2), (0, -4.55, 1.6), dogr, 0)); [o.append(kutu("ahc%d" % s, (.22, .12, 3.2), (s * 1.7, -4.58, 1.6), siva[1], 0)) for s in (-1, 1)]; o.append(kutu("ahu", (3.6, .12, .22), (0, -4.58, 3.3), siva[1], 0)); pencere(o, 0, -4.55, 5.6, 1.2, 1.2, 1.); return o
def kilise():
    o = []; besik(o, 9, 16, 7, 5, siva[1], cati[1], .4, True); [pencere(o, x, -8.05, 3.8, .9, 2.8, 1.1, (1., .62, .30)) for x in (-2.6, 2.6)]; o.append(kutu("kk", (1.6, .1, 3.), (0, -8.05, 1.5), dogr, 0)); o += [kutu("kule", (4.2, 4.2, 17), (-6.3, -5, 8.5), siva[1], 0)]; pencere(o, -6.3, -7.15, 13.6, 1., 2.2, .9); k = torna("kulah", [(3.3, 0), (.9, 5.6), (.10, 10.), (.0001, 10.2)], cati[2], (-6.3, -5, 17), (0, 0, math.pi / 4), 4); o.append(k); o.append(silindir("saat", .95, .08, siva[1], (-6.3, -7.08, 10.6), (math.pi / 2, 0, 0), .01, 40)); [p.__setattr__("use_smooth", False) for p in k.data.polygons]; return o
def cami():
    o = [kutu("cg", (13, 13, 7.5), (0, 0, 3.75), siva[1], .05), kutu("cg2", (10, 10, 2.6), (0, 0, 8.6), siva[1], .05), torna("kubbe", [(4.9 * math.cos(a), 4.3 * math.sin(a)) for a in [i / 20 * math.pi / 2 for i in range(20)]] + [(.0001, 4.32)], cati[2], (0, 0, 9.8), n=64), torna("alem", [(.0001, 1.6), (.06, 1.5), (.05, .9), (.16, .7), (.05, .5), (.10, 0)], metal("alemm", (.8, .55, .2), .3), (0, 0, 14.1), n=16)]; [pencere(o, x, -6.55, 2.9, 1.1, 2.6, 1.1) for x in (-4.4, 0, 4.4)]; [pencere(o, x, -5.05, 8.6, .8, 1.3, 1.) for x in (-3, -1, 1, 3)]
    o += [torna("min", [(1.25, 0), (1.15, 9), (.95, 10), (.92, 20), (1.5, 20.6), (1.5, 21.6), (.80, 21.7), (.78, 26), (.95, 26.2), (.0001, 32)], siva[1], (8.4, 1, 0), n=20), silindir("serefe", 1.42, .10, isikM("serefei", (1., .70, .34), 5.), (8.4, 1, 21.55), n=24)]; return o
def denizfeneri(): b, k = siva[1], boya("kirm", (.46, .045, .035), .6, .2, 10); o = [torna("df%d" % i, [(3.0 - i * .30, i * 4.), (3.0 - (i + 1) * .30, (i + 1) * 4.)], (b, k)[i % 2], n=48) for i in range(5)]; return o + [silindir("dfb", 2.1, .5, dogr, (0, 0, 20), n=40), silindir("dfl", 1.05, 2.2, isikM("dflamba", (1., .86, .60), 60.), (0, 0, 20.6), n=32), torna("dfk", [(1.5, 0), (1.3, .5), (.3, 1.6), (.0001, 2.3)], k, (0, 0, 22.8), n=32), torna("dfr", [(1.95, 21.4), (2.0, 21.45), (1.95, 21.5)], dogr, n=40), kutu("dfe", (7, 5, 3.4), (6.0, 1, 1.7), b, 0), nesne("dfc", [(2.1, -2, 3.4), (9.9, -2, 3.4), (9.9, 4, 3.4), (2.1, 4, 3.4), (2.1, 1, 5.4), (9.9, 1, 5.4)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], cati[1], False)] + (lambda o: (pencere(o, 5, -1.55, 1.8, .9, 1.1, 1.), pencere(o, 7.6, -1.55, 1.8, .9, 1.1, 0), o)[2])([])
def kale():
    q = random.Random(3); o = []
    def sur(x0, x1, h, y=0):
        n = int((x1 - x0) / 1.5); o.append(kutu("sr%.1f" % x0, (x1 - x0, 1.8, h), ((x0 + x1) / 2, y, h / 2), tas, .05)); [o.append(kutu("sm%.1f_%d" % (x0, i), (.8, 1.8, 1.1), (x0 + (i + .5) * (x1 - x0) / n, y, h + .5), tas, .04)) for i in range(n) if q.random() < .84]
    def kul(x, r, h, y=0, isk=0): o.append(torna("kl%.1f" % x, [(r * 1.08, 0), (r, 2), (r * .97, h), (r * 1.12, h + .5), (r * 1.12, h + 2.), (r * .9, h + 2.), (.001, h + 1.2)], tas, (x, y, 0), n=28)); [o.append(kutu("ks%.1f_%d" % (x, i), (.9, .5, 1.1), (x + r * 1.02 * math.cos(a), y + r * 1.02 * math.sin(a), h + 2.4), tas, .03, (0, 0, a + math.pi / 2))) for i in range(9) for a in (i * 6.283 / 9,)]; isk and pencere(o, x, y - r * 1.0, h * .66, .6, 1.4, 1.2)
    sur(-15, -4, 7); sur(-3, 9, 8.5, 1); sur(10, 17, 5); kul(-15, 2.8, 11); kul(-3.4, 3.6, 17, 0, 1); kul(9.5, 3.0, 12, 1, 1); kul(17.5, 2.2, 7); o.append(kutu("bay", (.12, .12, 5), (-3.4, 0, 21), dogr, 0)); return o
def yeldeg(): 
    o = [torna("yg", [(3.4, 0), (2.5, 9.5), (2.4, 10)], siva[1], n=36), torna("yk", [(2.8, 0), (2.2, 1.6), (.0001, 3.4)], cati[3], (0, 0, 10), n=36)]; pencere(o, 0, -2.75, 6.4, .7, 1., 1.); o.append(kutu("yp", (1.1, .2, 2.2), (0, -3.25, 1.1), dogr, 0))
    for i in range(4):
        a = i * math.pi / 2 + .5; e = bos("yb%d" % i, (0, -3.2, 11), (0, a, 0)); [bag(x, e) for x in [kutu("ybk", (.20, .14, 8.4), (0, 0, 4.2), ahs, 0), kutu("yby", (1.5, .04, 6.6), (.80, 0, 4.9), boya("bez%d" % i, (.62, .56, .46), .9), 0)]]; o.append(e)
    return o
def apart(t, kat, n, sv, dam=0):
    q = random.Random(t); en, h = n * 3.1, kat * 3.0 + .8; o = [kutu("ag", (en, 11, h), (0, 0, h / 2), sv, .04), kutu("ad", (en + .5, 11.5, .4), (0, 0, h + .1), beton, .02)]
    for k in range(kat):
        for i in range(n): pencere(o, -en / 2 + (i + .5) * 3.1, -5.52, 1.9 + k * 3., 1.35, 1.35, q.choice((0, 0, 0, .7, 1., 1.3)), q.choice(((1., .60, .26), (1., .74, .46), (.75, .85, 1.))))
    if dam: o += [kutu("dc%d" % i, (.10, 1.6, .9), (-en / 2 + 2 + i * 2.6, 0, h + .8), siva[4], 0, (0, .5, 0)) for i in range(n - 1)]
    else: besik(o2 := [], en, 11, .1, 3., sv, cati[t % 2], .5); [setattr(x, "location", (x.location[0], x.location[1], x.location[2] + h)) for x in o2]; o += o2
    return o
def fabrika(): o = [kutu("fg", (30, 14, 8), (3, 0, 4), boya("tugla", (.27, .10, .065), .9, .4, 4, .2, (.12, .06, .05)), 0)]; [pencere(o, -10 + i * 3.1, -7.05, 4.4, 1.7, 3.6, (0, 1., 0, .8, 1., 0, 1.2, .9, 0)[i], (1., .70, .40)) for i in range(9)]; [o.append(torna("fb%d" % i, [(1.7, 0), (1.15, 27 + i * 5), (1.3, 27.3 + i * 5), (1.3, 28.2 + i * 5), (.8, 28.2 + i * 5)], boya("bacat%d" % i, (.30, .13, .09), .9, .3, 5), (-14.5 + i * 5.2, 2, 0), n=28)) for i in range(2)]; return o
def sukulesi(): d = boya("skd", (.10, .12, .13), .6, .2, 10, .4, (.16, .07, .04)); return [boru("sa%d" % i, [(math.cos(a) * 3.2, math.sin(a) * 3.2, -.2), (math.cos(a) * 2.2, math.sin(a) * 2.2, 14)], .16, d) for i in range(6) for a in (i * 6.283 / 6 + .3,)] + [torna("sh%d" % z, [(3.2 - z * .075, z), (3.3 - z * .075, z + .12), (3.2 - z * .075, z + .24)], d, n=36) for z in (4, 9)] + [torna("st", [(.0001, 13.4), (2.6, 14), (3.4, 15.2), (3.4, 19.5), (.0001, 22.)], boya("stg", (.30, .33, .33), .6, .2, 8, .35, (.20, .09, .05)), n=48)]
def pilon():
    d = metal("pild", (.42, .44, .45), .5, .3, .2, 8); o = []; g = lambda z: 2.6 * (1 - z / 30) ** 1.25 + .45
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(boru("pa%d%d" % (sx, sy), [(sx * g(z), sy * g(z), z) for z in (-.2, 5, 10, 16, 22, 28)], .10, d))
    zz = [0, 4, 8, 11.5, 15, 18, 21, 24, 26, 28]
    for a, b in zip(zz, zz[1:]):
        for sy in (-1, 1): o += [boru("px%d%d" % (a * 10, sy), [(-g(a), sy * g(a), a), (g(b), sy * g(b), b)], .05, d), boru("py%d%d" % (a * 10, sy), [(g(a), sy * g(a), a), (-g(b), sy * g(b), b)], .05, d)]
    for z, w in ((19.5, 6.4), (23.5, 7.6), (27.5, 5.6)): o += [boru("pk%d%d" % (z, s), [(0, 0, z + 1.0), (s * w, 0, z), (0, 0, z - .3)], .07, d) for s in (-1, 1)] + [silindir("pi%d%d" % (z, s), .10, 1.5, boya("izol", (.20, .10, .07), .2), (s * w, 0, z - 1.5), n=10) for s in (-1, 1)]
    return o
def viyaduk():
    o = []; n = 5; A = 8.
    for i in range(n): 
        x = (i - (n - 1) / 2) * A; v, f = [], []; K = 24; r = 3.1; zz = 13.
        for y in (-2, 2): v += [(x + r * math.cos(math.pi * k / K), y, zz + r * math.sin(math.pi * k / K)) for k in range(K + 1)] + [(x + A / 2 * (1 - 2 * k / K), y, 18.2) for k in range(K + 1)]
        m = K + 1; f = [(k, k + 1, m + k + 1, m + k) for k in range(K)] + [(2 * m + k + 1, 2 * m + k, 3 * m + k, 3 * m + k + 1) for k in range(K)] + [(k + 1, k, 2 * m + k, 2 * m + k + 1) for k in range(K)] + [(m + k, m + k + 1, 3 * m + k + 1, 3 * m + k) for k in range(K)]; o.append(nesne("vk%d" % i, v, f, tas, False)); o.append(kutu("vk2%d" % i, (A - 2 * r, 4, 13.2), (x + A / 2, 0, 6.6), tas, .04)); o.append(kutu("vk3%d" % i, (.02 + A / 2 - r, 4, 5.2), (x + r + (A / 2 - r) / 2, 0, 15.6), tas, 0)); o.append(kutu("vk4%d" % i, (.02 + A / 2 - r, 4, 5.2), (x - r - (A / 2 - r) / 2, 0, 15.6), tas, 0))
    return o + [kutu("vkb", (A - 2 * r, 4, 13.2), (-(n / 2) * A, 0, 6.6), tas, .04), kutu("vku", (n * A + 3, 4.6, .7), (0, 0, 18.5), tas, .05)]
def stat():
    o = []; d = boya("statd", (.36, .37, .38), .7); v, f = [], []; K = 60
    for k in range(K + 1): a = 2 * math.pi * k / K; c, s = math.cos(a), math.sin(a); e = (abs(c) ** 4 + abs(s) ** 4) ** -.25; v += [(52 * c * e, 38 * s * e, 0), (58 * c * e, 44 * s * e, 21), (40 * c * e, 27 * s * e, 24.5), (39 * c * e, 26 * s * e, 22.5)]
    f = [(4 * k + j, 4 * k + 4 + j, 4 * k + 5 + j, 4 * k + 1 + j) for k in range(K) for j in range(3)]; o.append(nesne("sg", v, f, d, False)); o.append(torna("sg2", [(1., 3), (1., 5.5)], isikM("statk", (1., .74, .44), 1.6), n=60)); o[-1].scale = (57.5, 43.5, 1)
    for x in (-50, 50):
        for y in (-36, 36): o += [boru("sd%d%d" % (x, y), [(x * 1.12, y * 1.1, -.2), (x * 1.06, y * 1.04, 36)], .7, d), kutu("sp%d%d" % (x, y), (9, 1., 5.5), (x * 1.06, y * 1.04, 38), isikM("projk%d%d" % (x, y), (.84, .92, 1.), 20.), 0)]
    o.append(kutu("ssis", (74, 48, .5), (0, 0, 24), isikM("ssism", (.62, .80, 1.), .55), 0)); return o
def istasyon():
    o = ev(41, 17, 8, 6.4, 3.2, siva[3], cati[1], False, 2, 1); d = boya("isd", (.040, .10, .085), .5); o += [kutu("isc", (24, 4.4, .16), (0, -6.4, 3.9), d, .02, (.10, 0, 0))] + [boru("isa%d" % i, [(-10.8 + i * 4.3, -8.2, 0), (-10.8 + i * 4.3, -8.2, 3.5), (-10.8 + i * 4.3, -7.0, 3.85)], .09, d) for i in range(6)] + [silindir("isl%d" % i, .20, .10, isikM("isli%d" % i, (1., .70, .36), 24.), (-8.6 + i * 4.3, -7.4, 3.55), n=20) for i in range(5)] + [silindir("iss", .62, .16, isikM("issa", (1., .90, .72), 2.2), (0, -4.2, 7.2), (math.pi / 2, 0, 0), .01, 40)]; return o
YAPI = [("ev1", 10, lambda: ev(1, 10, 8, 3.4, 3.2, siva[0], cati[0])), ("ev2", 9, lambda: ev(2, 8, 9, 5.6, 3.6, siva[1], cati[1], True, 2)), ("ev3", 12, lambda: ev(3, 12, 8, 6., 3., siva[2], cati[0], False, 2)), ("ev4", 8, lambda: ev(4, 7, 9, 3.2, 3.6, siva[3], cati[3], True)), ("ev5", 11, lambda: ev(5, 11, 8, 5.8, 3.4, siva[5], cati[2], False, 2)), ("ev6", 9, lambda: ev(6, 9, 8, 3.2, 3.0, ahs, cati[3])), ("ahir", 14, ahir), ("istasyon", 25, istasyon), ("apart1", 20, lambda: apart(1, 6, 6, siva[1])), ("apart2", 16, lambda: apart(2, 9, 5, siva[4], 1)), ("apart3", 22, lambda: apart(3, 5, 7, siva[3])), ("fabrika", 36, fabrika), ("kilise", 27, kilise), ("cami", 32, cami), ("sukulesi", 22, sukulesi), ("pilon", 30, pilon), ("denizfeneri", 26, denizfeneri), ("kale", 36, kale), ("yeldeg", 20, yeldeg), ("viyaduk", 46, viyaduk), ("stat", 120, stat)]
def ISIK(is_):
    S = C.scene; w = bpy.data.worlds.new("d"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    if is_ == "gok": t = w.node_tree; k = t.nodes.new("ShaderNodeTexCoord"); s = t.nodes.new("ShaderNodeSeparateXYZ"); r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(k.outputs["Generated"], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .0, (.16, .16, .16, 1); e[1].position, e[1].color = .85, (1, 1, 1, 1); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.
    else: bg.inputs[1].default_value = 0.
    if is_ == "gunes": l = bpy.data.lights.new("g", "SUN"); l.energy = 3.4; l.angle = .03; o = bpy.data.objects.new("g", l); S.collection.objects.link(o); o.rotation_euler = (Vector((.86, .42, -.56))).to_track_quat("-Z", "Y").to_euler()
    for l in LAM: l.hide_render = is_ != "isik"; l.visible_camera = False
    for m, guc in PAR: [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = guc if is_ == "isik" else 0.
def sayfa(L, sut, hux=HU, huy=HU, bas=0, say=None):
    """her parça kendi hücresinde, tabanı hücrenin altında"""
    K = {}; sat = math.ceil(len(L) / sut)
    for i, (ad, boy, f) in enumerate(L):
        if say and ad not in say: continue
        o = f(); bpy.context.view_layer.update(); B = [ob.matrix_world @ Vector(c) for ob in o for ob in ([ob] + list(ob.children_recursive)) if ob.type in ("MESH", "CURVE") for c in ob.bound_box]; x0, x1, z1 = min(b.x for b in B), max(b.x for b in B), max(b.z for b in B); w, h = x1 - x0, z1; k = min((hux - .16) / w, (huy - .16) / h); cx, cz = (i % sut + .5) * hux, (sat - 1 - i // sut) * huy + .08; e = bos("h_" + ad, (cx - (x0 + x1) / 2 * k, 0, cz)); [setattr(ob, "parent", e) for ob in o if ob.parent is None]; e.scale = (k,) * 3
        K[ad] = [round(q, 5) for q in (((i % sut) * hux + hux / 2 - w * k / 2 - .03) / (sut * hux), ((sat - 1 - i // sut) * huy) / (sat * huy), ((i % sut) * hux + hux / 2 + w * k / 2 + .03) / (sut * hux), ((sat - 1 - i // sut) * huy + .11 + h * k) / (sat * huy), (w * k + .06) / k, (.11 + h * k) / k, .08 / k)]
    return K, sut * hux, sat * huy
def kamera(W_, H_, egim=.0):
    k = bpy.data.cameras.new("k"); k.type = "ORTHO"; k.ortho_scale = max(W_, H_); k.clip_end = 1e5; o = bpy.data.objects.new("k", k); C.scene.collection.objects.link(o); o.location = (W_ / 2, -400, H_ / 2); o.rotation_euler = (math.pi / 2 - egim, 0, 0); C.scene.camera = o; return o
def ciz(cik, en, boy, orn):
    MK.ayar(en, orn); S = C.scene; S.render.resolution_y = boy; S.render.film_transparent = True; S.render.image_settings.color_mode = "RGBA"; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.transparent_max_bounces = 8; S.render.filepath = cik; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    t = time.time(); sf, is_, cik = sys.argv[1:4]; ol = float(sys.argv[4]) if len(sys.argv) > 4 else .25; orn = int(sys.argv[5]) if len(sys.argv) > 5 else 16; say = os.environ.get("YALNIZ"); say = say.split(",") if say else None; MK.sahne()
    if sf in ("agac", "yapi"): ORTAM(); SIVA(); K, W_, H_ = sayfa({"agac": AGAC, "yapi": YAPI}[sf], 8 if sf == "agac" else 7, say=say)
    else: import manzara2 as M2; K, W_, H_ = M2.kur(sf, sys.modules["__main__"])
    if is_ == "veri": json.dump({"boy": [round(W_ * PX), round(H_ * PX)], "p": K}, open(cik, "w"), separators=(",", ":")); print(len(K), W_, H_)
    else: kamera(W_, H_); ISIK(is_); ciz(cik, round(W_ * PX * ol), round(H_ * PX * ol), orn)
    print("SÜRE", round(time.time() - t, 1))
