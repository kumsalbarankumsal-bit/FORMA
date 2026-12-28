"""manzara.py'nin devamı: ufuk şeritleri (yana döngülü), nadir görülenler, istasyon ve karşı tren."""
import math, random, numpy as np
from ortak import *
import ortak as OR
_kutu = kutu
def kutu(ad, b, yer, mal, pah=0, don=(0, 0, 0)):
    o = _kutu(ad, b, yer, mal, pah, don)
    if not pah: o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o
P = 40.96
def gurP(x, z, per, t):
    """x'te döngülü eğimli gürültü ve türevleri (per: bir döngüdeki hücre sayısı)"""
    q = np.random.default_rng(t); A = q.uniform(0, 2 * np.pi, (per, 257)); ix, iz = np.floor(x).astype(int), np.floor(z).astype(int); fx, fz = x - ix, z - iz; u, w = fx ** 3 * (fx * (fx * 6 - 15) + 10), fz ** 3 * (fz * (fz * 6 - 15) + 10); du, dw = 30 * fx * fx * (fx * (fx - 2) + 1), 30 * fz * fz * (fz * (fz - 2) + 1)
    def g(a, b): k = A[(ix + a) % per, (iz + b) % 257]; return np.cos(k), np.sin(k)
    ga, gb, gc, gd = g(0, 0), g(1, 0), g(0, 1), g(1, 1); va, vb, vc, vd = ga[0] * fx + ga[1] * fz, gb[0] * (fx - 1) + gb[1] * fz, gc[0] * fx + gc[1] * (fz - 1), gd[0] * (fx - 1) + gd[1] * (fz - 1); k = va - vb - vc + vd
    n = va + u * (vb - va) + w * (vc - va) + u * w * k; dx = ga[0] + u * (gb[0] - ga[0]) + w * (gc[0] - ga[0]) + u * w * (ga[0] - gb[0] - gc[0] + gd[0]) + du * (w * k + vb - va); dz = ga[1] + u * (gb[1] - ga[1]) + w * (gc[1] - ga[1]) + u * w * (ga[1] - gb[1] - gc[1] + gd[1]) + dw * (u * k + vc - va); return n * 1.41, dx * 1.41, dz * 1.41
def yuma(x, z, per, okt, t, kalan=.5):
    s, a, o = 0., 1., 0.
    for i in range(okt): s = s + a * gurP(x / P * per * 2 ** i, z / P * per * 2 ** i, per * 2 ** i, t + i)[0]; o += a; a *= kalan
    return s / o
def asin(x, z, per, okt, t):
    """aşınmış dağ: eğim büyüdükçe küçük ayrıntı azalır (sırt ve oluk çıkar); her yerde sürekli"""
    s, a, dx, dz = 0., 1., 0., 0.
    for i in range(okt): f = per * 2 ** i; n, gx, gz = gurP(x / P * f + i * 7, z / P * f + i * 3.7, f, t + i); k = np.sqrt(n * n + .012 / (1 + i)); r = 1 - k; sg = -n / k; dx = dx + a * gx * sg; dz = dz + a * gz * sg; s = s + a * (r if i else r * r) / (1 + .42 * (dx * dx + dz * dz)); a *= .50
    return s
def yer_(ad, hf, mal, y0, y1, nx=1500, ny=170, renkf=None, yum=True, pay=.12):
    """yükseklik işlevinden arazi örgüsü; renkf köşe rengi (rgb)"""
    n = int(nx * (1 + 2 * pay)); xs = np.linspace(-P * pay, P * (1 + pay), n + 1); ys = y0 + (y1 - y0) * np.linspace(0, 1, ny + 1) ** 1.15; X, Y = np.meshgrid(xs, ys); Z = hf(X, Y); V = np.stack([X, Y, Z], 2).reshape(-1, 3); a = (np.arange(ny)[:, None] * (n + 1) + np.arange(n)[None]).ravel(); F = np.stack([a, a + 1, a + n + 2, a + n + 1], 1); me = bpy.data.meshes.new(ad); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype("f4").ravel()); me.loops.add(len(F) * 4); me.loops.foreach_set("vertex_index", F.astype("i4").ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 4, 4, "i4")); me.polygons.foreach_set("use_smooth", np.full(len(F), yum)); me.update(calc_edges=True)
    if renkf is not None: at = me.color_attributes.new("yr", "FLOAT_COLOR", "POINT"); c = renkf(X, Y, Z).reshape(-1, 3); at.data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).astype("f4").ravel())
    o = bpy.data.objects.new(ad, me); C.scene.collection.objects.link(o); me.materials.append(mal); return o
def yerM(ad, puruz=.95, kab=None, tan=None):
    m = M(ad); at = m.n("Attribute"); at.attribute_name = "yr"; k = m.kor((1, 1, 1)); r = at.outputs["Color"]
    if tan: r = m.kar(tan[1], r, m.ramp(m.gur(k, tan[0], 6, .68), (.25, .45), (.75, 1.5)), "MULTIPLY")
    m.set(renk=r, puruz=puruz, yansi=.12, **({"normal": m.kab(m.gur(k, kab[0], 8, .7), kab[1], kab[2])} if kab else {})); return m.m
def kopya(kay, yerler):
    """kay: [[nesne…]…] örnekler; yerler: (tür, x, y, z, ölçek, dönüş)"""
    for g in kay:
        for o in g: o.location = (0, 0, -900)
    for t, x, y, z, s, r in yerler:
        for o in kay[t]:
            for dx in ((0, P) if x < P * .1 else (0, -P) if x > P * .9 else (0,)): q = bpy.data.objects.new("k", o.data); C.scene.collection.objects.link(q); q.location = (x + dx, y, z); q.scale = (s, s, s); q.rotation_euler = (0, 0, r)
