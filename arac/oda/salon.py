"""HOCALAR KÜTÜPHANESİ · etüt salonu. Kendi yerinden (uzun masanın başı) bakılır; iki yanda çalışan hocalar, karşıda sahaya açılan pencere, tepede skor tabelası.
   python salon.py plaka <ders|mola> <çıktı.exr> [en] [örnek]        dört ışık katmanı tek dosyada (lamba, gok, sabah, ikindi) + saydamlık (pencere)
   python salon.py dongu <sakin|jest|mola> <klasör> <ilk> <son> <adım> [en] [örnek]   hocaların kareleri (iki şerit)
   python salon.py veri <salon.json>                                  arayüzün tutunduğu yerler
Düzen: x sağ, y ileri, z yukarı; göz (0,-.55,1.42)."""
import sys, os, math, random, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bina_esya import *
import insan as I
from bpy_extras.object_utils import world_to_camera_view as W2C
W, Y0, Y1, H, GZ = 5.6, -2.6, 10.4, 5.5, 2.86        # yarı en, arka, ön duvar, tavan, galeri
GOZ, EGIM, LENS = (0., -.55, 1.42), -6.0, 24.
FPS, SN = 6, 8
GRUP = {}                                              # nesne adı → ışık katmanı
pi = math.pi; S = math.sin; K = math.cos
def grupla(g, *o):
    for q in o: GRUP[q.name] = g
    return o[0]
# ══ MİMARİ ══
def raf_takimi():
    """beş ayrı dolu raf (1.04 m); dolaplar bunların kopyasını kullanır"""
    L = []
    for i in range(7): o = kitaplar(-.50, .50, 0, 0, .33, 40 + i, .97, .22); L.append(pisir(o)); o.hide_render = True; o.location = (0, 0, -50)
    return L
def dolap(x, y, z, don, boy, RT, no, w=1.12, d=.34, kat=None):
    kat = kat or max(3, round(boy / .40)); h = boy / kat; m = MZ["ceviz"]; q = random.Random(no * 7 + 3)
    with Yer((x, y, z), don):
        [kutu("dy", (.05, d, boy), (s * (w / 2 - .025), d / 2, boy / 2), m, .004) for s in (-1, 1)]; kutu("da", (w, .02, boy), (0, d - .01, boy / 2), MZ["cita"], 0); kutu("dt", (w + .04, d + .05, .07), (0, d / 2 - .025, boy + .035), m, .010)
        for i in range(kat): kutu("dr", (w - .08, d - .02, .024), (0, d / 2, i * h + .012), m, .003)
    e = Matrix.Translation((x, y, z)) @ Matrix.Rotation(don, 4, "Z")
    for i in range(kat):
        o = q.choice(RT); a = o.copy(); C.scene.collection.objects.link(a); a.hide_render = False; a.matrix_world = e @ Matrix.Translation((q.uniform(-.01, .01), .045, i * h + .025)) @ Matrix.Scale(min(1., h / .385), 4);
        if q.random() < .5: a.matrix_world = e @ Matrix.Translation((0, .045 + .22, i * h + .025)) @ Matrix.Rotation(0, 4, "Z") @ Matrix.Translation((0, -.22, 0)) @ Matrix.Scale(-1 if False else 1, 4)
def pencere_kemer(yy):
    """karşı duvar: kemerli büyük pencere"""
    w, zb, zs = 2.60, .92, 2.15; r = w; n = 36; m = MZ["sivak"]; v, f = [], []
    for z0, z1, x0, x1 in ((0, H, -W, -w), (0, H, w, W), (0, zb, -w, w)): a = len(v); v += [(x0, yy, z0), (x1, yy, z0), (x1, yy, z1), (x0, yy, z1)]; f.append((a, a + 1, a + 2, a + 3))
    a = len(v)
    for i in range(n + 1): t = pi - pi * i / n; v += [(r * K(t), yy, zs + r * S(t)), (r * K(t), yy, H)]
    f += [(a + 2 * i, a + 2 * i + 2, a + 2 * i + 3, a + 2 * i + 1) for i in range(n)]; o = nesne("duvar_on", v, f, m, False); q = o.modifiers.new("k", "SOLIDIFY"); q.thickness = .34; q.offset = -1
    k = MZ["cerceve"]; nok = [(-w, yy - .02, zb)] + [(-w, yy - .02, zs)] + [(r * K(pi - pi * i / n), yy - .02, zs + r * S(pi - pi * i / n)) for i in range(1, n)] + [(w, yy - .02, zs), (w, yy - .02, zb)]
    boru("pk", nok, .055, MZ["ceviz"]); boru("pk2", [(x * .965, y + .05, z if z <= zs else zs + (z - zs) * .965) for x, y, z in nok], .030, k)
    for x in (-1.95, -1.30, -.65, 0, .65, 1.30, 1.95): z1 = zs + math.sqrt(max(0, r * r - x * x)); kutu("pb", (.034, .06, z1 - zb), (x, yy + .06, (z1 + zb) / 2), k, .004)
    for z in (1.53, 2.15, 2.80, 3.45, 4.10): xx = w if z <= zs else math.sqrt(max(0, r * r - (z - zs) ** 2)); kutu("pb", (2 * xx, .06, .030), (0, yy + .06, z), k, .004)
    kutu("pd", (2 * w + .3, .40, .06), (0, yy - .14, zb - .03), MZ["ceviz"], .010); CAM.append(dort("cam_on", [(-w, yy + .075, zb), (w, yy + .075, zb), (w, yy + .075, zs + r), (-w, yy + .075, zs + r)], MZ["cam"]))
def yan_duvar(s, RT, no0):
    x = s * W; ys = [1.05 + 2.36 * i for i in range(4)]; pw, z0, z1 = .56, 3.32, 5.02; m = MZ["sivak"]; v, f = [], []
    def d(y0, y1, a, b): i = len(v); v.extend([(x, y0, a), (x, y1, a), (x, y1, b), (x, y0, b)]); f.append((i, i + 1, i + 2, i + 3))
    d(Y0, Y1, 0, z0); d(Y0, Y1, z1, H); k = [Y0] + [q for y in ys for q in (y - pw, y + pw)] + [Y1]; [d(k[i], k[i + 1], z0, z1) for i in range(0, len(k), 2)]
    o = nesne("duvar_yan", v, f, m, False); q = o.modifiers.new("k", "SOLIDIFY"); q.thickness = .30; q.offset = s
    for y in ys:
        for a, b, c, e in ((.05, 1.12, 0, 0),): kutu("yc", (.06, 1.18, .06), (x, y, z0), MZ["ceviz"], .006); kutu("yc", (.06, 1.18, .06), (x, y, z1), MZ["ceviz"], .006); [kutu("yc", (.06, .06, z1 - z0), (x, y + t * pw, (z0 + z1) / 2), MZ["ceviz"], .006) for t in (-1, 1)]; kutu("yb", (.03, .026, z1 - z0), (x, y, (z0 + z1) / 2), MZ["cerceve"], .003); [kutu("yb", (.03, 1.1, .024), (x, y, z), MZ["cerceve"], .003) for z in (3.74, 4.17, 4.60)]
        l = alan("gokyan", (x + s * .32, y, (z0 + z1) / 2), (x - s * 3, y, 2.6), 1.1, 1.7, 95, (1, 1, 1)); l.visible_camera = False; grupla("gok", l)
    n = 0
    for i in range(9): y = -.10 + 1.18 * i; dolap(x - s * .345, y, .10, -s * pi / 2, 2.56, RT, no0 + i);
    kutu("sup", (.38, Y1 - Y0, .10), (x - s * .19, (Y0 + Y1) / 2, .05), MZ["ceviz"], .006)
    for i in range(4): y = ys[i] + 1.18; (y < Y1 - .5) and dolap(x - s * .30, y, GZ + .02, -s * pi / 2, 2.16, RT, no0 + 20 + i, d=.29)
    kutu("gal", (1.12, Y1 - Y0, .13), (x - s * .56, (Y0 + Y1) / 2, GZ - .065), MZ["ceviz"], .008); kutu("galk", (.05, Y1 - Y0, .20), (x - s * 1.12, (Y0 + Y1) / 2, GZ - .09), MZ["mese2"], .008); korkuluk([(x - s * 1.09, Y0 + .1), (x - s * 1.09, Y1 - 1.05)])
    for i in range(6): y = -.69 + 2.36 * i; silindir("sut", .042, GZ - .13, MZ["bronz"], (x - s * 1.06, y, 0), n=28); torna("sutb", yumusak([(.0001, 0), (.10, 0), (.10, .03), (.055, .10), (.0001, .10)], 3), MZ["bronz"], (x - s * 1.06, y, 0), n=28); torna("sutu", yumusak([(.0001, 0), (.045, 0), (.09, .10), (.09, .13), (.0001, .13)], 3), MZ["bronz"], (x - s * 1.06, y, GZ - .26), n=28)
    for i in range(5):
        y = .49 + 2.36 * i; l = lamba((x - s * .72, y, GZ - .15), (x - s * .36, y, 1.0), 1.5, .03, 15, kelvin(2650), 2.3); grupla("lamba", l); grupla("lamba", kutu("ser", (.012, 1.5, .010), (x - s * .72, y, GZ - .136), parla("ser%d%d" % (s, i), kelvin(2650), 9.), 0))
