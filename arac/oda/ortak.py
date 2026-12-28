"""Blender (bpy) yardımcıları: malzeme ve biçim. Bütün malzemeler burada, koddan üretilir; dışarıdan doku yoktur."""
import bpy, math, random
from mathutils import Vector, Matrix, noise
C = bpy.context
def temizle():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def baglan(m, a, b): m.node_tree.links.new(a, b)
class M:
    """küçük düğüm dili"""
    def __init__(s, ad):
        s.m = bpy.data.materials.new(ad); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.n("OutputMaterial"); s.b = s.n("BsdfPrincipled"); s.l(s.b.outputs[0], s.o.inputs[0]); s.k = s.n("TexCoord")
    def n(s, tip, **k):
        d = s.t.nodes.new("ShaderNode" + tip)
        for a, v in k.items():
            if hasattr(d, a): setattr(d, a, v)
        return d
    def l(s, a, b): s.t.links.new(a, b)
    def kor(s, olcek=(1, 1, 1), tur="Object", don=(0, 0, 0), yer=(0, 0, 0)):
        p = s.n("Mapping"); p.inputs["Scale"].default_value = olcek; p.inputs["Rotation"].default_value = don; p.inputs["Location"].default_value = yer; s.l(s.k.outputs[tur], p.inputs[0]); return p.outputs[0]
    def gur(s, v, sc=5, det=6, ro=.55, dis=0.):
        d = s.n("TexNoise"); d.inputs["Scale"].default_value = sc; d.inputs["Detail"].default_value = det; d.inputs["Roughness"].default_value = ro; d.inputs["Distortion"].default_value = dis; s.l(v, d.inputs["Vector"]); return d.outputs[0]
    def vor(s, v, sc=5, tip="F1", cik="Distance"):
        d = s.n("TexVoronoi", feature=tip); d.inputs["Scale"].default_value = sc; s.l(v, d.inputs["Vector"]); return d.outputs[cik]
    def ramp(s, x, *du):
        d = s.n("ValToRGB"); e = d.color_ramp.elements
        while len(e) < len(du): e.new(.5)
        for q, (p, c) in zip(e, du): q.position = p; q.color = (*c, 1) if hasattr(c, "__len__") else (c, c, c, 1)
        s.l(x, d.inputs[0]); return d.outputs[0]
    def mat(s, op, a, b=0., c=None):
        d = s.n("Math", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): d.inputs[i].default_value = v
            else: s.l(v, d.inputs[i])
        return d.outputs[0]
    def kar(s, f, a, b, tip="MIX"):
        d = s.n("Mix", data_type="RGBA", blend_type=tip); i = d.inputs
        for y, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): i[y].default_value = v if y == 0 else (v, v, v, 1)
            elif isinstance(v, tuple): i[y].default_value = (*v, 1)
            else: s.l(v, i[y])
        return d.outputs[2]
    def kab(s, h, guc=.2, mes=.001, once=None):
        d = s.n("Bump"); d.inputs["Strength"].default_value = guc; d.inputs["Distance"].default_value = mes; s.l(h, d.inputs["Height"])
        if once is not None: s.l(once, d.inputs["Normal"])
        return d.outputs[0]
    def set(s, **k):
        ad = {"renk": "Base Color", "puruz": "Roughness", "metal": "Metallic", "normal": "Normal", "vernik": "Coat Weight", "vpuruz": "Coat Roughness", "isik": "Emission Color", "isikg": "Emission Strength", "gecir": "Transmission Weight", "ior": "IOR", "kadife": "Sheen Weight", "alfa": "Alpha", "sss": "Subsurface Weight", "yansi": "Specular IOR Level"}
        for a, v in k.items():
            i = s.b.inputs[ad[a]]
            if isinstance(v, (int, float)): i.default_value = v
            elif isinstance(v, tuple): i.default_value = (*v, 1)
            else: s.l(v, i)
        return s.m
def nesne(ad, v, f, mal=None, yum=True, uv=None):
    me = bpy.data.meshes.new(ad); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(ad, me); C.scene.collection.objects.link(o)
    if uv:
        L = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            for li in p.loop_indices: L.data[li].uv = uv[me.loops[li].vertex_index]
    if mal: me.materials.append(mal)
    if yum:
        for p in me.polygons: p.use_smooth = True
    return o
def kutu(ad, b, yer, mal, pah=.003, don=(0, 0, 0), par=3):
    x, y, z = [q / 2 for q in b]; v = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]; f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]; o = nesne(ad, v, f, mal); o.location = yer; o.rotation_euler = don
    if pah: m = o.modifiers.new("p", "BEVEL"); m.width = pah; m.segments = par; m.limit_method = "ANGLE"; o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o