def tepeler(sf, MZ):
    q = np.random.default_rng(7); H_ = 6.4; nokta = lambda hf, x, y: float(hf(np.array([[x]]), np.array([[y]]))[0, 0])
    if sf == "orman":
        hf = lambda X, Y: np.clip(Y / 16, 0, 1) ** .8 * (2.9 + 1.9 * yuma(X, Y * .4, 4, 4, 11) + .5 * yuma(X, Y, 12, 4, 31)) - np.clip((Y - 17) / 9, 0, 1) ** 1.6 * 2.5 - .1
        yer_("ar", hf, yerM("arm", tan=(3., .7)), -.5, 26, 700, 90, lambda X, Y, Z: np.stack([np.full(X.shape, .030), np.full(X.shape, .048), np.full(X.shape, .016)], 2)); kay = [MZ.igneli(51, 1., .20, None, 16, .3, .04, .55), MZ.igneli(52, 1., .24, None, 15, .35, .05, .55), MZ.yayvan(53, 1., MZ.koyuy, .12, (.36, .42), 22, 90, .05), MZ.yayvan(54, 1., MZ.yesil, .12, (.40, .40), 22, 90, .05), MZ.igneli(55, 1., .17, None, 17, .25, .04, .55), MZ.yayvan(56, 1., MZ.solgun, .14, (.34, .40), 20, 90, .05)]; Y_ = []
        n = 5200; X = q.uniform(0, P, n); Yy = q.uniform(.2, 21, n) ** 1.; Z = hf(X[None], Yy[None])[0]; tur = yuma(X[None], Yy[None], 7, 3, 77)[0]
        for i in range(n): ig = tur[i] + q.normal() * .10 > -.03; Y_.append((int(q.choice((0, 1, 4)) if ig else q.choice((2, 3, 5))), X[i], Yy[i], Z[i] - .02, q.uniform(.42, .78) * (1. if ig else .82), q.uniform(0, 6.28)))
        kopya(kay, Y_)
    elif sf == "tarla":
        hf = lambda X, Y: np.clip(Y / 20, 0, 1) ** 1.1 * (2.0 + 1.6 * yuma(X, Y * .5, 3, 3, 5)) + .10 * yuma(X, Y, 9, 3, 8) - np.clip((Y - 21) / 10, 0, 1) ** 1.6 * 2.
        n = 46; px, py = q.uniform(0, P, n), q.uniform(-2, 24, n); RT = np.array([(.105, .150, .035), (.150, .185, .050), (.260, .215, .075), (.330, .260, .095), (.085, .120, .030), (.120, .080, .045), (.200, .220, .065), (.070, .105, .030), (.300, .245, .085)]); rk = q.integers(0, len(RT), n); yn = q.uniform(0, 3.14, n)
        def bol(X, Y):
            d1 = np.full(X.shape, 1e9); d2 = d1.copy(); kim = np.zeros(X.shape, int); wx = X + .5 * yuma(X, Y, 8, 2, 3); wy = Y + .5 * yuma(X, Y, 8, 2, 4)
            for i in range(n): dx = np.abs((wx - px[i] + P / 2) % P - P / 2); d = np.hypot(dx, (wy - py[i]) * 1.25); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); kim = np.where(m, i, kim); d1 = np.where(m, d, d1)
            return kim, d2 - d1
        def rn(X, Y, Z): k, s = bol(X, Y); a = yn[k]; sr = .5 + .5 * np.sin((np.cos(a) * X + np.sin(a) * Y) * 26); c = RT[rk[k]] * (.80 + .28 * sr[..., None]); e = np.clip(1 - s / .10, 0, 1)[..., None]; return c * (1 - e) + np.array([.045, .070, .020]) * e
        yer_("ar", hf, yerM("arm", tan=(2.4, .55)), -.5, 30, 2300, 420, rn); kay = [MZ.yayvan(61, 1., MZ.yesil, .14, (.42, .40), 22, 90, .05), MZ.yayvan(62, 1., MZ.koyuy, .14, (.38, .42), 22, 90, .05), MZ.ince(63, 1., .10, MZ.yesil, 1500), MZ.yayvan(64, 1., MZ.solgun, .16, (.40, .38), 20, 90, .05)]; m = 9000; X, Yy = q.uniform(0, P, m), q.uniform(.6, 22, m); k, s = bol(X[None], Yy[None]); ko = yuma(X[None], Yy[None], 6, 2, 41)[0]; Z = hf(X[None], Yy[None])[0]; kopya(kay, [(int(q.choice((0, 0, 1, 1, 2, 3))), X[i], Yy[i], Z[i] - .02, q.uniform(.20, .40), q.uniform(0, 6)) for i in range(m) if (s[0, i] < .07 and q.uniform() < .6) or ko[i] > .34 or q.uniform() < .006])
        evl = [MZ.ev(71, 10, 8, 3.4, 3.2, MZ.siva[0], MZ.cati[0]), MZ.ev(72, 8, 9, 5.6, 3.6, MZ.siva[1], MZ.cati[1], True, 2), MZ.ev(73, 12, 8, 6., 3., MZ.siva[3], MZ.cati[0], False, 2), MZ.ahir()]; bpy.context.view_layer.update(); ko2 = [(q.uniform(0, P), q.uniform(5, 18)) for _ in range(9)]
        for g in evl: g[:] = [birles(g)]
        kopya(evl, [(int(q.choice((0, 1, 2, 0, 1, 2, 3))), (cx + q.normal() * .75) % P, cy + q.normal() * .6, nokta(hf, cx, cy) + .02, .040, q.normal() * .3) for cx, cy in ko2 for _ in range(int(q.integers(2, 7)))])
    elif sf in ("dag", "kaya"):
        kar = sf == "dag"; H_ = 7.2; zf = lambda Y: np.clip(Y / 13, 0, 1) ** .9
        hf = lambda X, Y: zf(Y) * (.5 + (4.3 if kar else 2.7) * asin(X, Y * 1.1 + 40, 4, 8, 21 if kar else 91) * (.66 + .85 * yuma(X, Y * .1, 3, 2, 61))) - np.clip((Y - 14) / 8, 0, 1) * 2.4 - .1
        def rn(X, Y, Z):
            gy, gx = np.gradient(Z); e = np.hypot(gx / (P * 1.24 / 2350), gy / (23 / 420)); n = yuma(X, Y, 24, 4, 5); s = (.5 + .5 * np.sin(Z * 9 + n * 5))[..., None]; kay = (np.array([.105, .098, .100]) if kar else np.array([.200, .135, .090])) * (1 - .32 * s) * (1 + .5 * n[..., None]); ot = np.array([.045, .062, .024]) if kar else np.array([.120, .105, .050]); k = np.clip((e - .50 - .25 * n) / .4, 0, 1)[..., None]; a = np.clip((Z - (1.7 if kar else 1.9) - n * .8) / .7, 0, 1)[..., None]; c = ot * (1 - k) + kay * k; c = c * (1 - a) + kay * a
            if kar: b = (np.clip((Z - 2.35 - n * .9) / .55, 0, 1) * np.clip((1.75 - e + n * .5 + np.clip(Z - 3.4, 0, 2) * .4) / .45, 0, 1))[..., None]; c = c * (1 - b) + np.array([.74, .78, .84]) * b
            return c
        yer_("ar", hf, yerM("arm", kab=(9., .5, .05), tan=(5., .35)), -.4, 22, 1900, 420, rn)
    elif sf == "tepe":
        H_ = 5.12; hf = lambda X, Y: np.clip(Y / 15, 0, 1) ** .9 * (1.9 + 1.5 * yuma(X, Y * .4, 3, 5, 3, .45) + .35 * asin(X, Y, 8, 4, 9)) - np.clip((Y - 16) / 9, 0, 1) ** 1.5 * 2 - .1
        yer_("ar", hf, yerM("arm", kab=(14., .4, .03), tan=(4., .5)), -.5, 25, 1500, 260, lambda X, Y, Z: np.array([.125, .118, .052]) * (1 + .5 * yuma(X, Y, 10, 4, 6)[..., None]) + np.array([.030, .005, -.004]) * yuma(X, Y, 5, 2, 7)[..., None]); kay = [MZ.cali(81, 1., MZ.koyuy), MZ.yayvan(82, 1., MZ.zeytin, .12, (.44, .38), 20, 90, .05), MZ.ince(83, 1., .085, MZ.servi, 1300)]; m = 2600; X, Yy = q.uniform(0, P, m), q.uniform(.4, 17, m); ko = yuma(X[None], Yy[None], 7, 3, 45)[0]; Z = hf(X[None], Yy[None])[0]; kopya(kay, [(int(q.choice((0, 0, 0, 1, 1, 2))), X[i], Yy[i], Z[i] - .02, q.uniform(.10, .26), q.uniform(0, 6)) for i in range(m) if ko[i] + q.normal() * .15 > .10])
    elif sf == "kum":
        H_ = 5.12
        def hf(X, Y): w = X + 2.4 * yuma(X, Y * .6, 4, 2, 15); a = yuma(w, Y * .7, 5, 1, 16); r = 1 - np.abs(a) * 1.9; r = np.where(a > 0, r, 1 - np.abs(a) * 3.1); return np.clip(Y / 13, 0, 1) * (.75 + 1.9 * np.clip(r, 0, 1) ** 1.35 * (.75 + .5 * yuma(X, Y * .2, 3, 2, 18)) + .22 * yuma(X, Y, 11, 3, 19)) - np.clip((Y - 14) / 9, 0, 1) * 2 - .1
        m = M("kumm"); k = m.kor((1, 1, 1)); w = m.n("TexWave", bands_direction="DIAGONAL"); w.inputs["Scale"].default_value = 7.; w.inputs["Distortion"].default_value = 3.5; m.l(k, w.inputs[0]); m.set(renk=m.kar(.35, (.56, .33, .16), m.ramp(m.gur(k, 1.2, 5), (.3, .7), (.7, 1.25)), "MULTIPLY"), puruz=.95, yansi=.1, normal=m.kab(w.outputs[1], .16, .02)); yer_("ar", hf, m.m, -.4, 23, 1900, 320)
    elif sf in ("sehir", "kasaba"):
        dz = lambda X, Y: np.zeros(X.shape) - .05
        if sf == "sehir":
            H_ = 6.4; mal = [cephe(i, c, w) for i, (c, w) in enumerate((((.34, .33, .31), .36), ((.20, .21, .23), .42), ((.42, .36, .28), .32), ((.10, .125, .15), .55), ((.28, .19, .14), .30), ((.46, .45, .42), .34)))]; X = 0; q2 = random.Random(12)
            for kat, (y, hmn, hmx, bos_) in enumerate(((17, 1.8, 4.6, .10), (12.5, 1.2, 3.4, .12), (8, .8, 2.3, .12), (4, .5, 1.45, .10))):
                x = 0
                while x < P - .3:
                    en = q2.uniform(.55, 1.35) * (1 if kat < 3 else 1.15); yg = float(yuma(np.array([[x]]), np.array([[0.]]), 4, 2, 13 + kat)[0, 0]); h = hmn + (hmx - hmn) * max(0, min(1, .42 + yg * .9 + q2.uniform(-.3, .3))) * (1.25 if q2.random() < .10 else 1.); en = min(en, P - x); m = q2.choice(mal); dr = q2.uniform(.5, 1.1)
                    for dx in ((0, P) if x < 4 else (0, -P) if x > P - 5 else (0,)):
                        kutu("b", (en, dr, h), (x + en / 2 + dx, y, h / 2), m, 0)
                        if h > 2.6 and q2.random() < .55: kutu("b2", (en * .55, dr * .6, h * .16), (x + en / 2 + dx, y, h * 1.08), m, 0); silindir("ant", .012, .7, MZ.dogr, (x + en / 2 + dx, y, h * 1.16), n=8); top("uy", .030, (x + en / 2 + dx, y, h * 1.16 + .7), MZ.isikM("uyarı%.1f%d" % (x, kat), (1., .06, .03), 14.))
                        elif q2.random() < .5: kutu("b3", (en * .22, dr * .3, .12), (x + en * q2.uniform(.3, .7) + dx, y, h + .06), MZ.beton, 0)
                    x += en + (q2.uniform(.05, .5) if q2.random() < .5 else .02)
            kutu("yol", (P * 1.3, 26, .1), (P / 2, 10, -.05), MZ.beton, 0); kay = [MZ.yayvan(91, 1., MZ.koyuy, .14, (.42, .40), 20, 90, .05), MZ.yayvan(92, 1., MZ.yesil, .14, (.42, .40), 20, 90, .05)]; kopya(kay, [(int(q.integers(0, 2)), q.uniform(0, P), q.uniform(1.2, 2.8), 0, q.uniform(.26, .46), 0) for _ in range(120)]); L = MZ.isikM("sokak", (1., .62, .28), 30.); [top("sl%d" % i, .022, (i * P / 48 + .3, 1.0, .42), L) for i in range(48)]
        else:
            H_ = 5.12; hf = lambda X, Y: np.clip(Y / 14, 0, 1) ** .9 * (1.7 + 1.5 * yuma(X, Y * .2, 3, 2, 25)) - np.clip((Y - 15) / 8, 0, 1) * 2 - .08
            yer_("ar", hf, yerM("arm", tan=(4., .5)), -.5, 23, 900, 140, lambda X, Y, Z: np.array([.115, .115, .050]) * (1 + .5 * yuma(X, Y, 10, 3, 6)[..., None])); evl = [[birles(g)] for g in (MZ.ev(71, 9, 8, 5.6, 1.9, MZ.siva[1], MZ.cati[0], False, 2), MZ.ev(72, 8, 8, 6.2, 2.2, MZ.siva[0], MZ.cati[0], True, 2), MZ.ev(73, 11, 8, 3.4, 1.8, MZ.siva[5], MZ.cati[0]), MZ.ev(74, 7, 8, 8.4, 1.7, MZ.siva[1], MZ.cati[1], False, 3), MZ.ev(75, 9, 8, 5.8, 2., MZ.siva[3], MZ.cati[0], False, 2))]; Y_ = []; dolu = []
            for i in range(5200):
                x, y = q.uniform(0, P), q.uniform(.8, 14.5); 
                if yuma(np.array([[x]]), np.array([[y * .5]]), 5, 2, 33)[0, 0] + q.normal() * .06 < .06 or any(abs(x - a) < .40 and abs(y - b) < .55 for a, b in dolu[-900:]): continue
                dolu.append((x, y)); Y_.append((int(q.integers(0, 5)), x, y, nokta(hf, x, y) - .02, .042 * q.uniform(.85, 1.2), q.normal() * .25))
            kopya(evl, Y_); kay = [MZ.ince(93, 1., .085, MZ.servi, 1300), MZ.yayvan(94, 1., MZ.zeytin, .12, (.44, .38), 20, 90, .05), MZ.yayvan(95, 1., MZ.koyuy, .14, (.42, .40), 20, 90, .05)]; m = 900; X, Yy = q.uniform(0, P, m), q.uniform(.5, 15, m); Z = hf(X[None], Yy[None])[0]; kopya(kay, [(int(q.choice((0, 0, 1, 2))), X[i], Yy[i], Z[i] - .02, q.uniform(.22, .52), 0) for i in range(m)]); L = MZ.isikM("sokak", (1., .62, .28), 26.); [top("sl%d" % i, .016, (x, y - .3, nokta(hf, x, y - .3) + .22), L) for i, (x, y) in enumerate(dolu[::6])]
    else: raise SystemExit("bilinmeyen şerit " + sf)
    return {sf: [0, 0, 1, 1, P, H_, 0]}, P, H_