def korkuluk(P):
    m, b = MZ["bronz"], MZ["pirinc"]; (x0, y0), (x1, y1) = P; L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(L / .145)); v = []
    o = pisir(silindir("kr", .0085, .84, m, (0, 0, 0), n=10)); o.location = (x0, y0, GZ + .02)
    for i in range(1, n + 1): t = i / n; kop(o, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, GZ + .02))
    boru("kru", [(x0, y0, GZ + .90), (x1, y1, GZ + .90)], .030, MZ["ceviz"]); boru("krb", [(x0, y0, GZ + .80), (x1, y1, GZ + .80)], .010, b); boru("kra", [(x0, y0, GZ + .09), (x1, y1, GZ + .09)], .010, b)
def tabela(w=3.0, h=.90, y=7.0, z=2.93):
    """asılı skor tabelası: yüzü boş, yazısı uygulamadan canlı gelir"""
    kutu("tbk", (w + .16, .13, h + .16), (0, y + .03, z), MZ["ceviz"], .016); kutu("tby", (w, .03, h), (0, y - .045, z), MZ["tabela"], .004); [kutu("tbp", (w + .02, .012, .014), (0, y - .062, z + s * (h / 2 + .006)), MZ["pirinc"], .002) for s in (-1, 1)]; [kutu("tbp", (.014, .012, h + .02), (s * (w / 2 + .006), y - .062, z), MZ["pirinc"], .002) for s in (-1, 1)]
    for sx in (-1, 1):
        silindir("tbc", .012, H - z - h / 2, MZ["pirinc"], (sx * w * .36, y + .03, z + h / 2), n=16)
        for sz in (-1, 1): silindir("tbv", .016, .012, MZ["pirinc"], (sx * (w / 2 + .045), y - .035, z + sz * (h / 2 + .045)), (pi / 2, 0, 0), n=20)
    top_((sx * (w / 2 + .30), y, z - .2)) if False else None
    yuzey("skor", [(-w / 2 + .02, y - .062, z + h / 2 - .02), (w / 2 - .02, y - .062, z + h / 2 - .02), (w / 2 - .02, y - .062, z - h / 2 + .02), (-w / 2 + .02, y - .062, z - h / 2 + .02)])
def masa_uzun(x, w, y0, y1, lamba_y, koltuklar):
    m = MZ["masa"]; kutu("mut", (w, y1 - y0, .045), (x, (y0 + y1) / 2, .7275), m, .010, par=4); kutu("mue", (w - .10, y1 - y0 - .10, .09), (x, (y0 + y1) / 2, .660), MZ["ceviz"], .006); kutu("muo", (.20, y1 - y0 - .7, .004), (x, (y0 + y1) / 2 + .05, .7515), MZ["pirinc"], .001) if w > 9 else None
    n = max(2, round((y1 - y0) / 2.1) + 1)
    for i in range(n):
        y = y0 + .35 + (y1 - y0 - .7) * i / (n - 1); kutu("mua", (w * .62, .09, .60), (x, y, .32), MZ["ceviz"], .010); kutu("mub", (w * .78, .13, .06), (x, y, .03), MZ["ceviz"], .012)
    for y in lamba_y: masalamba(x, y, .75, pi / 2 if w > 1.3 else pi / 2, "pirinc", tur=1, guc=11.)
    for sx, y in koltuklar: kutu("ped", (.40, .58, .006), (x + sx * (w / 2 - .27), y, .7525), MZ["yesild"], .002)
