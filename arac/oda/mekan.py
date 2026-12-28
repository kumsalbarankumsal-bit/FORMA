"""MEKÂNLAR · soyunma odası, zirve salonu, kupa koridoru. python mekan.py <ad> <iş> <çıktı> [en] [örnek]
   iş: taban (oda ışığı) · isik (eşyaların kendi ışığı) · hepsi (yalnız bakmak için) · maske (R boya, G şerit, B 1/uzaklık) · veri (json)"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import numpy as np
from bpy_extras.object_utils import world_to_camera_view as W
R = random.Random(5); BOYA, SERIT = set(), set(); OG = {}; I = {"taban": [], "isik": []}; ISIYAN = {"taban": [], "isik": []}
def goz(yer, hedef, lens, f=5.6, odak=None):
    k = bpy.data.cameras.new("goz"); k.lens = lens; k.sensor_width = 36; k.clip_start = .03; k.clip_end = 200; o = bpy.data.objects.new("goz", k); bpy.context.scene.collection.objects.link(o); o.location = yer; o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler(); k.dof.use_dof = True; k.dof.focus_distance = odak or math.dist(yer, hedef); k.dof.aperture_fstop = f; bpy.context.scene.camera = o; return o
def nk(p, z=False): q = W(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return [round(q.x, 5), round(1 - q.y, 5)] + ([round(1 / q.z, 4)] if z else [])
def dik(ad, en, boy, kal, yer, mal, pah=.004):
    """dik duran tahta: damar yukarı gider"""
    return kutu(ad, (boy, en, kal), yer, mal, pah, (0, math.pi / 2, 0) if en >= kal else (0, math.pi / 2, 0))
def isik(grup, *o): I[grup] += list(o); return o[0]
def parla(ad, renk, guc, grup): m = isiyan(ad, renk, guc); ISIYAN[grup].append((m, guc)); return m
def sahne():
    temizle(); S = bpy.context.scene; w = bpy.data.worlds.new("d"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1); return S
def top(yer, r=.11, don=(.5, .9, .3), acik=(.62, .60, .55), koyu=(.016, .017, .020)):
    import bmesh; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.object; o.name = "top"; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=.3512, offset_type="OFFSET", affect="VERTICES", segments=1, profile=.5); bm.to_mesh(o.data); bm.free(); o.data.materials.append(deri("topa", acik, .42)); o.data.materials.append(deri("topk", koyu, .42))
    for p in o.data.polygons: p.material_index = 1 if len(p.vertices) == 5 else 0; p.use_smooth = True
    x = o.modifiers.new("i", "EDGE_SPLIT"); x.split_angle = .01; s = o.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = s.render_levels = 4; o.modifiers.new("c", "CAST").factor = 1.; so = o.modifiers.new("so", "SOLIDIFY"); so.thickness = -.05; be = o.modifiers.new("be", "BEVEL"); be.width = .030; be.segments = 4; be.limit_method = "ANGLE"; be.angle_limit = .7; o.scale = (r,) * 3; o.location = yer; o.rotation_euler = don; return o
def polyester(ad, renk=(.80, .80, .79)):
    m = M(ad); v = m.kor((1, 1, 1)); w1 = m.n("TexWave", bands_direction="X"); w1.inputs["Scale"].default_value = 260; w2 = m.n("TexWave", bands_direction="Z"); w2.inputs["Scale"].default_value = 260; m.l(v, w1.inputs[0]); m.l(v, w2.inputs[0]); h = m.mat("MULTIPLY", w1.outputs[1], w2.outputs[1]); r = m.kar(.22, renk, m.ramp(h, (.1, .5), (.8, 1.15)), "MULTIPLY"); return m.set(renk=r, puruz=.62, kadife=.35, normal=m.kab(h, .22, .0006), yansi=.32)
def rulo(ad, yer, r, boy, mal, don=0.):
    """rulo havlu"""
    n, v, f = 150, [], []
    for i in range(n):
        t = i / (n - 1); a = t * 2 * math.pi * 4.2; q = r * (.12 + .88 * t) * (1 + .02 * math.sin(a * 3 + t * 9))
        for y in (-boy / 2, boy / 2): v.append((q * math.cos(a), y, q * math.sin(a)))
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]; o = nesne(ad, v, f, mal, uv=[(q[0], q[1]) for q in v]); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = r * .16; o.location = yer; o.rotation_euler = (0, 0, don); return o
def yastik(ad, b, yer, mal, sis=.018, n=16):
    """dolgun deri minder: dört köşe, yumuşak bombe, kenar dikişi"""
    x, y, z = b; v, f = [], []; N = n + 1
    for s in (1, -1):
        for j in range(N):
            for i in range(N):
                u, w = i / n * 2 - 1, j / n * 2 - 1; e = (1 - abs(u) ** 7) * (1 - abs(w) ** 7); X = x / 2 * u * (1 - .012 * abs(w) ** 6); Y = y / 2 * w * (1 - .012 * abs(u) ** 6); v.append((X, Y, s * (z / 2 * e ** .33 * (1 if e > 0 else 0)) + (sis * (1 - u * u) * (1 - w * w) if s > 0 else 0) + .0016 * math.sin(9 * u + 5 * w) * e * s))
    for s in (0, 1):
        for j in range(n):
            for i in range(n): a = s * N * N + j * N + i; q = (a, a + 1, a + N + 1, a + N); f.append(q if s == 0 else q[::-1])
    o = nesne(ad, v, f, mal); o.location = yer; m = o.modifiers.new("w", "WELD"); m.merge_threshold = .0004; o.modifiers.new("s", "SUBSURF").render_levels = 1; kn = boru(ad + "k", [(x / 2 * a * .994, y / 2 * b_ * .994, 0) for a, b_ in [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]], .0035, mal, True); kn.data.splines[0].order_u = 2; kn.location = yer; return o
# ═══ SOYUNMA ODASI ═══
def soyunma():
    S = sahne(); GEN, YA, DER = .80, 4.90, .56; XS = [(i - 2.5) * GEN for i in range(6)]
    ceviz = ahsap("ceviz", (.012, .0065, .004), (.044, .023, .012), (.098, .056, .030), tahta=.40); citam = ahsap("cita", (.014, .008, .005), (.054, .029, .015), (.110, .064, .034), tahta=.050); siyah = boya("siyah", (.012, .012, .013), .50, .15, 60); mind = deri("minder", (.018, .017, .017), .42); pirinc = metal("pirinc", (.62, .42, .19), .26, .5, .2, 80); celik = metal("celik", (.50, .51, .52), .26, .8, .2, 90)
    # zemin: koyu cilalı beton, yer yer ıslak
    m = M("zemin"); g = m.gur(m.kor((1, 1, 1)), 1.1, 9, .62); g2 = m.gur(m.kor((1, 1, 1)), 46, 6, .6); isl = m.ramp(m.gur(m.kor((1, 1, 1), yer=(3, 1, 0)), .72, 6, .6), (.44, 0.), (.60, 1.)); zem = m.set(renk=m.kar(isl, m.ramp(g, (.3, (.034, .034, .036)), (.7, (.074, .073, .072))), (.020, .020, .022)), puruz=m.kar(isl, m.ramp(g2, (.3, .32), (.7, .50)), .075), normal=m.kab(g2, .10, .001), yansi=.5)
    kutu("zemin", (9, 9, .1), (0, 2, -.05), zem, 0)
    for x in (-1.2, 1.2): kutu("derz%d" % x, (.004, 9, .002), (x, 2, .0005), siyah, 0)
    kutu("derzy", (9, .004, .002), (0, 2.9, .0005), siyah, 0)
    duv = boya("duvar", (.105, .112, .118), .82, .35, 34, .10, (.08, .08, .085)); kutu("arka", (9, .1, 3.2), (0, YA + .06, 1.6), duv, 0); kutu("tavan", (9, 9, .1), (0, 2, 2.95), boya("tavan", (.020, .021, .023), .9), 0)
    for s in (-1, 1): kutu("yan%d" % s, (.1, 9, 3.2), (s * 3.55, 2, 1.6), duv, 0)
    kutu("onduvar", (9, .1, 3.2), (0, -2.4, 1.6), duv, 0)
    npz = np.load(os.environ.get("FORMA", "/home/user/cizim/mekan/forma.npz")); ff = [tuple(int(i) for i in q) for q in npz["f3"]] + [tuple(int(i) for i in q) for q in npz["f4"]]; duz = npz["duz"]; mm = int(npz["m"])
    bez, sbez = polyester("bez"), polyester("bezserit"); BOYA.add("bez"); SERIT.add("bezserit"); havlu = kumas("havlu", (.56, .54, .50), 240, guc=.9); asko = ahsap("aski", (.06, .034, .018), (.16, .10, .055), (.28, .19, .11), tahta=.2); Q, KU, IS = [], [], []
    YF = YA - .235   # formanın asıldığı düzlem
    for i, x in enumerate(XS):
        # arka: ince dikey çıtalar
        n = 15
        for j in range(n): dik("c%d_%d" % (i, j), .0405, 1.52, .018, (x - (GEN - .05) / 2 + (j + .5) * (GEN - .05) / n, YA - .012, 1.215), citam, .0035)
        kutu("arkapan%d" % i, (GEN, .01, 1.9), (x, YA - .001, 1.2), siyah, 0)
        kutu("raf%d" % i, (GEN - .036, DER - .06, .034), (x, YA - DER / 2 + .03, 1.985), ceviz, .004); kutu("ustkapak%d" % i, (GEN - .044, .022, .36), (x, YA - DER + .05, 2.21), ceviz, .004); silindir("dugme%d" % i, .011, .020, pirinc, (x + .30, YA - DER + .038, 2.09), (math.pi / 2, 0, 0))
        # ışık çubuğu: rafın altında, öne yakın
        kutu("led%d" % i, (GEN - .13, .012, .006), (x, YA - DER + .100, 1.962), parla("led%d" % i, kelvin(3500), 18., "isik"), .001); kutu("ledkap%d" % i, (GEN - .05, .010, .030), (x, YA - DER + .078, 1.955), siyah, .002)
        l = alan("li%d" % i, (x, YA - DER + .105, 1.950), (x, YA - .20, 1.10), GEN - .16, .02, 9.5, kelvin(3700)); l.data.spread = 2.5; isik("isik", l); l2 = alan("lb%d" % i, (x, YA - DER - .55, 2.86), (x, YA - DER + .1, .5), .05, .05, 15., kelvin(3600), "SPOT"); l2.data.spot_size = .62; l2.data.spot_blend = .8; isik("isik", l2)
        # isim plakası
        kutu("plaka%d" % i, (.40, .006, .072), (x, YA - DER + .034, 2.265), metal("pl%d" % i, (.075, .072, .068), .34, .4, .2, 120), .0016)
        # askı çubuğu ve askı
        silindir("kanca%d" % i, .0055, .165, pirinc, (x, YA - .02, 1.875), (math.pi / 2, 0, 0)); boru("askitel%d" % i, [(x, YA - .165, 1.880), (x + .012, YF + .062, 1.898), (x + .018, YF + .02, 1.880), (x + .004, YF, 1.862), (x, YF, 1.820)], .0022, celik); ab = nesne("aski%d" % i, *[(lambda p: ([(a, b, c) for a, c in p for b in (-.0075, .0075)], [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * len(p)), (2 * k + 2) % (2 * len(p))) for k in range(len(p))] + [tuple(range(0, 2 * len(p), 2))[::-1], tuple(range(1, 2 * len(p), 2))]))([(-.165, -.050), (-.09, -.022), (0, .006), (.09, -.022), (.165, -.050), (.168, -.066), (.09, -.044), (0, -.022), (-.09, -.044), (-.168, -.066)])][0], asko, False); ab.location = (x, YF, 1.812); be = ab.modifiers.new("b", "BEVEL"); be.width = .004; be.segments = 3
        # forma
        a = npz["v%d" % (i % 3)].astype("f8").copy(); 
        if i % 2: a[:, 0] *= -1
        fs = [q[::-1] for q in ff] if i % 2 else ff; o = nesne("forma%d" % i, [tuple(q) for q in a], fs, bez); o.data.materials.append(sbez); ko = np.concatenate([duz, duz])
        for p in o.data.polygons:
            c = ko[list(p.vertices)].mean(0); kolu = (abs(c[0]) - .30) * .88 + (-c[1] - .262) * .62   # kol ağzına uzaklık
            if (abs(c[0]) < .095 and c[1] > -.055 + .35 * abs(c[0])) or c[1] < -.752 or (abs(c[0]) > .27 and kolu > .040): p.material_index = 1
        so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .0012; sb = o.modifiers.new("sb", "SUBSURF"); sb.levels = sb.render_levels = 1; o.location = (x, YF, 1.815); o.rotation_euler = (0, 0, R.uniform(-.045, .045)); bpy.context.view_layer.update()
        kosa = [(-.215, -.735), (.215, -.735), (.215, -.055), (-.215, -.055)]; sg = -1 if i % 2 else 1; kn = [int(np.argmin(np.hypot(duz[:, 0] - sg * u, duz[:, 1] - w))) for u, w in kosa]; Q.append([c for k in kn for c in o.matrix_world @ Vector(a[k])]); 
        # minder, altta dolap ve krampon
        yastik("minder%d" % i, (GEN - .030, .44, .085), (x, YA - DER + .235, .495), mind); 
        kr = BOT(i, x, YA - DER + .19, siyah, pirinc)
        if i in (0, 3): [rulo("havlu%d_%d" % (i, j), (x - .20 + j * .115 + .0, YA - .26, 2.050), .046, .30, havlu, .04 * j) for j in range(3)]
        if i in (1, 4): kutu("kutu%d" % i, (.33, .24, .13), (x + .02, YA - .28, 2.068), boya("karton%d" % i, (.055, .040, .028), .8), .003)
        if i == 2: rulo("havlum", (x + .22, YA - .36, .590), .052, .30, havlu, .5)
        if i == 4: top((x - .20, YA - .33, .642), .108, (.3, .2, 1.1))
        KU.append([(x - GEN / 2 + .03, YA - DER, .42), (x + GEN / 2 - .03, YA - .30, 2.32)]); IS.append((x, YF, 1.45))
    kutu("bankon", (6 * GEN, .035, .085), (0, YA - DER + .022, .405), ceviz, .005); kutu("bank", (6 * GEN, .50, .03), (0, YA - .29, .435), siyah, 0); kutu("altarka", (6 * GEN, .02, .40), (0, YA - .02, .20), siyah, 0); kutu("altraf", (6 * GEN, .42, .018), (0, YA - .24, .095), siyah, .002)
    for i in range(7): x = (i - 3) * GEN; dik("dikme%d" % i, DER, 2.40, .036, (x, YA - DER / 2, 1.20), ceviz, .004).rotation_euler = (0, math.pi / 2, 0); kutu("ayak%d" % i, (.036, .44, .4), (x, YA - .24, .2), siyah, 0)
    kutu("tac", (6 * GEN + .09, DER + .05, .055), (0, YA - DER / 2 - .01, 2.425), ceviz, .006)
    # yanlarda düz ahşap kaplama
    for s in (-1, 1):
        for j in range(3): dik("yankap%d%d" % (s, j), .355, 2.44, .024, (s * (3 * GEN + .22 + j * .36), YA - .02, 1.22), ceviz, .003)
    # sağda tünele açılan kapı: soğuk ışık
    kutu("kapisov", (.12, 1.16, 2.24), (3.50, 2.10, 1.12), siyah, .006); kutu("kapiisik", (.02, .98, 2.10), (3.432, 2.10, 1.06), parla("tunelisik", (.55, .74, 1.), 3.5, "taban"), 0); isik("taban", alan("tunel", (3.38, 2.10, 1.15), (.4, 3.0, .3), .94, 2.0, 190., (.52, .72, 1.)))
    # solda taktik tahtası
    kutu("tahtacer", (.04, 1.62, 1.06), (-3.48, 3.05, 1.52), celik, .006); kutu("tahta", (.012, 1.56, 1.00), (-3.456, 3.05, 1.52), boya("beyaztahta", (.60, .62, .62), .16, .02, 20, 0, vernik=.6), .002)
    # ortada alçak sıra: önde, hafif yumuşak
    yastik("sira", (1.70, .42, .075), (-1.55, 3.05, .455), deri("sirad", (.030, .024, .020), .38)); kutu("sirag", (1.62, .34, .05), (-1.55, 3.05, .395), ceviz, .004); [boru("sa%d%d" % (a, b), [(-1.55 + a * .70, 3.05 + b * .13, .38), (-1.55 + a * .74, 3.05 + b * .15, .0)], .014, celik) for a in (-1, 1) for b in (-1, 1)]; top((-1.02, 3.04, .608), .11, (1.1, .4, .2)); rulo("havlus", (-2.02, 3.03, .548), .052, .32, havlu, .25)
    for k, x in enumerate((-1.46, -1.38)): torna("sise%d" % k, yumusak([(.0001, 0), (.030, 0), (.034, .006), (.034, .135), (.030, .150), (.018, .158), (.018, .172)], 2), M("su%d" % k).set(renk=(.62, .74, .80), puruz=.12, gecir=.55, ior=1.33), (x, 3.10 - k * .06, .498), n=40); silindir("kapak%d" % k, .020, .022, boya("kapakb%d" % k, (.02, .10, .32), .3), (x, 3.10 - k * .06, .668))
    silindir("bant", .036, .024, boya("bant", (.78, .77, .74), .7), (-1.66, 2.98, .498)); torna("bantdelik", [(.018, .0245), (.018, .001)], siyah, (-1.66, 2.98, .498))
    # tavanda iki ışık çizgisi
    for x in (-1.3, 1.3): kutu("cizgi%d" % x, (.045, 3.6, .02), (x, 1.9, 2.892), parla("cz%d" % x, kelvin(4600), 2.4, "taban"), .002); isik("taban", alan("cza%d" % x, (x, 1.9, 2.87), (x, 1.9, 0), .05, 3.6, 150., kelvin(4500)))
    goz((0, .40, 1.46), (0, YA, 1.26), 27.5, 5.6, YA - .40 - .3)
    pq = [[c for u, w in ((-.195, 2.231), (.195, 2.231), (.195, 2.299), (-.195, 2.299)) for c in (x + u, YA - DER + .030, w)] for x in XS]; return {"ad": [[c for u, w in ((-1.9, 2.545), (1.9, 2.545), (1.9, 2.835), (-1.9, 2.835)) for c in (u, YA + .008, w)]], "yazi": Q, "plaka": pq, "kutu": KU, "isik": IS, "tahta": [[c for y, z in ((2.29, 1.04), (3.81, 1.04), (3.81, 2.00), (2.29, 2.00)) for c in (-3.449, y, z)]]}
def BOT(i, x, y, siyah, pir):
    """bir çift krampon: yandan bakan sade kalıp"""
    d = deri("krampon%d" % i, ((.016, .016, .018), (.050, .050, .054), (.018, .018, .020), (.030, .012, .012), (.016, .016, .018), (.040, .042, .050), 0, 0, 0, (.02, .02, .02))[i], .30); tab = boya("taban%d" % i, (.10, .10, .11), .35)
    for s in (-1, 1):
        kes = [(0., .030, .070, .062), (.03, .036, .085, .085), (.07, .035, .098, .100), (.10, .034, .092, .082), (.14, .036, .064, .050), (.19, .042, .046, .040), (.24, .043, .038, .036), (.275, .032, .030, .030), (.292, .012, .018, .020)]; v, f = [], []; n = 18
        for (yy, g, h, h2) in kes:
            for k in range(n): a = 2 * math.pi * k / n; cx = math.copysign(abs(math.cos(a)) ** .75, math.cos(a)); cz = math.copysign(abs(math.sin(a)) ** .8, math.sin(a)); v.append((g * cx, -yy, .020 + (h if cz > 0 else .012) * cz))
        f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(kes) - 1) for k in range(n)] + [tuple(range(n)), tuple(range((len(kes) - 1) * n, len(kes) * n))[::-1]]; o = nesne("bot%d%d" % (i, s), v, f, d); o.modifiers.new("s", "SUBSURF").render_levels = 2; o.location = (x + s * .062 + .02, y + .16, .106 + .012); o.rotation_euler = (0, 0, s * .10 + R.uniform(-.06, .06)); bag(kutu("botb%d%d" % (i, s), (.050, .10, .010), (0, -.115, .078), boya("bag%d" % i, (.7, .7, .7), .8), .004), o).rotation_euler = (.42, 0, 0)
        [bag(silindir("dis%d%d%d" % (i, s, q), .006, .012, tab, (u, -w, -.002)), o) for q, (u, w) in enumerate(((-.022, .03), (.022, .03), (-.026, .20), (.026, .20), (0, .26)))]
# ═══ ZİRVE SALONU ═══ 45 koltuk: altı dersin yedişer koltuğu, ortada TOK ile makalenin üç koltuğu
def zirve():
    S = sahne(); CX, CY = 0., 1.; RD = (5.0, 6.6, 8.2); ZK = (0., .42, .84); YAY = math.radians(55); SEK = 2 * YAY / 6; BOS_ = math.radians(1.5)
    ceviz = ahsap("ceviz", (.030, .017, .010), (.118, .068, .038), (.215, .138, .082), tahta=.60); fin = ahsap("fin", (.085, .054, .032), (.250, .172, .108), (.400, .295, .195), tahta=.09); siyah = boya("siyah", (.012, .012, .013), .45, .1, 60); der = deri("koltuk", (.014, .062, .088), .38); derm = deri("sumen", (.016, .030, .032), .42); pir = metal("pirinc", (.66, .45, .21), .24, .5, .2, 80); celik = metal("celik", (.50, .51, .53), .22, .7, .2, 90); kag = kagit("evrak", (.80, .78, .73)); hali = kumas("hali", (.040, .062, .082), 320, guc=.9); tas = M("tas"); g = tas.gur(tas.kor((1, 1, 1)), 95., 6, .65, .1); tas.set(renk=tas.ramp(g, (.34, (.040, .043, .048)), (.52, (.075, .080, .088)), (.66, (.135, .140, .150))), puruz=.13, yansi=.55); tas = tas.m
    P = lambda r, a, z: (CX + r * math.sin(a), CY + r * math.cos(a), z)
    def yay(ad, r0, r1, z0, z1, a0, a1, mal, n=40, uv=False):
        """halka dilimi: dolu, köşeli"""
        v = [P(r, a0 + (a1 - a0) * i / n, z) for i in range(n + 1) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]; f = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(n) for k in range(4)] + [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]; o = nesne(ad, v, f, mal, False, uv=[(q[0], q[1]) for q in v]); b = o.modifiers.new("p", "BEVEL"); b.width = .006; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = .9; return o
    kutu("zemin", (30, 30, .1), (0, 4, -.05), hali, 0); silindir("ortatas", 3.9, .012, tas, (CX, CY, 0), n=160); [torna("halka%d" % i, [(r, .0125), (r + .03, .0125)], pir, (CX, CY, 0.0005), n=200) for i, r in enumerate((3.45, 3.80))]
    for t in (1, 2):
        yay("basamak%d" % t, RD[t] - 1.02, RD[t] + (1.5 if t == 1 else 3.2), 0, ZK[t], -YAY - .30, YAY + .30, hali, 90); yay("burun%d" % t, RD[t] - 1.05, RD[t] - .99, ZK[t] - .03, ZK[t] + .012, -YAY - .30, YAY + .30, pir, 90); yay("bled%d" % t, RD[t] - 1.043, RD[t] - 1.028, ZK[t] - .052, ZK[t] - .040, -YAY - .30, YAY + .30, parla("basi%d" % t, kelvin(3600), 7., "taban"), 90)
    # koltuk biçimi bir kez kurulur, kopyalanır
    def koltuk_():
        n, m, v, f = 20, 22, [], []
        for yuz in (0, 1):
            for j in range(m + 1):
                t = j / m; z = .44 + .72 * t; w = .285 * (1 - .10 * t ** 3) * (1 - .55 * max(0, t - .88) / .12 * .5)
                for i in range(n + 1):
                    u = i / n * 2 - 1; e = max(0, (1 - abs(u) ** 8) * (1 - abs(2 * t - 1) ** 14)) ** .4; ku = .10 * u * u; kal = .052 * e * (1 - .28 * math.exp(-((t - .30) / .035) ** 2) - .28 * math.exp(-((t - .58) / .035) ** 2) - .22 * math.exp(-((t - .80) / .03) ** 2)); y = .20 + .11 * t * t - ku + (-kal if yuz == 0 else .030 * e); v.append((w * u, y, z))
            for j in range(m):
                for i in range(n): a = yuz * (n + 1) * (m + 1) + j * (n + 1) + i; q = (a, a + 1, a + n + 2, a + n + 1); f.append(q if yuz == 0 else q[::-1])
        o = nesne("sirt", v, f, der); o.modifiers.new("w", "WELD").merge_threshold = .004; o.modifiers.new("s", "SUBSURF").render_levels = 1; l = [o, yastik("otur", (.56, .54, .13), (0, -.02, .47), der, .03)]
        for s in (-1, 1): l += [boru("kol%d" % s, [(s * .315, .20, .70), (s * .325, .02, .71), (s * .322, -.17, .70), (s * .31, -.20, .60), (s * .30, -.19, .46)], .024, der)]
        l += [silindir("ayak", .030, .36, celik, (0, 0, .06)), silindir("taban", .26, .035, celik, (0, 0, .02), pah=.012)]; return l + [c for q in list(l) for c in q.children]
    KL = koltuk_(); extra = [o for o in bpy.data.objects if o.name.startswith("oturk")]; KL += extra; A0 = [o.matrix_world.copy() for o in KL]
    def kopya(l, ana, ad):
        for o in l: q = o.copy(); q.data = o.data; q.name = ad + o.name; bpy.context.scene.collection.objects.link(q); q.parent = ana
    def masagerec():
        """ışık çubuğu, mikrofon, evrak, bardak: hepsi koltuğun önünde (yerel -y masaya bakar)"""
        l = [silindir("lt", .050, .012, pir, (.235, -.60, .760)), silindir("ls", .0065, .30, pir, (.235, -.60, .770)), boru("lk", [(.235, -.60, 1.062), (.10, -.60, 1.075), (-.06, -.60, 1.075)], .0065, pir), kutu("lb", (.30, .050, .020), (.065, -.60, 1.064), pir, .008), kutu("li", (.27, .034, .004), (.065, -.60, 1.0525), parla("lambaicc", kelvin(2950), 26., "isik"), .001)]
        l += [silindir("mt", .034, .022, siyah, (-.20, -.64, .760), pah=.006), boru("mb", [(-.20, -.64, .78), (-.20, -.635, .92), (-.195, -.60, 1.00), (-.185, -.53, 1.04)], .0045, siyah), silindir("mu", .010, .045, siyah, (-.185, -.535, 1.038), (-1.25, 0, 0)), torna("mh", [(.0112, .036), (.0128, .036), (.0128, .042), (.0112, .042)], parla("miki", (1., .16, .10), 6., "isik"), (-.185, -.535, 1.038), (-1.25, 0, 0), 32)]
        l += [kutu("ev", (.215, .300, .004), (.02, -.44, .7605), kag, .0008, (0, 0, .06)), kutu("ev2", (.215, .300, .004), (.028, -.445, .7645), kag, .0008, (0, 0, -.03)), torna("bardak", [(.0001, .004), (.026, .003), (.029, .006), (.032, .098), (.0305, .098), (.0275, .010), (.0001, .009)], camsi("cam", (1, 1, 1), .0, 1.45), (-.10, -.60, .760), n=40)]; return l
    G_ = masagerec(); X, IS, YZ, KU = [], [], [], []
    def koy(a, r, z, i):
        e = bos("k%d" % i, P(r + .62, a, z), (0, 0, -a)); kopya(KL, e, "k%d" % i); e2 = bos("g%d" % i, P(r + .62, a, z), (0, 0, -a)); kopya(G_, e2, "g%d" % i); bpy.context.view_layer.update(); mt = e2.matrix_world; q = mt @ Vector((.065, -.60, 1.046)); l = alan("la%d" % i, q, mt @ Vector((.03, -.50, 0)), .26, .03, 4.2, kelvin(3100)); l.data.spread = 2.7; isik("isik", l); y_ = alan("lz%d" % i, mt @ Vector((.05, -.62, 1.09)), mt @ Vector((0, .25, .95)), .20, .10, 1.1, kelvin(3200)); y_.visible_camera = False; isik("isik", y_); IS.append(tuple(mt @ Vector((.02, -.18, .90))))
    # sıra: ders ders; her dersin yedi koltuğu önden arkaya
    i = 0
    for s in range(6):
        a0, a1 = -YAY + s * SEK + BOS_, -YAY + (s + 1) * SEK - BOS_
        for t, n in enumerate((2, 2, 3)):
            r = RD[t]
            for j in range(n): koy(a0 + (a1 - a0) * (j + .5) / n, r, ZK[t], i); i += 1
            z = ZK[t]; yay("mus%d%d" % (s, t), r - .30, r + .30, z + .728, z + .760, a0, a1, ceviz, 24); yay("sum%d%d" % (s, t), r - .02, r + .27, z + .7595, z + .7615, a0 + .02, a1 - .02, derm, 24); yay("mon%d%d" % (s, t), r - .285, r - .255, z + .02, z + .73, a0 + .004, a1 - .004, ceviz, 24); yay("mser%d%d" % (s, t), r - .292, r - .284, z + .655, z + .672, a0 + .004, a1 - .004, pir, 24)
            for y_ in (a0, a1): e = bos("yn", P(r, y_, z), (0, 0, -y_)); bag(kutu("yan", (.03, .56, .73), (0, 0, .365), ceviz, .004), e)
        am = (a0 + a1) / 2; h = (a1 - a0) * .40; r = RD[0] - .287; YZ.append([c for a, z in ((am - h, .30), (am + h, .30), (am + h, .61), (am - h, .61)) for c in P(r, a, z)]); p = [nk_ for nk_ in (P(RD[0] - .3, a0, .05), P(RD[2] + .8, a1, 2.1))]; KU.append(([min(P(q, a, 0)[k] for q in (RD[0] - .3, RD[2] + .7) for a in (a0, a1)) for k in (0, 1)] + [.1], [max(P(q, a, 0)[k] for q in (RD[0] - .3, RD[2] + .7) for a in (a0, a1)) for k in (0, 1)] + [1.9]))
    a0, a1, r = -.52, .52, 2.55
    for j in range(3): koy(a0 + (a1 - a0) * (j + .5) / 3, r, 0, i); i += 1
    yay("musc", r - .30, r + .30, .728, .760, a0, a1, ceviz, 30); yay("sumc", r - .02, r + .27, .7595, .7615, a0 + .03, a1 - .03, derm, 30); yay("monc", r - .285, r - .255, .02, .73, a0 + .005, a1 - .005, ceviz, 30); yay("mserc", r - .292, r - .284, .655, .672, a0 + .005, a1 - .005, pir, 30)
    for y_ in (a0, a1): e = bos("yn", P(r, y_, 0), (0, 0, -y_)); bag(kutu("yan", (.03, .56, .73), (0, 0, .365), ceviz, .004), e)
    YZ.append([c for a, z in ((-.36, .28), (.36, .28), (.36, .61), (-.36, .61)) for c in P(r - .287, a, z)]); KU.append(((-1.5, CY + 1.9, .1), (1.5, CY + 3.6, 1.3)))
    for o in KL + G_: o.hide_render = True
    # arka duvar: dik ahşap kanatlar, aralarında aşağıdan yukarı ışık
    RW = 11.2; aw = YAY + .42; yay("arkaduvar", RW, RW + .1, 0, 7.4, -aw, aw, boya("arkaboya", (.050, .046, .042), .8), 120); n = 118; A_ = (-.262, .262)
    f0 = dik("fin", .05, 5.9, .20, (0, 0, 0), fin, .008); 
    for j in range(n):
        a = -aw + 2 * aw * (j + .5) / n
        if A_[0] - .012 < a < A_[1] + .012: b, z = (1.02, .51 + .84), None; k = f0.copy(); k.scale = (.20, 1, 1); k.location = P(RW - .12, a, 5.95 + .3); k.rotation_euler = (0, math.pi / 2, 0)
        else: k = f0.copy(); k.location = P(RW - .12, a, .84 + 2.95)
        k.rotation_mode = "XYZ"; k.rotation_euler = (Matrix.Rotation(-a, 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "Y")).to_euler(); bpy.context.scene.collection.objects.link(k)
    f0.hide_render = True
    yay("ustkorn", RW - .40, RW + .1, 6.72, 6.90, -aw, aw, ceviz, 120); yay("altkorn", RW - .42, RW, .84, .98, -aw, aw, ceviz, 120)
    for j in range(26):
        a = -aw + 2 * aw * (j + .5) / 26; e = alan("yu%d" % j, P(RW - .34, a, 1.02), P(RW - .10, a, 5.), .5, .06, 30., kelvin(3500)); isik("taban", e); e = alan("yd%d" % j, P(RW - .36, a, 6.62), P(RW - .08, a, 3.), .5, .06, 26., kelvin(3500)); isik("taban", e)
    # büyük ekran
    ar = RW - .44; yay("ekrancer", ar + .02, ar + .12, 2.05, 5.05, A_[0] - .008, A_[1] + .008, siyah, 40); yay("ekran", ar, ar + .02, 2.12, 4.98, A_[0], A_[1], boya("ekranc", (.010, .012, .015), .16, .02, 20), 40)
    # tavan: iç içe ışık halkaları
    kutu("tavan", (30, 30, .1), (0, 4, 7.45), boya("tavan", (.050, .048, .046), .9), 0)
    for r_, h, g_ in ((3.6, 6.2, 760.), (5.9, 6.75, 1000.)):
        torna("hal%.1f" % r_, [(r_ - .16, 0), (r_ + .16, 0), (r_ + .16, .16), (r_ - .16, .16), (r_ - .16, 0)], fin, (CX, CY + 2.2, h), n=200); torna("hai%.1f" % r_, [(r_ - .12, -.004), (r_ + .12, -.004)], parla("hai%.1f" % r_, kelvin(4200), 9., "taban"), (CX, CY + 2.2, h), n=200)
        for j in range(12): a = 2 * math.pi * j / 12; e = alan("ha%.1f%d" % (r_, j), (CX + r_ * math.sin(a), CY + 2.2 + r_ * math.cos(a), h - .02), (CX + r_ * math.sin(a), CY + 2.2 + r_ * math.cos(a), 0), r_ * .5, .24, g_ / 12, kelvin(4300)); e.rotation_euler = (0, 0, -a); e.visible_camera = False; isik("taban", e)
    goz((0, -3.35, 3.05), (0, 7.2, 1.62), 25.5, 7.1, 8.4)
    h = (A_[1] - A_[0]) / 2 * .97; return {"yazi": YZ, "ekran": [[c for a, z in ((-h, 2.18), (h, 2.18), (h, 4.92), (-h, 4.92)) for c in P(ar - .004, a, z)]], "kutu": KU, "isik": IS}
# ═══ KUPA KORİDORU ═══ on niş, on özgün biçim; hiçbiri gerçek bir kupanın kopyası değildir
def koridor():
    S = sahne(); GEN, YA = 1.0, 3.55; XS = [(i - 2.5) * GEN for i in range(5)]; ZS = (1.80, .80); NY = .80; DER = .50; H = .82
    ceviz = ahsap("ceviz", (.022, .012, .007), (.090, .050, .028), (.170, .104, .060), tahta=.45); siyah = boya("siyah", (.012, .012, .013), .5, .15, 60); kad = kumas("kadife", (.020, .052, .070), 500, kadife=.7, guc=.4); gum = metal("gumus", (.88, .87, .84), .075, .5, .10, 60); alt = metal("altin", (.93, .66, .26), .11, .5, .12, 60); bron = metal("bronz", (.50, .27, .13), .24, .7, .2, 50); celik = metal("celik", (.50, .51, .53), .20, .7, .2, 90); mer = M("mermer"); g = mer.gur(mer.kor((1, 1, 1)), 9., 10, .68, 1.6); mer.set(renk=mer.ramp(g, (.40, (.012, .013, .015)), (.55, (.026, .027, .030)), (.60, (.42, .40, .36)), (.635, (.03, .03, .033))), puruz=.09, yansi=.6); mer = mer.m; kri = camsi("kristal", (.97, .99, 1.), .0, 1.52); kir = kumas("kurdele", (.36, .020, .028), 260, guc=.5); lac = kumas("kurdele2", (.014, .040, .16), 260, guc=.5)
    m = M("zemin"); g = m.gur(m.kor((1, 1, 1)), 95., 6, .65, .1); gz = m.set(renk=m.ramp(g, (.34, (.060, .062, .066)), (.52, (.105, .108, .114)), (.66, (.170, .172, .178))), puruz=.085, yansi=.55); kutu("zemin", (24, 34, .1), (4, 8, -.05), gz, 0)
    for k in range(-6, 14): kutu("dx%d" % k, (.004, 34, .002), (k * 1.2, 8, .0004), siyah, 0)
    for k in range(-3, 18): kutu("dy%d" % k, (24, .004, .002), (4, k * 1.2, .0004), siyah, 0)
    duv = boya("duvar", (.115, .120, .124), .7, .25, 40); kutu("tavan", (24, 34, .1), (4, 8, 3.25), boya("tavanb", (.07, .07, .072), .9), 0)
    XL, XR = XS[0] - GEN / 2, XS[-1] + GEN / 2
    # niş duvarı: önde ahşap çerçeve
    kutu("nisarka", (XR - XL + .2, .04, 2.4), ((XL + XR) / 2, YA + DER + .02, 1.55), kad, 0)
    for z0, h, ad in ((0, ZS[1], "alt"), (ZS[1] + H, ZS[0] - ZS[1] - H, "orta"), (ZS[0] + H, 3.2 - ZS[0] - H, "ust")): kutu("kus" + ad, (XR - XL + 3.2, DER + .05, h), ((XL + XR) / 2 - 1.55, YA + DER / 2 + .025, z0 + h / 2), ceviz, .004)
    for i in range(6): x = XL + i * GEN; dik("dik%d" % i, GEN - NY, 3.2, DER + .05, (x, YA + DER / 2 + .025, 1.6), ceviz, .004).rotation_euler = (0, math.pi / 2, 0); bpy.data.objects["dik%d" % i].dimensions = (3.2, GEN - NY, DER + .05)
    kutu("solduvar", (3.2, DER, 3.2), (XL - 1.70, YA + DER / 2 + .02, 1.6), ceviz, .004)
    IS, PL, KU, no = [], [], [], 0
    for z in ZS:
        for x in XS:
            kutu("tab%d" % no, (NY, DER, .02), (x, YA + DER / 2 + .02, z + .010), kad, .002); kutu("cer%d" % no, (NY + .03, .012, .014), (x, YA - .008, z + .004), alt, .002); kutu("cus%d" % no, (NY + .03, .012, .014), (x, YA - .008, z + H - .004), alt, .002)
            [kutu("cy%d%d" % (no, s), (.014, .012, H), (x + s * (NY / 2 + .006), YA - .008, z + H / 2), alt, .002) for s in (-1, 1)]
            kutu("nled%d" % no, (NY - .12, .05, .006), (x, YA + .10, z + H - .004), parla("nl%d" % no, kelvin(3600), 9., "isik"), .001); a1 = alan("na%d" % no, (x, YA + .11, z + H - .012), (x, YA + .24, z), NY - .14, .06, 7.5, kelvin(3600)); a1.data.spread = 2.4; isik("isik", a1); a2 = alan("nb%d" % no, (x, YA + .03, z + H - .02), (x, YA + .30, z + .22), NY - .10, .03, 3.4, kelvin(4600)); a2.visible_camera = False; a2.visible_glossy = False; isik("isik", a2)
            c = nesne("cam%d" % no, [(x - NY / 2, YA, z), (x + NY / 2, YA, z), (x + NY / 2, YA, z + H), (x - NY / 2, YA, z + H)], [(0, 1, 2, 3)], camduz("vitrin%d" % no), False)
            IS.append((x, YA + .2, z + H * .46)); PL.append([q for u, w in ((-.36, -.088), (.36, -.088), (.36, -.022), (-.36, -.022)) for q in (x + u, YA - .004, z + w)]); KU.append(((x - NY / 2, YA, z - .1), (x + NY / 2, YA, z + H))); no += 1
    def kaide(x, z, b=.17, h=.085, mal=None): kutu("kaide", (b, b, h), (x, YA + .26, z + .02 + h / 2), mal or mer, .004); kutu("kaidep", (b * .62, .004, h * .42), (x, YA + .26 - b / 2 - .002, z + .02 + h / 2), pl, .001); return z + .02 + h
    pl = metal("plaket", (.80, .62, .32), .22, .4, .1, 120); Y = YA + .26
    def K(k):
        """bir önceki nişin eşyasını büyütür, sıradakinin yerini verir"""
        if k and BU: buyut(k - 1)
        BU.clear(); BU.update(o.name for o in bpy.data.objects); return XS[k % 5], ZS[k // 5]
    BU = set(); OLC = (1.32, 1.34, 1.36, 1.42, 1.34, 1.30, 1.45, 1.32, 1.45, 1.16)
    def buyut(k):
        x, z = XS[k % 5], ZS[k // 5] + .02; e = bos("nis%d" % k, (x, Y, z)); e.scale = (OLC[k],) * 3; T_ = Matrix.Translation(-Vector((x, Y, z)))
        for o in list(bpy.data.objects):
            if o.name not in BU and o is not e and o.parent is None: o.parent = e; o.matrix_parent_inverse = T_
    # 0 lig: ince uzun gümüş kupa, köşeli kulplar
    x, z = K(0); z = kaide(x, z); torna("lig", yumusak([(.0001, .0), (.060, .0), (.058, .010), (.020, .030), (.013, .075), (.022, .100), (.013, .118), (.036, .150), (.074, .215), (.088, .300), (.092, .395), (.104, .425), (.106, .430), (.098, .430), (.084, .390), (.080, .300), (.030, .165), (.0001, .160)], 4), gum, (x, Y, z), n=128); [boru("likul%d" % s, [(x + s * .078, Y, z + .225), (x + s * .150, Y, z + .245), (x + s * .158, Y, z + .330), (x + s * .152, Y, z + .395), (x + s * .094, Y, z + .400)], .0075, gum) for s in (-1, 1)]; torna("likus", [(.0885, .285), (.0925, .290), (.0935, .305), (.0915, .312)], alt, (x, Y, z), n=128)
    # 1 yerel kupa: kapaklı altın tas
    x, z = K(1); z = kaide(x, z, .19, .07); torna("yer", yumusak([(.0001, 0), (.072, 0), (.070, .012), (.026, .034), (.018, .060), (.030, .082), (.085, .120), (.128, .175), (.140, .225), (.144, .232), (.136, .234), (.0001, .234)], 4), alt, (x, Y, z), n=128); torna("yek", yumusak([(.142, .236), (.140, .246), (.118, .275), (.070, .300), (.026, .312), (.014, .325), (.022, .345), (.012, .362), (.018, .378), (.0001, .398)], 4), alt, (x, Y, z), n=128); [boru("yekul%d" % s, [(x + s * .118, Y, z + .155), (x + s * .190, Y, z + .165), (x + s * .205, Y, z + .225), (x + s * .170, Y, z + .262), (x + s * .138, Y, z + .226)], .0085, alt) for s in (-1, 1)]
    # 2 kıta: burulan üç kuşak, tepede kristal
    x, z = K(2); z = kaide(x, z, .16, .06)
    for q in range(3):
        v, f = [], []; n = 60
        for i in range(n + 1): t = i / n; a = q * 2.094 + t * 3.4; r = .050 + .052 * t ** 1.6 + .018 * math.cos(t * 3.14) ** 2; w = .036 - .012 * t; [v.append((r * math.cos(a + s * w / r * .5), r * math.sin(a + s * w / r * .5), .40 * t)) for s in (-1, 1)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; o = nesne("kus%d" % q, v, f, gum); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .007; o.modifiers.new("b", "BEVEL").width = .002; o.location = (x, Y, z)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.066, location=(x, Y, z + .445)); o = bpy.context.object; o.data.materials.append(kri); [setattr(p, "use_smooth", True) for p in o.data.polygons]; torna("kih", [(.098, .395), (.106, .395), (.106, .406), (.098, .406), (.098, .395)], alt, (x, Y, z), n=128)
    # 3 dünya: çok halkalı altın gök küresi
    x, z = K(3); z = kaide(x, z, .17, .10); torna("dus", yumusak([(.0001, 0), (.056, 0), (.050, .012), (.016, .034), (.012, .090), (.024, .118), (.0001, .124)], 4), alt, (x, Y, z), n=96)
    for q, (a, b, r) in enumerate(((0, 0, .150), (1.57, 0, .150), (1.57, 1.57, .150), (.41, 0, .139), (1.15, .6, .139))): t_ = torna("dh%d" % q, [(r - .004, -.009), (r + .004, -.009), (r + .004, .009), (r - .004, .009), (r - .004, -.009)], alt, (x, Y, z + .275), (a, 0, b), n=160)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.060, location=(x, Y, z + .275)); o = bpy.context.object; o.data.materials.append(alt); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    # 4 avrupa: gümüş ayakta kristal dikit
    x, z = K(4); z = kaide(x, z, .18, .05); torna("avs", yumusak([(.0001, 0), (.070, 0), (.064, .018), (.040, .060), (.046, .085), (.0001, .085)], 4), gum, (x, Y, z), n=96); n = 7; v = [(.046 * math.cos(2 * math.pi * i / n), .046 * math.sin(2 * math.pi * i / n), 0) for i in range(n)] + [(.078 * math.cos(2 * math.pi * (i + .5) / n), .078 * math.sin(2 * math.pi * (i + .5) / n), .17) for i in range(n)] + [(.052 * math.cos(2 * math.pi * i / n + .2), .052 * math.sin(2 * math.pi * i / n + .2), .33 + .03 * math.sin(i * 2.1)) for i in range(n)] + [(.010, 0, .415)]; f = [tuple(range(n))[::-1]] + [t for i in range(n) for t in ((i, (i + 1) % n, n + i), ((i + 1) % n, n + (i + 1) % n, n + i), (n + i, n + (i + 1) % n, 2 * n + (i + 1) % n), (n + i, 2 * n + (i + 1) % n, 2 * n + i), (2 * n + i, 2 * n + (i + 1) % n, 3 * n))]; o = nesne("dikit", v, f, kri, False); o.location = (x, Y, z + .083)
    # 5 boğaz: iki ayaklı köprü, çelik halatlar
    x, z = K(5); z = kaide(x, z, .20, .06); bpy.data.objects[-1] if False else None; kutu("kopyol", (.50, .034, .008), (x, Y, z + .110), celik, .002)
    for s in (-1, 1): [boru("ay%d%d" % (s, t), [(x + s * .135, Y + t * .020, z), (x + s * .135, Y + t * .015, z + .34)], .0068, gum) for t in (-1, 1)]; [kutu("bg%d%.2f" % (s, h), (.012, .044, .010), (x + s * .135, Y, z + h), gum, .002) for h in (.16, .25, .335)]
    for t in (-1, 1):
        ip = [(x + u * .50 - .25, Y + t * .016, z + (.120 + .21 * ((u * .50 - .25) / .135) ** 2 if abs(u * .5 - .25) < .135 else .33 - (.33 - .118) * (abs(u * .5 - .25) - .135) / .115)) for u in [i / 40 for i in range(41)]]; boru("halat%d" % t, ip, .0026, gum); [boru("as%d%d" % (t, i), [(p[0], p[1], z + .112), p], .0011, gum, cöz=2) for i, p in enumerate(ip) if i % 2 == 0]
    # 6 altın krampon
    x, z = K(6); z = kaide(x, z, .30, .085, ceviz); [setattr(q, "name", "gk" + q.name) for q in ()]; BOT(9, x, Y, siyah, alt); ob = [o for o in bpy.data.objects if o.name.startswith("bot91")]; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("bot9-1") or (o.parent and o.parent.name.startswith("bot9-1"))]; o = bpy.data.objects["bot91"]; o.data.materials.clear(); o.data.materials.append(alt); [(c.data.materials.clear(), c.data.materials.append(alt)) for c in o.children]; o.location = (x - .13, Y, z + .014); o.rotation_euler = (0, 0, math.pi / 2 + .12); o.scale = (1.05,) * 3
    # 7 gümüş tepsi, ayaklıkta
    x, z = K(7); z = kaide(x, z, .24, .05); o = torna("tepsi", yumusak([(.0001, .004), (.110, .004), (.140, .010), (.178, .026), (.190, .030), (.192, .034), (.178, .034), (.138, .018), (.108, .010), (.0001, .010)], 2), gum, (x, Y + .04, z + .205), (math.radians(76), 0, 0), n=160); [torna("tepk%d" % i, [(r, .0112), (r + .0022, .0128), (r + .0044, .0112)], alt, (x, Y + .04, z + .205), (math.radians(76), 0, 0), n=160) for i, r in enumerate((.040, .092))]; [boru("say%d" % s, [(x + s * .07, Y - .06, z + .002), (x + s * .07, Y - .02, z + .030), (x + s * .07, Y + .075, z + .008), (x + s * .07, Y + .10, z + .17)], .005, alt) for s in (-1, 1)]
    # 8 maç topu
    x, z = K(8); z = kaide(x, z, .20, .06); torna("tophalka", [(.058, .0), (.070, .0), (.066, .030), (.060, .030), (.058, .0)], alt, (x, Y, z), n=96); top((x, Y, z + .125), .112, (.4, .7, .2), (.66, .60, .48), (.050, .028, .016))
    # 9 madalyalar
    x, z = K(9); kutu("panoc", (.56, .02, .56), (x, YA + .40, z + .32), ceviz, .004); kutu("panok", (.50, .006, .50), (x, YA + .388, z + .32), kad, .001)
    for j, (u, ku_, me_) in enumerate(((-.155, lac, bron), (0., kir, alt), (.155, lac, gum))):
        for s in (-1, 1): o = nesne("ser%d%d" % (j, s), [(x + u + s * .040 - .015, YA + .380, z + .55), (x + u + s * .040 + .015, YA + .380, z + .55), (x + u + s * .004 + .013, YA + .376, z + .30), (x + u + s * .004 - .013, YA + .376, z + .30)], [(0, 1, 2, 3)], ku_, False, uv=[(0, 0), (.03, 0), (.03, .25), (0, .25)]); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .0014
        torna("mad%d" % j, yumusak([(.0001, .004), (.036, .004), (.040, .006), (.047, .010), (.050, .006), (.050, 0), (.0001, 0)], 2), me_, (x + u, YA + .374, z + .245), (math.pi / 2, 0, 0), n=96); torna("madh%d" % j, [(.026, .0042), (.0275, .0056), (.029, .0042)], me_, (x + u, YA + .374, z + .245), (math.pi / 2, 0, 0), n=96)
    buyut(9)
    # sağda uzanan koridor
    X2 = XR + 2.65; kutu("sagduvar", (.2, 30, 3.3), (X2 + .1, 9, 1.65), duv, 0); kutu("solic", (.2, 24, 3.3), (XR + .14, YA + 12.05, 1.65), duv, 0); kutu("koseg", (.30, DER + .08, 3.2), (XR + .13, YA + DER / 2 + .01, 1.6), ceviz, .006)
    for k in range(6):
        y = 2.4 + k * 2.9; kutu("kl%d" % k, (1.5, .10, .02), ((XR + X2) / 2 + .1, y, 3.19), parla("kli%d" % k, kelvin(4500), 9., "taban"), .002); isik("taban", alan("kla%d" % k, ((XR + X2) / 2 + .1, y, 3.17), ((XR + X2) / 2 + .1, y, 0), 1.5, .10, 95., kelvin(4500)))
        if k: kutu("cr%d" % k, (.03, .96, 1.26), (X2 - .012, y - 1.3, 1.66), siyah, .004); kutu("cri%d" % k, (.012, .86, 1.16), (X2 - .030, y - 1.3, 1.66), boya("poster%d" % k, ((.10, .13, .16), (.17, .09, .06), (.07, .12, .10), (.14, .13, .10), (.09, .09, .14), (.12, .12, .12))[k], .35), .001)
    kutu("son", (2.7, .1, 3.3), ((XR + X2) / 2, 20.3, 1.65), parla("sonisik", (.62, .80, 1.), 2.4, "taban"), 0)
    for x in (-1.6, .9): kutu("on%.1f" % x, (1.8, .10, .02), (x, 1.2, 3.19), parla("oni%.1f" % x, kelvin(3900), 5., "taban"), .002); isik("taban", alan("ona%.1f" % x, (x, 1.2, 3.17), (x, 1.6, 0), 1.8, .10, 120., kelvin(4200)))
    kutu("arkaduvar", (24, .1, 3.3), (4, -3.2, 1.65), duv, 0)
    goz((-.12, -1.72, 1.56), (.18, YA, 1.44), 24.2, 6.3, YA + 1.77)
    return {"plaka": PL, "kutu": KU, "isik": IS}
SAHNE = {"soyunma": soyunma, "zirve": zirve, "koridor": koridor}
# ═══ ÇİZİM ═══
def ayar(en, orn):
    S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = orn; c.use_adaptive_sampling = True; c.adaptive_threshold = .01; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.blur_glossy = .6; S.render.resolution_x = en; S.render.resolution_y = round(en * .625); S.view_settings.view_transform = "Standard"; f = S.render.image_settings; f.file_format = "OPEN_EXR"; f.color_depth = "16"
def yak(is_):
    for g, l in I.items():
        ac = is_ in (g, "hepsi")
        for o in l: o.hide_render = not ac
        for m, guc in ISIYAN[g]: [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = guc if ac else 0.
def maske(cik, en):
    S = bpy.context.scene; ayar(en, 24); S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = 0; S.camera.data.dof.use_dof = False; f = S.render.image_settings; f.color_depth = "32"; S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t = m.node_tree; t.nodes.clear(); c = t.nodes.new("ShaderNodeCameraData"); dv = t.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[0].default_value = 1.; t.links.new(c.outputs["View Z Depth"], dv.inputs[1]); cm = t.nodes.new("ShaderNodeCombineColor"); cm.inputs[0].default_value = 1. if m.name in BOYA else 0.; cm.inputs[1].default_value = 1. if m.name in SERIT else 0.; t.links.new(dv.outputs[0], cm.inputs[2]); e = t.nodes.new("ShaderNodeEmission"); t.links.new(cm.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    for g in I: [setattr(o, "hide_render", True) for o in I[g]]
    S.render.filepath = cik; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    t = time.time(); ad, is_, cik = sys.argv[1:4]; D = SAHNE[ad](); en = int(sys.argv[4]) if len(sys.argv) > 4 else 960; orn = int(sys.argv[5]) if len(sys.argv) > 5 else 24; S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1600, 1000; bpy.context.view_layer.update()
    if is_ == "veri":
        def dort(l): return [[c for k in range(0, 12, 3) for c in nk(q[k:k + 3])] for q in l]
        def kut(l): r = []; [r.append((lambda P: [round(min(p[0] for p in P), 4), round(min(p[1] for p in P), 4), round(max(p[0] for p in P), 4), round(max(p[1] for p in P), 4)])([nk((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])) for a, b in l]; return r
        C_ = S.camera; O_ = {k: (kut(v) if k == "kutu" else [nk(p, True) for p in v] if k in ("isik", "nokta") else dort(v)) for k, v in D.items()}; O_["odak"] = round(1 / C_.data.dof.focus_distance, 4); json.dump(O_, open(cik, "w"), separators=(",", ":"))
    elif is_ == "maske": maske(cik, en)
    else:
        ayar(en, orn); yak(is_); KS = os.environ.get("KESIT"); r_ = S.render
        if KS: r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = map(float, KS.split(","))
        r_.filepath = cik; bpy.ops.render.render(write_still=True)
    print("SÜRE", round(time.time() - t, 1))