def top(ad, r, yer, mal, n=16): o = torna(ad, [(max(.00001, r * math.cos(a)), r * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / 10 for i in range(11)]], mal, yer, n=n); return o
def birles(L):
    """parçaları tek örgüde topla (kopyalamak için)"""
    dg = bpy.context.evaluated_depsgraph_get(); V, F, MI, mats, s = [], [], [], [], 0; bpy.context.view_layer.update()
    for o in L:
        for ob in [o] + list(o.children_recursive):
            if ob.type not in ("MESH", "CURVE"): continue
            e = ob.evaluated_get(dg); me = e.to_mesh(); W = ob.matrix_world; V += [W @ v.co for v in me.vertices]
            for p in me.polygons:
                m = ob.data.materials[min(p.material_index, len(ob.data.materials) - 1)]
                if m not in mats: mats.append(m)
                F.append([s + i for i in p.vertices]); MI.append(mats.index(m))
            s += len(me.vertices); e.to_mesh_clear()
    me = bpy.data.meshes.new("birles"); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", np.array(MI, "i4")); me.update(); o = bpy.data.objects.new("birles", me); C.scene.collection.objects.link(o)
    for ob in L:
        for c in [ob] + list(ob.children_recursive): c.hide_render = True; c.location.z -= 900
    return o