def oda():
    Z = malzemeler(); ODA_AD[0] = "lamba"; Z["sivak"] = siva("sivak", (.30, .245, .175)); Z["cerceve"] = boya("cerceve", (.020, .022, .022), .42, .08, 60); Z["tabela"] = boya("tabela", (.0065, .0070, .0085), .55, .10, 90); Z["mese2"] = tahta("mese2", (.050, .028, .014), (.140, .082, .042), (.225, .145, .080), .30); Z["masa"] = tahta("masa", (.020, .010, .0055), (.080, .041, .020), (.150, .084, .043), .30, .22); Z["pirinc"] = metal("pirinc", (.68, .45, .19), .19, .2, .07, 70); Z["bordob"] = boya("bordob", (.14, .012, .020), .4, .1, 60); Z["hali"] = hali_("hali", (.010, .030, .022), (.018, .050, .036)); Z["halik"] = hali_("halik", (.075, .045, .016), (.12, .075, .028))
    kutu("zemin", (2 * W, Y1 - Y0, .04), (0, (Y0 + Y1) / 2, -.02), Z["balikk"], 0); kutu("tavan", (2 * W, Y1 - Y0, .04), (0, (Y0 + Y1) / 2, H + .02), siva("tavanm", (.34, .28, .20)), 0); kutu("arka", (2 * W, .1, H), (0, Y0 - .05, H / 2), Z["sivak"], 0)
    for x, b in ((0, 3.5), (-3.4, 2.5), (3.4, 2.5)): kutu("hl", (b, 8.6, .012), (x, 4.6, .006), Z["hali"], .004); [kutu("hlk", (.05, 8.4, .0125), (x + s * (b / 2 - .16), 4.6, .0068), Z["halik"], 0) for s in (-1, 1)]; kutu("hlk", (b - .27, .05, .0125), (x, 8.75, .0068), Z["halik"], 0)
    for y in [Y0 + .6 + 1.18 * i for i in range(12)]: kutu("kir", (2 * W, .16, .22), (0, y, H - .11), Z["ceviz"], .012)
    RT = raf_takimi(); pencere_kemer(Y1); yan_duvar(-1, RT, 100); yan_duvar(1, RT, 200)
    for s in (-1, 1):
        for i in range(2): x = s * (3.38 + 1.15 * i); dolap(x, Y1 - .345, .10, 0, 2.56, RT, 300 + i + (s > 0) * 5); dolap(x, Y1 - .30, GZ + .02, 0, 2.16, RT, 320 + i + (s > 0) * 5, d=.29)
        gx = 2.78; kutu("gala", (W - gx, 1.0, .13), (s * (W + gx) / 2, Y1 - .5, GZ - .065), Z["ceviz"], .008); kutu("galak", (W - gx - 1.1, .05, .20), (s * (W + gx - 1.1) / 2, Y1 - 1.0, GZ - .09), Z["mese2"], .008); korkuluk([(s * (gx + .03), Y1 - .98), (s * (W - 1.09), Y1 - .98)]); korkuluk([(s * (gx + .03), Y1 - .98), (s * (gx + .03), Y1 - .10)])
        l = lamba((s * 3.95, Y1 - .72, GZ - .15), (s * 3.95, Y1 - .36, 1.), 2.1, .03, 26, kelvin(2650), 2.3); grupla("lamba", l); grupla("lamba", kutu("ser", (2.1, .012, .010), (s * 3.95, Y1 - .72, GZ - .136), parla("sero%d" % s, kelvin(2650), 9.), 0))
        # merdiven (raflara yaslı)
        with Yer((s * (W - 1.02), 5.0 if s > 0 else 6.9, 0), 0):
            for t in (-1, 1): boru("mrd", [(0, t * .20, 0), (s * .58, t * .20, 2.62)], .018, Z["mese2"])
            for j in range(8): u = (j + 1) / 9; boru("mrb", [(s * .58 * u, -.20, 2.62 * u), (s * .58 * u, .20, 2.62 * u)], .013, Z["mese2"])
        for y in (3.4, 5.9, 8.4):   # opal küreler
            x = s * 2.28; bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=.155, location=(x, y, 3.62)); o = C.object; bpy.ops.object.shade_smooth(); o.data.materials.append(parla("kure%d%.1f" % (s, y), kelvin(2850), 5.2)); grupla("lamba", o); silindir("kc", .006, H - 3.78, Z["pirinc"], (x, y, 3.78), n=12); torna("kt", yumusak([(.0001, .06), (.03, .05), (.055, 0), (.0001, 0)], 3), Z["pirinc"], (x, y, 3.755), n=28); grupla("lamba", nokta_((x, y, 3.42), 42, kelvin(2850), .15))
    kutu("alt", (4.7, .36, .74), (0, Y1 - .20, .37), Z["ceviz"], .008); kutu("altu", (4.8, .40, .04), (0, Y1 - .20, .76), Z["mese2"], .006); [bitki(x, Y1 - .20, .78, .74, t, "comlek" if t else "sir", 3 + t) for x, t in ((-2.05, 0), (2.02, 2))]
    # dünya küresi
    torna("dk", yumusak([(.0001, 0), (.10, 0), (.10, .015), (.022, .04), (.016, .14), (.0001, .14)], 3), Z["pirinc"], (.95, Y1 - .20, .78), n=32); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, radius=.155, location=(.95, Y1 - .20, 1.085)); o = C.object; bpy.ops.object.shade_smooth(); m = M("kureh"); g = m.gur(m.kor((1, 1, 1)), 9, 7, .62); o.data.materials.append(m.set(renk=m.ramp(g, (.50, (.030, .062, .070)), (.53, (.30, .20, .09)), (.70, (.16, .10, .045))), puruz=.32, vernik=.5)); yigin_kitap(-.75, Y1 - .20, .78, 5, 8); yigin_kitap(-1.05, Y1 - .19, .78, 3, 9)
    kupa_(-.10, Y1 - .20, .78, .40); kupa_(.22, Y1 - .19, .78, .28, "gumus"); kupa_(-.40, Y1 - .19, .78, .24, "gumus", False); taktik(2.42, 9.35, -.42); topg((-.30, 4.02, .75 + .11), .11); topg((2.05, 8.85, .11), .11, (.2, .5, 1.1))
    tabela(); KL = [(-1, y) for y in SOLY] + [(1, y) for y in SAGY]; masa_uzun(0, 1.50, .28, 6.75, [2.38, 3.60, 4.82, 6.04], KL); masa_uzun(-3.4, 1.10, 3.0, 7.7, [4.05, 6.35], [(s, y) for s in (-1, 1) for y in (3.7, 5.2, 6.7)]); masa_uzun(3.4, 1.10, 3.0, 7.7, [4.05, 6.35], [(s, y) for s in (-1, 1) for y in (3.7, 5.2, 6.7)])
    # gökyüzü ve güneşler
    l = alan("gokon", (0, Y1 + .55, 2.7), (0, 0, 1.0), 5.0, 3.7, 900, (1, 1, 1)); l.visible_camera = False; grupla("gok", l); w = bpy.data.worlds.new("d"); C.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; GRUP["__dunya"] = "gok"
    for ad, yon, el, az in (("sabah", -1, 20, 17), ("ikindi", 1, 14.5, 14)):   # güneş büyük pencereden içeri vurur
        el, az = math.radians(el), math.radians(az); d = Vector((yon * K(el) * S(az), -K(el) * K(az), -S(el))); g = bpy.data.lights.new(ad, "SUN"); g.energy = 11; g.angle = .010; o = bpy.data.objects.new(ad, g); C.scene.collection.objects.link(o); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); grupla(ad, o)
    l = lamba((0, 3.6, H - .4), (0, 3.6, 0), 6., 7., 150, kelvin(2900)); grupla("lamba", l)
def yuz_isigi():
    """kâğıtlardan yüzlere vuran ışık"""
    for y in (2.0, 3.2, 4.4, 5.6):
        for q in (-1, 1): l = lamba((q * .16, y, .92), (q * 1.15, y - .10, 1.20), .34, .12, 5.5, kelvin(2800), 2.4); l.visible_camera = l.visible_glossy = False; grupla("lamba", l)
SOLY, SAGY = (1.92, 3.12, 4.34, 5.56), (2.02, 3.24, 4.46, 5.68)
def benim_masam(mod):
    with Yer((.045, .885, .7505), -.035): acikkitap(.52, .33, .024, "kagitd"); yuzey("defterSol", [(-.245, .150, .030), (-.012, .150, .026), (-.012, -.150, .026), (-.245, -.150, .030)]); yuzey("defterSag", [(.012, .150, .026), (.245, .150, .030), (.245, -.150, .030), (.012, -.150, .026)])
    with Yer((.352, .92, .752), 1.25): kalem_(Vector((0, -.075, .006)), Vector((0, .075, .010)))
    bardak(.50, 1.10, .7505, 0); yigin_kitap(.60, 1.42, .7505, 3, 21, .25, .18)
    masalamba(-.665, .80, .75, .35, "pirinc", tur=1, guc=10.)
    # masa zili ve düdük
    torna("zlt", yumusak([(.0001, 0), (.050, 0), (.050, .010), (.044, .014), (.0001, .014)], 2), MZ["ceviz"], (.60, .93, .7505), n=40); torna("zl", yumusak([(.044, .016), (.0455, .018), (.040, .040), (.020, .056), (.0001, .058)], 4), MZ["pirinc"], (.60, .93, .7505), n=48); silindir("zld", .007, .012, MZ["pirinc"], (.60, .93, .808), n=20)
    # günün programı: ayaklı kart
    with Yer((-.385, 1.13, .7505), .24):
        e = -.24; kutu("prk", (.345, .012, .285), (0, .036, .146), MZ["ceviz"], .004, (e, 0, 0)); kutu("prka", (.24, .10, .012), (0, .05, .006), MZ["ceviz"], .003); Q = Matrix.Rotation(e, 4, "X"); f = lambda x, z: tuple(Q @ Vector((x, -.0075, z)) + Vector((0, .036, .146))); dort("prf", [f(-.158, -.128), f(.158, -.128), f(.158, .128), f(-.158, .128)], MZ["kagitd"]); yuzey("kart", [f(-.152, .122), f(.152, .122), f(.152, -.122), f(-.152, -.122)])
    p = W2C(C.scene, C.scene.camera, Vector((.50, 1.10, .845))) if C.scene.camera else None
def kalem_(a, b, mal="siyah", uc="pirinc", ad="klm"):
    d = (b - a); L = d.length; o = torna(ad, [(.0001, 0), (.0008, .001), (.0036, .016), (.0046, .030), (.0048, L - .02), (.0040, L), (.0001, L)], MZ[mal], n=16); o.location = a; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o
def sandal(x, y, don=0., mal="konyak", ah="mese2"):
    """ahşap kütüphane sandalyesi: tornalı ayak, çubuklu kavisli arkalık, çivili deri minder"""
    with Yer((x, y, 0), don):
        kutu("sk", (.46, .45, .034), (0, .005, .418), MZ[ah], .014, par=4); yastik("so", (.415, .40, .046), (0, 0, .452), MZ[mal], .012)
        for a in (-1, 1):
            for b in (-1, 1): boru("sa", [(a * .165, b * .155, .41), (a * .19, b * .18, .24), (a * .215, b * .205, .0)], .0165, MZ[ah], cöz=3)
            boru("sg", [(a * .195, -.185, .20), (a * .195, .185, .20)], .010, MZ[ah])
        boru("sg", [(-.195, 0, .20), (.195, 0, .20)], .010, MZ[ah]); L = [(.255 * S(t), .165 + .105 * K(t) - .02 * abs(S(t)), .845 + .035 * K(t)) for t in np.linspace(-1.25, 1.25, 13)]
        for dz in (0, .030, .060): boru("sr", [(p[0], p[1] + dz * .10, p[2] + dz) for p in L], .0165, MZ[ah], cöz=4)
        for t in np.linspace(-1.12, 1.12, 7): boru("sc", [(.200 * S(t), .150 + .060 * K(t), .43), (.255 * S(t), .165 + .105 * K(t) - .02 * abs(S(t)), .845 + .035 * K(t))], .0082, MZ[ah])