def torna(ad, prof, mal, yer=(0, 0, 0), don=(0, 0, 0), n=72, kapat=False):
    v, f = [], []; m = len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, z in prof: v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n):
        for j in range(m - 1): a, b = i * m + j, ((i + 1) % n) * m + j; f.append((a, b, b + 1, a + 1))
    o = nesne(ad, v, f, mal); o.location = yer; o.rotation_euler = don; return o
def yumusak(prof, n=6):
    """profil köşelerini yuvarlar (Chaikin)"""
    for _ in range(n // 2):
        q = [prof[0]]
        for a, b in zip(prof, prof[1:]): q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        prof = q + [prof[-1]]
    return prof
def boru(ad, nok, r, mal, kapali=False, cöz=6):
    c = bpy.data.curves.new(ad, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = cöz; c.resolution_u = 16; s = c.splines.new("NURBS"); s.points.add(len(nok) - 1); s.use_cyclic_u = kapali; s.use_endpoint_u = not kapali; s.order_u = min(4, len(nok))
    for p, q in zip(s.points, nok): p.co = (*q, 1)
    o = bpy.data.objects.new(ad, c); C.scene.collection.objects.link(o); c.materials.append(mal); c.use_fill_caps = True; return o
def silindir(ad, r, h, mal, yer=(0, 0, 0), don=(0, 0, 0), pah=.001, n=64): return torna(ad, [(0.00001, 0), (r - pah, 0), (r - pah * .3, pah * .3), (r, pah), (r, h - pah), (r - pah * .3, h - pah * .3), (r - pah, h), (0.00001, h)], mal, yer, don, n)
def bag(o, ana): o.parent = ana; return o
def bos(ad, yer, don=(0, 0, 0)): o = bpy.data.objects.new(ad, None); C.scene.collection.objects.link(o); o.location = yer; o.rotation_euler = don; return o
def alan(ad, yer, hedef, en, boy, guc, renk, tip="AREA"):
    l = bpy.data.lights.new(ad, tip); l.energy = guc; l.color = renk
    if tip == "AREA": l.shape = "RECTANGLE"; l.size = en; l.size_y = boy
    else: l.shadow_soft_size = en
    o = bpy.data.objects.new(ad, l); C.scene.collection.objects.link(o); o.location = yer; o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler(); return o
def kelvin(k):
    t = k / 100; r = 255 if t <= 66 else 329.7 * (t - 60) ** -.1332; g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -.0755; b = 255 if t >= 66 else 0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04; return tuple(max(0, min(1, q / 255)) ** 2.2 for q in (r, g, b))
# ── malzemeler ──
def ahsap(ad="ahsap", koyu=(.020, .011, .006), orta=(.085, .047, .024), acik=(.175, .105, .058), leke=(), tahta=.17):
    """meşe tahtalar: her tahtanın kendi damarı, gözeneği, derzi; üstünde çizik, bardak izi ve yer yer aşınmış vernik"""
    m = M(ad); sep = m.n("SeparateXYZ"); m.l(m.k.outputs["Object"], sep.inputs[0]); y = sep.outputs["Y"]; t = m.mat("DIVIDE", y, tahta); no = m.mat("FLOOR", t); fr = m.mat("FRACT", t); rs = m.n("TexWhiteNoise", noise_dimensions="1D"); m.l(no, rs.inputs["W"]); rk = rs.outputs[0]
    cm = m.n("CombineXYZ"); m.l(m.mat("ADD", sep.outputs["X"], m.mat("MULTIPLY", rk, 9.)), cm.inputs[0]); m.l(m.mat("ADD", y, m.mat("MULTIPLY", rk, 5.)), cm.inputs[1]); m.l(sep.outputs["Z"], cm.inputs[2]); K = cm.outputs[0]
    def kr(ol): q = m.n("Mapping"); q.inputs["Scale"].default_value = ol; m.l(K, q.inputs[0]); return q.outputs[0]
    bk = m.gur(kr((.9, 7, 7)), 1.5, 3, .5, .6); hal = m.mat("FRACT", m.mat("MULTIPLY", m.mat("ADD", bk, m.mat("MULTIPLY", m.gur(kr((3, 60, 60)), 1., 5, .6), .055)), 13.)); hal = m.ramp(hal, (.0, .15), (.55, .75), (.86, 1.), (1., .15)); lif = m.gur(kr((14, 700, 700)), 1., 4, .7); goz = m.ramp(m.gur(kr((26, 1300, 1300)), 1., 2, .5), (.60, 0.), (.68, 1.)); r = m.ramp(hal, (.0, koyu), (.45, orta), (1., acik)); r = m.kar(.55, r, m.ramp(lif, (.32, .55), (.66, 1.18)), "MULTIPLY"); r = m.kar(m.mat("MULTIPLY", goz, .7), r, koyu); r = m.kar(.8, r, m.ramp(rk, (0., .62), (1., 1.18)), "MULTIPLY"); as_ = m.gur(m.kor((3, 3, 3)), 2.1, 9, .72); r = m.kar(m.ramp(as_, (.58, 0.), (.74, .30)), r, tuple(q * 1.5 for q in acik)); r = m.kar(m.ramp(as_, (.26, .55), (.40, 0.)), r, koyu)
    der = m.mat("MINIMUM", fr, m.mat("SUBTRACT", 1., fr)); der = m.ramp(der, (.0, 1.), (.0085, 0.)); r = m.kar(m.mat("MULTIPLY", der, .92), r, (.004, .002, .001)); p = m.ramp(m.gur(m.kor((5, 5, 5)), 2., 9, .75), (.30, .30), (.72, .58)); bol = lambda a, b, o: m.ramp(m.gur(m.kor((1, 1, 1), yer=(o, o * 2.3, 0)), 5.5, 3, .6), (a, 0.), (b, 1.)); cz_ = lambda e, b, ac, dis: m.ramp(m.gur(m.kor((e, b, 6), don=(0, 0, ac)), 3., 2, .5, dis), (.690, 0.), (.705, 1.)); ci = m.mat("MULTIPLY", cz_(62, 1.6, .62, .35), bol(.52, .60, 3.1)); ci2 = m.mat("MULTIPLY", cz_(2.1, 88, .33, .30), bol(.55, .62, 7.7)); ci3 = m.mat("MULTIPLY", cz_(75, 2.4, 1.18, .5), bol(.56, .63, 1.3)); ci = m.mat("MAXIMUM", ci, ci3); r = m.kar(m.mat("MULTIPLY", m.mat("MAXIMUM", ci, ci2), .20), r, tuple(q * 1.6 for q in acik))
    for (x, yy, rr) in leke:
        d = m.n("VectorMath", operation="DISTANCE"); m.l(m.k.outputs["Object"], d.inputs[0]); d.inputs[1].default_value = (x, yy, .02); h = m.mat("ABSOLUTE", m.mat("SUBTRACT", d.outputs["Value"], rr)); h = m.mat("MULTIPLY", m.mat("SUBTRACT", 1., m.mat("MINIMUM", m.mat("DIVIDE", h, .0030), 1.)), m.ramp(as_, (.35, .2), (.6, 1.))); r = m.kar(m.mat("MULTIPLY", h, .6), r, tuple(q * .30 for q in koyu))
    n = m.kab(lif, .20, .0005); n = m.kab(m.mat("ADD", goz, m.mat("MULTIPLY", der, 4.)), .5, .0007, n, ) ; n.node.invert = True; n = m.kab(m.mat("MAXIMUM", ci, ci2), .10, .0005, n); return m.set(renk=r, puruz=p, normal=n, vernik=.16, vpuruz=.24, yansi=.42)
def boya(ad, renk, puruz=.55, kab=.12, olc=60, asin=.0, alt=(.3, .3, .3), vernik=0.):
    m = M(ad); g = m.gur(m.kor((1, 1, 1)), olc, 6, .6); b = m.gur(m.kor((1, 1, 1)), 2.4, 7, .65); r = m.kar(.5, renk, m.ramp(b, (.3, .62), (.7, 1.22)), "MULTIPLY")
    if asin: r = m.kar(m.mat("MULTIPLY", m.ramp(m.gur(m.kor((1, 1, 1)), 9, 9, .75), (.60, 0.), (.66, 1.)), asin), r, alt)
    return m.set(renk=r, puruz=m.ramp(b, (.25, max(.05, puruz - .14)), (.75, min(1., puruz + .14))), normal=m.kab(g, kab, .001), vernik=vernik, vpuruz=.12)
def metal(ad, renk, puruz=.22, cizik=.5, leke=.18, olc=40.):
    m = M(ad); b = m.gur(m.kor((1, 1, 1)), olc, 8, .72); c = m.gur(m.kor((olc * 9, olc * .5, olc * 4)), 1., 2, .5); return m.set(renk=m.kar(.6, renk, m.ramp(b, (.3, .55), (.62, 1.05)), "MULTIPLY"), metal=1., puruz=m.ramp(b, (.30, max(.04, puruz - leke * .5)), (.75, puruz + leke)), normal=m.kab(c, .05 * cizik, .0003))
def kumas(ad, renk, olc=900., iki=None, kadife=.35, guc=.5):
    m = M(ad); v = m.kor((1, 1, 1), "UV"); w1 = m.n("TexWave", bands_direction="X"); w1.inputs["Scale"].default_value = olc; w2 = m.n("TexWave", bands_direction="Y"); w2.inputs["Scale"].default_value = olc; m.l(v, w1.inputs[0]); m.l(v, w2.inputs[0]); h = m.mat("MULTIPLY", w1.outputs[1], w2.outputs[1]); b = m.gur(m.kor((1, 1, 1)), 7, 6, .7); r = m.kar(.6, renk, m.ramp(b, (.3, .55), (.7, 1.2)), "MULTIPLY"); r = m.kar(.45, r, m.ramp(h, (.1, .55), (.8, 1.25)), "MULTIPLY"); return m.set(renk=r, puruz=.92, kadife=kadife, normal=m.kab(h, guc, .0006), yansi=.25)
def deri(ad, renk, puruz=.48, leke=()):
    m = M(ad); a = m.vor(m.kor((1, 1, 1)), 620); b = m.vor(m.kor((1, 1, 1)), 260, "SMOOTH_F1"); w = m.gur(m.kor((1, 1, 1)), 24, 8, .75); r = m.kar(m.ramp(w, (.55, 0.), (.72, .55)), renk, tuple(min(1, q * 3.2 + .02) for q in renk)); ince = m.gur(m.kor((1, 1, 1)), 90, 6, .7)
    for (x, yy, zz, rr) in leke:
        d = m.n("VectorMath", operation="DISTANCE"); m.l(m.k.outputs["Object"], d.inputs[0]); d.inputs[1].default_value = (x, yy, zz); h = m.mat("ABSOLUTE", m.mat("SUBTRACT", m.mat("ADD", d.outputs["Value"], m.mat("MULTIPLY", m.mat("SUBTRACT", ince, .5), .004)), rr)); h = m.mat("MULTIPLY", m.mat("SUBTRACT", 1., m.mat("MINIMUM", m.mat("DIVIDE", h, .0026), 1.)), m.ramp(w, (.30, .15), (.55, 1.))); r = m.kar(m.mat("MULTIPLY", h, .75), r, (.085, .060, .035))
    return m.set(renk=r, puruz=m.ramp(w, (.3, puruz - .12), (.7, puruz + .18)), normal=m.kab(b, .25, .0006, m.kab(a, .35, .0004)))
def kagit(ad="kagit", renk=(.74, .68, .56)):
    m = M(ad); g = m.gur(m.kor((1, 1, 1)), 900, 4, .6); b = m.gur(m.kor((1, 1, 1)), 9, 6, .6); return m.set(renk=m.kar(.35, renk, m.ramp(b, (.3, .78), (.7, 1.06)), "MULTIPLY"), puruz=.88, normal=m.kab(g, .10, .0002, m.kab(b, .16, .004)), yansi=.25, sss=.0)
def resim(ad, dosya, taban=(.74, .68, .56), puruz=.88, isik=0., guc=1.1):
    m = M(ad); t = m.n("TexImage"); t.image = bpy.data.images.load(dosya); t.extension = "EXTEND"; m.l(m.k.outputs["UV"], t.inputs[0]); c = t.outputs[0]
    if isik: return m.set(renk=(.01, .01, .012), puruz=.35, isik=c, isikg=isik)
    g = m.gur(m.kor((1, 1, 1)), 900, 4, .6); b = m.gur(m.kor((1, 1, 1)), 9, 6, .6); q = m.gur(m.kor((1, 1, 1)), 34, 5, .6); return m.set(renk=m.kar(1., tuple(x * guc for x in taban), c, "MULTIPLY"), puruz=puruz, normal=m.kab(q, .10, .0016, m.kab(g, .16, .0003, m.kab(b, .28, .005))), yansi=.22)
def camduz(ad):
    """pencere camı: içeriyi yansıtır, dışarısı saydam kalır"""
    m = M(ad); f = m.n("Fresnel"); f.inputs["IOR"].default_value = 1.52; g = m.n("BsdfGlossy"); g.inputs["Roughness"].default_value = .012; t = m.n("BsdfTransparent"); x = m.n("MixShader"); m.l(f.outputs[0], x.inputs[0]); m.l(t.outputs[0], x.inputs[1]); m.l(g.outputs[0], x.inputs[2]); m.l(x.outputs[0], m.o.inputs[0]); return m.m
def camsi(ad, renk=(1, 1, 1), puruz=.0, ior=1.5): return M(ad).set(renk=renk, puruz=puruz, gecir=1., ior=ior)
def isiyan(ad, renk, guc): m = M(ad); return m.set(renk=(0, 0, 0), isik=renk, isikg=guc)