def cephe(i, renk, cam):
    """pencereli cephe: her pencere kendi başına yanar ya da sönük"""
    m = M("cephe%d" % i); mt = lambda op, a, b=0., c=0.: (lambda n: ([m.l(x, n.inputs[j]) if hasattr(x, "links") else setattr(n.inputs[j], "default_value", x) for j, x in enumerate((a, b, c)[:len(n.inputs)])], n.outputs[0])[1])(m.n("Math", operation=op)); g = m.n("NewGeometry"); s = m.n("SeparateXYZ"); m.l(g.outputs["Position"], s.inputs[0]); oi = m.n("ObjectInfo"); sx, sz = 7.2, 6.4; x = mt("MULTIPLY", s.outputs[0], sx); z = mt("MULTIPLY", s.outputs[2], sz); fx, fz = mt("FRACT", x), mt("FRACT", z); ix, iz = mt("FLOOR", x), mt("FLOOR", z); w = mt("MULTIPLY", mt("LESS_THAN", mt("ABSOLUTE", mt("SUBTRACT", fx, .5)), cam * .62), mt("LESS_THAN", mt("ABSOLUTE", mt("SUBTRACT", fz, .5)), .29)); cv = m.n("CombineXYZ"); [m.l(a, cv.inputs[j]) for j, a in enumerate((ix, iz, mt("MULTIPLY", oi.outputs["Random"], 91.)))]; wn = m.n("TexWhiteNoise"); m.l(cv.outputs[0], wn.inputs[0]); yan = mt("GREATER_THAN", wn.outputs["Value"], .60); nn = m.n("NewGeometry"); sn = m.n("SeparateXYZ"); m.l(nn.outputs["Normal"], sn.inputs[0]); on = mt("GREATER_THAN", mt("MULTIPLY", sn.outputs[1], -1.), .5); wo = mt("MULTIPLY", w, on); rk = m.ramp(wn.outputs["Color"], (.0, (1., .50, .18)), (.55, (1., .70, .40)), (1., (.70, .84, 1.)))
    m.set(renk=m.kar(wo, renk, (.030, .040, .052)), puruz=.7, yansi=.3, isik=m.kar(mt("MULTIPLY", wo, yan), (0, 0, 0), rk), isikg=2.6); import manzara as _m, sys; sys.modules["__main__"].PAR.append((m.m, 2.6)); return m.m