def kupa_(x, y, z, h=.34, mal="altin", kulp=True):
    """bizim kupamız: hiçbir gerçek kupanın kopyası değil"""
    kutu("kpt", (.13 * h / .34, .13 * h / .34, .07 * h / .34), (x, y, z + .035 * h / .34), MZ["ceviz"], .006); q = h / .34; torna("kpg", yumusak([(.0001, .07 * q), (.040 * q, .07 * q), (.030 * q, .09 * q), (.012 * q, .12 * q), (.012 * q, .15 * q), (.045 * q, .19 * q), (.066 * q, .26 * q), (.070 * q, .34 * q), (.066 * q, .34 * q), (.050 * q, .22 * q), (.0001, .20 * q)], 3), MZ[mal], (x, y, z), n=44)
    if kulp: [boru("kpk", [(x + s * .066 * q, y, z + .30 * q), (x + s * .108 * q, y, z + .31 * q), (x + s * .104 * q, y, z + .235 * q), (x + s * .055 * q, y, z + .215 * q)], .0055 * q, MZ[mal], cöz=4) for s in (-1, 1)]
def taktik(x, y, don):
    """ayaklı taktik tahtası: yeşil saha, mıknatıslar"""
    with Yer((x, y, 0), don):
        kutu("ttk", (1.16, .030, .80), (0, 0, 1.32), MZ["mese2"], .008); kutu("tty", (1.08, .012, .72), (0, -.016, 1.32), MZ["yesild"], .002); c = MZ["krem"]; f = lambda a, b, w, h: kutu("ttc", (w, .003, h), (a, -.0235, 1.32 + b), c, 0)
        [f(0, k * .33, 1.0, .006) for k in (-1, 1)]; [f(k * .5, 0, .006, .66) for k in (-1, 0, 1)]; [f(k * .42, j * .17, .16, .006) for k in (-1, 1) for j in (-1, 1)]; [f(k * .34, 0, .006, .34) for k in (-1, 1)]; boru("ttd", [(.09 * K(t), -.0235, 1.32 + .09 * S(t)) for t in np.linspace(0, 2 * pi, 32, endpoint=False)], .003, c, True)
        for k, (a, b) in enumerate(((-.44, 0), (-.30, .20), (-.32, .07), (-.32, -.07), (-.30, -.20), (-.14, .12), (-.16, -.02), (-.13, -.15), (.03, .22), (.07, .0), (.04, -.21))): silindir("ttm", .021, .010, MZ["bordob"] if k else MZ["altin"], (a, -.022, 1.32 + b), (pi / 2, 0, 0), pah=.003, n=24)
        [boru("tta", [(k * .50, .02, 1.70), (k * .54, .02, .0)], .015, MZ["mese2"]) for k in (-1, 1)]; boru("tta", [(0, .04, 1.62), (0, .46, .0)], .015, MZ["mese2"])
# ══ HOCALAR ══
def gozluk(kisi, mal="siyah"):
    """ince çerçeve; başla birlikte döner"""
    H_ = kisi.H; g = []; ey, ez = (H_["eye.L"][1], H_["eye.L"][2]); L = []
    for s, q in ((1, "L"), (-1, "R")):
        c = H_[f"eye.{q}"]; P = [(c[0] + .0225 * K(a), ey - .026 + .004 * abs(K(a)), ez + .0185 * S(a) - .002) for a in np.linspace(0, 2 * pi, 28, endpoint=False)]; L.append(boru("gz", P, .0013, MZ[mal], True, 3)); L.append(boru("gz", [(c[0] + s * .0225, ey - .022, ez + .004), (c[0] + s * .034, ey + .02, ez + .006), (c[0] + s * .036, ey + .075, ez - .002)], .0012, MZ[mal], False, 3))
    L.append(boru("gz", [(H_["eye.R"][0] + .0225, ey - .024, ez + .002), (0, ey - .029, ez + .006), (H_["eye.L"][0] - .0225, ey - .024, ez + .002)], .0013, MZ[mal], False, 3)); kisi.bas_esya = [(o, o.location.copy()) for o in L]
