"""GECE TRENİ · bilette seçilen altı vagonun içi. python vagon6.py <ad> <çıktı.exr> [en] [örnek]
   ad: gozlem · telgraf · posta · kitap · yatak · kurye. Her biri kendi ışığıyla çizilir; gök, yıldız ve film eğrisi vagon6_pisir.py'de eklenir.
   Malzemeler vagon.py'deki kompartımanla aynıdır. Dışarıdan doku yok; tavandaki harita public/dunya/yuzey.png'den çizilir (harita6 işi)."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import mekan as MK, numpy as np
from mekan import goz, yastik, kutu, dik
from vagon import kapitone, yuvarlak, delikli, halka
from types import SimpleNamespace as NS
R = random.Random(16); PI = math.pi; GEC = os.environ.get("GECICI", "/tmp")

# ── malzemeler (vagon.py ile aynı reçeteler) ──
def gerec():
    g = NS(); g.ceviz = ahsap("ceviz", (.018, .0085, .0042), (.070, .034, .016), (.150, .082, .040), tahta=9.); g.koyu = ahsap("koyu", (.009, .0048, .003), (.030, .016, .009), (.060, .034, .019), tahta=9.); g.zemin = ahsap("zeminah", (.010, .0055, .003), (.036, .019, .010), (.072, .041, .022), tahta=.11)
    k = M("kok"); a = k.gur(k.kor((1, 1, 1)), 3.2, 9, .66, 2.4); b = k.gur(k.kor((2, 2, 7)), 6., 8, .7, 3.4); g.kok = k.set(renk=k.kar(.6, k.ramp(a, (.28, (.028, .012, .005)), (.50, (.115, .052, .022)), (.72, (.215, .112, .050))), k.ramp(b, (.3, .55), (.62, 1.25)), "MULTIPLY"), puruz=.22, vernik=.7, vpuruz=.07, yansi=.5)
    g.pirinc = metal("pirinc", (.72, .47, .18), .20, .5, .20, 70); g.pirincm = metal("pirincm", (.60, .40, .17), .34, .5, .22, 60); g.celik = metal("celik", (.56, .57, .58), .2, .8, .2, 90); g.demir = metal("demir", (.17, .18, .19), .42, .8, .22, 30); g.bakir = metal("bakir", (.70, .30, .13), .28, .4, .15, 90)
    g.krem = boya("krem", (.52, .47, .37), .5, .12, 50, .05, (.30, .26, .2)); g.siyah = boya("siyah", (.010, .010, .011), .4, .1, 100); g.beyaz = boya("beyaz", (.70, .68, .62), .35, .05, 40, 0, vernik=.4); g.emaye = boya("emaye", (.008, .050, .038), .16, .03, 24, .10, (.10, .11, .11), .9)
    g.deriK = deri("derik", (.105, .036, .014), .40); g.deriS = deri("deris", (.060, .018, .010), .38); g.deriY = deri("deriy", (.014, .034, .026), .40); g.deriT = deri("derit", (.150, .066, .026), .46)
    g.kagit = kagit("kagit"); g.kagit2 = kagit("kagit2", (.66, .55, .37)); g.mur = boya("mur", (.022, .024, .040), .7); g.mum = M("mum").set(renk=(.42, .012, .014), puruz=.28, sss=.12, vernik=.35, vpuruz=.2); g.cam = camduz("cam"); g.kristal = camsi("kristal", (1, 1, 1), .0, 1.48)
    return g
def hali(ad, renk=(.075, .014, .014), kenar=(.26, .15, .050), en=1., boy=3.):
    """uzun yol halısı: koyu zemin, iki ince bordür"""
    m = M(ad); s = m.n("SeparateXYZ"); m.l(m.k.outputs["Object"], s.inputs[0]); x = m.mat("DIVIDE", m.mat("ABSOLUTE", s.outputs["X"]), en / 2); w = m.gur(m.kor((1, 1, 1)), 240, 4, .7); b = m.ramp(x, (.0, 0.), (.795, 0.), (.80, 1.), (.825, 1.), (.83, 0.), (.875, 0.), (.88, .7), (.935, .7), (.94, 0.)); d = m.vor(m.kor((9, 9, 9)), 1., "F1"); r = m.kar(m.mat("MULTIPLY", m.ramp(d, (.20, .55), (.32, 0.)), .5), renk, tuple(q * 2.4 for q in renk)); r = m.kar(b, r, kenar); return m.set(renk=r, puruz=.95, kadife=.6, normal=m.kab(w, .6, .002), yansi=.1)
def ampul(ad, yer, r, guc, k=2600, w=6., hedef=None, tip="POINT"):
    """görünen küçük ampul ve gerçek ışığı"""
    if r: torna(ad, yumusak([(.0001, -r), (r * .7, -r * .8), (r, 0), (r * .7, r * .8), (.0001, r)], 4), isiyan(ad + "m", tuple(q ** .8 for q in kelvin(k)), guc), yer, n=32)
    l = alan(ad + "l", yer, hedef or (yer[0], yer[1], 0), max(r, .02) * (1 if tip == "POINT" else 2), max(r, .02) * 2, w, kelvin(k), tip); l.visible_camera = False; l.visible_glossy = False; return l
def alanl(ad, yer, hedef, en, boy, guc, renk, parlak=False): l = alan(ad, yer, hedef, en, boy, guc, renk); l.visible_camera = False; l.visible_glossy = parlak; return l
def kart(ad, yer, hedef, en, boy, guc, renk):
    """yalnız parlak yüzeylerde görünen ışık: pirincin, cilanın ve camın kenarını okutur"""
    l = alan(ad, yer, hedef, en, boy, guc, renk); l.visible_camera = l.visible_diffuse = l.visible_transmission = False; return l
def camaz(ad, k=.35):
    m = M(ad); f = m.n("Fresnel"); f.inputs["IOR"].default_value = 1.45; g = m.n("BsdfGlossy"); g.inputs["Roughness"].default_value = .015; t = m.n("BsdfTransparent"); x = m.n("MixShader"); m.l(m.mat("MULTIPLY", f.outputs[0], k), x.inputs[0]); m.l(t.outputs[0], x.inputs[1]); m.l(g.outputs[0], x.inputs[2]); m.l(x.outputs[0], m.o.inputs[0]); return m.m
def kemer(ad, hx, dz, tepe, y0, y1, mal, us=.82, n=48, kal=0., ters=False):
    """basık kemer tavan; kal verilirse kalınlığı olan kaburga"""
    v, f, uv = [], [], []
    for y in (y0, y1):
        for i in range(n + 1): a = PI * i / n; v.append((hx * math.cos(a), y, dz + (tepe - dz) * math.sin(a) ** us)); uv.append(((1 - i / n) if not ters else i / n, (y - y0) / max(1e-6, y1 - y0)))
    f = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; o = nesne(ad, v, f, mal, uv=uv)
    if kal: s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = kal; s.offset = 1
    return o
def masalamba(G, yer, o=1., w=9., guc=1.2, renk=(1., .50, .20)):
    x, y, z = yer; t = lambda p: [(r * o, h * o) for r, h in p]; torna("lt%.2f" % x, t(yumusak([(.0001, .030), (.016, .028), (.030, .020), (.062, .014), (.070, .006), (.070, 0)], 4)), G.pirinc, yer); torna("lg%.2f" % x, t(yumusak([(.010, .02), (.012, .04), (.008, .055), (.0075, .085), (.015, .105), (.018, .118), (.010, .132), (.0065, .150), (.0065, .200)], 4)), G.pirinc, yer, n=48)
    b = M("bs%.2f" % x); pil = b.n("TexWave", bands_direction="X"); b.l(b.kor((1, 1, 1), "UV"), pil.inputs[0]); pil.inputs["Scale"].default_value = 11.; bs = b.set(renk=(.62, .40, .22), puruz=.8, normal=b.kab(pil.outputs[1], .7, .004), isik=b.kar(1., renk, b.ramp(pil.outputs[1], (.0, .55), (1., 1.25)), "MULTIPLY"), isikg=guc); n, K = 96, 12; v, f, uv = [], [], []
    for j in range(K + 1):
        q = j / K; h = .160 + .125 * q; r = .100 - .052 * q ** .82 + .004 * math.sin(q * PI)
        for i in range(n + 1): a = 2 * PI * i / n; k = 1 + .010 * math.cos(a * 40); v.append((r * k * math.cos(a) * o, r * k * math.sin(a) * o, h * o)); uv.append((i / n * 6.283, q))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(K) for i in range(n)]; q = nesne("bsn%.2f" % x, v, f, bs, uv=uv); q.location = yer
    for i, (r, h) in enumerate(((.100, .160), (.0485, .285))): torna("bk%d%.2f" % (i, x), t([(r + .0016, h - .002), (r + .0030, h), (r + .0016, h + .002)]), G.pirinc, yer, n=96)
    ampul("la%.2f" % x, (x, y, z + .215 * o), 0, 0, 2550, w); alanl("lb%.2f" % x, (x, y, z + .165 * o), (x, y, z), .15 * o, .15 * o, w * .4, kelvin(2500))
def koltuk(ad, G, yer, don, mal):
    """alçak deri kulüp koltuğu: düğmeli sırt, dolgun kolçak"""
    K = bos(ad, yer, (0, 0, don)); P = lambda n, b, y, r=(0, 0, 0), s=.02: (lambda o: (bag(o, K), setattr(o, "rotation_euler", r)))(yastik(ad + n, b, y, mal, s, 14)); once = set(bpy.data.objects)
    P("ot", (.56, .56, .17), (0, .02, .40), s=.030); P("alt", (.74, .64, .20), (0, .0, .22), s=.004)
    for s in (-1, 1): P("kol%d" % s, (.17, .66, .30), (s * .345, .0, .46), s=.012); o = torna(ad + "yuv%d" % s, [(.0001, -.335), (.080, -.335), (.095, -.322), (.095, .322), (.080, .335), (.0001, .335)], mal, (s * .350, 0, .605), (PI / 2, 0, 0), 40); bag(o, K)
    kapitone(ad + "sirt", -.30, .30, .0, .52, 0, 1, mal, mal)
    yeni = [o for o in bpy.data.objects if o not in once and o.name.startswith(ad + "sirt")]; S = bos(ad + "S", (0, .285, .47), (-.24, 0, PI / 2)); bag(S, K)
    for o in yeni: bag(o, S)
    o = yastik(ad + "ark", (.70, .15, .62), (0, .335, .70), mal, .010, 14); o.rotation_euler = (-.22, 0, 0); bag(o, K); o = torna(ad + "ust", [(.0001, -.33), (.055, -.33), (.070, -.315), (.070, .315), (.055, .33), (.0001, .33)], mal, (0, .405, 1.005), (0, PI / 2, 0), 40); bag(o, K)
    # kapitone düğmeleri de sırtla birlikte döner
    for o in [o for o in bpy.data.objects if o.name.startswith(ad + "sirtd")]:
        if o.parent is None: bag(o, S)
    for x in (-.30, .30):
        for y in (-.26, .26): bag(torna(ad + "ay%.1f%.1f" % (x, y), yumusak([(.012, 0), (.022, .02), (.030, .07), (.034, .12)], 2), G.koyu, (x, y, 0), n=24), K)
    return K
def zarf(ad, en, boy, kal, mal, yer=(0, 0, 0), don=(0, 0, 0), kapak=None, muhur=None, pul=None, ana=None):
    """zarf: ince gövde, üçgen kapak, istenirse mum mühür ya da pul"""
    Z = bos(ad, yer, don); bag(kutu(ad + "g", (en, boy, kal), (0, 0, kal / 2), mal, min(.0012, kal * .3)), Z)
    if kapak: h = kal + .0009; u = boy * .56; v = [(-en / 2, boy / 2, kal + .0002), (en / 2, boy / 2, kal + .0002), (en * .05, boy / 2 - u, h), (-en * .05, boy / 2 - u, h)]; o = nesne(ad + "k", v, [(0, 3, 2, 1)], kapak, False); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0008; s.offset = 1; bag(o, Z)
    if muhur: bag(mumla(ad + "m", (0, boy / 2 - boy * .50, kal + .001), min(en, boy) * .155, muhur), Z)
    if pul: bag(kutu(ad + "p", (boy * .22, boy * .27, .0004), (en / 2 - boy * .19, boy / 2 - boy * .21, kal + .0003), pul, 0), Z)
    if ana: bag(Z, ana)
    return Z
def mumla(ad, yer, r, mal):
    """kenarı taşmış mum mühür, ortası basık, yıldızlı"""
    q = random.Random(ad); fz = [q.uniform(0, 6.28) for _ in range(4)]; n, m = 72, 14; v, f = [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n):
            a = 2 * PI * i / n; dis = 1 + .07 * math.sin(3 * a + fz[0]) + .05 * math.sin(5 * a + fz[1]) + .03 * math.sin(9 * a + fz[2]); rr = r * t * (1 if t < .72 else 1 + (dis - 1) * (t - .72) / .28); yil = max(0, math.cos(2.5 * ((a + .3) % (2 * PI / 5) - PI / 5)) - .55 * (t / .5)) if t < .52 else 0; h = r * (.13 + .035 * min(1, yil * 2.2) if t < .66 else .13 + .16 * math.sin((t - .66) / .34 * PI) ** .8 - .10 * max(0, (t - .86) / .14)); v.append((rr * math.cos(a), rr * math.sin(a), max(0, h)))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; f = [q[::-1] for q in f]; o = nesne(ad, v, f, mal); o.location = yer; return o
def karma(ad, *l):
    """köşe rengi 'renk' ile boyanan toplu nesne malzemesi"""
    m = M(ad); a = m.n("Attribute"); a.attribute_name = "renk"; return m, a.outputs[0]
def toplu(ad, kutular, mal):
    """çok sayıda küçük kutu tek ağda: [(merkez, yarıboy, (x,y,z ekseni), renk)]"""
    v, f, c, uv = [], [], [], []; F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    for (o, h, E, r) in kutular:
        b = len(v); o = Vector(o)
        for sz in (-1, 1):
            for sy in (-1, 1):
                for sx in (-1, 1): v.append(tuple(o + E[0] * (h[0] * sx) + E[1] * (h[1] * sy) + E[2] * (h[2] * sz))); uv.append(((sx + 1) / 2, (sz + 1) / 2)); c.append(r)
        f += [tuple(b + i for i in q) for q in F]
    o = nesne(ad, v, f, mal, False, uv=uv); A = o.data.color_attributes.new("renk", "FLOAT_COLOR", "POINT"); A.data.foreach_set("color", np.array([(*q, 1) for q in c], "f4").ravel()); return o
def EKS(a=0., b=0., g=0.): m = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(b, 3, "Y") @ Matrix.Rotation(g, 3, "X"); return [m @ Vector((1, 0, 0)), m @ Vector((0, 1, 0)), m @ Vector((0, 0, 1))]
def gunes(ad, yer, hedef, guc, renk, aci=.012):
    l = bpy.data.lights.new(ad, "SUN"); l.energy = guc; l.color = renk; l.angle = aci; o = bpy.data.objects.new(ad, l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler(); return o
def ortam(renk, guc): w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (*renk, 1); w.inputs[1].default_value = guc
def tabak_cay(G, x, y, z, no=0):
    ck = [(.0001, .010), (.019, .0105), (.0225, .014), (.0215, .030), (.0185, .050), (.0190, .062), (.0235, .080), (.0285, .096)]; torna("tabak%d" % no, yumusak([(.0001, .004), (.028, .004), (.044, .007), (.057, .013), (.058, .0145), (.044, .0095), (.028, .0065), (.0001, .0062)], 2), G.beyaz, (x, y, z), n=72); torna("bardak%d" % no, yumusak(ck, 4) + [(q - .0014, h) for q, h in reversed(yumusak(ck, 4)) if h > .012], G.kristal, (x, y, z), n=64); torna("cayi%d" % no, [(.0001, .0135), (.0195, .0138), (.0200, .030), (.0170, .050), (.0174, .062), (.0210, .0775), (.0001, .0775)], M("cay%d" % no).set(renk=(.42, .075, .010), puruz=.0, gecir=.92, ior=1.33), (x, y, z), n=48)

# ═══ 1 · GÖZLEM VAGONU ═══ vagonun ucu camdan bir yarım küre; ay ışığı kaburgaların gölgesini halıya düşürür
def gozlem():
    S = MK.sahne(); G = gerec(); Rr, ZS, YE, Y0 = 1.34, .84, 1.15, -2.9; cer = metal("cer", (.42, .30, .15), .30, .5, .2, 50)
    hl = hali("hali", (.030, .010, .026), (.30, .19, .07), 2.5); kutu("zemin", (3.2, 6.2, .06), (0, -.3, -.03), hl, 0)
    # alt gövde: U biçimli ceviz lambri
    def u_yol(r, n=26): return [(r, Y0)] + [(r * math.cos(PI * i / n), YE + r * math.sin(PI * i / n)) for i in range(n + 1)] + [(-r, Y0)]
    def serit(ad, r, z0, z1, mal, kal=.03):
        p = u_yol(r); v = [(x, y, z) for z in (z0, z1) for x, y in p]; n = len(p); o = nesne(ad, v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mal); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = kal; s.offset = 0; return o
    serit("lambri", Rr, 0, ZS, G.ceviz); serit("kapl", Rr - .024, .16, ZS - .13, G.kok, .010)
    for z in (.145, ZS - .115): boru("cz%.2f" % z, [(x, y, z) for x, y in u_yol(Rr - .032)], .005, G.pirinc).data.splines[0].order_u = 2
    for i in range(27): a = PI * i / 26; kutu("dk%d" % i, (.020, .020, ZS - .06), ((Rr - .022) * math.cos(a), YE + (Rr - .022) * math.sin(a), ZS / 2), G.koyu, .004, (0, 0, a))
    # geniş eşik ve üstünde pirinç korkuluk
    p, q_ = u_yol(Rr + .02), u_yol(Rr - .15); n = len(p); o = nesne("esik", [(x, y, ZS) for x, y in p] + [(x, y, ZS) for x, y in q_], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], G.kok); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .035; s.offset = 0; boru("esikp", [(x, y, ZS + .001) for x, y in u_yol(Rr - .152)], .011, G.pirinc).data.splines[0].order_u = 2
    # cam kubbe: tonoz ve yarım küre
    KZ = 1.02; tz = lambda e: ZS + Rr * KZ * math.sin(e); tr_ = lambda e: Rr * math.cos(e); E = [math.radians(q) for q in (0, 27, 52, 74)]
    def egri(ad, nok, r): b = boru(ad, nok, r, cer, cöz=4); return b
    ys = [Y0 + .55 + i * .62 for i in range(6)] + [YE]
    for k, y in enumerate(ys): egri("kab%d" % k, [(tr_(a), y, tz(a)) for a in [PI * i / 24 for i in range(25)]], .021)
    for b in range(1, 8): a = PI * b / 8; egri("mer%d" % b, [(tr_(e) * math.cos(a), YE + tr_(e) * math.sin(a), tz(e)) for e in [PI / 2 * i / 14 for i in range(15)]], .017)
    for e in E[1:]:
        r = tr_(e); egri("par%.2f" % e, [(r, Y0, tz(e))] + [(r * math.cos(PI * i / 18), YE + r * math.sin(PI * i / 18), tz(e)) for i in range(19)] + [(-r, Y0, tz(e))], .012)
    egri("tepe", [(0, Y0, tz(PI / 2)), (0, 0, tz(PI / 2)), (0, YE, tz(PI / 2))], .018); torna("gobek", yumusak([(.0001, -.05), (.03, -.045), (.075, -.02), (.09, .01)], 4), G.pirinc, (0, YE, tz(PI / 2) - .01), n=48)
    for k, y in enumerate(ys):   # kaburga ayakları: küçük pirinç pabuç
        for s in (-1, 1): kutu("pb%d%d" % (k, s), (.05, .07, .05), (s * (Rr - .012), y, ZS + .03), G.pirinc, .010)
    v, f = [], []; n = 40; m = 12
    for y in (Y0, YE): v += [(tr_(PI * i / n) * .994, y, tz(PI * i / n) - .004) for i in range(n + 1)]
    f = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; b0 = len(v)
    for j in range(m + 1): e = PI / 2 * j / m; v += [(tr_(e) * .994 * math.cos(PI * i / n), YE + tr_(e) * .994 * math.sin(PI * i / n), tz(e) - .004) for i in range(n + 1)]
    f += [(b0 + j * (n + 1) + i, b0 + j * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; nesne("cam", v, f, camaz("kubbecam", .30))
    # iki koltuk yıldızlara bakar, arada küçük masa ve kısık lamba
    koltuk("k1", G, (-.74, .16, 0), PI - .62, G.deriK); koltuk("k2", G, (.76, .10, 0), PI + .70, G.deriK)
    TZ = .52; torna("sehpa", yumusak([(.0001, TZ), (.225, TZ), (.235, TZ - .008), (.232, TZ - .022), (.0001, TZ - .024)], 2), G.kok, (.02, .52, 0), n=96); torna("sehpap", [(.2355, TZ - .018), (.239, TZ - .010), (.2355, TZ - .002)], G.pirinc, (.02, .52, 0), n=96); torna("sehpaa", yumusak([(.13, 0), (.12, .02), (.03, .035), (.016, .10), (.022, .28), (.014, .42), (.05, TZ - .024)], 4), G.pirincm, (.02, .52, 0), n=48)
    masalamba(G, (.09, .60, TZ), .92, 3.4, .75, (1., .42, .13)); tabak_cay(G, -.075, .45, TZ)
    # açık yıldız atlası
    A = bos("atlas", (.03, .40, TZ), (0, 0, .25)); bag(kutu("atk", (.20, .14, .006), (0, 0, .003), deri("atkd", (.012, .018, .045), .4), .001), A); bag(kutu("ats", (.186, .130, .008), (0, 0, .010), G.kagit, .002), A)
    # pirinç teleskop, ahşap üç ayak
    T = bos("tel", (.0, 1.42, 1.18), (0, 0, 0)); yon = Vector((-.52, .40, .72)).normalized(); T.rotation_euler = yon.to_track_quat("Z", "Y").to_euler()
    bag(torna("tb", [(.0001, -.30), (.020, -.30), (.024, -.285), (.024, -.235), (.018, -.225), (.018, -.13), (.030, -.12), (.032, -.10), (.032, .0), (.040, .012), (.043, .03), (.043, .52), (.052, .53), (.054, .55), (.054, .60), (.047, .605)], G.pirinc, n=64), T); bag(torna("tbd", [(.0435, .06), (.0452, .065), (.0452, .30), (.0435, .305)], deri("tbdd", (.045, .012, .009), .4), n=64), T); bag(torna("tbc", [(.0001, .59), (.046, .59)], camsi("mercek", (.35, .45, .8), .05, 1.5), n=48), T)
    for r, z in ((.047, .02), (.047, .34), (.047, .50), (.036, -.11)): bag(torna("th%.2f" % z, [(r - .004, z - .008), (r, z - .006), (r, z + .006), (r - .004, z + .008)], G.pirincm, n=48), T)
    bag(torna("bul", [(.0001, -.10), (.010, -.10), (.010, .06), (.014, .07), (.014, .10)], G.pirinc, (0, -.062, .10), n=32), T)
    torna("bas", yumusak([(.0001, -.10), (.03, -.10), (.045, -.05), (.028, .0), (.02, .06)], 4), G.pirincm, (0, 1.42, 1.09), n=40)
    for i in range(3): a = 2 * PI * i / 3 + .4; x, y = .34 * math.cos(a), .34 * math.sin(a); boru("ta%d" % i, [(x * .10, 1.42 + y * .10, 1.02), (x * .6, 1.42 + y * .6, .50), (x, 1.42 + y, .01)], .014, G.koyu); boru("tk%d" % i, [(x * .5, 1.42 + y * .5, .56), (0, 1.42, .52)], .005, G.pirinc)
    # ışık: soldan yüksek ay, ufkun soluk aydınlığı, arkada koridor kapısının sıcak aralığı
    ortam((.10, .17, .42), .20); gunes("ay", (-2.7, 2.3, 3.3), (.15, .4, .2), 1.65, (.55, .72, 1.), .010); alanl("kapi", (.55, -2.75, 1.25), (0, .4, .6), .5, 1.5, 7., kelvin(2700)); alanl("ufuk", (0, YE + 3.4, 1.0), (0, .4, .9), 6, 1.2, 26., (.36, .50, 1.))
    kart("ky", (-1.0, -2.2, 2.0), (0, 1.0, .9), 1.6, .5, 16., kelvin(3000)); kart("ky2", (2.6, 1.0, 2.6), (0, .8, .8), 1.2, 2.2, 40., (.5, .68, 1.)); goz((.05, -2.42, 1.60), (.0, 1.30, 1.37), 20.5, 5.6, 2.75); return S

# ═══ 2 · TELGRAF VAGONU ═══ kâğıt şerit maniplenin yanından kıvrılıp önüne kadar gelir
def telgraf():
    S = MK.sahne(); G = gerec(); TZ = .78; kutu("masa", (2.3, .74, .040), (0, .05, TZ - .020), G.kok, .008); kutu("masap", (2.3, .008, .016), (0, -.322, TZ - .020), G.pirinc, .002); kutu("masaalt", (2.3, .70, .10), (0, .07, TZ - .09), G.ceviz, .004); kutu("sumen", (.78, .44, .004), (.08, -.08, TZ + .002), G.deriY, .001); [boru("smp%d" % i, [(x0, y0, TZ + .005), (x1, y1, TZ + .005)], .0014, G.pirinc) for i, (x0, y0, x1, y1) in enumerate(((-.29, -.28, .45, -.28), (-.29, .12, .45, .12), (-.29, -.28, -.29, .12), (.45, -.28, .45, .12)))]
    # arkada güvercin gözleri
    YA = .40; kutu("arka", (2.4, .02, 1.7), (0, YA + .24, TZ + .80), G.koyu, 0); nx, nz, gx, gz = 15, 6, .150, .135; X0 = -nx * gx / 2; Z0 = TZ + .20; gzr = random.Random(4)
    kutu("gust", (nx * gx + .04, .27, .024), (0, YA + .11, Z0 + nz * gz + .012), G.ceviz, .004); kutu("galt", (nx * gx + .04, .27, .024), (0, YA + .11, Z0 - .012), G.ceviz, .004)
    for i in range(nx + 1): kutu("gd%d" % i, (.010, .24, nz * gz), (X0 + i * gx, YA + .115, Z0 + nz * gz / 2), G.ceviz, .002)
    for j in range(1, nz): kutu("gy%d" % j, (nx * gx, .24, .010), (0, YA + .115, Z0 + j * gz), G.ceviz, .002)
    KU = []; ren = [(.66, .58, .43), (.72, .67, .55), (.60, .49, .30), (.70, .62, .46), (.52, .55, .55), (.62, .40, .30)]
    for i in range(nx):
        for j in range(nz):
            cx, cz = X0 + (i + .5) * gx, Z0 + j * gz + .006; bol = gzr.random()
            kutu("et%d_%d" % (i, j), (.040, .003, .013), (cx, YA - .008, cz - .006), G.pirinc, .0008)
            if bol < .20: continue
            if bol < .55:   # rulo telgraflar
                for k in range(gzr.randint(1, 4)): r = gzr.uniform(.012, .019); torna("ru%d_%d_%d" % (i, j, k), [(r * .55, 0), (r * .6, -.001), (r, 0), (r, .17)], G.kagit if gzr.random() < .6 else G.kagit2, (cx + (k - 1.2) * .033 + gzr.uniform(-.004, .004), YA + gzr.uniform(-.01, .05), cz + r + (.03 if k == 3 else 0)), (-PI / 2, 0, 0), 24)
            else:           # katlanmış kâğıtlar
                h = 0
                for k in range(gzr.randint(2, 9)): kl = gzr.uniform(.0022, .007); KU.append(((cx + gzr.uniform(-.01, .01), YA + .10 + gzr.uniform(-.02, .03), cz + h + kl / 2), (gx * .40, .085, kl / 2 * .86), EKS(gzr.uniform(-.09, .09)), tuple(c * gzr.uniform(.8, 1.1) for c in gzr.choice(ren)))); h += kl
    m, a = karma("kagitlar"); toplu("kagitlar", KU, m.set(renk=a, puruz=.86, yansi=.2))
    # duvar saati
    sx, sz = .0, Z0 + nz * gz + .20; torna("saat", yumusak([(.0001, .02), (.115, .02), (.135, .03), (.150, .018), (.156, 0)], 2), G.pirinc, (sx, YA + .06, sz), (PI / 2, 0, 0), 96); torna("kadran", [(.0001, .024), (.118, .024)], G.krem, (sx, YA + .06, sz), (PI / 2, 0, 0), 96)
    # yeşil camlı masa lambası
    lx, ly = -.435, .135; torna("lt", yumusak([(.0001, .034), (.030, .032), (.050, .022), (.095, .014), (.100, .006), (.100, 0)], 4), G.pirinc, (lx, ly, TZ), n=72); boru("lk", [(lx, ly, TZ + .02), (lx, ly, TZ + .20), (lx, ly + .01, TZ + .34), (lx, ly - .01, TZ + .405), (lx, ly - .06, TZ + .40)], .008, G.pirinc)
    yc = M("yesilcam").set(renk=(.004, .115, .045), puruz=.10, isik=(.02, .42, .13), isikg=.55, vernik=1., vpuruz=.03); bc = M("beyazcam").set(renk=(.8, .8, .74), puruz=.3, isik=(1., .74, .40), isikg=2.6)
    def yarim(ad, r, L, mal, iv=0):
        n, k = 20, 26; v = [((-L / 2 + L * i / k) * (1 - .06 * (1 - math.sin(PI * j / n)) * 0), (r - iv) * math.cos(PI * j / n), (r - iv) * .80 * math.sin(PI * j / n)) for i in range(k + 1) for j in range(n + 1)]; f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(k) for j in range(n)]; o = nesne(ad, v, f, mal); o.location = (lx, ly - .055, TZ + .345); o.rotation_euler = (.16, 0, .10); return o
    o = yarim("abajur", .092, .30, yc); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .003; yarim("abic", .092, .296, bc, .0045)
    alanl("abaj", (lx, ly - .055, TZ + .335), (lx + .10, ly - .12, TZ), .26, .07, 7.5, kelvin(2700)); ampul("abn", (lx, ly - .055, TZ + .37), 0, 0, 2600, 1.6)
    # maniple: pirinç kol, kara düğme
    B = bos("man", (.235, -.155, TZ + .004), (0, 0, .26)); bag(kutu("mt", (.150, .085, .016), (0, 0, .008), G.ceviz, .004), B); bag(kutu("mt2", (.128, .060, .006), (0, 0, .019), G.pirinc, .002), B)
    bag(kutu("mk", (.150, .012, .007), (.004, 0, .050), G.pirinc, .002), B); [bag(kutu("md%d" % s, (.014, .008, .036), (.012, s * .016, .038), G.pirincm, .002), B) for s in (-1, 1)]; bag(silindir("mm", .003, .046, G.celik, (.012, -.023, .050), (-PI / 2, 0, 0), .0006, 20), B); bag(torna("mdg", yumusak([(.0001, .020), (.012, .019), (.020, .014), (.021, .008), (.012, .003), (.005, 0)], 4), G.siyah, (-.070, 0, .053), n=40), B); bag(silindir("my", .0075, .010, G.pirinc, (-.070, 0, .024), pah=.002, n=24), B)
    for x, y in ((.056, .022), (.056, -.022), (-.045, .030)): bag(torna("mv%.2f%.2f" % (x, y), [(.0001, .016), (.006, .016), (.0078, .013), (.0078, .008), (.004, .007), (.004, 0)], G.pirinc, (x, y, .022), n=24), B);
    bag(silindir("ma", .0045, .022, G.pirincm, (.064, 0, .040), pah=.001, n=20), B); bag(silindir("ma2", .008, .004, G.pirinc, (.064, 0, .060), pah=.001, n=20), B)
    for k, y in enumerate((.026, -.018)): boru("tel%d" % k, [(.305, -.125 + y, TZ + .026), (.40, -.10 + y, TZ + .010), (.50, .06, TZ + .008), (.44 - .03 * k, .22, TZ + .008), (.30, .30, TZ + .008)], .0024, kumas("telk%d" % k, ((.05, .09, .05), (.20, .035, .02))[k], 260))
    # kayıt makinesi: makara, silindirler, kıvrılan şerit
    kx, ky = -.115, .175; kutu("kt", (.300, .150, .030), (kx, ky, TZ + .015), G.ceviz, .006); kutu("kt2", (.27, .12, .006), (kx, ky, TZ + .033), G.pirinc, .002)
    for s in (-1, 1): kutu("kl%d" % s, (.13, .005, .125), (kx + .045, ky + s * .034, TZ + .098), G.pirinc, .004)
    for (x, z, r) in ((.018, .075, .024), (.070, .070, .020), (.045, .128, .017)): torna("ks%.2f" % x, [(.0001, -.031), (r, -.031), (r, .031), (.0001, .031)], G.pirincm, (kx + x, ky, TZ + z), (PI / 2, 0, 0), 48)
    torna("makd", [(.0001, -.013), (.012, -.013), (.013, -.010), (.013, .010), (.074, .0095), (.075, .0), (.074, -.0095), (.013, -.010)], G.kagit, (kx - .085, ky, TZ + .150), (PI / 2, 0, 0), 96); [torna("mak%d" % s, [(.0001, s * .0125), (.030, s * .0125), (.032, s * .0110)], G.pirinc, (kx - .085, ky, TZ + .150), (PI / 2, 0, 0), 48) for s in (-1, 1)]; kutu("makk", (.012, .008, .150), (kx - .085, ky + .022, TZ + .090), G.pirincm, .002)
    yol = [(kx - .085, .222), (kx - .03, .200), (kx + .015, .108), (kx + .045, .104), (kx + .080, .098), (kx + .120, .086), (kx + .150, .040), (kx + .165, .006)]
    zz = [Vector((x, ky, TZ + z)) for x, z in yol] + [Vector(q) for q in ((.105, .110, TZ + .0045), (.165, .020, TZ + .0045), (.150, -.085, TZ + .006), (.050, -.130, TZ + .0045), (-.075, -.105, TZ + .012), (-.170, -.150, TZ + .0045), (-.150, -.245, TZ + .0045), (-.030, -.268, TZ + .016), (.080, -.235, TZ + .0045), (.200, -.262, TZ + .0045), (.330, -.300, TZ + .0045), (.40, -.345, TZ - .010), (.405, -.352, TZ - .10), (.395, -.350, TZ - .22))]
    def cr(P, t): i = min(len(P) - 2, int(t)); u = t - i; p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; return .5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
    n = 900; P = [cr(zz, (len(zz) - 1) * i / n) for i in range(n + 1)]; P = [Vector((p.x, p.y, max(p.z, TZ + .0062))) if (p.y > -.335 and i / n * (len(zz) - 1) > 7) else p for i, p in enumerate(P)]; v, f, uv = [], [], []; L = 0.; w = .0095
    for i, p in enumerate(P):
        t = (P[min(n, i + 1)] - P[max(0, i - 1)]).normalized(); yt = Vector((-t.y, t.x, 0)); k = kis_(math.hypot(t.x, t.y) * 1.4 - .25) if i * (len(zz) - 1) / n > 7.2 else 0.; yan = Vector((0, 1, 0)) * (1 - k) + (yt.normalized() if yt.length > .01 else Vector((0, 1, 0))) * k; yan.normalize(); L += (P[i] - P[i - 1]).length if i else 0
        for s in (-1, 1): v.append(tuple(p + yan * (w * s))); uv.append((L, (s + 1) / 2))
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; sm = M("serit"); q = sm.n("SeparateXYZ"); sm.l(sm.k.outputs["UV"], q.inputs[0]); hx = sm.mat("MULTIPLY", q.outputs["X"], 1 / .0095); no = sm.mat("FLOOR", hx); fr = sm.mat("FRACT", hx); rs = sm.n("TexWhiteNoise", noise_dimensions="1D"); sm.l(no, rs.inputs["W"]); uz = sm.ramp(rs.outputs[0], (.0, .0), (.17, .0), (.171, .30), (.58, .30), (.581, .86), (1., .86)); uz.node.color_ramp.interpolation = "CONSTANT"; ac = sm.mat("MULTIPLY", sm.mat("LESS_THAN", fr, uz), sm.mat("LESS_THAN", sm.mat("ABSOLUTE", sm.mat("SUBTRACT", q.outputs["Y"], .5)), .11)); o = nesne("serit", v, f, sm.set(renk=sm.kar(ac, (.80, .73, .57), (.030, .034, .075)), puruz=.8, yansi=.2), uv=uv); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .0003
    # ses kutusu: iki bakır bobin
    ox, oy = .44, .245; kutu("st", (.170, .110, .022), (ox, oy, TZ + .011), G.ceviz, .005)
    for s in (-1, 1): torna("bob%d" % s, [(.0001, 0), (.024, 0), (.024, .004), (.019, .006)] + [(.0200 + .0010 * (i % 2), .006 + i * .0021) for i in range(26)] + [(.024, .062), (.024, .066), (.0001, .066)], G.bakir, (ox + s * .030, oy + .012, TZ + .022), n=48)
    kutu("sk", (.120, .014, .006), (ox, oy + .012, TZ + .097), G.pirinc, .002); kutu("skk", (.010, .030, .060), (ox + .066, oy + .012, TZ + .052), G.pirincm, .002)
    # formlar, kalem, çay, kasa altı kâğıtlar
    F = bos("form", (.60, -.135, TZ), (0, 0, -.30)); [bag(kutu("fr%d" % i, (.150, .205, .0012), (gzr.uniform(-.004, .004), gzr.uniform(-.004, .004), .0008 + i * .0013), G.kagit2 if i % 3 else G.kagit, .0002, (0, 0, gzr.uniform(-.05, .05))), F) for i in range(9)]; bag(kutu("frb", (.132, .022, .0006), (0, .082, .0126), boya("fbas", (.030, .055, .075), .6), 0), F)
    for r in range(9):
        x = -.060; y = .058 - r * .0155
        while x < .056 - gzr.uniform(0, .05): w_ = gzr.uniform(.006, .018); bag(boru("fy%d_%.3f" % (r, x), [(x + w_ * k / 6, y + gzr.uniform(-.0014, .0016), .0128) for k in range(7)], .00042, G.mur, cöz=1), F); x += w_ + .004
    K = bos("kalem", (.585, -.165, TZ + .020), (0, .05, 1.0)); bag(silindir("kg", .0046, .125, boya("kgm", (.012, .016, .030), .18, .01, 30, 0, vernik=.8), (-.06, 0, 0), (0, PI / 2, 0), .001, 32), K); bag(silindir("kb", .0050, .006, G.pirinc, (.0, 0, 0), (0, PI / 2, 0), .001, 32), K); bag(torna("ku", [(.0042, 0), (.0030, .012), (.0008, .022)], G.pirinc, (.065, 0, 0), (0, PI / 2, 0), 32), K)
    tabak_cay(G, -.385, -.205, TZ)
    alanl("doldur", (.9, -1.5, 1.9), (0, .3, 1.0), .9, .6, 5.5, kelvin(3100)); alanl("ustr", (0, .02, TZ + 1.34), (0, .5, 1.1), 1.7, .05, 5.0, kelvin(2600)); alanl("ay", (1.9, -.6, 1.7), (.1, .1, .9), .5, .9, 9., (.36, .52, 1.))
    kart("ky1", (-.2, -.75, 1.75), (.1, .0, TZ), 1.3, .30, 9., kelvin(3000)); kart("ky2", (1.5, .0, 1.5), (.1, .0, TZ), .5, .8, 8., (.55, .72, 1.)); kart("ky3", (-1.4, -.2, 1.3), (.1, .0, TZ), .4, .8, 6., kelvin(2700)); goz((.10, -.955, 1.230), (.015, .06, .905), 30.5, 3.5, 1.04); return S
kis_ = lambda v, a=0., b=1.: max(a, min(b, v))

# ═══ 3 · POSTA VAGONU ═══ iki yanda gözler dolusu mektup; tezgâhta mühürlü bir zarf seni bekler
def posta():
    S = MK.sahne(); G = gerec(); hx, dz, tepe, Y0, Y1 = 1.24, 2.02, 2.46, -2.6, 3.3; q = random.Random(9); kutu("zemin", (2.6, 6.4, .06), (0, .3, -.03), G.zemin, 0, (0, 0, 0)); kemer("tavan", hx, dz, tepe, Y0, Y1, G.krem)
    for i in range(7): kemer("kb%d" % i, hx - .004, dz, tepe - .004, -2.3 + i * .9, -2.3 + i * .9 + .06, G.ceviz, kal=.03)
    for s in (-1, 1): kutu("yan%d" % s, (.05, 6.4, dz), (s * (hx + .025), .3, dz / 2), G.ceviz, 0); kutu("kor%d" % s, (.05, 6.4, .07), (s * (hx - .02), .3, dz), G.koyu, .010); boru("korp%d" % s, [(s * (hx - .050), Y0, dz - .03), (s * (hx - .050), Y1, dz - .03)], .006, G.pirinc)
    ren = [(.70, .63, .50), (.74, .70, .60), (.60, .47, .28), (.46, .52, .58), (.66, .56, .42), (.70, .62, .46), (.58, .36, .28), (.72, .66, .52)]; KU = []
    def raf(s, xi, der, ny, gy, nz, gz, y0, z0):
        """s yönündeki duvarda mektup gözleri; xi gözün ağzı"""
        L = ny * gy; xm = s * (xi + der / 2); y1 = y0 + L
        for i in range(ny + 1): kutu("rd%d%d" % (s, i), (der, .011, nz * gz), (xm, y0 + i * gy, z0 + nz * gz / 2), G.ceviz, .0025)
        for j in range(nz + 1): kutu("ry%d%d" % (s, j), (der, L + .011, .011), (xm, (y0 + y1) / 2, z0 + j * gz), G.ceviz, .0025)
        kutu("ra%d" % s, (.01, L, nz * gz), (s * (xi + der), (y0 + y1) / 2, z0 + nz * gz / 2), G.koyu, 0); kutu("rt%d" % s, (der + .04, L + .06, .05), (xm - s * .01, (y0 + y1) / 2, z0 + nz * gz + .028), G.koyu, .010); boru("rp%d" % s, [(s * (xi - .012), y0, z0 + nz * gz + .010), (s * (xi - .012), y1, z0 + nz * gz + .010)], .005, G.pirinc)
        for i in range(ny):
            for j in range(nz):
                cy, cz = y0 + (i + .5) * gy, z0 + j * gz + .006; kutu("re%d%d_%d" % (s, i, j), (.003, .052, .013), (s * (xi - .0015), cy, cz - .006), G.pirinc, .0008); b = q.random()
                if b < .10: continue
                if b < .52:      # yatık deste
                    h = 0
                    for k in range(q.randint(3, 15)): kl = q.uniform(.0028, .008); KU.append(((s * (xi + .105 + q.uniform(-.035, .02)), cy + q.uniform(-.012, .012), cz + h + kl / 2), (.100, gy * q.uniform(.34, .42), kl * .43), EKS(q.uniform(-.10, .10)), tuple(c * q.uniform(.75, 1.12) for c in q.choice(ren)))); h += kl
                else:            # dik duran mektuplar
                    y = cy - gy * .40; eg = q.uniform(-.05, .30) * q.choice((1, 1, -1)); ust = q.uniform(.66, .86) * gz
                    while y < cy + gy * q.uniform(.10, .40): kl = q.uniform(.0025, .010); KU.append(((s * (xi + .10 + q.uniform(-.045, .02)), y + kl / 2, cz + ust * .5), (.095, kl * .44, ust * q.uniform(.44, .52)), EKS(0, 0, -eg), tuple(c * q.uniform(.75, 1.12) for c in q.choice(ren)))); y += kl + q.uniform(.0004, .004)
    raf(-1, .84, .36, 15, .235, 7, .158, -.95, .88); kutu("tz", (.62, 3.9, .045), (-.93, .82, .845), G.kok, .008); kutu("tzp", (.006, 3.9, .018), (-.617, .82, .845), G.pirinc, .002); [kutu("cek%d" % i, (.02, .60, .20), (-.66, -.85 + i * .66, .70), G.ceviz, .006) for i in range(6)]; [torna("cd%d" % i, yumusak([(.0001, .022), (.012, .020), (.015, .012), (.007, .004), (.007, 0)], 2), G.pirinc, (-.648, -.85 + i * .66, .70), (0, PI / 2, 0), 24) for i in range(6)]; kutu("altg", (.56, 3.9, .60), (-.95, .82, .30), G.koyu, .004)
    raf(1, .98, .22, 9, .235, 7, .158, .95, .88); kutu("tz2", (.30, 2.2, .045), (1.09, 2.0, .845), G.kok, .008); kutu("altg2", (.24, 2.2, .82), (1.12, 2.0, .41), G.koyu, .004); m, a = karma("mektup"); toplu("mektup", KU, m.set(renk=a, puruz=.86, yansi=.2))
    # sağda askıda deri posta çantaları
    kutu("aski", (.03, 2.9, .10), (1.215, -.45, 1.74), G.koyu, .006)
    def torba(ad, y, z, o, mal):
        n, mm = 64, 40; v, f = [], []; fz = [q.uniform(0, 6.28) for _ in range(4)]
        for j in range(mm + 1):
            t = j / mm; w = (.10 + .125 * math.sin(min(1, t * 1.18) * PI * .62) ** .8) * (1 if t < .93 else (1 - (t - .93) / .07 * .75)); w = w * (1 - .55 * math.exp(-((t - .10) / .045) ** 2) * .75)
            for i in range(n): a = 2 * PI * i / n; k = 1 + (.055 * math.sin(5 * a + fz[0]) + .03 * math.sin(9 * a + fz[1] + 2 * t)) * (1 - t) ** 1.2 + .03 * math.sin(3 * a + fz[2] + 5 * t); v.append((w * .62 * k * math.cos(a) * o, w * 1.18 * k * math.sin(a) * o, -t * .78 * o))
        f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(mm) for i in range(n)]; T = nesne(ad, v, f, mal); T.location = (1.06, y, z); s = T.modifiers.new("k", "SOLIDIFY"); s.thickness = .005; boru(ad + "ip", [(1.06 + .058 * math.cos(b) * o, y + .095 * math.sin(b) * o, z - .078 * o) for b in [2 * PI * i / 10 for i in range(10)]], .006, G.koyu, True); boru(ad + "as", [(1.19, y, 1.755), (1.13, y, 1.770), (1.075, y, 1.750), (1.062, y, z - .02)], .006, G.pirinc); kutu(ad + "et", (.004, .075, .050), (.965 - .01 * o, y, z - .42 * o), G.pirinc, .003, (0, .06, 0)); return T
    torba("tb1", -.60, 1.70, 1.06, G.deriT); torba("tb2", .02, 1.70, 1.0, G.deriK); torba("tb3", .58, 1.70, .94, G.deriT)
    # emaye asma lambalar
    for k, y in enumerate((.12, 1.22, 2.32)):
        lz = 1.86; torna("em%d" % k, yumusak([(.020, .115), (.030, .105), (.045, .085), (.110, .045), (.170, .010), (.176, 0)], 4), G.emaye, (.06, y, lz), n=72); torna("emi%d" % k, yumusak([(.018, .108), (.040, .078), (.106, .038), (.170, .004)], 4), M("emic%d" % k).set(renk=(.82, .80, .74), puruz=.25, isik=(1., .66, .34), isikg=.9), (.06, y, lz), n=72); boru("emk%d" % k, [(.06, y, lz + .11), (.06, y, tepe - .01)], .006, G.pirinc); torna("emg%d" % k, [(.03, .10), (.034, .13), (.022, .16), (.006, .17)], G.pirinc, (.06, y, lz), n=32)
        ampul("em%dl" % k, (.06, y, lz + .030), .030, 26., 2650, 0.0001); l = alanl("ems%d" % k, (.06, y, lz + .02), (.06, y, 0), .20, .20, (21., 24., 20.)[k], kelvin(2750)); ampul("emn%d" % k, (.06, y, lz - .03), 0, 0, 2700, 2.6)
    # tezgâhta: ipli desteler, terazi, mühür, sana gelen zarf
    def deste(x, y, n, don, en=.150, boy=.105):
        D = bos("ds%.2f%.2f" % (x, y), (x, y, .868), (0, 0, don)); h = 0
        for k in range(n): kl = q.uniform(.003, .0075); bag(kutu("dz%.2f%.2f_%d" % (x, y, k), (en * q.uniform(.92, 1.03), boy * q.uniform(.92, 1.03), kl * .9), (q.uniform(-.004, .004), q.uniform(-.004, .004), h + kl / 2), boya("dzm%.2f%.2f_%d" % (x, y, k), tuple(c * q.uniform(.85, 1.08) for c in q.choice(ren)), .85, .1, 200), .0008, (0, 0, q.uniform(-.06, .06))), D); h += kl
        ip = kumas("ip%.2f%.2f" % (x, y), (.42, .30, .16), 260); bag(kutu("ip1%.2f%.2f" % (x, y), (en * 1.05, .0035, h + .002), (0, .004, h / 2), ip, .001), D); bag(kutu("ip2%.2f%.2f" % (x, y), (.0035, boy * 1.05, h + .002), (.006, 0, h / 2), ip, .001), D); return h
    deste(-.80, -.74, 13, .20); deste(-.98, -.80, 9, -.12); deste(-.86, -.40, 17, .06); deste(-.76, .12, 10, -.25); deste(-.90, .55, 15, .1); deste(-.80, 1.10, 12, .3)
    zarf("sana", .215, .140, .0050, kagit("zarfk", (.74, .66, .50)), (-.735, -1.115, .868), (0, 0, .34), kagit("zarfk2", (.70, .61, .45)), G.mum); zarf("sana2", .200, .128, .0036, kagit("zarfm", (.40, .47, .54)), (-.955, -1.10, .868), (0, 0, -.22), kagit("zarfm2", (.36, .43, .50)), None)
    torna("mhr", yumusak([(.0001, .105), (.012, .103), (.019, .088), (.016, .070), (.009, .055), (.012, .036)], 4), G.koyu, (-.735, -.905, .868), n=36); torna("mhr2", [(.012, .036), (.017, .032), (.0185, .012), (.020, .010), (.020, 0), (.0001, 0)], G.pirinc, (-.735, -.905, .868), n=36)
    # uçta sürgülü kapı ve aydınlık yuvarlak camı
    kutu("son", (2.6, .05, 2.6), (0, Y1, 1.3), G.ceviz, 0); kutu("kapi", (.80, .04, 1.95), (.0, Y1 - .035, .98), G.kok, .010); torna("kc", [(.150, .0), (.165, .012), (.180, .0)], G.pirinc, (.0, Y1 - .056, 1.50), (PI / 2, 0, 0), 64); torna("kci", [(.0001, .002), (.152, .002)], isiyan("kcm", (.16, .28, .62), .9), (.0, Y1 - .056, 1.50), (PI / 2, 0, 0), 64); torna("ko", yumusak([(.0001, .05), (.016, .048), (.022, .035), (.010, .015), (.010, 0)], 2), G.pirinc, (.31, Y1 - .055, 1.0), (PI / 2, 0, 0), 32)
    boru("ray", [(-.66, Y1 - .07, 2.0), (.66, Y1 - .07, 2.0)], .012, G.pirincm)
    alanl("onv", (.5, -2.4, 1.9), (-.6, -.3, .9), .9, .9, 6., kelvin(3000)); alanl("ay", (1.15, -1.7, 1.55), (-.7, -.7, .9), .3, .6, 4.5, (.42, .58, 1.)); kart("ky1", (.2, -1.9, 2.2), (-.6, -.4, .8), .9, .4, 9., kelvin(3000)); goz((.16, -2.18, 1.47), (-.225, .60, 1.075), 24, 4.0, 1.55); return S

# ═══ 4 · KİTAPLIK VAGONU ═══ raflar yerden tavana, tavanda eski dünya haritası
def kitap():
    S = MK.sahne(); G = gerec(); hx, dz, tepe, Y0, Y1 = 1.22, 2.16, 2.66, -2.3, 3.7; q = random.Random(23); XR = .90; kutu("zemin", (2.6, 6.2, .06), (0, .7, -.03), G.zemin, 0); kutu("yolluk", (.92, 5.6, .010), (0, .6, .005), hali("yolluk", (.085, .012, .014), (.34, .21, .07), .92), .002)
    kemer("tavan", hx, dz, tepe, Y0, Y1, resim("tavanh", GEC + "/harita6.png", (.80, .70, .50), .85, 0., 1.)); [kemer("kb%d" % i, hx - .004, dz, tepe - .004, y - .035, y + .035, G.ceviz, kal=.030) for i, y in enumerate((-1.60, .06, 1.72, 3.38))]
    for s in (-1, 1): kutu("kor%d" % s, (.34, 6.2, .085), (s * (hx - .14), .7, dz - .005), G.ceviz, .012); boru("korp%d" % s, [(s * (XR - .014), Y0, dz - .055), (s * (XR - .014), Y1, dz - .055)], .008, G.pirinc); kutu("yan%d" % s, (.04, 6.2, 2.3), (s * (hx + .02), .7, 1.15), G.koyu, 0); kutu("dolap%d" % s, (.34, 6.2, .62), (s * (hx - .15), .7, .31), G.ceviz, .004); kutu("dolu%d" % s, (.40, 6.2, .032), (s * (hx - .17), .7, .635), G.kok, .008); kutu("sup%d" % s, (.36, 6.2, .09), (s * (hx - .155), .7, .045), G.koyu, .006)
    RZ = [.66, .965, 1.255, 1.535, 1.805]; US = 2.07; BG = .83; bays = [(-2.00 + i * BG) for i in range(7)]; KT = []
    ren = [(.090, .010, .010), (.120, .020, .012), (.012, .040, .026), (.010, .022, .060), (.085, .042, .016), (.140, .075, .028), (.030, .018, .014), (.055, .010, .030), (.020, .050, .055), (.20, .145, .075), (.33, .27, .17), (.016, .016, .020)]
    for s in (-1, 1):
        for i, y in enumerate(bays): dik("dk%d%d" % (s, i), .30, US - .60, .036, (s * (hx - .16), y, (US + .62) / 2), G.ceviz, .004).rotation_euler = (0, PI / 2, 0); kutu("pl%d%d" % (s, i), (.020, .060, US - .62), (s * (XR - .006), y, (US + .64) / 2), G.kok, .005); kutu("plp%d%d" % (s, i), (.026, .070, .030), (s * (XR - .008), y, US - .02), G.pirincm, .004)
        for b in range(len(bays) - 1):
            ya, yb = bays[b] + .024, bays[b + 1] - .024; kutu("kpk%d%d" % (s, b), (.016, yb - ya - .05, .40), (s * (XR - .035 + .0), (ya + yb) / 2, .345), G.kok, .008); torna("kd%d%d" % (s, b), yumusak([(.0001, .022), (.010, .020), (.013, .012), (.006, .004), (.006, 0)], 2), G.pirinc, (s * (XR - .045), (ya + yb) / 2 + .24, .42), (0, -s * PI / 2, 0), 20)
            for r, z in enumerate(RZ):
                if r: kutu("rf%d%d%d" % (s, b, r), (.29, yb - ya + .02, .020), (s * (hx - .165), (ya + yb) / 2, z - .010), G.ceviz, .003)
                H = ((RZ + [US])[r + 1]) - z - .022; y = ya + q.uniform(.0, .01); bosluk = q.random()
                while y < yb - .012:
                    if bosluk < .16 and y > (ya + yb) / 2 + .10: break
                    k = q.uniform(.013, .044); h = H * q.uniform(.70, .97); d = q.uniform(.075, .10); c = q.choice(ren); tk = q.randint(1, 5) if q.random() < .30 else 1
                    for _ in range(tk):   # takım ciltler
                        if y + k > yb - .004: break
                        KT.append((s, y, z, k, h, d, tuple(p * q.uniform(.8, 1.2) for p in c), 0.)); y += k + .0008
                    if q.random() < .05: y += q.uniform(.01, .03)
    v, f, uv, ck = [], [], [], []; n = 5
    for (s, y, z, k, h, d, c, e) in KT:
        o = len(v); xo = s * (XR + .035 + q.uniform(0, .018)); kes = [(xo + s * (-.006 * math.sin(PI * i / n)), y + k * i / n, i / n) for i in range(n + 1)]
        for zz, w in ((z, 0.), (z + h, 1.)):
            for (x_, y_, u) in kes: v.append((x_, y_, zz)); uv.append((u, w)); ck.append((*c, 1))
            for (x_, y_, u) in ((xo + s * 2 * d, y + k, 2.), (xo + s * 2 * d, y, 2.)): v.append((x_, y_, zz)); uv.append((u, .5)); ck.append((*c, 1))
        m = n + 3; f += [(o + i, o + (i + 1) % m, o + m + (i + 1) % m, o + m + i) for i in range(m)] + [tuple(o + m + i for i in range(m))]
    km = M("ciltler"); at = km.n("Attribute"); at.attribute_name = "renk"; sp = km.n("SeparateXYZ"); km.l(km.k.outputs["UV"], sp.inputs[0]); w = sp.outputs["Y"]; bnt = km.ramp(w, (.0, 0.), (.085, 1.), (.097, 0.), (.115, 1.), (.121, 0.), (.60, 1.), (.606, 0.), (.80, 1.), (.806, 0.), (.880, 1.), (.892, 0.), (.915, 1.), (.921, 0.)); bnt.node.color_ramp.interpolation = "CONSTANT"; yz = km.mat("MULTIPLY", km.mat("GREATER_THAN", km.gur(km.kor((1, 1, 1)), 420, 2, .5), .56), km.mat("MULTIPLY", km.mat("GREATER_THAN", w, .64), km.mat("LESS_THAN", w, .76))); ic = km.mat("MULTIPLY", km.mat("GREATER_THAN", sp.outputs["X"], .10), km.mat("LESS_THAN", sp.outputs["X"], .90)); al_ = km.mat("MULTIPLY", km.mat("MAXIMUM", bnt, yz), ic); es = km.gur(km.kor((1, 1, 1)), 38, 6, .7); gr = km.vor(km.kor((1, 1, 1)), 520); rk = km.kar(.55, at.outputs[0], km.ramp(es, (.3, .55), (.7, 1.35)), "MULTIPLY"); ciltm = km.set(renk=km.kar(al_, rk, (.70, .45, .15)), metal=al_, puruz=km.kar(al_, km.ramp(es, (.3, .34), (.7, .58)), .28), normal=km.kab(gr, .22, .0004), yansi=.45)
    o = nesne("ciltler", v, f, ciltm, False, uv=uv); A = o.data.color_attributes.new("renk", "FLOAT_COLOR", "POINT"); A.data.foreach_set("color", np.array(ck, "f4").ravel())
    # pirinç raylı merdiven (solda)
    boru("mray", [(-(XR - .055), Y0, 1.99), (-(XR - .055), Y1, 1.99)], .011, G.pirinc); [boru("mrk%d" % i, [(-(XR - .055), y, 1.99), (-(XR - .0), y, 1.99)], .007, G.pirinc) for i, y in enumerate(bays)]
    for k in (0, 1): y = .52 + k * .36; boru("mer%d" % k, [(-(XR - .055), y, 2.02), (-.67, y, 1.30), (-.42, y, .03)], .016, G.kok); boru("mkn%d" % k, [(-(XR - .055), y, 2.012), (-(XR - .075), y, 2.025), (-(XR - .095), y, 1.995)], .010, G.pirinc); silindir("mtk%d" % k, .030, .018, G.pirinc, (-.415, y - .009, .030), (-PI / 2, 0, 0), .003, 32)
    for i in range(7): t = (i + .7) / 7.6; x = -(XR - .055) + (XR - .055 - .42) * t ** 1.05; z = 2.02 - 1.99 * t; boru("bsm%d" % i, [(x, .52, z), (x, .88, z)], .012, G.koyu)
    # uçta yuvarlak pencere, koltuk, okuma lambası, küre
    kutu("sonu", (2.6, .05, .92), (0, Y1, 2.36 + .06), G.ceviz, 0); kutu("sona", (2.6, .05, 1.06), (0, Y1, .53), G.ceviz, 0); [kutu("sony%d" % s, (.90, .05, .92), (s * .87, Y1, 1.50), G.ceviz, 0) for s in (-1, 1)]; PZ, PR = 1.50, .40
    n = 64; v = [(PR * math.cos(2 * PI * i / n), Y1 - .025, PZ + PR * math.sin(2 * PI * i / n)) for i in range(n)]; d = []
    for i in range(n): a = 2 * PI * i / n; c, s_ = math.cos(a), math.sin(a); k = min(.46 / max(1e-6, abs(c)), .47 / max(1e-6, abs(s_))); d.append((k * c, Y1 - .025, PZ + k * s_))
    o = nesne("lombar", v + d, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], G.ceviz, False); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .03; torna("lomp", yumusak([(PR - .012, .0), (PR - .008, .024), (PR + .020, .030), (PR + .046, .020), (PR + .050, 0)], 2), G.pirinc, (0, Y1 - .038, PZ), (PI / 2, 0, 0), 96); boru("lomk", [(-PR, Y1 - .02, PZ), (PR, Y1 - .02, PZ)], .009, G.pirincm); boru("lomk2", [(0, Y1 - .02, PZ - PR), (0, Y1 - .02, PZ + PR)], .009, G.pirincm); nesne("lomc", [(-PR, Y1 - .01, PZ - PR), (PR, Y1 - .01, PZ - PR), (PR, Y1 - .01, PZ + PR), (-PR, Y1 - .01, PZ + PR)], [(0, 1, 2, 3)], G.cam, False)
    koltuk("ok", G, (.26, 2.92, 0), -.30, G.deriY)
    torna("lay", yumusak([(.0001, .03), (.06, .028), (.125, .014), (.130, 0)], 2), G.pirincm, (-.30, 3.20, 0), n=48); boru("lad", [(-.30, 3.20, .02), (-.30, 3.20, 1.10), (-.30, 3.18, 1.30), (-.27, 3.12, 1.38)], .010, G.pirinc); masalamba(G, (-.27, 3.10, 1.16), 1.35, 8., 1.6)
    # küre: önde sağda, ayaklı
    kx, ky, kz, kr = .53, 1.02, .82, .185; kr_ = resim("kurem", GEC + "/kure6.png", (.80, .70, .50), .35, 0., 1.); v, f, uv = [], [], []; n, m = 72, 36
    for j in range(m + 1):
        for i in range(n + 1): a, b = 2 * PI * i / n, PI * j / m; v.append((kr * math.sin(b) * math.cos(a), kr * math.sin(b) * math.sin(a), kr * math.cos(b))); uv.append((i / n, 1 - j / m))
    f = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]; o = nesne("kure", v, f, kr_, uv=uv); o.location = (kx, ky, kz); o.rotation_euler = (.0, .41, 3.55); torna("kmer", [(kr + .014, -.007), (kr + .024, -.007), (kr + .024, .007), (kr + .014, .007), (kr + .014, -.007)], G.pirinc, (kx, ky, kz), (PI / 2, 0, .25), 96); torna("kuf", [(kr + .010, -.010), (kr + .062, -.010), (kr + .066, 0), (kr + .062, .010), (kr + .010, .010), (kr + .010, -.010)], G.kok, (kx, ky, kz), n=96)
    for i in range(3): a = 2 * PI * i / 3 + .3; c, s_ = math.cos(a), math.sin(a); boru("kay%d" % i, [(kx + (kr + .04) * c, ky + (kr + .04) * s_, kz - .01), (kx + (kr + .02) * c, ky + (kr + .02) * s_, kz - .28), (kx + .09 * c, ky + .09 * s_, .36), (kx + .24 * c, ky + .24 * s_, .012)], .015, G.koyu)
    torna("kgb", yumusak([(.0001, -.05), (.03, -.04), (.05, 0), (.03, .04), (.0001, .05)], 4), G.pirinc, (kx, ky, .37), n=32)
    # raf lambaları: her dikmede küçük pirinç kapaklı ışık
    for s in (-1, 1):
        for i, y in enumerate(bays[1:]): boru("rl%d%d" % (s, i), [(s * (XR - .01), y, 2.055), (s * (XR - .10), y, 2.085), (s * (XR - .175), y, 2.05)], .006, G.pirinc); torna("rk%d%d" % (s, i), yumusak([(.008, .055), (.024, .045), (.036, .015), (.038, 0)], 2), G.pirinc, (s * (XR - .180), y, 2.000), (0, s * .30, 0), 32); torna("ra%d%d" % (s, i), [(.0001, .012), (.030, .012)], isiyan("ram%d%d" % (s, i), (1., .62, .30), 9.), (s * (XR - .180), y, 1.996), (0, s * .30, 0), 24); alanl("rs%d%d" % (s, i), (s * (XR - .19), y, 1.985), (s * (XR + .06), y, 1.20), .07, .07, 3.5, kelvin(2650))
    for i, y in enumerate((-1.2, .2, 1.6, 3.0)):
        for s in (-1, 1): alanl("ust%d%d" % (i, s), (s * .92, y, dz + .05), (-s * .15, y, tepe + .1), .06, .9, 2.8, kelvin(2700))
    alanl("onv", (.1, -2.2, 1.7), (0, .8, 1.0), .8, .9, 4.5, kelvin(2900)); gunes("ay", (.35, 6.2, 3.1), (-.05, 1.6, .2), .9, (.55, .72, 1.), .012); ortam((.10, .17, .42), .05); goz((-.05, -1.78, 1.22), (.0, 2.6, 1.43), 22.5, 5.0, 2.9); return S

# ═══ 5 · YATAK VAGONU ═══ perde aralığından giren ay, dönülmüş örtü, bir bardak su
def yatak():
    S = MK.sahne(); G = gerec(); W_, YP = 1.02, 1.12; kutu("zemin", (2.2, 3.8, .06), (0, -.5, -.03), hali("hali", (.016, .020, .040), (.20, .14, .07), 1.2), 0); kutu("tavan", (2.2, 3.8, .05), (0, -.5, 2.32), G.krem, 0); PX, PZ0, PZ1, PC = .47, 1.02, 1.80, -.36
    for s in (-1, 1): kutu("yan%d" % s, (.05, 3.8, 2.4), (s * (W_ + .025), -.5, 1.15), G.ceviz, 0)
    for s, y0, y1 in ((-1, -.9, -.02), (-1, .06, 1.02), (1, -.9, .10), (1, .18, 1.02)): kutu("pn%d%.1f" % (s, y0), (.012, y1 - y0, .60), (s * (W_ - .004), (y0 + y1) / 2, 1.52), G.kok, .005); [kutu("pc%d%.1f%.1f" % (s, y0, z), (.008, y1 - y0, .005), (s * (W_ - .012), (y0 + y1) / 2, z), G.pirinc, .001) for z in (1.215, 1.825)]
    # pencere duvarı
    o = delikli("duvar", PX, PZ0, PZ1, .08, 1.06, -.02, 2.34, YP, .05, G.ceviz); delikli("cerc", PX, PZ0, PZ1, .08, PX + .055, PZ0 - .055, PZ1 + .055, YP - .035, .03, G.kok); halka("ph", PX + .002, PZ0 - .002, PZ1 + .002, .08, YP - .052, .006, G.pirinc); kutu("kay", (2 * PX, .022, .022), (0, YP - .02, 1.56), G.koyu, .004); nesne("cam", [(-PX, YP, PZ0), (PX, YP, PZ0), (PX, YP, PZ1), (-PX, YP, PZ1)], [(0, 1, 2, 3)], G.cam, False); kutu("dz", (2 * PX + .16, .12, .026), (0, YP - .075, PZ0 - .068), G.kok, .007)
    # perde: solda toplu, sağda yarı çekili
    kd = M("kadife"); w2 = kd.gur(kd.kor((1, 1, 1)), 6, 5, .6); w = kd.gur(kd.kor((1, 1, 1)), 60, 5, .6); kad = kd.set(renk=kd.kar(.5, (.012, .026, .070), kd.ramp(w2, (.3, .5), (.7, 1.3)), "MULTIPLY"), puruz=.9, kadife=1., normal=kd.kab(w, .25, .001), yansi=.18)
    def perde2(ad, x0, x1, kiv, tohum, z0=.60, z1=1.93):
        q = random.Random(tohum); fz = [q.uniform(0, 6.28) for _ in range(4)]; n, m = 200, 50; v, f = [], []
        for j in range(m + 1):
            t = j / m
            for i in range(n + 1): u = i / n; v.append((x0 + (x1 - x0) * (u + .012 * math.sin(t * 4 + fz[0]) * math.sin(u * PI)), YP - .115 + .030 * math.sin(u * 2 * PI * kiv + fz[1] + .45 * math.sin(t * 2.6 + fz[2])) + .009 * math.sin(u * 2 * PI * kiv * 2.3 + fz[3] + t * 2), z1 + (z0 - z1) * t))
        f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; o = nesne(ad, v, f, kad); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .004
    boru("korn", [(-.72, YP - .115, 1.955), (.72, YP - .115, 1.955)], .010, G.pirinc); perde2("pr1", -.66, -.36, 5.5, 3); perde2("pr2", .06, .68, 7.5, 8); [silindir("hl%d" % i, .0165, .006, G.pirinc, (x, YP - .118, 1.955), (0, PI / 2, 0), .002, 24) for i, x in enumerate((-.63, -.56, -.49, -.42, .10, .20, .30, .40, .50, .60))]
    # yatak: sağ duvar boyunca, başı pencerede
    BX, BW, BZ, BY0, BY1 = .53, .92, .56, -1.75, .98; kutu("kar", (BW, BY1 - BY0, .20), (BX, (BY0 + BY1) / 2, .30), G.ceviz, .010); kutu("karp", (.010, BY1 - BY0, .014), (BX - BW / 2 - .003, (BY0 + BY1) / 2, .385), G.pirinc, .002)
    keten = M("keten"); k1 = keten.gur(keten.kor((1, 1, 1)), 420, 3, .6); k2 = keten.gur(keten.kor((1, 1, 1)), 5, 6, .6); ket = keten.set(renk=keten.kar(.3, (.72, .71, .68), keten.ramp(k2, (.3, .8), (.7, 1.05)), "MULTIPLY"), puruz=.85, kadife=.25, normal=keten.kab(k1, .08, .0004), yansi=.2)
    yun = M("yun"); y1 = yun.gur(yun.kor((1, 1, 1)), 190, 5, .75); sp = yun.n("SeparateXYZ"); yun.l(yun.k.outputs["Object"], sp.inputs[0]); cz_ = yun.ramp(yun.mat("FRACT", yun.mat("MULTIPLY", yun.mat("ADD", sp.outputs["Y"], 3.0), .62)), (.0, 0.), (.800, 1.), (.835, 0.), (.850, 1.), (.858, 0.)); cz_.node.color_ramp.interpolation = "CONSTANT"; yu = yun.set(renk=yun.kar(cz_, (.018, .046, .062), (.46, .36, .20)), puruz=.95, kadife=.8, normal=yun.kab(y1, .6, .002), yansi=.1)
    yastik("silte", (BW - .03, BY1 - BY0 - .03, .20), (BX, (BY0 + BY1) / 2, .46), ket, .008, 20)
    def ortu(ad, x0, x1, y0, y1, z, mal, kal, kiv, tohum, sark=0., don=0.):
        """yatağa serili örtü: kırışık, kenardan sarkan"""
        n, m = 130, 170; v, f = [], []
        for j in range(m + 1):
            for i in range(n + 1):
                u, t = i / n, j / m; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * t; p = Vector((x * 2.1, y * 1.6, tohum)); h = kiv * (noise.noise(p * 1.1) * .9 + abs(noise.noise(Vector((x * 3.2 + y * 1.8, y * 1.3 - x, tohum + 7)))) * 1.1 + noise.noise(p * 3.4) * .28); sr = max(0, (.12 - u) / .12) if sark else 0; hx_ = x; hz = z + h * (1 - .4 * sr) + .012 * math.sin(PI * min(1, u * 1.1))
                if sr: a = sr * PI / 2; hx_ = x0 + .12 * (x1 - x0) - .045 * math.sin(a) - .004 * math.sin(y * 34 + 2 * math.sin(y * 5)) * sr; hz = z + h * .5 - (1 - math.cos(a)) * .05 - max(0, sr - .35) * sark + .0
                if don and t > 1 - don: k_ = (t - (1 - don)) / don; y = y0 + (y1 - y0) * (1 - don) + .10 * math.sin(k_ * PI) * .35 - k_ * don * (y1 - y0) * .72; hz += .022 * math.sin(min(1, k_ * 2.2) * PI / 2) + .006
                v.append((hx_, y, hz))
        f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; o = nesne(ad, v, f, mal); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = kal; s.offset = 1; sb = o.modifiers.new("s", "SUBSURF"); sb.render_levels = 1; return o
    ortu("carsaf", BX - BW / 2 - .012, BX + BW / 2, -.55, .40, BZ + .022, ket, .003, .014, 3., .10); ortu("yorgan", BX - BW / 2 - .030, BX + BW / 2, BY0, .16, BZ + .034, yu, .010, .034, 11., .20); ortu("donus", BX - BW / 2 - .036, BX + BW / 2 - .01, -.02, .24, BZ + .060, ket, .004, .016, 5., .17)
    yn = yastik("yastik", (.60, .42, .150), (BX + .02, .66, BZ + .085), ket, .030, 24); yn.rotation_euler = (.24, .02, .05); yn2 = yastik("yastik2", (.62, .42, .135), (BX + .01, .80, BZ + .16), ket, .026, 24); yn2.rotation_euler = (.62, 0, -.03)
    # açık bırakılmış kitap ve gözlük
    D = bos("kitapb", (.36, -.22, BZ + .098), (.06, -.05, .52)); [bag(kutu("kpt%d" % s, (.104, .158, .012), (s * .052, 0, .0125), deri("kpd%d" % s, (.105, .016, .016), .42), .003, (0, s * .22, 0)), D) for s in (-1, 1)]; bag(boru("kps", [(0, -.078, .022), (0, .078, .022)], .0065, deri("kpsd", (.080, .012, .012), .42)), D)
    # solda küçük dolap: su, köstekli saat, gece lambası duvarda
    kutu("kom", (.40, .52, .80), (-W_ + .21, .74, .40), G.ceviz, .008); kutu("komt", (.43, .55, .028), (-W_ + .215, .74, .812), G.kok, .008); kutu("komk", (.012, .42, .56), (-W_ + .415, .74, .40), G.kok, .006); torna("komd", yumusak([(.0001, .022), (.010, .020), (.013, .012), (.006, .004), (.006, 0)], 2), G.pirinc, (-W_ + .42, .58, .50), (0, PI / 2, 0), 24)
    sx, sy, sz = -.70, .60, .826; prof = [(.0001, .004), (.026, .004), (.029, .010), (.031, .060), (.033, .118)]; torna("bardak", yumusak(prof, 2) + [(r - .0017, z) for r, z in reversed(yumusak(prof, 2)) if z > .008], G.kristal, (sx, sy, sz), n=64); torna("su", [(.0001, .0085), (.0270, .009), (.0295, .060), (.0304, .082), (.0001, .082)], M("su").set(renk=(.93, .97, 1.), puruz=0., gecir=1., ior=1.33), (sx, sy, sz), n=64)
    ss = bos("saatb", (-.655, .735, sz + .004), (0, 0, .4)); bag(torna("sk", yumusak([(.0001, .006), (.018, .006), (.0225, .003), (.0225, -.003), (.018, -.004), (.0001, -.004)], 2), G.pirinc, n=64), ss); bag(torna("skd", [(.0001, .0064), (.0180, .0064)], G.krem, n=48), ss); bag(silindir("skt", .004, .008, G.pirinc, (0, .023, 0), (-PI / 2, 0, 0), .001, 20), ss); boru("skz", [(-.664, .762, sz + .003), (-.70, .80, sz + .003), (-.76, .78, sz + .003), (-.80, .84, sz + .003), (-.86, .80, sz + .003)], .0014, G.pirinc)
    boru("apk", [(-W_ + .01, .52, 1.36), (-W_ + .07, .52, 1.34), (-W_ + .095, .52, 1.39)], .006, G.pirinc); torna("apt", yumusak([(.0001, .010), (.030, .008), (.036, 0)], 2), G.pirinc, (-W_ + .008, .52, 1.36), (0, PI / 2, 0), 32); torna("apl", yumusak([(.010, 0), (.032, .020), (.042, .055), (.038, .090), (.047, .108)], 4), isiyan("lale", (1., .46, .16), 1.55), (-W_ + .095, .52, 1.39), n=48); ampul("apa", (-W_ + .105, .50, 1.45), 0, 0, 2350, 3.0)
    # üst yatağın kapalı kapağı ve kısa merdiven
    kutu("ustk", (.10, 1.9, .50), (W_ - .05, -.05, 1.98), G.kok, .014, (0, .30, 0)); [boru("usz%d" % i, [(W_ - .16, y, 1.80), (W_ - .02, y, 2.20)], .005, G.pirinc) for i, y in enumerate((-.7, .7))]
    # terlik yerine: askıda ceket yok, kapı kancasında bilet
    ortam((.09, .15, .38), .10); gunes("ay", (-1.55, 4.1, 3.55), (.42, -.10, .56), 2.6, (.56, .73, 1.), .010); alanl("gok", (0, YP + .5, 1.6), (.2, -.8, .5), 1.0, .9, 11., (.42, .58, 1.)); alanl("kor", (-.55, -2.1, 1.7), (.3, .2, .7), .3, .9, 1.4, kelvin(2700)); goz((-.50, -1.42, 1.36), (.075, .62, .945), 25.5, 3.6, 1.72); return S

# ═══ 6 · KURYE VAGONU ═══ tek ışığın altında zincirli çanta; mühürlü kapı arkada
def kurye():
    S = MK.sahne(); G = gerec(); YP = 1.75; cel = metal("celikduvar", (.10, .115, .125), .46, .9, .24, 14); kutu("zemin", (3, 5, .06), (0, 0, -.03), G.zemin, 0); kutu("tavan", (3, 5, .05), (0, 0, 2.34), G.siyah, 0)
    for s in (-1, 1): kutu("yan%d" % s, (.05, 5, 2.4), (s * 1.30, 0, 1.15), cel, 0); [kutu("yk%d%d" % (s, i), (.030, .080, 2.4), (s * 1.265, y, 1.15), cel, .006) for i, y in enumerate((-.9, .0, .9))]
    kutu("arka", (2.7, .06, 2.4), (0, YP + .05, 1.15), cel, 0)
    # çelik kapı: perçinler, kol, küçük kapalı pencere
    kutu("kasa", (1.02, .05, 2.06), (0, YP + .010, 1.03), G.demir, .010); kutu("kapi", (.86, .05, 1.92), (0, YP - .020, .98), metal("kapim", (.13, .15, .155), .40, .9, .26, 10), .014)
    for x in (-.395, .395): [torna("pc%.1f%d" % (x, i), yumusak([(.0001, .009), (.008, .007), (.012, 0)], 2), G.celik, (x, YP - .046, .10 + i * .1475), (PI / 2, 0, 0), 20) for i in range(13)]
    for z in (.09, 1.87): [torna("pd%.2f%d" % (z, i), yumusak([(.0001, .009), (.008, .007), (.012, 0)], 2), G.celik, (-.30 + i * .12, YP - .046, z), (PI / 2, 0, 0), 20) for i in range(6)]
    for z in (.45, 1.50): kutu("mnt%.2f" % z, (.10, .040, .13), (-.46, YP - .04, z), G.demir, .008); silindir("mns%.2f" % z, .017, .16, G.celik, (-.46, YP - .072, z - .08), pah=.003, n=24)
    torna("gz", yumusak([(.085, 0), (.090, .018), (.110, .022), (.118, 0)], 2), G.pirinc, (0, YP - .045, 1.52), (PI / 2, 0, 0), 64); torna("gzk", yumusak([(.0001, .010), (.080, .008), (.088, 0)], 2), G.demir, (0, YP - .047, 1.52), (PI / 2, 0, 0), 64); torna("kol", yumusak([(.0001, .05), (.022, .048), (.030, .030), (.020, .012), (.034, 0)], 2), G.pirinc, (.27, YP - .046, 1.02), (PI / 2, 0, 0), 40); boru("kolk", [(.27, YP - .092, 1.02), (.18, YP - .098, 1.02), (.12, YP - .092, 1.02)], .012, G.pirinc)
    # kapının ağzında kordon ve kırmızı mühür
    boru("kor1", [(.40, YP - .052, 1.24), (.445, YP - .062, 1.215), (.49, YP - .050, 1.24)], .0042, kumas("kork", (.42, .30, .14), 260)); boru("kor2", [(.445, YP - .062, 1.215), (.440, YP - .066, 1.15), (.452, YP - .062, 1.09)], .0042, kumas("kork2", (.42, .30, .14), 260)); mk = mumla("kmuh", (.445, YP - .062, 1.215), .044, G.mum); mk.rotation_euler = (PI / 2, 0, .2)
    # masa: koyu ceviz, önde
    TZ = .76; kutu("masa", (1.36, .72, .042), (0, .10, TZ - .021), G.kok, .010); kutu("masap", (1.362, .006, .014), (0, -.262, TZ - .021), G.pirinc, .002); [boru("ma%d%d" % (a, b), [(a * .60, .10 + b * .28, TZ - .04), (a * .62, .10 + b * .30, 0)], .024, G.koyu) for a in (-1, 1) for b in (-1, 1)]; kutu("masak", (1.24, .60, .09), (0, .10, TZ - .085), G.ceviz, .006)
    # çanta: kalın deri, kapağı iki kayışla kilitli
    C_ = bos("canta", (-.055, .185, TZ), (0, 0, -.16)); dr = deri("cantad", (.165, .064, .022), .42); drk = deri("cantak", (.085, .030, .011), .40); en, der, boy = .46, .155, .32
    def govde(ad, X, Y, Z, mal, us=5., bom=.0, n=72, m=26):
        v, f = [], []
        for j in range(m + 1):
            t = j / m; k = 1 - .045 * (2 * t - 1) ** 6 + bom * math.sin(PI * t)
            for i in range(n): a = 2 * PI * i / n; c, s = math.cos(a), math.sin(a); r = (abs(c) ** us + abs(s) ** us) ** (-1 / us); v.append((X / 2 * r * c * k, Y / 2 * r * s * (k + bom * 1.6 * math.sin(PI * t)), Z * t))
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(m * n, (m + 1) * n))]; return nesne(ad, v, f, mal)
    bag(govde("cg", en, der, boy, dr, 6., .03), C_)
    # kapak: üstten öne iner
    n, m = 60, 40; v, f = [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1):
            u = i / n * 2 - 1; al_ = .205 - .030 * abs(u) ** 6; s = t * (der + .035 + al_)
            if s < der: y, z = der / 2 - s, boy + .010 + .006 * math.sin(PI * s / der)
            else:
                a = min(1, (s - der) / .040); y = -der / 2 - .016 * math.sin(a * PI / 2); z = boy + .010 - .018 * (1 - math.cos(a * PI / 2)) - max(0, s - der - .035) * 1.0
            v.append((u * (en / 2 + .004) * (1 - .012 * t), y - .006 * math.cos(u * PI / 2) * (1 if s > der else 0), z))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; o = nesne("ck", v, f, dr); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .0065; s.offset = 1; bag(o, C_); yk = -der / 2 - .030
    for x in (-.130, .130): bag(kutu("ks%.2f" % x, (.036, .007, .285), (x, yk - .002, .180), drk, .003), C_); bag(kutu("tk%.2f" % x, (.050, .006, .040), (x, yk - .007, .150), G.pirinc, .003), C_); bag(kutu("tki%.2f" % x, (.034, .008, .024), (x, yk - .007, .150), drk, .002), C_); bag(kutu("tkd%.2f" % x, (.004, .005, .034), (x, yk - .013, .152), G.pirincm, .001), C_)
    bag(kutu("kl", (.074, .016, .060), (0, yk - .006, .138), G.pirinc, .007), C_); bag(kutu("kl2", (.054, .010, .020), (0, yk - .009, .182), G.pirinc, .004), C_); bag(torna("kld", [(.0001, .0012), (.0055, .0012), (.0080, .003), (.0095, 0)], G.pirincm, (0, yk - .0140, .143), (PI / 2, 0, 0), 32), C_); bag(kutu("kldl", (.0028, .003, .012), (0, yk - .0150, .136), G.siyah, .0005), C_)
    bag(boru("sap", [(-.080, 0, boy + .018), (-.078, 0, boy + .050), (-.045, 0, boy + .074), (.045, 0, boy + .074), (.078, 0, boy + .050), (.080, 0, boy + .018)], .0125, drk), C_); [bag(torna("sph%d" % s, yumusak([(.010, 0), (.018, .004), (.018, .012), (.011, .016)], 2), G.pirinc, (s * .080, 0, boy + .012), n=32), C_) for s in (-1, 1)]
    for x in (-1, 1): bag(kutu("kos%d" % x, (.050, .012, .050), (x * (en / 2 - .030), -der / 2 - .006, .028), drk, .004), C_)
    # zincir ve kelepçe
    hal = [Vector(q) for q in ((.055, .115, TZ + .365), (.115, .055, TZ + .300), (.190, .010, TZ + .150), (.235, -.030, TZ + .040), (.275, -.060, TZ + .012), (.330, -.030, TZ + .010), (.365, .030, TZ + .010), (.335, .085, TZ + .010), (.380, .125, TZ + .010), (.440, .070, TZ + .010), (.455, -.020, TZ + .010), (.440, -.085, TZ + .016))]
    def cr(P, t): i = min(len(P) - 2, int(t)); u = t - i; p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; return .5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
    N = 2400; P = [cr(hal, (len(hal) - 1) * i / N) for i in range(N + 1)]; birik = [0.]
    for a, b in zip(P, P[1:]): birik.append(birik[-1] + (b - a).length)
    ad_ = .0165; k = 0
    for i in range(int(birik[-1] / ad_)):
        s = i * ad_
        while birik[k] < s: k += 1
        p = P[k]; t = (P[min(N, k + 6)] - P[max(0, k - 6)]).normalized(); hq = t.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Rotation(PI / 2 * (i % 2) + .35, 4, "X"); o = boru("zh%d" % i, [(x, y, 0) for x, y in ((-.0115, 0), (-.0085, .0062), (.0, .0070), (.0085, .0062), (.0115, 0), (.0085, -.0062), (0, -.0070), (-.0085, -.0062))], .0024, G.celik, True, 3); o.matrix_world = Matrix.Translation(p) @ hq
    torna("kel", [(.0320, -.0075), (.0365, -.0075), (.0375, 0), (.0365, .0075), (.0320, .0075), (.0310, 0), (.0320, -.0075)], G.celik, (.452, -.128, TZ + .012), (.10, .06, 0), 72); kutu("kelk", (.030, .024, .017), (.440, -.092, TZ + .013), G.celik, .004, (.05, .05, .3))
    # mühürlü zarf, kasket yerine fötr şapka ve eldiven
    zarf("evrak", .245, .165, .0085, kagit("evk", (.70, .60, .43)), (-.215, -.115, TZ + .0005), (0, 0, .20), kagit("evk2", (.66, .55, .38)), G.mum)
    fo = boya("fotr", (.034, .030, .028), .92, .5, 260); fk = boya("fotrk", (.010, .009, .009), .6, .2, 200); n, prof = 96, [(.0001, .108), (.040, .106), (.066, .108), (.080, .100), (.088, .080), (.093, .040), (.095, .012), (.104, .003), (.130, .002), (.152, .006), (.158, .011), (.152, .003), (.130, -.002), (.095, -.001)]; pr = yumusak(prof, 4); v = []
    for i in range(n):
        a = 2 * PI * i / n; c, s = math.cos(a), math.sin(a)
        for r, z in pr: cuk = .030 * math.exp(-((r * s) / .024) ** 2) * (1 if z > .085 else 0) * (1 - abs(r * c) / .16) + (.016 * max(0, -c) ** 3 if .055 < z < .12 else 0) * 0; v.append((r * c * 1.14, r * s * .98 * (1 - .13 * max(0, c) * (z > .03)), z - cuk + (.012 * abs(s) ** 2 * (r > .11) - .006 * abs(c) ** 2 * (r > .11))))
    m = len(pr); f = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)]; sp = nesne("sapka", v, f, fo); sp.location = (.405, .300, TZ + .004); sp.rotation_euler = (0, 0, 2.5); sp.modifiers.new("s", "SUBSURF").render_levels = 1; bn = torna("sapkab", [(.0955, .008), (.0965, .010), (.0950, .034), (.0935, .036)], fk, (.405, .300, TZ + .004), (0, 0, 2.5), 96); bn.scale = (1.145, .985, 1)
    # asma lamba
    lx, ly, lz = .02, .02, 1.72; torna("em", yumusak([(.020, .115), (.030, .105), (.045, .085), (.110, .045), (.170, .010), (.176, 0)], 4), G.emaye, (lx, ly, lz), n=72); torna("emi", yumusak([(.018, .108), (.040, .078), (.106, .038), (.170, .004)], 4), M("emic").set(renk=(.82, .80, .74), puruz=.25, isik=(1., .72, .42), isikg=1.6), (lx, ly, lz), n=72); boru("emk", [(lx, ly, lz + .11), (lx, ly, 2.33)], .005, G.siyah); torna("emg", [(.03, .10), (.034, .13), (.022, .16), (.006, .17)], G.pirinc, (lx, ly, lz), n=32); ampul("ea", (lx, ly, lz + .030), .032, 60., 2900, .0001)
    l = alanl("ems", (lx, ly, lz + .045), (lx, ly, 0), .05, .05, 60., kelvin(3000)); l.data.type = "SPOT"; l.data.spot_size = 1.45; l.data.spot_blend = .45; l.data.shadow_soft_size = .035; l.data.energy = 95.
    # ışık hüzmesi: havada ince toz
    if os.environ.get("TOZ", "1") == "1": hv = bpy.data.materials.new("hava"); hv.use_nodes = True; t = hv.node_tree; t.nodes.clear(); vs = t.nodes.new("ShaderNodeVolumePrincipled"); vs.inputs["Density"].default_value = .115; vs.inputs["Anisotropy"].default_value = .35; vs.inputs["Color"].default_value = (.95, .93, .90, 1); o_ = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(vs.outputs[0], o_.inputs["Volume"]); kutu("havak", (2.5, 4.4, 2.28), (0, -.35, 1.16), hv, 0)
    ortam((.10, .15, .24), .035); alanl("arkl", (-.95, 1.35, 2.15), (.1, YP, 1.1), .5, .12, 9., (.62, .78, 1.)); alanl("onv", (-.9, -1.9, 1.5), (0, .2, .9), .6, .9, 2.4, kelvin(3400)); goz((.0, -1.33, 1.185), (.045, .40, 1.005), 31, 3.2, 1.40); return S

SAHNE = {"gozlem": gozlem, "telgraf": telgraf, "posta": posta, "kitap": kitap, "yatak": yatak, "kurye": kurye}
if __name__ == "__main__":
    t = time.time(); ad, cik = sys.argv[1:3]; en = int(sys.argv[3]) if len(sys.argv) > 3 else 480; orn = int(sys.argv[4]) if len(sys.argv) > 4 else 32; S = SAHNE[ad](); MK.ayar(en, orn); S.render.resolution_y = round(en / 1.9); S.cycles.max_bounces = 8; S.cycles.transparent_max_bounces = 12; S.render.film_transparent = True; S.cycles.film_transparent_glass = True; S.render.image_settings.color_mode = "RGBA"; S.cycles.volume_step_rate = 4.; S.cycles.volume_bounces = 0
    S.render.filepath = cik; bpy.ops.render.render(write_still=True); print("SÜRE", ad, round(time.time() - t, 1))