# ── canlılar: kapsüllerden, tek deride birleştirilmiş ──
def govde(ad, K, mal, vox=.012, renkf=None, ayna=True):
    V, F, s = [], [], 0
    for k in K:
        p0, r0, p1, r1 = k[:4]
        for y in ((1, -1) if ayna and (abs(p0[1]) > 1e-4 or abs(p1[1]) > 1e-4) else (1,)):
            a, b = Vector((p0[0], p0[1] * y, p0[2])), Vector((p1[0], p1[1] * y, p1[2])); d = b - a; L = d.length; d = d.normalized() if L > 1e-6 else Vector((0, 0, 1)); u = d.orthogonal().normalized(); w = d.cross(u); n, h = 16, 5; hal = [(a - d * r0 * math.cos(t), r0 * math.sin(t)) for t in [math.pi / 2 * i / h for i in range(h + 1)]] + [(b + d * r1 * math.sin(t), r1 * math.cos(t)) for t in [math.pi / 2 * i / h for i in range(h + 1)]]
            for c, r in hal: V += [c + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * max(r, 1e-4) for i in range(n)]
            m = len(hal); F += [(s + j * n + i, s + j * n + (i + 1) % n, s + (j + 1) * n + (i + 1) % n, s + (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(s + i for i in range(n))[::-1], tuple(s + (m - 1) * n + i for i in range(n))]; s += m * n
    o = nesne(ad, V, F, mal); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = vox; r.use_smooth_shade = True; sm = o.modifiers.new("s", "SMOOTH"); sm.iterations = 5; sm.factor = .6; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); o.modifiers.clear(); o.data = me; me.materials.clear(); me.materials.append(mal)
    if renkf: at = me.color_attributes.new("yr", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.array([(*renkf(*v.co), 1.) for v in me.vertices], "f4").ravel())
    return o
def deriM(ad): return yerM("canli" + ad, .85, None, (60., .35))
def kar2(a, b, t): t = max(0, min(1, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))
def tilki():
    t, b, k = (.42, .145, .030), (.62, .55, .46), (.030, .020, .016)
    def r(x, y, z): c = kar2(t, b, (.33 - z) / .05 if -.30 < x < .30 else 0); c = kar2(c, k, (.17 - z) / .06 if x > -.40 else 0); c = kar2(c, b, (-.70 - x) / .05); c = kar2(c, b, (.50 - z) / .03 if x > .40 else 0); return kar2(c, k, (z - .625) / .02 if x < .42 else 0)
    o = govde("tl", [((-.26, 0, .37), .088, (.20, 0, .385), .100), ((.18, 0, .36), .095, (.24, 0, .42), .075), ((.22, 0, .42), .072, (.36, 0, .515), .052), ((.36, 0, .535), .060, (.42, 0, .530), .052), ((.43, 0, .520), .036, (.545, 0, .498), .014), ((.365, .034, .575), .026, (.350, .046, .655), .004), ((.19, .045, .33), .038, (.20, .045, .17), .018), ((.20, .045, .17), .018, (.205, .045, .015), .014), ((-.25, .050, .35), .062, (-.225, .050, .23), .034), ((-.225, .050, .23), .030, (-.30, .048, .15), .018), ((-.30, .048, .15), .017, (-.275, .048, .015), .013), ((-.33, 0, .37), .034, (-.50, 0, .285), .058), ((-.50, 0, .285), .060, (-.68, 0, .225), .056), ((-.68, 0, .225), .054, (-.82, 0, .21), .012)], deriM("tl"), .010, r); g = MZ_.isikM("tlgoz", (.75, 1., .35), 9.); return [o] + [top("tg%d" % s, .0075, (.425, s * .046, .548), g) for s in (-1, 1)]
def geyik():
    t, b, k = (.200, .105, .050), (.50, .42, .32), (.045, .030, .020); r = lambda x, y, z: kar2(kar2(t, b, (.86 - z) / .05 if abs(x) < .5 and z > .70 else 0), k, (.42 - z) / .2)
    B = [((-.52, 0, 1.03), .175, (.0, 0, 1.00), .185), ((.0, 0, 1.00), .185, (.44, 0, 1.03), .190), ((.44, 0, 1.05), .165, (.66, 0, 1.36), .105), ((.66, 0, 1.36), .100, (.78, 0, 1.62), .080), ((.78, 0, 1.66), .080, (.88, 0, 1.655), .070), ((.88, 0, 1.64), .058, (1.05, 0, 1.585), .036), ((.75, .05, 1.70), .030, (.66, .15, 1.77), .008), ((.42, .10, .95), .080, (.44, .10, .56), .036), ((.44, .10, .56), .034, (.43, .10, .06), .024), ((.43, .10, .06), .030, (.455, .10, .02), .024), ((-.50, .11, 1.0), .130, (-.44, .11, .70), .065), ((-.44, .11, .70), .055, (-.60, .11, .48), .034), ((-.60, .11, .48), .032, (-.54, .11, .06), .024), ((-.54, .11, .06), .028, (-.52, .11, .02), .024), ((-.68, 0, 1.08), .05, (-.76, 0, .96), .02)]
    A = [((.79, .04, 1.72), .020, (.70, .16, 1.92), .017), ((.70, .16, 1.92), .017, (.58, .28, 2.16), .014), ((.58, .28, 2.16), .014, (.62, .32, 2.40), .006), ((.78, .06, 1.76), .013, (.95, .13, 1.90), .005), ((.70, .16, 1.92), .013, (.88, .24, 2.10), .005), ((.61, .25, 2.10), .012, (.78, .33, 2.30), .005), ((.58, .28, 2.16), .012, (.46, .34, 2.34), .005)]
    return [govde("gy", B, deriM("gy"), .022, r), govde("gya", A, boya("boynuz", (.26, .19, .12), .7), .010)]
def leylek():
    bz, sy, kr = boya("ly1", (.72, .70, .66), .8), boya("ly2", (.018, .018, .022), .6), boya("ly3", (.52, .075, .030), .5); return [govde("ly", [((-.20, 0, .66), .085, (.12, 0, .72), .110), ((.12, 0, .74), .085, (.20, 0, .92), .040), ((.20, 0, .92), .038, (.17, 0, 1.06), .034), ((.17, 0, 1.08), .044, (.21, 0, 1.09), .036)], bz, .012), govde("lyk", [((-.02, .095, .72), .050, (-.34, .055, .62), .034), ((-.34, .055, .62), .034, (-.46, .02, .575), .010)], sy, .010), govde("lya", [((.23, 0, 1.085), .017, (.46, 0, 1.02), .004), ((-.02, .04, .60), .012, (0, .04, .32), .009), ((0, .04, .32), .010, (-.03, .04, .01), .008), ((-.03, .04, .01), .010, (.06, .04, .008), .005)], kr, .006)]
def at():
    t, k = (.115, .052, .024), (.016, .012, .010); r = lambda x, y, z: kar2(t, k, (.55 - z) / .2); m = boya("yele", k, .8)
    return [govde("at", [((-.55, 0, 1.18), .24, (.05, 0, 1.13), .235), ((.05, 0, 1.13), .235, (.50, 0, 1.18), .235), ((.52, 0, 1.24), .19, (.82, 0, 1.62), .115), ((.82, 0, 1.62), .110, (.92, 0, 1.78), .085), ((.94, 0, 1.76), .090, (1.10, 0, 1.58), .060), ((1.10, 0, 1.58), .060, (1.19, 0, 1.48), .048), ((.88, .04, 1.84), .022, (.89, .05, 1.95), .006), ((.48, .12, 1.05), .10, (.62, .12, .72), .050), ((.62, .12, .72), .045, (.50, .12, .38), .032), ((.50, .12, .38), .032, (.56, .12, .05), .042), ((.44, .02, 1.02), .10, (.36, .10, .60), .048), ((.36, .10, .60), .042, (.30, .10, .05), .042), ((-.58, .14, 1.12), .17, (-.42, .14, .74), .075), ((-.42, .14, .74), .065, (-.66, .14, .46), .040), ((-.66, .14, .46), .038, (-.62, .14, .05), .044)], deriM("at"), .024, r), govde("aty", [((.70, 0, 1.66), .05, (.42, 0, 1.44), .045), ((.90, 0, 1.86), .04, (.66, 0, 1.64), .06), ((-.76, 0, 1.24), .05, (-1.02, 0, 1.12), .075), ((-1.02, 0, 1.12), .075, (-1.20, 0, .82), .03)], m, .020)]
def deve():
    t = (.34, .215, .105); r = lambda x, y, z: kar2(t, (.20, .12, .06), (z - 1.95) / .3); L = lambda x: [((x, .16, 1.30), .12, (x + .03, .16, .78), .058), ((x + .03, .16, .78), .062, (x, .16, .08), .038), ((x, .16, .06), .055, (x + .08, .16, .04), .045)]
    return [govde("dv", [((-.60, 0, 1.48), .27, (.55, 0, 1.52), .28), ((-.10, 0, 1.72), .24, (-.04, 0, 1.98), .12), ((.62, 0, 1.44), .17, (1.05, 0, 1.36), .115), ((1.05, 0, 1.36), .110, (1.36, 0, 1.68), .085), ((1.36, 0, 1.68), .082, (1.46, 0, 2.04), .078), ((1.48, 0, 2.08), .090, (1.66, 0, 2.03), .062), ((1.66, 0, 2.02), .058, (1.78, 0, 1.97), .042), ((1.42, .05, 2.14), .022, (1.38, .06, 2.20), .008), ((-.88, 0, 1.52), .035, (-.96, 0, 1.12), .025)] + L(.50) + L(-.58), deriM("dv"), .028, r), kutu("dvh", (.72, .66, .07), (-.06, 0, 1.70), boya("heybe", (.30, .035, .030), .9), .02), kutu("dvy", (.42, .84, .42), (-.06, 0, 1.52), boya("heybe2", (.16, .085, .045), .9), .06)]
def balina():
    m = boya("balinam", (.030, .038, .046), .25, .2, 3); v, f = [], []; K = 24; ust = lambda t: (t * 1.9, .62 + .55 * t ** .8 + .14 * math.sin(t * 3.14) - .10 * (1 - t) ** 8); alt = lambda t: (t * 1.9, .62 - .22 * (1 - t) ** 2 + 1.05 * t ** 2.1)
    for s in (-1, 1):
        for i in range(K + 1): t = i / K; a, b = ust(t), alt(t); v += [(s * a[0], 0, max(a[1], b[1]) + .55), (s * b[0], 0, min(a[1], b[1]) + .55)]
    f = [(j * (2 * K + 2) + 2 * i, j * (2 * K + 2) + 2 * i + 1, j * (2 * K + 2) + 2 * i + 3, j * (2 * K + 2) + 2 * i + 2) for j in range(2) for i in range(K)]; o = nesne("bl", v, f, m); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .12; s.offset = 0; return [o, govde("blg", [((0, 0, 1.12), .14, (0, .10, .55), .24), ((0, .10, .55), .24, (0, .25, -.05), .42)], m, .04)]
def balon():
    rn = []; prof = yumusak([(.9, 3.4), (2.2, 5.0), (4.0, 7.6), (5.3, 10.2), (5.6, 12.2), (5.1, 14.3), (3.6, 16.0), (1.6, 16.8), (.01, 17.)], 6)
    for i, c in enumerate(((.58, .070, .045), (.72, .60, .40), (.050, .150, .240))): m = M("bl%d" % i); s = m.n("SeparateXYZ"); m.l(m.kor((1, 1, 1)), s.inputs[0]); r = m.ramp(s.outputs[2], (0., 1.), (1., .0)); mr = m.n("MapRange"); m.l(s.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 3.; mr.inputs[2].default_value = 17.; r = m.ramp(mr.outputs[0], (.0, 2.4), (.35, 1.1), (1., .28)); m.set(renk=c, puruz=.7, isik=m.kar(1., tuple(k * .8 + .06 for k in c), r, "MULTIPLY"), isikg=1.5); MZ_.PAR.append((m.m, 1.5)); rn.append(m.m)
    n = 96; v, f, mi = [], [], []
    for q, z in prof:
        for i in range(n): a = 2 * math.pi * i / n; k = 1 + .020 * abs(math.cos(a * 12)); v.append((q * k * math.cos(a), q * k * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); mi.append((i // 8) % 3)
    o = nesne("balon", v, f, rn[0]); [o.data.materials.append(m) for m in rn[1:]]; o.data.polygons.foreach_set("material_index", np.array(mi, "i4")); w = boya("sepet", (.16, .085, .040), .9, .5, 20)
    return [o, kutu("sp", (1.35, 1.35, 1.1), (0, 0, .62), w, .06), silindir("alv", .10, .5, MZ_.isikM("alev", (1., .60, .24), 60.), (0, 0, 2.3), n=12)] + [boru("hl%d" % i, [(sx * .6, sy * .6, 1.1), (sx * .75, sy * .75, 3.5)], .018, MZ_.dogr) for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)))]
def tekne(renk=(.040, .110, .200), yelken=False):
    L = 7.2 if not yelken else 9.; v, f = [], []; K, n = 26, 7
    for i in range(K + 1):
        t = i / K; x = (t - .5) * L; g = 1.25 * math.sin(math.pi * min(1, .18 + .82 * (1 - t) ** .62 if t > .5 else .62 + .38 * (t * 2) ** .5)) ** .8 if t < 1 else .02; g = max(.03, 1.2 * (1 - abs(2 * t - .85) ** 3.2) if t < .93 else 1.2 * (1 - t) * 6); ust = .95 + .55 * abs(2 * t - .8) ** 2.4
        for j in range(n + 1): a = j / n; v.append((x + .5 * a * (t - .3) * .5, g * a ** .55, -.25 + (ust + .25) * a ** 1.6)); 
        for j in range(n + 1): a = j / n; v.append((x + .5 * a * (t - .3) * .5, -g * a ** .55, -.25 + (ust + .25) * a ** 1.6))
    m = 2 * (n + 1)
    for i in range(K):
        for s in (0, n + 1): f += [(i * m + s + j, i * m + s + j + 1, (i + 1) * m + s + j + 1, (i + 1) * m + s + j) for j in range(n)]
    k = boya("tk%d" % (yelken), renk, .4, .3, 6, .15, (.3, .3, .3)); b = boya("tkb%d" % yelken, (.70, .68, .62), .5); o = [nesne("tkn", v, f, k), kutu("tkg", (L * .80, 1.7, .05), (-.1, 0, .62), boya("guv%d" % yelken, (.22, .13, .065), .7), 0)]
    if yelken:
        z = .7; y1 = nesne("yl", [(-.35 - 3.1 * (1 - t) * 1. , .22 * math.sin(math.pi * t) , z + 1.0 + 8.6 * t) if s == 0 else (-.30, .0, z + 1.0 + 8.6 * t) for t in [i / 16 for i in range(17)] for s in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(16)], b); y2 = nesne("yl2", [(-.05, 0, z + .7 + 7.4 * t) if s == 0 else (-.05 + 3.7 * (1 - t), .18 * math.sin(math.pi * t), z + .7 + 7.4 * t - .3 * (1 - t)) for t in [i / 16 for i in range(17)] for s in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(16)], b); o += [y1, y2, silindir("dr", .06, 10.2, MZ_.dogr, (-.2, 0, z), n=12), silindir("bm", .05, 3.4, MZ_.dogr, (-3.6, 0, z + .95), (0, math.pi / 2, 0), n=12), top("yli", .09, (-.2, 0, z + 10.25), MZ_.isikM("ylim", (1., .9, .75), 30.))]
    else: o += [kutu("kab", (1.7, 1.35, 1.5), (-1.5, 0, 1.4), b, .05), kutu("kabu", (2.0, 1.6, .10), (-1.5, 0, 2.2), k, .02), kutu("kabp", (1.0, .05, .55), (-1.5, -.70, 1.62), MZ_.isikM("kabi", (1., .62, .28), 5.), 0), silindir("drk", .045, 3.0, MZ_.dogr, (.7, 0, .7), n=10), top("lam", .10, (.7, 0, 3.7), MZ_.isikM("lamm", (1., .72, .38), 40.)), boru("ip1", [(.7, 0, 3.6), (3.3, 0, 1.4)], .012, MZ_.dogr), boru("ip2", [(.7, 0, 3.6), (-1.5, 0, 2.3)], .012, MZ_.dogr)]
    return o
def kale_():
    """köy sahası: direkler, ağ, top, tek projektör"""
    b = boya("dirkb", (.72, .72, .70), .5); cz = lambda ad, a, c, r: (lambda d: silindir(ad, r, d.length, b, a, Vector((0, 0, 1)).rotation_difference(d).to_euler(), n=10))(Vector(c) - Vector(a)); o = [cz("k%d" % i, a, c, r) for i, (a, c, r) in enumerate((((-3.66, 0, -.1), (-3.66, 0, 2.5), .07), ((3.66, 0, -.1), (3.66, 0, 2.5), .07), ((-3.72, 0, 2.44), (3.72, 0, 2.44), .07), ((-3.66, 1.6, 0), (-3.66, 0, 2.44), .03), ((3.66, 1.6, 0), (3.66, 0, 2.44), .03), ((-3.66, 1.6, 0), (3.66, 1.6, 0), .03)))]; ag = [cz("ax%d" % i, (-3.66 + i * .366, 1.6, 0), (-3.66 + i * .366, 0, 2.44), .010) for i in range(21)] + [cz("az%d" % i, (-3.66, 1.6 - 1.6 * i / 7, 2.44 * i / 7), (3.66, 1.6 - 1.6 * i / 7, 2.44 * i / 7), .010) for i in range(7)]; return o + ag + [top("top", .16, (1.1, -3, .16), boya("topm", (.74, .73, .70), .5, .6, 8, .4, (.05, .05, .05))), silindir("pd", .09, 7.7, MZ_.dogr, (6.2, 0, -.1), n=12), kutu("pk", (1.1, .3, .55), (6.0, -.1, 7.8), MZ_.isikM("pkm", (.95, .95, 1.), 45.), .02)]
MZ_ = None
NADIR = [("tilki", 1.4, tilki), ("geyik", 2.4, geyik), ("leylek", 1.2, leylek), ("at", 2.2, at), ("deve", 2.8, deve), ("balina", 4., balina), ("balon", 17., balon), ("tekne", 8., tekne), ("yelkenli", 12., lambda: tekne((.66, .64, .58), True)), ("kalesaha", 13., kale_)]
# ── istasyon ve karşı tren (yakın, ince işlenmiş) ──
def vagon_(no=0, uz=24.):
    g = boya("vg%d" % no, (.022, .045, .070), .22, .1, 30, .06, (.05, .05, .05), .8); a = boya("vga", (.62, .53, .38), .3, .1, 30, .05, vernik=.6); ct = boya("vgc", (.16, .165, .17), .7, .4, 8); s = MZ_.dogr; o = [kutu("vb", (uz, 2.9, 2.55), (0, 0, 2.30), g, .10), kutu("vs", (uz - .02, 2.92, .92), (0, 0, 2.62), a, .02), torna("vt", [(1.45, -uz / 2), (1.45, uz / 2)], ct, (0, 0, 3.42), (0, math.pi / 2, 0), 48), kutu("va", (uz - 1.6, 2.4, .5), (0, 0, .85), s, .05)]; o[2].scale = (.42, 1, 1)
    n = 9; [o.extend([kutu("vp%d" % i, (1.62, .05, .82), (x, -1.47, 2.64), MZ_.isikM("vgp%d_%d" % (no, i), (1., .62, .30) if (i * 7 + no) % 5 else (.95, .85, .7), (3.4, 2.2, 3.9, 0.02, 2.8, 3.4, 1.4, 3.0, 2.6)[(i + no * 4) % 9]), .03), kutu("vpc%d" % i, (1.72, .03, .92), (x, -1.455, 2.64), s, .03)]) for i in range(n) for x in (-uz / 2 + 2.9 + i * (uz - 5.8) / (n - 1),)]
    for x in (-uz / 2 + 1.0, uz / 2 - 1.0): o += [kutu("vk%.0f" % x, (.95, .05, 2.2), (x, -1.46, 2.2), g, .02), kutu("vkp%.0f" % x, (.55, .06, .75), (x, -1.47, 2.68), MZ_.isikM("vkpm%d%.0f" % (no, x), (1., .62, .30), 2.4), .02), kutu("vkc%.0f" % x, (1.02, .03, 2.26), (x, -1.45, 2.2), s, .02)]
    for x in (-uz / 2 + 4.2, uz / 2 - 4.2): o += [kutu("bj%.0f" % x, (3.4, 2.2, .35), (x, 0, .62), s, .05)] + [silindir("tk%.1f" % (x + d), .46, .12, metal("tkr", (.30, .29, .28), .35), (x + d, -1.05, .46), (math.pi / 2, 0, 0), .02, 40) for d in (-1.25, 1.25)]
    return o + [kutu("vçz%d" % i, (uz, 2.94, .035), (0, 0, z), metal("vçzm", (.70, .50, .20), .3), .005) for i, z in enumerate((2.13, 3.11))]
def lok():
    g, a, s = boya("lk", (.022, .045, .070), .2, .1, 30, .06, (.05, .05, .05), .8), boya("lka", (.62, .53, .38), .3, vernik=.6), MZ_.dogr; p = [(-8.8, .95), (8.9, .95), (9.35, 1.35), (9.35, 2.1), (8.2, 3.45), (7.4, 3.78), (-8.6, 3.78), (-8.8, 3.6)]; v = [(x, -1.45, z) for x, z in p] + [(x, 1.45, z) for x, z in p]; n = len(p); o = [nesne("lkg", v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], g, False)]; b = o[0].modifiers.new("b", "BEVEL"); b.width = .12; b.segments = 4; o += [kutu("lks", (17.6, 2.93, .42), (-.2, 0, 1.75), a, .02), kutu("lkp", (.95, 2.94, .72), (6.75, 0, 2.95), MZ_.isikM("lkpm", (1., .66, .36), 1.6), .05), torna("lkf", [(.0001, 0), (.17, .0), (.17, .07), (.0001, .08)], MZ_.isikM("lkfm", (1., .93, .78), 80.), (9.33, -.75, 1.62), (0, math.pi / 2, 0), 32), kutu("lkal", (17., 2.3, .5), (0, 0, .72), s, .05)] + [kutu("lki%d" % i, (1.35, .03, .95), (-6.6 + i * 1.75, -1.46, 2.85), boya("izg", (.055, .06, .065), .5), .02) for i in range(6)] + [kutu("lkiz%d_%d" % (i, j), (1.3, .03, .03), (-6.6 + i * 1.75, -1.48, 2.45 + j * .11), MZ_.beton, 0) for i in range(6) for j in range(8)]
    for x in (-5.6, 5.4): o += [silindir("ltk%.1f" % (x + d), .54, .12, metal("tkr2", (.30, .29, .28), .35), (x + d, -1.05, .54), (math.pi / 2, 0, 0), .02, 40) for d in (-1.5, 0, 1.5)]
    return o + [boru("pan", [(-5, 0, 3.8), (-4.2, 0, 4.35), (-5.1, 0, 4.95)], .035, s), kutu("panu", (.35, 1.6, .05), (-5.1, 0, 4.98), s, .01)]
def cephe_ist():
    """istasyonun perona bakan yüzü: tuğla, kemerli pencereler, bekleme salonu ışığı, büyük saat"""
    t = M("tugla2"); k = t.kor((1, 1, 1)); br = t.n("TexBrick"); mp = t.n("Mapping"); mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0); t.l(k, mp.inputs[0]); t.l(mp.outputs[0], br.inputs[0]); br.inputs["Scale"].default_value = 4.6; br.inputs["Color1"].default_value = (.23, .080, .048, 1); br.inputs["Color2"].default_value = (.15, .055, .036, 1); br.inputs["Mortar"].default_value = (.20, .17, .14, 1); br.inputs["Mortar Size"].default_value = .013; g = t.gur(k, 1.4, 6, .7); t.set(renk=t.kar(.6, br.outputs[0], t.ramp(g, (.3, .6), (.7, 1.25)), "MULTIPLY"), puruz=.88, normal=t.kab(br.outputs[1], -.5, .01)); tm = t.m; ts = MZ_.tas; o = [kutu("cp", (24, .5, 7.6), (0, 0, 3.8), tm, 0), kutu("cpa", (24.02, .62, .55), (0, 0, .27), ts, .03), kutu("cpu", (24.02, .9, .30), (0, 0, 7.55), ts, .04), kutu("cpm", (24.02, .60, .16), (0, 0, 5.15), ts, .02)]
    kap = boya("istk", (.045, .115, .090), .4, .2, 14, .1, (.10, .10, .09)); q = random.Random(4)
    def kem(x, w, z0, h, m, y=-.27):
        r = w / 2; K = 20; v = [(x - r, y, z0), (x + r, y, z0)] + [(x + r * math.cos(math.pi * i / K), y, z0 + h + r * math.sin(math.pi * i / K)) for i in range(K + 1)]; return nesne("km%.1f%.1f" % (x, z0), v, [tuple(range(len(v)))], m, False)
    for i, x in enumerate((-10.2, -7.2, -4.2, 4.2, 7.2, 10.2)):
        ig = MZ_.isikM("isp%d" % i, (1., .58, .26), (2.6, 3.0, 2.8, 3.0, 2.4, 2.8)[i]); r = .85; o += [kem(x, 2.06, 1.2, 1.9, ts, -.262), kem(x, 1.7, 1.25, 1.9, ig, -.28)] + [kutu("cb%d%.1f" % (i, dx), (.055, .05, 2.6), (x + dx, -.30, 2.5), kap, .005) for dx in (-.42, 0, .42)] + [kutu("cz%d%.1f" % (i, z), (1.7, .05, .055), (x, -.30, z), kap, .005) for z in (1.9, 2.6, 3.15)] + [boru("ck%d" % i, [(x + r * math.cos(a), -.30, 3.15 + r * math.sin(a)) for a in [math.pi * j / 20 for j in range(21)]], .04, kap), kutu("cs%d" % i, (2.2, .30, .12), (x, -.36, 1.14), ts, .02)]
    for i, x in enumerate((-1.45, 1.45)): ig = MZ_.isikM("isk%d" % i, (1., .62, .30), 2.8); o += [kutu("kpc%d" % i, (2.3, .06, 3.3), (x, -.27, 1.75), ts, .02), kutu("kp%d" % i, (2.0, .06, 3.0), (x, -.30, 1.6), kap, .02)] + [kutu("kpw%d%.1f" % (i, dx), (.72, .05, 1.7), (x + dx, -.335, 2.05), ig, .02) for dx in (-.48, .48)] + [kutu("kpy%d%.1f" % (i, dx), (.03, .06, 1.7), (x + dx, -.345, 2.05), kap, 0) for dx in (-.48, .48)]
    [pencere_ust(o, x, i, kap, ts) for i, x in enumerate((-10.2, -7.2, -4.2, 4.2, 7.2, 10.2))]
    for x in (-8.7, -2.9, 2.9, 8.7): o += [boru("dl%.1f" % x, [(x, -.25, 4.05), (x, -.62, 4.20), (x, -.80, 4.02)], .022, MZ_.dogr), torna("dlb%.1f" % x, yumusak([(.04, .14), (.06, .10), (.17, .0), (.16, -.01), (.05, .08)], 3), kap, (x, -.80, 3.88), n=28), top("dla%.1f" % x, .055, (x, -.80, 3.90), MZ_.isikM("dlam%.1f" % x, (1., .70, .38), 40.))]; MZ_.LAM.append(alan("dli%.1f" % x, (x, -.85, 3.84), (x, -.45, .6), .16, .16, 70., (1., .66, .34)))
    o += [silindir("sts", .92, .16, MZ_.dogr, (0, -.20, 5.0), (math.pi / 2, 0, 0), .03, 64), silindir("stk", .82, .05, MZ_.isikM("stkm", (1., .90, .72), 1.7), (0, -.36, 5.0), (math.pi / 2, 0, 0), .005, 64)] + [kutu("srk%d" % i, (.035 if i % 3 else .06, .02, .10 if i % 3 else .15), (.70 * math.sin(a), -.42, 5.0 + .70 * math.cos(a)), MZ_.dogr, 0, (0, a, 0)) for i in range(12) for a in (i * math.pi / 6,)]
    o += [kutu("lvh%d" % i, (3.3, .07, .62), (x, -.31, 4.62), boya("lvhm", (.012, .034, .060), .25, vernik=.7), .015) for i, x in enumerate((-7.2, 7.2))] + [kutu("lvhc%d" % i, (3.42, .05, .74), (x, -.29, 4.62), boya("lvhcm", (.62, .58, .48), .4), .015) for i, x in enumerate((-7.2, 7.2))]; bk = MZ_.ahs
    for x in (-8.7, -2.95, 5.7): o += [kutu("bn%.1f%d" % (x, i), (1.9, .09, .05), (x, -.95 + i * .11, .48), bk, .01) for i in range(4)] + [kutu("bs%.1f%d" % (x, i), (1.9, .05, .10), (x, -.55, .66 + i * .14), bk, .01) for i in range(3)] + [boru("ba%.1f%d" % (x, s), [(x + s * .8, -1.0, 0), (x + s * .8, -.95, .45), (x + s * .8, -.56, .47), (x + s * .8, -.52, .98)], .025, MZ_.dogr) for s in (-1, 1)]
    return o