KISI = {
    "viktor": dict(yas=.62, kilo=.35, kas=.1, ten="old_caucasian_male", sac="short01", sacrenk=(7.5, 7.4, 7.6), sakal=.55, kiyafet=(("male_elegantsuit01", (1.5, 1.7, 2.6), 1.),), yuz=(("nose/nose-hump-incr", .5), ("chin/chin-prominent-incr", .3))),
    "marta": dict(erkek=.0, yas=.28, ten="middleage_caucasian_female", sac="ponytail01", sacrenk=(.85, .62, .48), kiyafet=(("female_elegantsuit01", (.62, .54, .42), 1.5, 1.),), ayakkabi=None, yuz=(("cheek/l-cheek-bones-incr", .4), ("cheek/r-cheek-bones-incr", .4))),
    "kwame": dict(irk=(("african", 1.),), yas=.30, kas=.45, boy=.3, ten="middleage_african_male", sac="short04", sacrenk=(.5, .5, .5), sakal=.8, kiyafet=(("male_casualsuit05", (.95, .80, .62), 1.25),), yuz=()),
    "hiroshi": dict(irk=(("asian", 1.),), yas=.50, kilo=-.25, ten="middleage_asian_male", sac="short03", sacrenk=(.55, .55, .58), kiyafet=(("male_casualsuit01", (.55, .58, .70), .85, 1.),), yuz=()),
    "ingrid": dict(erkek=.0, yas=.42, boy=.35, ten="middleage_caucasian_female", sac="bob02", sacrenk=(1.05, .92, .70), kiyafet=(("male_casualsuit02", (.62, .20, .17), 1., 1.),), ayakkabi=None, yuz=()),
    "samir": dict(irk=(("caucasian", .6), ("african", .4)), yas=.18, kas=.2, ten="young_caucasian_male", tenkoyu=.72, sac="short04", sacrenk=(.42, .36, .34), sakal=1., kiyafet=(("male_casualsuit03", (.92, .95, 1.), 1.7, 1.),), yuz=()),
    "enzo": dict(yas=.95, kilo=.55, ten="old_caucasian_male", sac="short02", sacrenk=(12., 11.8, 11.5), kiyafet=(("male_casualsuit05", (.70, .62, .55), 1.1, .7),), yuz=(("nose/nose-scale-vert-incr", .4),)),
    "lucia": dict(erkek=.0, irk=(("caucasian", .6), ("african", .4)), yas=.16, ten="young_caucasian_female", tenkoyu=.82, sac="braid01", sacrenk=(.6, .45, .38), kiyafet=(("male_casualsuit01", (.20, .34, .52), 1.3, 1.),), ayakkabi=None, yuz=()),
    "piotr": dict(yas=.40, kilo=.2, ten="middleage_caucasian_male", sac="short02", sacrenk=(.9, .75, .55), kiyafet=(("male_casualsuit01", (.30, .24, .17), 1.4, 1.),), sakal=.6),
    "amina": dict(erkek=.0, irk=(("african", 1.),), yas=.34, ten="middleage_african_female", sac="afro01", sacrenk=(.6, .5, .45), kiyafet=(("female_elegantsuit01", (.62, .30, .12), 1.6, 1.),), ayakkabi=None),
}
# yer: (masa ortası x, yön: -1 solda oturur +x'e bakar, y)
OTUR = {"viktor": (0, -1, SOLY[0]), "kwame": (0, -1, SOLY[1]), "ingrid": (0, -1, SOLY[2]), "enzo": (0, -1, SOLY[3]), "marta": (0, 1, SAGY[0]), "hiroshi": (0, 1, SAGY[1]), "samir": (0, 1, SAGY[2]), "piotr": (-3.4, -1, 5.2), "amina": (3.4, 1, 5.2)}
MASAY = {0: .75, -3.4: .55, 3.4: .55}
def yum(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def ara(a, b, k):
    """iki poz arasında yumuşak geçiş"""
    if k <= 0: return a
    if k >= 1: return b
    if isinstance(a, dict): return {q: ara(a.get(q, b.get(q)), b.get(q, a.get(q)), k) for q in set(a) | set(b)}
    if isinstance(a, (tuple, list)): return tuple(ara(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k
EL = {"kalem": {0: (30, 45, 30), 1: (0, 22, 24), 2: (40, 38, 18), 3: (44, 48, 24), 5: (46, 56, 34)}, "yatik": {0: (8, 14, 8), 1: (0, 8, 8)}, "yumusak": {0: (24, 32, 20), 1: (0, 14, 14)}, "tut": {0: (42, 58, 34), 1: (0, 24, 26)}, "yumruk": {0: (62, 78, 48), 1: (0, 30, 34)}, "yaz": {0: (26, 34, 18), 1: (0, 12, 10)}}
T0 = dict(kz=.57, kegil=.05, egil=.42, bas=(.42, .0, .0), kapak=.30, goz=(.28, 0), ayak={"L": (.11, -.40, .09), "R": (-.12, -.30, .09)})
SAGYAZ = ((-.13, -.42, .787), (.45, -.85, -.12), (.62, .10, .74), (-.6, .25, -.5), EL["kalem"]); SOLYAT = ((.19, -.40, .774), (-.62, -.75, -.02), (-.8, .5, .02), (.6, .3, -.5), EL["yatik"]); SAGYAT = ((-.20, -.40, .774), (.55, -.80, -.02), (.8, .5, .02), (-.6, .3, -.5), EL["yatik"])
def P(**k): r = dict(T0); r.update(k); return r
YAZ = P(eller={"R": SAGYAZ, "L": SOLYAT}); OKU = P(egil=.34, bas=(.40, 0, 0), eller={"R": SAGYAT, "L": SOLYAT})
CENE = P(egil=.46, bas=(.20, -.10, .10), kapak=.24, eller={"R": SAGYAZ, "L": ((.075, -.335, .985), (-.30, .16, .94), (-.35, -.93, .05), (.42, -.18, -.9), EL["yumusak"])})
CAY = P(egil=.12, bas=(.10, .05, 0), kapak=.12, goz=(.1, 0), eller={"R": ((-.10, -.36, 1.045), (.72, -.38, .50), (.20, .30, .93), (-.62, -.10, -.75), EL["tut"]), "L": SOLYAT}); CAYM = P(egil=.26, bas=(.30, -.12, 0), eller={"R": ((-.24, -.46, .815), (.52, -.80, .10), (.25, .10, .96), (-.7, .1, -.5), EL["tut"]), "L": SOLYAT})
BAK = P(egil=.10, bas=(-.16, .0, 0), kapak=.05, goz=(-.05, 0), eller={"R": SAGYAZ, "L": SOLYAT}); GER = P(egil=-.10, kegil=-.06, bas=(-.10, 0, 0), kapak=.45, omuz={"L": (.10, .05), "R": (.10, .05)}, eller={"R": ((-.155, .045, 1.215), (.80, .42, .42), (.10, -.80, .30), (-.9, -.25, .25), EL["yumusak"]), "L": ((.155, .045, 1.215), (-.80, .42, .42), (-.10, -.80, .30), (.9, -.25, .25), EL["yumusak"])})
GOZLUK = P(egil=.30, bas=(.26, 0, .04), eller={"R": ((-.085, -.300, 1.155), (.42, .10, .90), (.55, -.80, .10), (-.70, -.15, -.7), {0: (50, 60, 30), 1: (0, 14, 14), 2: (14, 18, 10)}), "L": SOLYAT})
GAZETE = P(egil=.02, kegil=-.06, bas=(.30, 0, 0), kapak=.26, eller={"R": ((-.235, -.46, .935), (.06, -.42, .90), (.32, .85, .40), (-.7, .3, -.7), EL["tut"]), "L": ((.235, -.46, .935), (-.06, -.42, .90), (-.32, .85, .40), (.7, .3, -.7), EL["tut"])}); TUS = P(egil=.24, bas=(.26, 0, 0), kapak=.2, eller={"R": ((-.115, -.40, .800), (.16, -.97, -.06), (.9, .1, .05), (-.6, .3, -.6), EL["yaz"]), "L": ((.115, -.40, .800), (-.16, -.97, -.06), (-.9, .1, .05), (.6, .3, -.6), EL["yaz"])})
def kipir(p, t, tohum, kalem=False, tus=False, per=8.):
    """nefes, baş salınımı, göz kırpma, yazı: hepsi 8 saniyede bir başa döner"""
    q = random.Random(tohum); w = 2 * pi * t / per; f = [q.uniform(0, 6.28) for _ in range(12)]; p = dict(p); n = S(2 * w + f[0]); p["nefes"] = n; b = p["bas"]; p["bas"] = (b[0] + .030 * S(w + f[1]) + .012 * S(3 * w + f[2]), b[1] + .045 * S(w + f[3]) + .015 * S(2 * w + f[4]), b[2] + .018 * S(w + f[5])); p["egil"] = p["egil"] + .012 * S(w + f[6]) + .006 * n; g = p["goz"]; p["goz"] = (g[0] + .05 * S(2 * w + f[7]), g[1] + .16 * S(4 * w + f[8]) * (1 if kalem else .8))
    for tk in (q.uniform(.6, 3.), q.uniform(4., 7.2)): d = abs((t - tk + per / 2) % per - per / 2); p["kapak"] = max(p["kapak"], .72 * (1 - min(1, d / .16)) + p["kapak"] * min(1, d / .16))
    if kalem:
        e = dict(p["eller"]); r = e["R"]; u = (t * 3 / per + q.random()) % 1; sx = (-.045 + .10 * (u / .86)) if u < .86 else (.055 - .10 * yum((u - .86) / .14)); hop = .010 * S(pi * (u - .86) / .14) if u > .86 else 0; s_ = int(t * 3 / per + q.random()) % 3; e["R"] = ((r[0][0] + sx + .0035 * S(16 * w + f[9]), r[0][1] + .004 * S(13 * w + f[10]) - .006 * ((t * 3 / per) % 3), r[0][2] + hop + .002 * S(15 * w)), *r[1:]); p["eller"] = e
    if tus:
        e = dict(p["eller"])
        for h in ("R", "L"): r = e[h]; kv = {i: tuple(v + (13 * max(0, S((9 + i + (h == "L") * 2) * w + i * 1.7)) if j == 0 else 0) for j, v in enumerate(EL["yaz"][0])) for i in range(2, 6)}; kv[1] = EL["yaz"][1]; e[h] = (*r[:4], kv)
        p["eller"] = e
    return p
def jest(t, *K_):
    """anahtar pozlar: (saniye, poz) sırası; aradaki geçişler yumuşak"""
    for (a, p), (b, q) in zip(K_, K_[1:]):
        if t <= b: return p if p is q else ara(p, q, yum((t - a) / (b - a)))
    return K_[-1][1]
def cevir(p, dy):
    """oturanın gövdesini hafif çevirir"""
    r = dict(p); r["don"] = r.get("don", 0) + dy; return r
JEST = {"j1": ("viktor", "samir"), "j2": ("marta", "kwame"), "j3": ("hiroshi", "ingrid")}   # her klipte iki kişi kıpırdar, ötekiler çalışır
def poz_al(ad, klip, t):
    j = ad in JEST.get(klip, ())
    if ad == "viktor":   # başını kaldırır, sana bakar, selam verir
        p = jest(t, (0, YAZ), (1.0, YAZ), (2.1, BANA), (2.7, BANA), (3.05, SELAM), (3.45, BANA), (4.6, BANA), (5.9, YAZ), (8, YAZ)) if j else YAZ; return kipir(p, t, 1, not j or t < .9 or t > 6.0)
    if ad == "kwame": return kipir(jest(t, (0, TUS), (1.6, TUS), (2.9, CENE2), (5.6, CENE2), (7.0, TUS), (8, TUS)) if j else TUS, t, 2, tus=not j or t < 1.5 or t > 7.1)
    if ad == "ingrid": return kipir(jest(t, (0, CENE), (.9, CENE), (2.6, GER), (4.6, GER), (6.6, CENE), (8, CENE)) if j else CENE, t, 3, not j or t < .8 or t > 6.7)
    if ad == "enzo": return kipir(GAZETE, t, 4)
    if ad == "marta": return kipir(jest(t, (0, OKU), (1.0, OKU), (2.1, SAYFA0), (3.0, SAYFA1), (3.8, SAYFA2), (5.2, OKU), (8, OKU)) if j else OKU, t, 5)
    if ad == "hiroshi": return kipir(jest(t, (0, YAZ), (3.0, YAZ), (4.3, GOZLUK), (5.3, GOZLUK), (6.6, YAZ), (8, YAZ)) if j else YAZ, t, 6, not j or t < 2.9 or t > 6.7)
    if ad == "samir": return kipir(jest(t, (0, CAYM), (.7, CAYM), (2.3, CAY), (4.3, CAY), (6.2, CAYM), (8, CAYM)) if j else CAYM, t, 7)
    if ad == "piotr": return kipir(YAZ, t, 8, True)
    return kipir(OKU, t, 9)
CENE2 = P(egil=.36, bas=(.10, .12, -.10), kapak=.16, goz=(.12, .1), eller={"L": ((.115, -.40, .800), (-.16, -.97, -.06), (-.9, .1, .05), (.6, .3, -.6), EL["yaz"]), "R": ((-.075, -.335, .985), (.30, .16, .94), (.35, -.93, .05), (-.42, -.18, -.9), EL["yumusak"])})
BANA = P(egil=.20, don=-.16, bas=(-.04, -.62, .02), kapak=.06, goz=(0, -.30), eller={"R": SAGYAZ, "L": SOLYAT}); SELAM = P(egil=.23, don=-.16, bas=(.17, -.60, .02), kapak=.22, goz=(-.12, -.30), eller={"R": SAGYAZ, "L": SOLYAT})
_s = lambda x, y, z: ((x, y, z), (.40, -.80, -.30), (.75, .15, .55), (-.6, .3, -.5), EL["yumusak"]); SAYFA0 = P(egil=.36, bas=(.42, .10, 0), eller={"R": _s(-.22, -.44, .800), "L": SOLYAT}); SAYFA1 = P(egil=.35, bas=(.40, 0, 0), eller={"R": _s(-.06, -.44, .905), "L": SOLYAT}); SAYFA2 = P(egil=.36, bas=(.42, -.10, 0), eller={"R": _s(.07, -.45, .800), "L": SOLYAT})
# ══ MOLA ══
AYAKTA = dict(kz=None, kegil=0., egil=.03, bas=(.05, 0, 0), kapak=.06, goz=(.04, 0), diz=(0, -1, .02), ayak={"L": (.11, -.02, .085), "R": (-.11, .02, .085)})
def D(**k): r = dict(AYAKTA); r.update(k); return r
KOLASAGI = lambda s: ((s * .235, .02, .84), (-s * .05, -.12, -.99), (0, -1, .1), (s * .4, 1, 0), EL["yumusak"]); FINCAN = lambda s, z=1.10, y=-.27: ((s * .12, y, z), (-s * .75, -.55, .25), (-s * .2, .1, .95), (s * .7, .2, -.8), EL["tut"])
DAYAN = lambda s: ((s * .34, .10, 1.02), (s * .2, .3, -.9), (0, -1, 0), (s, .4, 0), EL["yumusak"])
def mola_poz(ad, t):
    w = 2 * pi * t / 8
    if ad == "viktor": return kipir(D(egil=.05, bas=(.0, .10 * S(w), 0), eller={"R": ((-.17 + .05 * S(w), -.50, 1.36 + .06 * S(2 * w)), (.10, -.98, .12), (.95, .1, -.2), (-.5, .2, -.8), {0: (52, 66, 40), 1: (0, 24, 26), 2: (4, 6, 4)}), "L": ((.20, .10, 1.02), (-.75, -.35, -.55), (0, .3, 1), (.9, .5, 0), EL["yumusak"])}), t, 11)
    if ad == "kwame": return kipir(D(bas=(.04, -.22 + .10 * S(w + 1), -.03), eller={"R": KOLASAGI(-1), "L": FINCAN(1, 1.10)}), t, 13)
    if ad == "enzo": return kipir(GAZETE, t, 4)
    if ad == "marta": return kipir(P(egil=.02, kegil=-.03, don=-.30, bas=(.02, -.62 + .07 * S(w), .05), kapak=.06, goz=(0, -.12), eller={"R": ((-.10 + .03 * S(2 * w), -.36, .98 + .05 * S(w)), (.35, -.80, .45), (.5, .2, .8), (-.7, .3, -.7), EL["yumusak"]), "L": ((.12, -.34, 1.02), (-.75, -.40, .45), (-.2, .3, .93), (.62, -.10, -.75), EL["tut"])}), t, 12)
    if ad == "hiroshi": return kipir(P(egil=-.02, kegil=-.05, don=.20, bas=(-.03, .60 + .08 * S(w), 0), kapak=.08, goz=(0, .14), eller={"R": SAGYAT, "L": CAYM_L}), t, 16)
    if ad == "ingrid": return kipir(D(bas=(-.04, .14 * S(w), 0), eller={"R": KOLASAGI(-1), "L": KOLASAGI(1)}), t, 15)
    if ad == "samir": return kipir(D(bas=(-.10, .12 * S(w), 0), eller={"R": ((-.12 + .05 * S(w), -.42, 1.50 + .03 * S(2 * w)), (.05, -.75, .66), (.6, .4, .5), (-.6, .1, -.8), EL["tut"]), "L": KOLASAGI(1)}), t, 14)
    return kipir(D(bas=(.34, .05 * S(w), 0), eller={"R": ((-.10, -.30, 1.12), (.5, -.6, .5), (.8, .2, .3), (-.7, .2, -.7), EL["tut"]), "L": ((.12, -.30, 1.10), (-.5, -.6, .5), (-.8, .2, .3), (.7, .2, -.7), EL["tut"])}), t, 17)
CAYM_L = ((.24, -.46, .815), (-.52, -.80, .10), (-.25, .10, .96), (.7, .1, -.5), EL["tut"])
MOLA_YER = {"enzo": (0, -1, SOLY[3], "otur"), "marta": (0, 1, SAGY[0], "otur"), "hiroshi": (0, 1, SAGY[1], "otur"), "viktor": (1.62, 8.62, 2.30, "ayak"), "kwame": (2.98, 8.10, 3.55, "ayak"), "ingrid": (-.95, 9.45, 3.05, "ayak"), "samir": (-2.66, 9.36, 3.42, "ayak"), "amina": (-2.52, 6.75, .42, "ayak")}
KUR = {}
def esyalar(ad, x, s, y, mod):
    """oturanın önündeki eşya; s: -1 solda"""
    m = MASAY[x]; kx = x + s * (m - .23); don = -s * pi / 2; r = random.Random(ad)
    # masa üstü takımı: yerel -y masanın ortasına bakar
    with Yer((x + s * (m + .23), y, 0), -s * pi / 2):
        if ad in ("viktor", "hiroshi", "piotr", "ingrid"):
            with Yer((-.02, -.50, .7565), .06): acikkitap(.40, .27, .020, "kagitd")
        if ad in ("marta", "amina", "lucia"):
            with Yer((-.02, -.50, .7565), -.03): acikkitap(.44, .29, .034, "kagitd")
        if ad == "kwame" and mod != "x":
            kutu("lpt", (.325, .225, .014), (0, -.50, .762), MZ["gumus2"], .005); kutu("lpk", (.28, .10, .0015), (0, -.475, .770), MZ["siyah"], 0)
            with Yer((0, -.612, .768), 0, e=Matrix.Rotation(-.30, 4, "X")): kutu("lpe", (.325, .008, .215), (0, 0, .1075), MZ["gumus2"], .004); grupla("lamba", dort("lps", [(-.155, .0052, .012), (.155, .0052, .012), (.155, .0052, .205), (-.155, .0052, .205)], parla("lps", (.55, .70, .95), 1.6)))
        if ad in ("viktor", "marta", "enzo"): bardak(.36 if ad != "enzo" else -.33, -.62, .7505, 0 if ad != "marta" else 1, "sir")
        if ad in ("ingrid", "piotr", "viktor", "hiroshi"): yigin_kitap(.40 * (1 if r.random() < .6 else -1), -.55 if ad != "viktor" else -.40, .7505, r.randint(2, 5), r.randint(1, 99), .22, .16)
        with Yer((s * .30, -.80 if m > .6 else -.62, .7505), s * pi / 2 + s * .22): kutu("isl", (.21, .030, .058), (0, 0, .029), MZ["ceviz"], .004, (-.22, 0, 0)); dort("isf", [(-.098, -.0218, .007), (.098, -.0218, .007), (.098, -.0116, .054), (-.098, -.0116, .054)], MZ["krem"]); yuzey("ad_" + ad, [(-.098, -.0116, .054), (.098, -.0116, .054), (.098, -.0218, .007), (-.098, -.0218, .007)])
def hoca_kur(mod):
    MZ["gumus2"] = metal("gumus2", (.42, .43, .45), .30, .2, .1, 60); MZ["kagitd"] = MZ.get("kagitd") or kagit("kagitd", (.80, .76, .66)); L = OTUR if mod != "mola" else MOLA_YER
    for ad, yr in L.items():
        k = I.Insan(ad, **KISI[ad]); KUR[ad] = k; k.bas_esya = []; k.el_esya = []
        if ad in ("hiroshi", "enzo"): gozluk(k, "siyah" if ad == "hiroshi" else "pirinc")
        if mod != "mola" or yr[3] == "otur":
            x, s, y = yr[:3]; m = MASAY[x]; ax, a = x + s * (m + .23), -s * pi / 2; k.yer(ax, y, 0, a)
            sandal(ax + s * .02, y, a, "konyak" if x == 0 else "yesild"); esyalar(ad, x, s, y, mod)
            if ad in ("viktor", "hiroshi", "piotr", "ingrid") and mod != "mola": k.kalem = kalem_(Vector((0, 0, 0)), Vector((0, 0, .145)), "siyah" if ad != "ingrid" else "bordob", ad="kl" + ad)
            if ad == "samir" or (ad == "marta" and mod == "mola"): bardak(0, 0, 0, 1, "sir" if ad == "samir" else "beyaz"); k.fincan = [o for o in C.scene.collection.objects if o.name.startswith(("kp", "kk"))][-2:]
            if ad == "enzo": k.gazete = gazete()
            if ad == "marta" and mod != "mola": k.sayfa = nesne("syf", [(0, 0, 0)] * 26, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)], MZ["kagitd"]); k.sayfa.location = (ax, y, 0); k.sayfa.rotation_euler = (0, 0, a)
        else:
            x, y, a = yr[:3]; k.yer(x, y, 0, a); k.ayakta = k.H["root"][2]
            if ad == "kwame": bardak(0, 0, 0, 1, "sir"); k.fincan = [o for o in C.scene.collection.objects if o.name.startswith(("kp", "kk"))][-2:]
            if ad == "amina": k.kitap = kutu("ktp", (.17, .24, .03), (0, 0, 0), MZ["bordod"], .003)
    bos = [(0, -1, SOLY[0]), (0, -1, SOLY[1]), (0, -1, SOLY[2]), (0, 1, SAGY[2]), (0, 1, SAGY[3])] if mod == "mola" else [(0, 1, SAGY[3])]
    for x, s, y in bos: m = MASAY[x]; q = random.Random(y); sandal(x + s * (m + (.62 if mod == "mola" else .30)), y + q.uniform(-.05, .05), -s * pi / 2 + (q.uniform(-.5, .5) if mod == "mola" else .08), "konyak")
    if mod == "mola": [esyalar(ad, 0, s, y, mod) for ad, s, y in (("viktor", -1, SOLY[0]), ("kwame", -1, SOLY[1]), ("ingrid", -1, SOLY[2]), ("samir", 1, SAGY[2]))]
    for x in (-3.4, 3.4):
        for s in (-1, 1):
            for y in (3.7, 5.2, 6.7):
                if (x, s, y) not in [v[:3] for v in L.values()]: sandal(x + s * .72, y, -s * pi / 2, "yesild")
def gazete():
    n = 11; v, f, uv = [], [], []
    for s in (-1, 1):
        a = len(v)
        for i in range(n): u = i / (n - 1); x = s * .29 * u; y = -.03 * S(u * pi * .9) - .10 * u; [v.append((x, y, z)) or uv.append((.5 + s * u * .5, (z + .20) / .40)) for z in (-.20, .20)]
        f += [(a + 2 * i, a + 2 * i + 1, a + 2 * i + 3, a + 2 * i + 2) for i in range(n - 1)]
    m = M("gzt"); g = m.n("TexBrick"); g.inputs["Color1"].default_value = (.52, .49, .42, 1); g.inputs["Color2"].default_value = (.44, .41, .35, 1); g.inputs["Mortar"].default_value = (.62, .59, .51, 1); g.inputs["Scale"].default_value = 1.; g.inputs["Brick Width"].default_value = .115; g.inputs["Row Height"].default_value = .017; g.inputs["Mortar Size"].default_value = .006; m.l(m.k.outputs["UV"], g.inputs[0]); return nesne("gazete", v, f, m.set(renk=g.outputs[0], puruz=.9, sss=.0), True, uv=uv)
def kare(klip, t):
    """bütün hocaları t anına getirir"""
    for ad, k in KUR.items():
        p = mola_poz(ad, t) if klip == "mola" else poz_al(ad, klip, t)
        if p.get("kz") is None: p = dict(p); p["kz"] = k.ayakta - .006
        k.poz(p); R = k.R["head"]; g = k.M[1]
        for o, yer in k.bas_esya: o.matrix_world = Matrix((*[(*r, q) for r, q in zip(g @ R, k.dunya(k.T["head"] - R @ k.H["head"]))], (0, 0, 0, 1)))
        if hasattr(k, "kalem"):
            a = (k.ucu(1, "R") + k.ucu(2, "R")) / 2; b = k.nokta("el.R", k.H["finger2-1.R"]) + np.array([0, .02, .035]); d = I.birim(b - a); o = k.kalem; e = Vector(k.dunya(a - d * .034)); o.location = e; o.rotation_euler = Vector(g @ d).to_track_quat("Z", "Y").to_euler()
        if hasattr(k, "fincan"):
            q = "L" if klip == "mola" else "R"; a = (k.ucu(1, q) + k.nokta(f"finger3-2.{q}", k.H[f"finger3-2.{q}"])) / 2; egi = 0.; e = k.dunya(a);
            for o in k.fincan: o.location = (e[0], e[1], e[2] - .055)
        if hasattr(k, "gazete"): a = (k.ucu(1, "R") + k.ucu(1, "L")) / 2; e = k.dunya(a + np.array([0, .035, .06])); k.gazete.location = e; k.gazete.rotation_euler = (-.30, 0, math.atan2(g[1, 0], g[0, 0]))
        if hasattr(k, "kitap"): a = (k.ucu(3, "R") + k.ucu(3, "L")) / 2; k.kitap.location = k.dunya(a + np.array([0, 0, .02])); k.kitap.rotation_euler = (.7, 0, math.atan2(g[1, 0], g[0, 0]))
        if hasattr(k, "sayfa"):
            u = yum((t - 2.1) / 1.7) if klip == "jest" else 0.; me = k.sayfa.data; v = []
            for i in range(13): r = i / 12; ac = pi * u; eg = .55 * S(pi * u); x = r * .215; aa = ac - eg * r; xx = -K(aa) * x; zz = S(aa) * x; zz += .020 + .012 * S(pi * min(1, r * 1.1)) * abs(K(ac)); [v.append((xx - .02, yy, .7565 + zz)) for yy in (-.50 - .140, -.50 + .140)]
            me.vertices.foreach_set("co", [q for p_ in v for q in p_]); me.update()
    C.view_layer.update()
# ══ ÇEKİM ══
def kamera(en):
    c = bpy.data.cameras.new("goz"); c.lens = LENS; o = bpy.data.objects.new("goz", c); C.scene.collection.objects.link(o); o.location = GOZ; o.rotation_euler = (math.radians(90 + EGIM), 0, 0); c.dof.use_dof = True; c.dof.focus_distance = 3.1; c.dof.aperture_fstop = 5.6; C.scene.camera = o; r = C.scene.render; r.resolution_x = en; r.resolution_y = round(en * 9 / 16); r.resolution_percentage = 100
def ayar(orn, sabit=True):
    s = C.scene; s.render.engine = "CYCLES"; c = s.cycles; c.samples = orn; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = False; c.max_bounces = int(os.environ.get('SEK', 4)); c.diffuse_bounces = min(3, c.max_bounces); c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 20.; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1.; c.use_light_tree = True; c.seed = 7; s.render.film_transparent = True; s.render.use_persistent_data = True; s.view_settings.view_transform = "Standard"
    v = s.view_layers[0]; [v.lightgroups.add(name=g) for g in KATMAN if g not in v.lightgroups]; v.use_pass_combined = True; v.cycles.denoising_store_passes = True
    for a, g in GRUP.items():
        if a == "__dunya": s.world.lightgroup = g
        elif a in bpy.data.objects: bpy.data.objects[a].lightgroup = g
    par = {m.name for l in PAR.values() for m, _ in l}
    for o in bpy.data.objects:
        if o.type == "LIGHT" and not o.lightgroup: o.lightgroup = "lamba"
        if o.type == "MESH" and any(m and m.name in par for m in o.data.materials) and not o.lightgroup: o.lightgroup = "lamba"
KIRP_P = {"ders": (432, 352, 1464, 904), "mola": (448, 320, 1536, 904)}   # 1920x1080 karede piksel
KIRPLER = {k: ((a + .01) / 1920, (b - .01) / 1080, (c + .01) / 1920, (e - .01) / 1080) for k, (a, b, c, e) in KIRP_P.items()}   # hocaların göründüğü parça: x0 y0 x1 y1 (sol üstten)
KATMAN = ["lamba", "gok", "sabah", "ikindi"]
def dugum(katman):
    """her ışık katmanı ayrı gürültüden arındırılır, tek çok katmanlı EXR'e yazılır"""
    s = C.scene; t = bpy.data.node_groups.new("karistir", "CompositorNodeTree"); s.compositing_node_group = t; s.render.use_compositing = True; s.render.compositor_device = "CPU"; rl = t.nodes.new("CompositorNodeRLayers"); f = t.nodes.new("CompositorNodeOutputFile"); f.format.media_type = "MULTI_LAYER_IMAGE"; f.format.file_format = "OPEN_EXR_MULTILAYER"; f.format.color_depth = "16"; f.format.exr_codec = "ZIP"; n = rl.outputs; nr, al = n.get("Denoising Normal"), n.get("Denoising Albedo")
    f.file_output_items.clear(); ad = {}
    for k in katman:
        d = t.nodes.new("CompositorNodeDenoise"); t.links.new(n[f"Combined_{k}"], d.inputs["Image"]); t.links.new(nr, d.inputs["Normal"]); t.links.new(al, d.inputs["Albedo"]); f.file_output_items.new("RGBA", k); t.links.new(d.outputs[0], f.inputs[len(ad)]); ad[k] = 1
    f.file_output_items.new("FLOAT", "alfa"); t.links.new(n["Alpha"], f.inputs[len(ad)]); return f
def ciz(f, yol): d, a = os.path.split(yol); f.directory = d + "/"; f.file_name = a[:-4]; C.scene.render.filepath = "/tmp/_bos"; bpy.ops.render.render(write_still=False)
def kur(mod, en, orn, katman=KATMAN):
    temizle(); t = time.time(); FORM.clear(); KUR.clear(); GRUP.clear(); YUZEY.clear(); kamera(en); MZ.clear(); oda(); MZ["kagitd"] = kagit("kagitd", (.80, .76, .66)); hoca_kur(mod); yuz_isigi(); benim_masam(mod); ayar(orn); print("kuruldu", round(time.time() - t, 1), "sn", len(bpy.data.objects), "nesne", flush=True)
def kutusu(adlar, klip, pay=14):
    """bu hocaların klip boyunca kapladığı kare parçası (piksel, sol üstten)"""
    s, c = C.scene, C.scene.camera; w, h = s.render.resolution_x, s.render.resolution_y; X, Y = [], []
    for t in range(0, SN * 2 + 1):
        kare(klip, min(SN - .01, t / 2))
        for a in adlar:
            k = KUR[a]; L = [o for o, *_ in k.par] + [o for o, _ in k.bas_esya] + [getattr(k, q) for q in ("kalem", "gazete", "sayfa", "kitap") if hasattr(k, q)] + list(getattr(k, "fincan", []))
            for o in L:
                for v in o.data.vertices[::23]:
                    p = W2C(s, c, o.matrix_world @ v.co)
                    if p.z > .1: X.append(p.x * w); Y.append((1 - p.y) * h)
    x0, x1, y0, y1 = max(0, min(X) - pay), min(w, max(X) + pay), max(0, min(Y) - pay), min(h, max(Y) + pay); return [int(x0 // 8 * 8), int(y0 // 8 * 8), int(math.ceil(x1 / 8) * 8), int(math.ceil(y1 / 8) * 8)]
if __name__ == "__main__":
    A = sys.argv[1:]
    if A[0] == "plaka":
        en = int(A[3]) if len(A) > 3 else 1280; orn = int(A[4]) if len(A) > 4 else 48; kur(A[1], en, orn); kare("mola" if A[1] == "mola" else "sakin", 0.); t = time.time(); f = dugum(KATMAN); ciz(f, A[2]); print("çizildi", round(time.time() - t, 1), "sn", flush=True)
    elif A[0] == "dongu":
        klip, kl, a, b, ad = A[1], A[2], int(A[3]), int(A[4]), int(A[5]); en = int(A[6]) if len(A) > 6 else 1920; orn = int(A[7]) if len(A) > 7 else 12; os.makedirs(kl, exist_ok=True); kur("mola" if klip == "mola" else "ders", en, orn); r = C.scene.render; x0, y0, x1, y1 = KIRPLER["mola" if klip == "mola" else "ders"]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0; f = dugum(KATMAN)
        for i in range(a, b, ad):
            y = f"{kl}/{klip}-{i:03d}.exr"; 
            if os.path.exists(y) and os.path.getsize(y) > 1000: continue
            t = time.time(); kare(klip, i / FPS); t1 = time.time(); ciz(f, y); print(klip, i, round(t1 - t, 1), round(time.time() - t1, 1), flush=True)
    elif A[0] == "derin":   # derinlik: salon.py derin <ders|mola> <exr> [en]
        kur(A[1], int(A[3]) if len(A) > 3 else 1280, 1); kare("mola" if A[1] == "mola" else "sakin", 0.); s = C.scene; s.camera.data.dof.use_dof = False; s.view_layers[0].use_pass_z = True; f = dugum(["lamba"]); t = s.compositing_node_group; rl = next(n for n in t.nodes if n.bl_idname == "CompositorNodeRLayers"); f.file_output_items.new("FLOAT", "z"); t.links.new(rl.outputs["Depth"], f.inputs[2]); ciz(f, A[2])
    elif A[0] == "veri":
        D_ = {}
        for mod in ("ders", "mola"):
            kur(mod, 1920, 8); s, c = C.scene, C.scene.camera; nk = lambda p: [round(q, 5) for q in (lambda r: (r.x, 1 - r.y))(W2C(s, c, Vector(p)))]; kare("mola" if mod == "mola" else "sakin", 0.); Y = {a: [nk(p[i:i + 3]) for i in range(0, 12, 3)] for a, p in YUZEY["lamba"].items()}; bas = {a: nk(k.dunya(k.T["head"] + np.array([0, 0, .24]))) for a, k in KUR.items()}; D_[mod] = {"bas": bas}
            if mod == "ders": D_["yuzey"] = {a: p for a, p in Y.items() if not a.startswith("ad_")}; D_["ad"] = {a[3:]: p for a, p in Y.items() if a.startswith("ad_")}
        yon = lambda t: nk((GOZ[0] - t[0] * 300, GOZ[1] - t[1] * 300, GOZ[2] - t[2] * 300)); gun = {}
        for ad in ("sabah", "ikindi"): v = bpy.data.objects[ad].matrix_world.to_3x3() @ Vector((0, 0, -1)); gun[ad] = yon(v)
        D_.update(kirp=KIRP_P, fps=FPS, sn=SN, ufuk=nk((0, 3000, 1.42))[1], cay=nk((.50, 1.10, .845)), zil=nk((.60, .93, .80)), gun=gun, lamba=[nk((0, y, 1.07)) + [round(1 / (y + .55), 4)] for y in (2.38, 3.60, 4.82, 6.04)] + [nk((-.665, .80, 1.07)) + [.7]], kure=[nk((q * 2.28, y, 3.62)) + [round(1 / (y + .55), 4)] for q in (-1, 1) for y in (3.4, 5.9, 8.4)], odak=round(LENS / 36, 5)); json.dump(D_, open(A[1], "w"), separators=(",", ":")); print(json.dumps(D_)[:1800])
