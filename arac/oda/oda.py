"""HOCANIN MASASI · gece yarısı kulüp odası. python oda.py <çıktı.exr> <en> <örnek> <ışık,ışık…|hepsi> [glb]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *
import bpy; DK = os.environ.get("DOKU", "/home/user/cizim/doku"); R = random.Random(7); Z = .76
def kur():
    temizle(); global C; S = bpy.context.scene; col = S.collection
    w = bpy.data.worlds.new("d"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    # ── malzeme ──
    masa = ahsap("masa", leke=((-.555, -.13, .041), (-.520, -.105, .041), (.655, -.075, .042))); koyuA = ahsap("koyuahsap", (.010, .006, .004), (.034, .019, .011), (.070, .042, .025), tahta=9.); duvar = boya("duvar", (.030, .050, .042), .72, .30, 45, .22, (.05, .075, .065)); cerc = boya("cerceve", (.016, .020, .022), .42, .10, 70, .75, (.12, .085, .06)); emaye = boya("emaye", (.012, .058, .042), .20, .03, 30, .55, (.05, .045, .04), .8); beyazE = boya("emayeic", (.80, .77, .70), .34, .02, 30); pirinc = metal("pirinc", (.72, .46, .17), .24, .6, .22, 60); celik = metal("celik", (.56, .57, .58), .20, .8, .20, 90); krom = metal("krom", (.78, .79, .80), .09, .5, .16, 120); siyahP = boya("siyahplastik", (.010, .010, .011), .38, .12, 400); sumen = deri("sumen", (.012, .030, .022), .50, ((.318, .085, .003, .0405), (.352, .055, .003, .0405))); kag = kagit(); kagK = kagit("kagitkenar", (.60, .53, .41)); kapak = deri("kapak", (.055, .018, .010), .42); seram = boya("seramik", (.52, .50, .45), .16, .02, 20, .30, (.10, .07, .05), .9); cay = M("cay").set(renk=(.030, .008, .002), puruz=.02, yansi=.6); kursun = boya("kalemboya", (.42, .26, .03), .30, .02, 40, .35, (.35, .22, .10), .4); odun = boya("kalemucu", (.42, .25, .12), .8); grafit = boya("grafit", (.02, .02, .022), .35); bant = kumas("bant", (.42, .012, .016), 160, guc=.7); serit = kumas("serit", (.015, .020, .060), 200, guc=.6); mant = boya("mantar", (.30, .18, .09), .9, .5, 220)
    # ── oda kabuğu ──
    kutu("masaustu", (2.6, 1.02, .045), (0, .17, Z - .0225), masa, .006, par=4); kutu("masaalni", (2.6, .03, .12), (0, -.31, Z - .10), koyuA, .004)
    kutu("denizlik", (4.6, .26, .05), (0, .82, .86), koyuA, .008); kutu("altduvar", (4.6, .05, .9), (0, .73, .42), duvar, 0); [kutu("lambri%d" % i, (.0985, .012, .9), (-1.75 + i * .10, .699, .42), duvar, .0032) for i in range(36)]
    for x in (-2.05, 2.05): kutu("yan%d" % x, (.12, 4, 3), (x, -.4, 1.4), duvar, 0)
    kutu("arka", (4.6, .1, 3), (0, -2.6, 1.4), duvar, 0); kutu("tavan", (4.6, 4, .1), (0, -.6, 2.72), duvar, 0); kutu("zemin", (4.6, 4, .1), (0, -.6, -.05), koyuA, 0)
    for z, h in ((.915, .06), (2.35, .09)): kutu("yatay%d" % (z * 100), (4.2, .075, h), (0, .955, z), cerc, .004)
    for x in (-1.98, -.86, .86, 1.98): kutu("dikey%d" % (x * 100), (.055, .075, 1.5), (x, .955, 1.65), cerc, .004); kutu("cita%d" % (x * 100), (.018, .02, 1.5), (x + .036, .925, 1.65), cerc, .002)
    kol = silindir("mandal", .008, .10, pirinc, (.86, .905, 1.16), (0, 0, 0)); silindir("mandalt", .015, .012, pirinc, (.86, .918, 1.17), (math.pi / 2, 0, 0))
    cam_ = camduz("pencerecam")
    for i, (yy, eg) in enumerate(((.9500, .0), (.9640, .0022))): o = nesne("cam%d" % i, [(-2, 0, -.72), (2, 0, -.72), (2, 0, .72), (-2, 0, .72)], [(0, 1, 2, 3)], cam_, False); o.location = (0, yy, 1.64); o.rotation_euler = (eg, 0, eg)
    cek = kumas("ceket", (.020, .026, .044), 420, guc=.3); v, f = [], []; n = 72; kat = 16
    for j in range(kat + 1):
        t = j / kat; z = 1.78 - .86 * t; g = .19 + .05 * t + (.05 * (1 - t) ** 6) * -1; 
        for i in range(n): a = 2 * math.pi * i / n; k = 1 + (.05 + .17 * t) * math.sin(9 * a + 1.2 * t) * .5 + .08 * t * math.sin(17 * a); v.append((g * math.cos(a) * (1 if j else .35) * (1 + .05 * k), .085 * math.sin(a) * k * (1 if j else .4), z + (.03 if j == 0 else 0)))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(kat) for i in range(n)]; ck = nesne("ceket", v, f, cek, uv=[(q[0], q[2]) for q in v]); ck.location = (.95, -2.40, 0)
    for q in (-1, 1): bag(boru("kol%d" % q, [(q * .15, 0, 1.70), (q * .25, -.01, 1.52), (q * .27, .02, 1.28), (q * .25, .03, 1.06)], .055, cek), ck)
    kutu("askilik", (.9, .03, .10), (.95, -2.53, 1.80), koyuA, .006); kutu("kapiaralik", (.10, .02, 2.05), (-.95, -2.545, 1.03), isiyan("koridor", kelvin(3300), .22), 0); kutu("kapi", (.86, .05, 2.05), (-1.44, -2.52, 1.03), koyuA, .006)
    # ── sümen, defter ──
    kutu("sumen", (.92, .56, .006), (.015, .115, Z + .003), sumen, .0028); kutu("sumenkenar", (.94, .58, .003), (.015, .115, Z + .0015), kapak, .0014)
    D = bos("defter", (.0, .125, Z + .0062), (0, 0, math.radians(2.2))); en, boy, kal = .262, .352, .013
    sagK, solK = resim("sayfasag", DK + "/sayfa_sag.png"), resim("sayfasol", DK + "/sayfa_sol.png")
    def sayfa(yon, ad, dz=0., kay=0., en=en, mal_=None):
        mal_ = mal_ or (sagK if yon > 0 else solK)
        n, m = 40, 24; v, f, uv = [], [], []
        for j in range(m + 1):
            for i in range(n + 1):
                t = i / n; y = (j / m - .5) * boy; x = t * en; z = kal * (1 - math.exp(-t * 9)) * (1 - .30 * t ** 2.2) + .0075 * math.exp(-((t - .16) / .15) ** 2) - .0035 * t ** 6 + .0016 * math.sin(3 * t + 2.2 * j / m) * t + dz + (.0022 * max(0, (t - .80) / .2) ** 2 * max(0, (.42 - j / m) / .42) ** 1.5 * 13 if yon > 0 else .0022 * max(0, (t - .84) / .16) ** 2 * max(0, (j / m - .7) / .3) * 5); v.append((yon * (x + .0006), y + kay, z + .0015)); uv.append((t if yon > 0 else 1 - t, j / m))
        for j in range(m):
            for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1) if yon > 0 else (a, a + n + 1, a + n + 2, a + 1))
        return bag(nesne(ad, v, f, mal_, uv=uv), D)
    def blok(yon):
        # sayfa kalınlığı: kenardan görünen yaprak destesi
        n = 40; v, f = [], []
        for j, y in enumerate((-boy / 2, boy / 2)):
            for i in range(n + 1): t = i / n; z = kal * (1 - math.exp(-t * 9)) * (1 - .30 * t ** 2.2) + .0075 * math.exp(-((t - .16) / .15) ** 2) - .0035 * t ** 6; v += [(yon * t * (en - .001), y, z + .001), (yon * t * (en + .0015), y, .0012)]
        k = 2 * (n + 1)
        for i in range(n): a = 2 * i; f += [(a, a + 1, a + 3, a + 2), (k + a, k + a + 2, k + a + 3, k + a + 1)]
        a = 2 * n; f.append((a, a + 1, k + a + 1, k + a)); o = nesne("yaprak%d" % yon, v, f, yk); return bag(o, D)
    y_ = M("yaprakkenar"); w1 = y_.gur(y_.kor((3, 3, 2300)), 1., 3, .85); yk = y_.set(renk=y_.ramp(w1, (.34, (.24, .19, .12)), (.58, (.78, .71, .58))), puruz=.9, normal=y_.kab(w1, .8, .0008))
    for q in (-1, 1):
        blok(q)
        for i in range(7): o = sayfa(q, "alt%d%d" % (q, i), -.0010 - i * .00045, R.uniform(-.0012, .0012), en + R.uniform(-.0010, .0016), kag); o.rotation_euler = (0, 0, R.uniform(-.0035, .0035))
        sayfa(q, "sayfa_sol" if q < 0 else "sayfa_sag")
    bag(kutu("defterkapak", (en * 2 + .018, boy + .014, .0024), (0, 0, .0004), kapak, .001), D); bag(boru("ayrac", [(.004, .17, .016), (.006, .05, .0205), (.004, -.10, .0185), (.012, -.185, .012), (.022, -.225, .0006), (.030, -.262, .0004)], .0019, bant), D)
    # kurşun kalem
    K = bos("kalem", (.300, .115, Z + .0085), (0, 0, math.radians(74))); n6 = []; g = nesne("kalemgovde", [(x, .0036 * math.cos(math.pi / 3 * i), .0036 * math.sin(math.pi / 3 * i)) for x in (-.075, .070) for i in range(6)], [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], kursun, False); bag(g, K); bag(torna("kalemuc", [(.0036, 0), (.0011, .014)], odun, (.070, 0, 0), (0, math.pi / 2, 0), 24), K); bag(torna("kalemgrafit", [(.0011, .0138), (.00015, .0185)], grafit, (.070, 0, 0), (0, math.pi / 2, 0), 16), K); bag(silindir("kalembilezik", .0041, .012, pirinc, (-.087, 0, 0), (0, math.pi / 2, 0), .0005, 24), K); bag(silindir("silgi", .0037, .010, boya("silgi", (.42, .13, .11), .8), (-.096, 0, 0), (0, math.pi / 2, 0), .0012, 24), K)
    # ── lamba ──
    lx, ly = -.60, .43; torna("lambataban", yumusak([(.0001, .030), (.020, .030), (.050, .026), (.082, .016), (.088, .006), (.088, 0)], 4), emaye, (lx, ly, Z)); silindir("lambagobek", .014, .035, pirinc, (lx, ly, Z + .028)); p0, p1, p2 = (lx, ly, Z + .06), (lx - .10, ly - .05, Z + .33), (-.345, .235, Z + .475)
    for k in (-.008, .008): boru("kol1%d" % (k * 1e3), [(p0[0], p0[1] + k, p0[2]), (p1[0], p1[1] + k, p1[2])], .0036, celik); boru("kol2%d" % (k * 1e3), [(p1[0], p1[1] + k, p1[2]), (p2[0], p2[1] + k, p2[2])], .0036, celik)
    for p in (p0, p1, p2): silindir("mafsal%d" % (p[2] * 1e3), .011, .030, pirinc, (p[0], p[1] + .015, p[2]), (math.pi / 2, 0, 0))
    yay = []; 
    for i in range(170): t = i / 169; a = t * 2 * math.pi * 17; b = Vector(p0).lerp(Vector(p1), .16 + t * .34); yay.append((b.x + .0052 * math.cos(a), b.y + .020 + .0052 * math.sin(a), b.z + .0012 * math.sin(a)))
    boru("yay", yay, .0008, celik, cöz=2)
    B = bos("baslik", (-.300, .205, Z + .462)); yon = (Vector((-.02, .06, Z)) - Vector(B.location)).normalized(); B.rotation_euler = yon.to_track_quat("-Z", "Y").to_euler()
    dis = yumusak([(.0165, .118), (.020, .112), (.024, .085), (.036, .062), (.066, .030), (.088, .000), (.0895, -.004)], 4); bag(torna("abajurdis", dis, emaye, n=96), B); bag(torna("abajuric", [(r - .0016, z) for r, z in dis], beyazE, n=96), B); bag(torna("abajurkenar", [(.0878, -.004), (.0898, -.0052), (.0902, -.0036), (.0890, -.002)], pirinc, n=96), B); bag(silindir("duy", .0135, .040, pirinc, (0, 0, .088)), B); bag(torna("ampul", yumusak([(.0001, -.004), (.018, .002), (.026, .022), (.020, .044), (.012, .060), (.012, .074)], 4), isiyan("ampul", kelvin(2750), 60.), n=48), B)
    # ── fincan (porselen kupa) ──
    mx, my = .425, .285; silindir("altlik", .050, .004, mant, (mx, my, Z), pah=.001); torna("kupa", yumusak([(.0001, .0035), (.030, .003), (.037, .006), (.0405, .020), (.0415, .060), (.0420, .090), (.0428, .0935), (.0414, .0945), (.0398, .092), (.0388, .060), (.0372, .018), (.028, .0085), (.0001, .0080)], 4), seram, (mx, my, Z + .004), n=96); silindir("caysivi", .0390, .0008, cay, (mx, my, Z + .080), pah=.0002); boru("kulp", [(mx + .038, my - .010, Z + .082), (mx + .060, my - .017, Z + .086), (mx + .074, my - .021, Z + .064), (mx + .068, my - .019, Z + .036), (mx + .038, my - .010, Z + .024)], .0056, seram)
    # çay izi: ağızdan aşağı süzülmüş
    iz = M("cayizi").set(renk=(.085, .035, .012), puruz=.35, yansi=.5)
    for a_, u in ((3.95, .030),): boru("sizinti", [(mx + (.0424 + .0002) * math.cos(a_ + .010 * math.sin(5 * t)), my + .0426 * math.sin(a_ + .010 * math.sin(5 * t)), Z + .0965 - u * t) for t in [i / 7 for i in range(8)]], .0006, iz, cöz=3)
    # lambanın kablosu, ataçlar, silgi kırıntısı
    boru("kablo", [(lx - .02, ly + .080, Z + .006), (lx - .05, ly + .13, Z + .0035), (lx + .06, ly + .19, Z + .0035), (lx + .24, ly + .17, Z + .0035), (lx + .34, ly + .22, Z + .0035), (lx + .36, ly + .30, Z - .02)], .0030, siyahP)
    for x, y, a_ in ((.375, .235, .5), (.392, .172, 1.9), (.60, .335, 2.7)):
        q = bos("atac", (x, y, Z + .0068 if x < .47 else Z + .0010), (0, 0, a_)); bag(boru("at", [(.013, -.0035, 0), (-.010, -.0035, 0), (-.0135, 0, 0), (-.010, .0035, 0), (.010, .0035, 0), (.0132, .0008, 0), (.010, -.0020, .0006), (-.007, -.0020, .0006), (-.0095, .0002, .0006), (-.007, .0020, .0006), (.006, .0020, .0006)], .00048, krom, cöz=3), q)
    kr = boya("kirinti", (.34, .16, .14), .9, .2, 300); vv, ff = [], []
    for i in range(90):
        x, y = .285 + R.gauss(0, .040), -.055 + R.gauss(0, .028); 
        if x < .275 and y > -.055: continue
        a = len(vv); q = R.uniform(.0004, .0011); ug = R.uniform(1., 2.6); ac_ = R.uniform(0, 3.14); vv += [(x + q * ug * math.cos(ac_), y + q * ug * math.sin(ac_), Z + .0066), (x - q * ug * math.cos(ac_), y - q * ug * math.sin(ac_), Z + .0066), (x + q * .5 * math.sin(ac_), y - q * .5 * math.cos(ac_), Z + .0066 + q), (x - q * .5 * math.sin(ac_), y + q * .5 * math.cos(ac_), Z + .0064)]; ff += [(a, a + 2, a + 3), (a + 2, a + 1, a + 3), (a, a + 1, a + 2), (a, a + 3, a + 1)]
    nesne("kirintilar", vv, ff, kr, False)
    # ── telefon ──
    T = bos("telefon", (.560, .005, Z + .0002), (0, 0, math.radians(-11))); bag(kutu("telgovde", (.0745, .158, .0082), (0, 0, .0041), metal("telmetal", (.10, .105, .115), .30, .3), .0036, par=5), T); tc = M("telcam"); pz = tc.gur(tc.kor((1, 1, 1)), 46, 7, .7, .8); cam = tc.set(renk=(.004, .004, .005), puruz=tc.ramp(pz, (.42, .04), (.62, .30)), vernik=1., vpuruz=tc.ramp(pz, (.45, .015), (.66, .16))); bag(kutu("telcam", (.0705, .154, .0008), (0, 0, .0084), cam, .0003), T); ek = isiyan("telekranisik", (.55, .72, 1.), 0.); bag(nesne("telekran", [(-.0338, -.0742, .00885), (.0338, -.0742, .00885), (.0338, .0742, .00885), (-.0338, .0742, .00885)], [(0, 1, 2, 3)], ek, False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), T)
    # ── düdük ve ipi ──
    W = bos("duduk", (-.372, .010, Z + .0195), (0, math.radians(4), math.radians(-28))); W.scale = (1.3,) * 3; r = .0142; pr = [(r * math.cos(a), r * math.sin(a)) for a in [math.radians(90 + 12 * i) for i in range(23)]] + [(.0150, .0052), (.043, .0062), (.0445, .0072), (.0445, .0118), (.043, .0128), (.012, r)]; n = len(pr); v = [(x, y, z) for z in (-.0108, .0108) for x, y in pr]; o = nesne("dudukgovde", v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], krom, False); be = o.modifiers.new("b", "BEVEL"); be.width = .0013; be.segments = 3; be.limit_method = "ANGLE"; be.angle_limit = .5
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    o.modifiers.new("n", "WEIGHTED_NORMAL"); bag(o, W); bag(kutu("dudukyarik", (.0095, .0060, .0180), (.0125, .0125, 0), siyahP, .0004), W); bag(silindir("dudukkapak", .0105, .0010, celik, (0, 0, .0106), pah=.0004), W); bag(silindir("dudukkapak2", .0070, .0016, krom, (0, 0, .0106), pah=.0005), W); bag(boru("dudukhalka", [(-.0165 + .0066 * math.cos(a), .0066 * math.sin(a), 0) for a in [i * math.pi / 4 for i in range(8)]], .0010, celik, True), W)
    ip = [(-.402, .026, Z + .020), (-.420, .016, Z + .012)]; a0 = 0
    for i in range(26): t = i / 25; a = -2.3 + t * 7.6; r = .050 + .040 * math.sin(t * 3.0) + .012 * math.sin(t * 11); ip.append((-.500 + r * 1.35 * math.cos(a) + t * .02, .010 + r * math.sin(a) + t * .05, Z + .0092 + .0032 * (1 if i % 7 == 3 else 0) + .0012 * math.sin(i)))
    ip.append((-.404, .030, Z + .021)); boru("dudukip", ip, .0024, serit)
    # ── kaptan pazubandı ── yumuşak halka, yanı üstüne yatık
    PB = bos("pazubant", (-.385, .275, Z + .0068), (0, 0, math.radians(14))); L, G2 = .190, .066; n, k = 72, 14; v, f, uv = [], [], []
    for kat, zz in ((0, .0007), (1, .0040)):
        t0 = len(v)
        for j in range(k + 1):
            for i in range(n + 1): x, y = i / n - .5, j / k - .5; ss = (2 * x) ** 2; v.append((x * L, y * G2 * (1 + .012 * math.sin(9 * x + kat)), zz + (.0024 * math.sin(6 * x + 1.4 + kat) * (1 - ss) + .0011 * math.sin(15 * x + 4 * y) * (1 - ss) if kat else 0) + (.0016 * (1 - ss) if kat else 0) + .0007 * abs(2 * y) ** 6)); uv.append((x * 3.4, y))
        f += [(t0 + j * (n + 1) + i, t0 + j * (n + 1) + i + 1, t0 + (j + 1) * (n + 1) + i + 1, t0 + (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
    o = bag(nesne("bantkat", v, f, bant, uv=uv), PB); so = o.modifiers.new("k", "SOLIDIFY"); so.thickness = .0014
    for q in (-1, 1): bag(boru("bantkat%d" % q, [(q * L * .5, y * G2, .0024) for y in (-.5, -.2, .2, .5)], .0021, bant), PB)
    beyazK = kumas("beyazbez", (.62, .60, .55), 240, guc=.5); tx = bpy.data.curves.new("C", "FONT"); tx.body = "C"; tx.size = .062; tx.align_x = "CENTER"; tx.align_y = "CENTER"; tx.extrude = .0004; tx.offset = .0016; to = bpy.data.objects.new("bantC", tx); col.objects.link(to); tx.materials.append(beyazK); bag(to, PB); to.location = (0, 0, .0088)
    for q in (-1, 1): bag(kutu("bantserit%d" % q, (L * .97, .0055, .0008), (0, q * .0245, .0066), beyazK, .0002), PB)
    # ── kâğıtlar, not kâğıtları, anahtar, mektup ──
    def yaprak(ad, x, y, ac_, en_=.210, boy_=.297, mal=kag, z=.0004, kiv=.004, tohum=1):
        n, k = 20, 26; rr = random.Random(tohum); a1, a2 = rr.uniform(0, 6), rr.uniform(0, 6); v = [((i / n - .5) * en_, (j / k - .5) * boy_, z + kiv * (max(0, (j / k - .25) / .75) ** 2.4 * (.75 + .5 * i / n) * 1.3 + .10 * (1 + math.sin(3 * i / n + a1) * math.sin(4 * j / k + a2)))) for j in range(k + 1) for i in range(n + 1)]; o = nesne(ad, v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], mal, uv=[(i / n, j / k) for j in range(k + 1) for i in range(n + 1)]); o.location = (x, y, Z); o.rotation_euler = (0, 0, math.radians(ac_)); return o
    yaprak("kagit1", -.72, .10, 24, tohum=2, mal=resim("kadro", DK + "/kadro.png", (.72, .69, .62)), kiv=.005); yaprak("kagit2", -.80, .17, -14, z=.0002, kiv=.003, tohum=3); yaprak("kagit3", .84, .05, -21, z=.0006, kiv=.009, tohum=5); sari = kagit("sari", (.70, .50, .10)); pem = kagit("pembe", (.62, .22, .20))
    yaprak("not1", .275, .335, 7, .076, .076, sari, .0064, .0085, 7); yaprak("not2", -.225, .365, -12, .076, .076, pem, .0064, .0070, 8)
    zar = kagit("zarf", (.52, .42, .27)); bag(kutu("mektup", (.225, .115, .0022), (0, 0, 0), zar, .0008), bos("mektupy", (.760, .245, Z + .0032), (0, 0, math.radians(-9))))
    AN = bos("anahtar", (.675, .10, Z + .0012), (0, 0, .7)); bag(boru("ahalka", [(.0135 * math.cos(i * math.pi / 5), .0135 * math.sin(i * math.pi / 5), .0008) for i in range(10)], .0009, celik, True), AN)
    for i, (ac_, m_) in enumerate(((.4, pirinc), (1.35, celik), (2.5, krom))): q = bos("an%d" % i, (.0135 * math.cos(ac_), .0135 * math.sin(ac_), .0010 + i * .0012), (0, .04 * i, ac_)); bag(q, AN); bag(silindir("ab%d" % i, .0105, .0020, m_, (.012, 0, 0), pah=.0005), q); bag(kutu("ag%d" % i, (.034, .0062, .0020), (.038, 0, .001), m_, .0004), q); [bag(kutu("ad%d%d" % (i, j), (.0032, .0042 - .0008 * (j % 2), .0018), (.040 + .0052 * j, .0042, .001), m_, .0002), q) for j in range(3)]
    # ── taktik tahtası ── pencereye yaslı
    TT = bos("taktik", (-.98, .600, Z + .004), (math.radians(73), 0, math.radians(14))); bag(kutu("tahtacerceve", (.50, .35, .014), (0, .175, 0), koyuA, .004), TT); saha = boya("tahtayuzey", (.018, .085, .050), .30, .02, 60, .15, (.05, .10, .07), .3); bag(kutu("tahtayuzey", (.465, .315, .002), (0, .175, .0076), saha, .0006), TT); cz = boya("tebesir", (.62, .64, .60), .8, .3, 500)
    def ciz(x, y, w_, h_): bag(kutu("cz", (w_, h_, .0003), (x, .175 + y, .0088), cz, 0), TT)
    e = .0022; [ciz(*q) for q in ((0, .142, .42, e), (0, -.142, .42, e), (-.21, 0, e, .284), (.21, 0, e, .284), (0, 0, e, .284), (-.175, .07, .07, e), (-.175, -.07, .07, e), (-.14, 0, e, .14), (.175, .07, .07, e), (.175, -.07, .07, e), (.14, 0, e, .14))]; bag(boru("czd", [(.042 * math.cos(q * math.pi / 8), .175 + .042 * math.sin(q * math.pi / 8), .0088) for q in range(16)], .0011, cz, True), TT)
    kir, mav = boya("mkirmizi", (.42, .02, .02), .25, .02, 40, .1, (.2, .02, .02), .6), boya("mbeyaz", (.70, .70, .66), .25, .02, 40, 0, (.2, .2, .2), .6)
    for i, (x, y) in enumerate(((-.19, 0), (-.13, .09), (-.14, .03), (-.14, -.03), (-.13, -.09), (-.06, .06), (-.075, 0), (-.06, -.06), (.03, .085), (.045, -.01), (.02, -.09))): bag(silindir("mk%d" % i, .0088, .005, kir, (x, .175 + y, .0086), pah=.0016, n=32), TT)
    for i, (x, y) in enumerate(((.19, 0), (.12, .085), (.13, .03), (.125, -.035), (.12, -.09), (.075, .05), (.08, -.045))): bag(silindir("mb%d" % i, .0088, .005, mav, (x, .175 + y, .0086), pah=.0016, n=32), TT)
    # ── masa saati ── kadran boş, ibreler canlı çizilir
    ST = bos("saat", (.70, .43, Z + .066), (math.radians(82), 0, math.radians(-22))); bag(torna("saatgovde", yumusak([(.0001, -.040), (.045, -.040), (.060, -.030), (.0635, 0), (.0635, .012), (.0605, .016), (.0575, .012), (.0570, .006)], 4), emaye, n=96), ST); bag(torna("saatcember", [(.0575, .010), (.0600, .0168), (.0640, .0150), (.0645, .010)], pirinc, n=96), ST); v = [(0, 0, .006)] + [(.0572 * math.cos(2 * math.pi * i / 64), .0572 * math.sin(2 * math.pi * i / 64), .006) for i in range(64)]; bag(nesne("saatkadran", v, [(0, i + 1, (i + 1) % 64 + 1) for i in range(64)], boya("kadran", (.70, .65, .54), .6, .02, 200), False, uv=[(.5 + q[0] / .1144, .5 + q[1] / .1144) for q in v]), ST)
    for k in (-.030, .030): boru("saatayak%d" % (k * 100), [(.70 + k, .43, Z + .010), (.70 + k * 1.5, .415, Z + .003)], .0042, pirinc)
    # ── kitaplar, kalemlik ──
    y0 = Z; renkK = ((.040, .012, .012), (.012, .030, .055), (.060, .045, .018), (.018, .038, .024), (.055, .050, .042))
    for i, (kb, kd, kh) in enumerate(((.245, .178, .034), (.235, .170, .026), (.225, .160, .041), (.205, .145, .022))):
        ac_ = math.radians((-33, -28, -36, -21)[i]); K = bos("kitap%d" % i, (1.00 + (0, .006, -.008, .004)[i], .43, y0 + kh / 2), (0, 0, ac_)); mk = kumas("kitapbez%d" % i, renkK[i], 700, guc=.25, kadife=.1); bag(kutu("kt%da" % i, (kb, kd, .003), (0, 0, kh / 2 - .0015), mk, .0012), K); bag(kutu("kt%db" % i, (kb, kd, .003), (0, 0, -kh / 2 + .0015), mk, .0012), K); bag(kutu("kt%dc" % i, (kb, .0035, kh), (0, -kd / 2 + .0017, 0), mk, .0016), K); bag(kutu("kt%dd" % i, (kb - .008, kd - .010, kh - .0065), (0, .003, 0), yk, .001), K); y0 += kh
    torna("kalemlik", [(.0001, .002), (.034, .002), (.036, .004), (.037, .095), (.0355, .0965), (.0345, .095), (.0335, .006), (.0001, .005)], celik, (.335, .47, Z)); 
    for i in range(6): a = R.uniform(0, 6.28); x, y = .335 + .014 * math.cos(a), .47 + .014 * math.sin(a); boru("kk%d" % i, [(x, y, Z + .01), (x + .035 * math.cos(a), y + .02 * math.sin(a), Z + .155 + R.uniform(-.02, .03))], (.0036, .0042, .0036, .005, .0036, .0040)[i], (kursun, siyahP, grafit, celik, kir, siyahP)[i])
    # ── eski top ──
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.object; o.name = "top"; import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=.3512, offset_type="OFFSET", affect="VERTICES", segments=1, profile=.5); yuz = [f.index for f in bm.faces]; bm.faces.ensure_lookup_table(); l5 = bm.faces.layers.int.new("bes")
    for f in bm.faces: f[l5] = 1 if len(f.verts) == 5 else 0
    ks = [e for e in bm.edges]; bm.to_mesh(o.data); bm.free(); tm = deri("topderi", (.40, .37, .31), .55); tk = deri("topkoyu", (.030, .027, .026), .5); o.data.materials.append(tm); o.data.materials.append(tk)
    for p in o.data.polygons: p.material_index = 1 if len(p.vertices) == 5 else 0; p.use_smooth = True
    x = o.modifiers.new("i", "INSET" if False else "EDGE_SPLIT"); x.split_angle = .01; s = o.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = s.render_levels = 4; c = o.modifiers.new("c", "CAST"); c.factor = 1.; so = o.modifiers.new("so", "SOLIDIFY"); so.thickness = -.05; be = o.modifiers.new("be", "BEVEL"); be.width = .030; be.segments = 4; be.limit_method = "ANGLE"; be.angle_limit = .7; o.scale = (.108,) * 3; o.location = (-1.02, .30, Z + .108); o.rotation_euler = (.5, .9, .3); ic = o.copy(); 
    # ── ışıklar ──
    I = {}
    l = bpy.data.lights.new("lamba", "POINT"); l.energy = 5.2; l.color = kelvin(2750); l.shadow_soft_size = .022; o = bpy.data.objects.new("lamba", l); col.objects.link(o); o.parent = B; o.location = (0, 0, -.006); I["lamba"] = [o]; bpy.data.objects["ampul"].visible_shadow = False
    dol = alan("dolgu", (.3, -2.2, 2.45), (0, .1, .8), 2.4, 1.6, 5.2, kelvin(3400)); I["lamba"].append(dol); I["lamba"].append(alan("tahtaisik", (-1.15, .02, 1.42), (-1.02, .62, .92), .25, .25, .62, kelvin(3000)))
    [setattr(q, "visible_glossy", False) or setattr(q, "visible_camera", False) for q in I["lamba"][1:]]; I["projektor"] = [alan("pr1", (-13, 26, 10.5), (0, .3, .8), 1.6, 1.6, 3000, (.78, .90, 1.)), alan("pr2", (17, 30, 11.5), (0, .3, .8), 1.6, 1.6, 3000, (.78, .90, 1.))]; I["gece"] = [alan("gok", (0, 1.25, 1.62), (0, 0, .9), 4.0, 1.35, 3.0, (.16, .30, 1.))]
    I["safak"] = [alan("saf1", (0, 1.3, 1.95), (0, 0, .9), 4.0, .8, 9., (.24, .42, 1.)), alan("saf2", (.6, 1.3, 1.15), (0, -.2, 1.0), 3.6, .30, 6., (1., .42, .16))]
    e = alan("tel", (.560, .005, Z + .012), (.560, .005, Z + 1), .066, .148, .28, (.62, .78, 1.)); e.rotation_euler = (math.pi, 0, 0); I["telefon"] = [e]
    # ── göz ──
    k = bpy.data.cameras.new("goz"); k.lens = 22.; k.sensor_width = 36; k.clip_start = .02; k.clip_end = 400; ko = bpy.data.objects.new("goz", k); col.objects.link(ko); ko.location = (.0, -.660, 1.300); ko.rotation_euler = (Vector((.0, .5, .900)) - Vector(ko.location)).to_track_quat("-Z", "Y").to_euler(); k.dof.use_dof = True; k.dof.focus_distance = .90; k.dof.aperture_fstop = 8.0; S.camera = ko
    return I
def cizim(cik, en, ornek, isik, I, boy=None, saydam=True):
    S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = ornek; c.use_adaptive_sampling = True; c.adaptive_threshold = .008; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.denoising_quality = "HIGH"; c.max_bounces = 9; c.diffuse_bounces = 5; c.glossy_bounces = 5; c.transmission_bounces = 8; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.blur_glossy = .6; S.render.film_transparent = saydam; S.render.resolution_x = en; S.render.resolution_y = boy or round(en * .625); S.render.resolution_percentage = 100; S.view_settings.view_transform = "Standard"; f = S.render.image_settings
    for ad, l in I.items():
        for o in l: o.hide_render = not (isik == "hepsi" or ad in isik.split(","))
    bpy.data.objects["ampul"].hide_render = False; am = bpy.data.materials["ampul"].node_tree.nodes; [n for n in am if n.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = 40. if (isik == "hepsi" or "lamba" in isik.split(",")) else 0.
    f.file_format = "OPEN_EXR"; f.color_depth = "16"; S.render.filepath = cik; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    import time; t = time.time(); I = kur(); KS = os.environ.get("KESIT"); r_ = bpy.context.scene.render
    if KS: r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = map(float, KS.split(","))
    cizim(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], I); print("SÜRE", round(time.time() - t, 1))