def pencere_ust(o, x, i, kap, ts): ig = (0, 1, 0, 0, 1, 1)[i]; o += [kutu("pu%d" % i, (1.1, .05, 1.35), (x, -.27, 6.25), MZ_.isikM("ispu%d" % i, (1., .60, .28), 1.9) if ig else MZ_.boya_koyu, .02), kutu("puk%d" % i, (.05, .06, 1.35), (x, -.30, 6.25), kap, 0), kutu("puy%d" % i, (1.1, .06, .05), (x, -.30, 6.45), kap, 0), kutu("pus%d" % i, (1.4, .22, .10), (x, -.34, 5.52), ts, .02), kutu("puu%d" % i, (1.4, .16, .14), (x, -.30, 7.02), ts, .02)]
def direk_ist():
    """peron direği: dökme demir, iki lamba, sundurma kirişi"""
    d = boya("dkd", (.030, .080, .064), .35, .2, 20, .1, (.10, .09, .07), .4); o = [torna("dg", yumusak([(.26, 0), (.26, .10), (.17, .22), (.13, .50), (.15, .56), (.11, .64), (.085, 3.1), (.13, 3.2), (.10, 3.28), (.16, 3.5)], 3), d, n=28), kutu("dki", (12.02, .16, .24), (0, 0, 4.22), d, .01), kutu("dkv", (12.02, .05, .42), (0, -.12, 3.98), d, .01)] + [kutu("dkt%d" % i, (.11, .04, .20 + .07 * (i % 2)), (-5.9 + i * .1905, -.13, 3.72 - .035 * (i % 2)), d, .004) for i in range(63)]
    for s in (-1, 1): o += [boru("dkk%d" % s, [(0, 0, 3.3), (s * .45, 0, 3.55), (s * .95, 0, 4.12)], .035, d), boru("dkh%d" % s, [(s * .22 + .16 * math.cos(a), 0, 3.78 + .16 * math.sin(a)) for a in [i * 6.283 / 16 for i in range(16)]], .014, d, True), boru("dkl%d" % s, [(s * 3., 0, 4.1), (s * 3., 0, 3.62)], .014, MZ_.dogr), torna("dkb%d" % s, yumusak([(.05, .30), (.08, .24), (.25, .08), (.27, .0), (.25, .0), (.07, .2)], 3), d, (s * 3., 0, 3.36), n=36), top("dka%d" % s, .10, (s * 3., 0, 3.38), MZ_.isikM("dkam%d" % s, (1., .70, .38), 42.))]
    MZ_.LAM.extend(alan("dkls%d" % q, (q * 3., -.25, 3.30), (q * .8, 0, 1.2), .2, .2, 34., (1., .68, .36)) for q in (-1, 1)); return o
def sepetci():
    """peronda çay arabası: tente, semaver, bir küçük lamba"""
    a, k, b = MZ_.ahs, boya("tnt", (.44, .055, .040), .9), boya("tnt2", (.66, .60, .48), .9); o = [kutu("ca", (1.9, .85, .80), (0, 0, .72), boya("car", (.045, .13, .11), .4, .2, 16, .12, (.15, .13, .1), .4), .02), kutu("cau", (2.05, 1.0, .05), (0, 0, 1.15), a, .01)] + [silindir("ct%d" % s, .32, .05, MZ_.dogr, (s * .62, -.46, .32), (math.pi / 2, 0, 0), .01, 40) for s in (-1, 1)] + [boru("cd%d" % s, [(s * .92, -.38, 1.1), (s * .92, -.38, 2.35)], .022, metal("cdm", (.7, .5, .2), .3)) for s in (-1, 1)]
    for i in range(8): x = -1.12 + i * .28; o.append(nesne("cn%d" % i, [(x, -.62, 2.28), (x + .28, -.62, 2.28), (x + .28, .10, 2.62), (x, .10, 2.62), (x, -.64, 2.10), (x + .28, -.64, 2.10)], [(0, 1, 2, 3), (4, 5, 1, 0)], (k, b)[i % 2], False))
    pr = metal("sem", (.74, .50, .20), .18); o += [torna("smv", yumusak([(.10, 0), (.12, .04), (.06, .08), (.16, .18), (.19, .32), (.15, .46), (.08, .50), (.10, .56), (.03, .62)], 4), pr, (-.45, -.05, 1.175), n=48), boru("smk", [(-.45, -.22, 1.34), (-.45, -.34, 1.33), (-.45, -.35, 1.28)], .016, pr), top("cl", .055, (.45, -.30, 2.02), MZ_.isikM("clm", (1., .68, .34), 34.))]; MZ_.LAM.append(alan("cayi_", (.45, -.34, 1.92), (.10, -.10, 1.1), .10, .10, 26., (1., .66, .34))); MZ_.LAM.append(alan("cayi2", (.10, -1.6, 2.0), (0, -.2, 1.0), .5, .5, 18., (1., .70, .42))); o += [torna("cb%d" % i, [(.028, 0), (.022, .05), (.032, .10)], MZ_.isikM("cbm%d" % i, (.55, .12, .03), .5), (.05 + i * .13, -.28, 1.178), n=20) for i in range(6)] + [kutu("sm%d" % i, (.22, .16, .07), (.25 + (i % 3) * .24, .10, 1.21 + (i // 3) * .075), boya("simit", (.42, .22, .08), .9), .03) for i in range(6)]; return o
def saat_ist(): d = MZ_.dogr; return [torna("sd", yumusak([(.20, 0), (.16, .12), (.07, .3), (.055, 2.7), (.09, 2.8)], 3), d, n=24), silindir("sg", .46, .20, d, (0, .10, 3.18), (math.pi / 2, 0, 0), .03, 56), silindir("sy", .40, .03, MZ_.isikM("sym", (1., .93, .80), 1.9), (0, -.105, 3.18), (math.pi / 2, 0, 0), .003, 56)] + [kutu("sr%d" % i, (.018 if i % 3 else .032, .01, .05 if i % 3 else .08), (.345 * math.sin(a), -.140, 3.18 + .345 * math.cos(a)), d, 0, (0, a, 0)) for i in range(12) for a in (i * math.pi / 6,)]
PERON = [("vagon0", 24, lambda: vagon_(0)), ("vagon1", 24, lambda: vagon_(1)), ("lok", 18.5, lok), ("cepheist", 24, cephe_ist), ("dirist", 12, direk_ist), ("cayci", 2.6, sepetci), ("saatist", 3.6, saat_ist)]
def kur(sf, MZ):
    global MZ_; MZ_ = MZ; MZ.ORTAM(); MZ.SIVA(); MZ.boya_koyu = M("bkoyu").set(renk=(.02, .026, .034), puruz=.1, yansi=.6)
    if sf == "nadir": return MZ.sayfa(NADIR, 5)
    if sf in ("karsi", "peron"):  # geniş parçalar: elle yerleşim
        W_, H_, yer = (20.48, 17.92, {"vagon0": (0, 14.4, 20.48, 3.42), "vagon1": (0, 10.9, 20.48, 3.42), "cepheist": (0, 4.4, 20.48, 6.45), "lok": (0, 0, 16.2, 4.3)}) if sf == "karsi" else (20.48, 17.92, {"dirist": (0, 10.0, 20.48, 7.8), "cayci": (0, 0, 9.2, 9.9), "saatist": (9.4, 0, 3.4, 9.9)}); Kk = {}
        import os; say = os.environ.get("YALNIZ"); say = say.split(",") if say else None
        for ad, boy, f in PERON:
            if ad not in yer or (say and ad not in say): continue
            x0_, y0_, w_, h_ = yer[ad]; n0 = len(MZ.LAM); o = f(); bpy.context.view_layer.update(); B = [ob.matrix_world @ Vector(c) for q in o for ob in [q] + list(q.children_recursive) if ob.type in ("MESH", "CURVE") for c in ob.bound_box]; a, b, c = min(p.x for p in B), max(p.x for p in B), max(p.z for p in B); k = min((w_ - .16) / (b - a), (h_ - .16) / c); e = bos("h_" + ad, (x0_ + w_ / 2 - (a + b) / 2 * k, 0, y0_ + .08)); [setattr(ob, "parent", e) for ob in o + MZ.LAM[n0:] if ob.parent is None]; e.scale = (k,) * 3; hw = (b - a) * k / 2 + .03; Kk[ad] = [round(q, 5) for q in ((x0_ + w_ / 2 - hw) / W_, y0_ / H_, (x0_ + w_ / 2 + hw) / W_, (y0_ + .11 + c * k) / H_, 2 * hw / k, (.11 + c * k) / k, .08 / k)]
            for l in MZ.LAM[n0:]: l.data.energy *= k * k
        return Kk, W_, H_
    return tepeler(sf, MZ)
