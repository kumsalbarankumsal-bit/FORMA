"""KULÜP BİNASI · eşyalar ve malzemeler (bina.py kullanır). Hepsi koddan; resimler bina_doku.py çıktısı."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import numpy as np, bmesh
import mekan as MK
from mekan import yastik, top as top_, polyester
DK = os.environ.get("DOKU", "cikti/doku"); KUMAS = os.environ.get("FORMA", "cikti/forma.npz"); KOKD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public")
BOYA, SERIT, CAM = set(), set(), []; PAR = {}; ISIK = {}; YIGIN = [Matrix.Identity(4)]; ESYA = {}; YUZEY = {}; ODA_AD = [None]; R = random.Random(11); MZ = {}
# ── yerleştirme: iç içe geçen kendi takımı olan kümeler ──
class Yer:
    """with Yer((x,y,z), dönüş): içeride doğan her şey bu yere bağlanır"""
    def __init__(s, yer=(0, 0, 0), don=0., ol=1., e=None): s.m = Matrix.Translation(yer) @ (e if e is not None else Matrix.Rotation(don, 4, "Z")) @ Matrix.Scale(ol, 4)
    def __enter__(s): s.once = set(bpy.data.objects.keys()); YIGIN.append(YIGIN[-1] @ s.m); return s
    def __exit__(s, *a):
        YIGIN.pop(); e = bpy.data.objects.new("yer", None); C.scene.collection.objects.link(e); e.matrix_world = s.m; e.empty_display_size = .01
        for ad in bpy.data.objects.keys():
            if ad in s.once: continue
            o = bpy.data.objects[ad]
            if o.parent is None and o is not e: o.parent = e
def dunya(p): return YIGIN[-1] @ Vector(p)
def duvar(yon, w, D):
    """duvar takımı: x duvar boyunca, -y odaya bakar, y=0 duvarın yüzü"""
    return Yer((0, D, 0), 0.) if yon == "arka" else Yer((-w / 2, 0, 0), math.pi / 2) if yon == "sol" else Yer((w / 2, 0, 0), -math.pi / 2)
def esya(kim, a, b, et=None):
    """bir ekranın eşyası: kutusu ve etiketin bağlandığı nokta (dünya ölçüsü)"""
    P = [dunya((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; e = dunya(et) if et else Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2])); ESYA.setdefault(ODA_AD[0], {})[kim] = [round(q, 3) for q in (*lo, *hi, *e)]
def yuzey(ad, dort): YUZEY.setdefault(ODA_AD[0], {})[ad] = [round(q, 4) for p in dort for q in dunya(p)]
def isik(*o, g=None): ISIK.setdefault(g or ODA_AD[0], []).extend(o); return o[0]
def parla(ad, renk, guc, g=None): m = isiyan(ad, renk, guc); PAR.setdefault(g or ODA_AD[0], []).append((m, guc)); return m
def lamba(yer, hedef, en, boy, guc, renk, yay=None, g=None, gor=False, tip="AREA"):
    l = alan("l", yer, hedef, en, boy, guc, renk, tip)
    if yay and tip == "AREA": l.data.spread = yay
    if not gor: l.visible_camera = False
    return isik(l, g=g)
def spot(yer, hedef, guc, renk, aci=60, yum=.7, r=.03, g=None): l = alan("s", yer, hedef, r, r, guc, renk, "SPOT"); l.data.spot_size = math.radians(aci); l.data.spot_blend = yum; return isik(l, g=g)
def nokta_(yer, guc, renk, r=.03, g=None): l = alan("n", yer, (yer[0], yer[1], yer[2] - 1), r, r, guc, renk, "POINT"); return isik(l, g=g)
# ── ağ yardımcıları ──
def pisir(o):
    """değiştiricileri ağa işler: kopyaları tek ağı paylaşır"""
    d = C.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d); o.modifiers.clear(); o.data = m; return o
def kop(o, yer, don=(0, 0, 0), ol=1.): q = o.copy(); C.scene.collection.objects.link(q); q.parent = None; q.location = yer; q.rotation_euler = don; q.scale = (ol,) * 3 if isinstance(ol, (int, float)) else ol; q.hide_render = False; return q
def dort(ad, p, mal, uv=((0, 0), (1, 0), (1, 1), (0, 1)), kal=0):
    o = nesne(ad, p, [(0, 1, 2, 3)], mal, False, uv=list(uv))
    if kal: s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = kal; s.offset = 0
    return o
def kutular(ad, L, mal, pah=.002):
    """çok sayıda kutu tek ağda. L: (merkez, boy, renk, (dx,dy,dz) dönüş, rasgele)"""
    v, f, uv, rk = [], [], [], []
    for c, b, r, d, q in L:
        a = len(v); m = Matrix.Rotation(d[2], 3, "Z") @ Matrix.Rotation(d[1], 3, "Y") @ Matrix.Rotation(d[0], 3, "X") if any(d) else None
        for sz in (-1, 1):
            for sy in (-1, 1):
                for sx in (-1, 1): p = Vector((sx * b[0] / 2, sy * b[1] / 2, sz * b[2] / 2)); p = m @ p if m else p; v.append((p.x + c[0], p.y + c[1], p.z + c[2])); uv.append(((sx + 1) / 2, (sz + 1) / 2)); rk.append((*r, q))
        f += [tuple(a + i for i in t) for t in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
    o = nesne(ad, v, f, mal, True, uv=uv); ka = o.data.color_attributes.new(name="renk", type="FLOAT_COLOR", domain="POINT"); ka.data.foreach_set("color", [q for r in rk for q in r])
    if pah: m = o.modifiers.new("p", "BEVEL"); m.width = pah; m.segments = 2; m.limit_method = "ANGLE"; o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o
def renkli(ad, puruz=.6, vernik=0., guc=1.):
    m = M(ad); a = m.n("Attribute"); a.attribute_name = "renk"; g = m.gur(m.kor((1, 1, 1)), 30, 5, .65); return m.set(renk=m.kar(.5, a.outputs[0], m.ramp(g, (.3, .6), (.7, 1.25)), "MULTIPLY"), puruz=puruz, vernik=vernik, normal=m.kab(g, .08, .001))
def cilt():
    """kitap sırtı: bez kabartma, yaldız çizgiler, başlık bandı"""
    m = M("cilt"); a = m.n("Attribute"); a.attribute_name = "renk"; r, q = a.outputs[0], a.outputs[3]; s = m.n("SeparateXYZ"); m.l(m.k.outputs["UV"], s.inputs[0]); v = s.outputs[1]; u = s.outputs[0]; g = m.gur(m.kor((1, 1, 1)), 160, 4, .6); r = m.kar(.45, r, m.ramp(g, (.3, .6), (.7, 1.3)), "MULTIPLY")
    bant = lambda a_, b_: m.mat("MULTIPLY", m.mat("GREATER_THAN", v, a_), m.mat("LESS_THAN", v, b_)); ic = m.mat("MULTIPLY", m.mat("GREATER_THAN", u, .12), m.mat("LESS_THAN", u, .88)); yal = m.mat("ADD", m.mat("ADD", bant(.10, .113), bant(.13, .137)), m.mat("ADD", bant(.86, .873), bant(.84, .847))); yal = m.mat("MULTIPLY", yal, m.mat("GREATER_THAN", q, .42))
    ya = m.gur(m.kor((1, 1, 1), "UV"), 1., 2, .5); yz = m.n("TexWave", bands_direction="Y"); yz.inputs["Scale"].default_value = 15.; m.l(m.kor((1, 1, 1), "UV"), yz.inputs[0]); bas = m.mat("MULTIPLY", m.mat("MULTIPLY", bant(.44, .76), m.mat("GREATER_THAN", yz.outputs[1], .52)), m.mat("MULTIPLY", m.mat("GREATER_THAN", u, .30), m.mat("LESS_THAN", u, .70))); et = m.mat("MULTIPLY", bant(.62, .78), m.mat("LESS_THAN", q, .16))
    r = m.kar(m.mat("MULTIPLY", et, .9), r, (.62, .54, .40)); al = m.mat("MINIMUM", 1., m.mat("ADD", yal, m.mat("MULTIPLY", bas, .85))); r = m.kar(m.mat("MULTIPLY", al, .9), r, (.55, .37, .13)); return m.set(renk=r, puruz=m.kar(al, .72, .36), normal=m.kab(g, .16, .0006), metal=m.mat("MULTIPLY", al, .55))
def tahta(ad, koyu, orta, acik, en=.14, puruz=.36, kad=1.):
    """hafif ahşap: tahta tahta ayrışan damar, derz, ince lif (yakında da dağılmaz)"""
    m = M(ad); s = m.n("SeparateXYZ"); m.l(m.k.outputs["Object"], s.inputs[0]); t = m.mat("DIVIDE", s.outputs["Y"], en); w = m.n("TexWhiteNoise", noise_dimensions="1D"); m.l(m.mat("FLOOR", t), w.inputs["W"]); rk = w.outputs[0]; fr = m.mat("FRACT", t)
    c = m.n("CombineXYZ"); m.l(m.mat("ADD", s.outputs["X"], m.mat("MULTIPLY", rk, 9.)), c.inputs[0]); m.l(m.mat("ADD", s.outputs["Y"], m.mat("MULTIPLY", rk, 5.)), c.inputs[1]); m.l(s.outputs["Z"], c.inputs[2])
    def kr(o): q = m.n("Mapping"); q.inputs["Scale"].default_value = o; m.l(c.outputs[0], q.inputs[0]); return q.outputs[0]
    bk = m.gur(kr((.85, 7 * kad, 7 * kad)), 1.5, 3, .5, .6); hl = m.mat("FRACT", m.mat("MULTIPLY", bk, 12.)); hl = m.ramp(hl, (.0, .15), (.55, .75), (.86, 1.), (1., .15)); lf = m.gur(kr((11, 520, 520)), 1., 4, .7); r = m.ramp(hl, (.0, koyu), (.45, orta), (1., acik)); r = m.kar(.55, r, m.ramp(lf, (.32, .55), (.66, 1.18)), "MULTIPLY"); r = m.kar(.8, r, m.ramp(rk, (0., .62), (1., 1.2)), "MULTIPLY"); de = m.ramp(m.mat("MINIMUM", fr, m.mat("SUBTRACT", 1., fr)), (.0, 1.), (.012, 0.)); r = m.kar(m.mat("MULTIPLY", de, .9), r, tuple(q * .15 for q in koyu)); return m.set(renk=r, puruz=m.ramp(lf, (.3, puruz - .07), (.7, puruz + .12)), normal=m.kab(de, .4, .001, m.kab(lf, .16, .0005)), vernik=.12, vpuruz=.22, yansi=.42)
def balik(ad, koyu, acik, puruz=.30):
    """balıksırtı parke"""
    m = M(ad); s = m.n("SeparateXYZ"); m.l(m.k.outputs["Object"], s.inputs[0]); k = 1 / .52; X = m.mat("MULTIPLY", s.outputs["X"], k); Y = m.mat("MULTIPLY", s.outputs["Y"], k); ko = m.mat("FLOOR", X); tek = m.mat("MODULO", m.mat("ABSOLUTE", ko), 2.); fx = m.mat("FRACT", X); yon = m.kar(tek, fx, m.mat("SUBTRACT", 1., fx)); D_ = m.mat("ADD", m.mat("MULTIPLY", Y, 1.), yon); sr = m.mat("MULTIPLY", D_, 4.2); w = m.n("TexWhiteNoise", noise_dimensions="2D"); cb = m.n("CombineXYZ"); m.l(m.mat("FLOOR", sr), cb.inputs[0]); m.l(ko, cb.inputs[1]); m.l(cb.outputs[0], w.inputs[0]); fr = m.mat("FRACT", sr); de = m.mat("MINIMUM", m.mat("MINIMUM", fr, m.mat("SUBTRACT", 1., fr)), m.mat("MULTIPLY", m.mat("MINIMUM", fx, m.mat("SUBTRACT", 1., fx)), 4.)); de = m.ramp(de, (.0, 1.), (.035, 0.))
    cv = m.n("CombineXYZ"); m.l(m.mat("ADD", m.mat("MULTIPLY", sr, 3.2), m.mat("MULTIPLY", w.outputs[0], 40.)), cv.inputs[0]); m.l(m.mat("MULTIPLY", m.mat("SUBTRACT", Y, yon), .55), cv.inputs[1]); m.l(w.outputs[0], cv.inputs[2]); g = m.gur(cv.outputs[0], 2.2, 6, .65, .4); r = m.kar(g, koyu, acik); r = m.kar(.85, r, m.ramp(w.outputs[0], (0., .55), (1., 1.25)), "MULTIPLY"); r = m.kar(m.mat("MULTIPLY", de, .8), r, tuple(q * .2 for q in koyu)); return m.set(renk=r, puruz=m.ramp(g, (.3, puruz - .08), (.7, puruz + .10)), normal=m.kab(de, .35, .001), vernik=.25, vpuruz=.16)
def terrazo(ad, zem, tan, puruz=.13):
    m = M(ad); v = m.kor((1, 1, 1)); d = m.n("TexVoronoi"); d.inputs["Scale"].default_value = 34; m.l(v, d.inputs[0]); s = m.n("SeparateColor"); m.l(d.outputs["Color"], s.inputs[0]); ic = m.mat("MULTIPLY", m.ramp(d.outputs["Distance"], (.24, 1.), (.32, 0.)), m.mat("GREATER_THAN", s.outputs[0], .35)); g = m.gur(v, 1.3, 6, .6); r = m.kar(ic, m.kar(.5, zem, m.ramp(g, (.3, .7), (.7, 1.2)), "MULTIPLY"), m.ramp(s.outputs[1], (0., tan[0]), (.4, tan[1]), (.8, tan[2]))); return m.set(renk=r, puruz=m.ramp(g, (.3, puruz), (.7, puruz + .10)), yansi=.5)
def siva(ad, renk, puruz=.86): m = M(ad); g = m.gur(m.kor((1, 1, 1)), 3.2, 8, .62); i = m.gur(m.kor((1, 1, 1)), 90, 5, .6); return m.set(renk=m.kar(.55, renk, m.ramp(g, (.28, .66), (.72, 1.2)), "MULTIPLY"), puruz=puruz, normal=m.kab(i, .14, .0012, m.kab(g, .22, .006)), yansi=.25)
def cizgibeton(ad, renk): m = M(ad); g = m.gur(m.kor((1, 1, 1)), 1.6, 9, .64); i = m.gur(m.kor((1, 1, 6)), 7, 6, .7); return m.set(renk=m.kar(.7, renk, m.ramp(m.mat("ADD", m.mat("MULTIPLY", g, .6), m.mat("MULTIPLY", i, .4)), (.3, .55), (.7, 1.3)), "MULTIPLY"), puruz=.62, normal=m.kab(i, .12, .002), yansi=.35)
def hali_(ad, a, b=None): m = M(ad); g = m.gur(m.kor((1, 1, 1)), 420, 3, .7); s = m.gur(m.kor((1, 1, 1)), 3, 5, .6); r = m.kar(.8, a, m.ramp(g, (.3, .45), (.7, 1.45)), "MULTIPLY"); return m.set(renk=m.kar(.4, r, m.ramp(s, (.3, .7), (.7, 1.2)), "MULTIPLY"), puruz=.95, kadife=.4, normal=m.kab(g, .5, .003), yansi=.15)
def folyo(ad, resim_):
    m = M(ad); t = m.n("TexImage"); t.image = bpy.data.images.load(resim_, check_existing=True); t.extension = "EXTEND"; m.l(m.k.outputs["UV"], t.inputs[0]); g = m.gur(m.kor((1, 1, 1)), 60, 4, .6, .8); b = m.gur(m.kor((1, 1, .35)), 26, 3, .5, 1.2); return m.set(renk=m.kar(.25, t.outputs[0], m.ramp(g, (.3, .7), (.7, 1.3)), "MULTIPLY"), metal=.72, puruz=m.ramp(g, (.3, .18), (.7, .34)), normal=m.kab(b, .30, .004), vernik=.5, vpuruz=.08)
def malzemeler():
    Z = MZ; Z.clear(); BOYA.clear(); SERIT.clear(); CAM.clear(); PAR.clear(); ISIK.clear(); ESYA.clear(); YUZEY.clear()
    Z["ceviz"] = tahta("ceviz", (.016, .0085, .005), (.062, .033, .017), (.128, .074, .040), .42); Z["cita"] = tahta("cita", (.020, .011, .006), (.074, .040, .020), (.142, .083, .045), .055); Z["mese"] = tahta("mese", (.070, .040, .020), (.200, .124, .066), (.330, .222, .128), .30); Z["parke"] = tahta("parke", (.050, .027, .013), (.150, .086, .043), (.250, .155, .084), .115, .30); Z["balik"] = balik("balik", (.085, .047, .024), (.235, .145, .080)); Z["balikk"] = balik("balikk", (.040, .021, .011), (.130, .074, .040))
    Z["siyah"] = boya("siyah", (.012, .012, .013), .48, .12, 60); Z["koyu"] = boya("koyu", (.028, .029, .032), .5, .12, 60); Z["krem"] = boya("krem", (.58, .52, .42), .55, .1, 50); Z["beyaz"] = boya("beyaz", (.72, .71, .68), .5, .08, 50); Z["pirinc"] = metal("pirinc", (.66, .44, .19), .24, .5, .2, 80); Z["celik"] = metal("celik", (.52, .53, .55), .24, .8, .2, 90); Z["krom"] = metal("krom", (.80, .80, .80), .09, .3, .1, 60); Z["dokum"] = metal("dokum", (.10, .10, .105), .42, .5, .2, 40); Z["altin"] = metal("altin", (.93, .66, .26), .13, .5, .12, 60); Z["gumus"] = metal("gumus", (.88, .87, .84), .09, .5, .1, 60); Z["bronz"] = metal("bronz", (.050, .038, .028), .38, .6, .2, 60)
    Z["konyak"] = deri("konyak", (.120, .044, .016), .40); Z["kdef"] = deri("kdef", (.018, .017, .017), .42); Z["yesild"] = deri("yesild", (.014, .046, .030), .40); Z["bordod"] = deri("bordod", (.090, .014, .016), .40); Z["kahve"] = deri("kahve", (.055, .025, .012), .42)
    Z["kagit"] = kagit("kagit", (.78, .73, .62)); Z["kagitk"] = kagit("kagitk", (.62, .50, .33)); Z["renkli"] = renkli("renkli"); Z["cilt"] = cilt(); Z["cam"] = camduz("cam"); Z["mantar"] = (lambda m: m.set(renk=m.ramp(m.gur(m.kor((1, 1, 1)), 130, 5, .7), (.32, (.10, .052, .024)), (.50, (.26, .155, .078)), (.66, (.40, .26, .14))), puruz=.95, normal=m.kab(m.gur(m.kor((1, 1, 1)), 130, 5, .7), .4, .002), yansi=.15))(M("mantar"))
    Z["bez"] = polyester("bez"); Z["bezs"] = polyester("bezs"); BOYA.add("bez"); SERIT.add("bezs"); Z["boyali"] = boya("boyali", (.62, .62, .61), .38, .06, 40, vernik=.2); Z["boyalis"] = boya("boyalis", (.62, .62, .61), .38, .06, 40, vernik=.2); BOYA.add("boyali"); SERIT.add("boyalis"); Z["yaprak"] = (lambda m: m.set(renk=m.kar(m.gur(m.kor((1, 1, 1)), 5, 5, .6), (.010, .040, .008), (.045, .125, .022)), puruz=.34, vernik=.2, vpuruz=.2))(M("yaprak")); Z["topr"] = boya("topr", (.020, .012, .007), .95, .6, 50)
    Z["comlek"] = boya("comlek", (.30, .115, .055), .80, .2, 40); Z["sir"] = boya("sir", (.030, .085, .095), .20, .05, 12, vernik=.6); Z["havlu"] = kumas("havlu", (.56, .54, .50), 240, guc=.9); return Z
# ── eşyalar ──
def cerceve(w, h, dosya=None, cer="siyah", kal=.030, der=.028, pas=0., isikg=0., mal=None, guc=1.15, cam=False):
    """duvar takımında, merkezi (0,0): çerçeve + resim"""
    c = MZ[cer]; [kutu("cr", (w + 2 * kal, der, kal), (0, -der / 2, s * (h / 2 + kal / 2)), c, .003) for s in (-1, 1)]; [kutu("cr", (kal, der, h), (s * (w / 2 + kal / 2), -der / 2, 0), c, .003) for s in (-1, 1)]; kutu("ca", (w, .006, h), (0, -.004, 0), MZ["krem"] if pas else MZ["siyah"], 0)
    m = mal or (resim("rs" + os.path.basename(dosya), dosya, (.82, .80, .76), .5 if not cam else .3, isikg, guc) if dosya else MZ["kagit"]); q = dort("rs", [(-w / 2 + pas, -.009, -h / 2 + pas), (w / 2 - pas, -.009, -h / 2 + pas), (w / 2 - pas, -.009, h / 2 - pas), (-w / 2 + pas, -.009, h / 2 - pas)], m)
    if cam: k = dort("cm", [(-w / 2, -der * .7, -h / 2), (w / 2, -der * .7, -h / 2), (w / 2, -der * .7, h / 2), (-w / 2, -der * .7, h / 2)], MZ["cam"]); CAM.append(k)
    return q
def tabloisik(w, z, guc=9., k=3100, ad="ti"):
    """tablonun üstündeki pirinç çubuk ışık (duvar takımı)"""
    silindir("tc", .012, w, MZ["pirinc"], (-w / 2, -.15, z), (0, math.pi / 2, 0), n=24); [boru("tk", [(s * w * .25, -.004, z - .02), (s * w * .25, -.08, z + .03), (s * w * .25, -.15, z)], .005, MZ["pirinc"]) for s in (-1, 1)]; kutu("tl", (w * .94, .010, .006), (0, -.150, z - .0125), parla("tl%.2f%.2f" % (w, z), kelvin(k), 16.), .001); l = lamba((0, -.152, z - .02), (0, -.02, z - .75), w * .92, .02, guc, kelvin(k), 2.4); return l
def sarkit(x, y, zt, z, r=.17, mal="siyah", guc=26., k=2900, aci=120):
    """tavandan sarkan kubbe lamba; zt tavan, z lambanın ağzı"""
    boru("kb", [(x, y, zt), (x, y, z + r * .9)], .003, MZ["siyah"], cöz=2); silindir("rz", .045, .02, MZ[mal], (x, y, zt - .02), n=32); torna("kub", yumusak([(.018, r * .95), (.030, r * .90), (.055, r * .80), (r * .72, r * .52), (r * .98, r * .10), (r, 0), (r * .985, 0), (r * .95, r * .10), (r * .69, r * .49), (.045, r * .75), (.0001, r * .76)], 4), MZ[mal], (x, y, z), n=64); torna("am", yumusak([(.0001, -.036), (.020, -.030), (.034, 0), (.026, .032), (.012, .05), (.0001, .05)], 4), parla("am%.2f%.2f%.2f" % (x, y, z), kelvin(k), 34.), (x, y, z + r * .30), n=32); s = spot((x, y, z + r * .16), (x, y, 0), guc * 3.2, kelvin(k), aci, .55, .035); lamba((x, y, z + .01), (x, y, 0), r * 1.5, r * 1.5, guc * .30, kelvin(k)); return s
def raylispot(x0, x1, y, zt, hedefler, guc=20., k=3200, aci=46, mal="siyah"):
    """tavan rayı ve hedefe dönen küçük spotlar"""
    kutu("ray", (x1 - x0, .034, .020), ((x0 + x1) / 2, y, zt - .012), MZ[mal], .003); n = len(hedefler)
    for i, h in enumerate(hedefler):
        x = h[3] if len(h) > 3 else x0 + (x1 - x0) * (i + .5) / n; p = Vector((x, y, zt - .11)); d = (Vector(h[:3]) - p).normalized(); q = d.to_track_quat("Z", "Y").to_euler(); boru("rk", [(x, y, zt - .02), (x, y, zt - .10)], .008, MZ[mal], cöz=3); silindir("rg", .036, .13, MZ[mal], p - d * .055, q, .006, 32); silindir("ri", .029, .004, parla("ri%.2f%.2f%d" % (x, y, i), kelvin(k), 55.), p + d * .0735, q, .001, 24); spot(p + d * .085, h[:3], guc, kelvin(k), aci, .6, .025)
def koltuk(x, y, don, mal="konyak", ayak="ceviz"):
    m = MZ[mal]
    with Yer((x, y, 0), don):
        kutu("kg", (.80, .78, .20), (0, .02, .27), m, .045, par=5); [kutu("kk", (.155, .82, .40), (s * .355, 0, .41), m, .070, par=6) for s in (-1, 1)]; o = kutu("ks", (.80, .19, .62), (0, .36, .56), m, .080, (-.16, 0, 0), 6); yastik("ko", (.56, .60, .16), (0, -.07, .45), m, .035); q = yastik("ky", (.55, .44, .15), (0, .235, .70), m, .04)
        q.rotation_euler = (1.36, 0, 0); [setattr(c, "rotation_euler", (1.36, 0, 0)) for c in bpy.data.objects if c.name.startswith("kyk") and c.parent is None]; [silindir("ka", .020, .17, MZ[ayak], (a * .33, b * .31, 0), n=20) for a in (-1, 1) for b in (-1, 1)]
def sandalye(x, y, don=0., mal="kdef", met="siyah", h=.46):
    with Yer((x, y, 0), don):
        yastik("so", (.44, .43, .06), (0, 0, h), MZ[mal], .012); kutu("ss", (.42, .035, .30), (0, .215, h + .33), MZ[mal], .016, (-.14, 0, 0), 4)
        for s in (-1, 1): boru("sb", [(s * .20, -.19, 0), (s * .20, -.185, h - .03), (s * .20, .10, h - .035), (s * .20, .19, h), (s * .195, .235, h + .42)], .011, MZ[met], cöz=4); boru("sb2", [(s * .20, .21, 0), (s * .20, .16, h - .03)], .011, MZ[met], cöz=4)
def masa_(x, y, w, d, h, mal="ceviz", kal=.035, ayak="siyah", tip="ince"):
    kutu("mt", (w, d, kal), (x, y, h - kal / 2), MZ[mal], .004)
    if tip == "ince": [kutu("ma", (.032, .032, h - kal), (x + a * (w / 2 - .05), y + b * (d / 2 - .05), (h - kal) / 2), MZ[ayak], .003) for a in (-1, 1) for b in (-1, 1)]; [kutu("mb", (w - .1, .018, .05), (x, y + b * (d / 2 - .05), h - kal - .03), MZ[ayak], .002) for b in (-1, 1)]
    else: [kutu("ma", (.05, d * .86, h - kal), (x + a * (w / 2 - .14), y, (h - kal) / 2), MZ[mal], .004) for a in (-1, 1)]; kutu("mb", (w - .28, .025, .28), (x, y + d * .22, h - .24), MZ[mal], .003)
def bitki(x, y, z, s=1., tur=0, saksi="comlek", tohum=1):
    q = random.Random(tohum); r = .13 * s; torna("sk", yumusak([(.0001, 0), (r * .70, 0), (r * .74, .01), (r * .98, r * 1.62), (r * 1.06, r * 1.64), (r * 1.06, r * 1.82), (r * .96, r * 1.84), (r * .93, r * 1.60), (.0001, r * 1.58)], 2), MZ[saksi], (x, y, z), n=48); v, f = [], []; zt = z + r * 1.6; n = (30, 13, 22)[tur]
    for i in range(n):
        a = i * 2.4 + q.uniform(-.3, .3); t = (i + .5) / n
        if tur == 0: L, w, ac, eg = s * q.uniform(.34, .60) * (1.12 - .35 * t), s * .055, .35 + 1.0 * t, .9     # uzun yay yapraklar
        elif tur == 1: L, w, ac, eg = s * q.uniform(.42, .74), s * .034, q.uniform(.05, .26), .12           # dik kılıç yapraklar
        else: L, w, ac, eg = s * q.uniform(.22, .40), s * .085, .30 + .9 * t, 1.1                             # geniş yuvarlak yapraklar
        m = 8; b = len(v); yx, yy = math.cos(a), math.sin(a); px, pz = (0 if tur == 1 else .02) * s, 0.; te = ac; k0 = q.uniform(0, .03) * s; sap = .45 if tur == 2 else 0.
        for j in range(m + 1):
            u = j / m; te2 = ac + eg * u * u; g = w * (math.sin(min(1, max(0, (u - sap) / (1 - sap))) ** .72 * math.pi) if tur != 1 else (1 - u ** 3) * (.55 + .45 * math.sin(u * 2.4))) + .0022 * s
            for e in (-1, 0, 1): v.append((x + yx * (px + k0) - yy * g * e, y + yy * (px + k0) + yx * g * e, zt + pz - (.16 * g if e == 0 else 0)))
            px += L / m * math.sin(te2); pz += L / m * math.cos(te2)
        f += [t_ for j in range(m) for c in (0, 1) for t_ in ((b + 3 * j + c, b + 3 * j + c + 1, b + 3 * j + c + 4, b + 3 * j + c + 3),)]
    o = nesne("yp", v, f, MZ["yaprak"]); o.modifiers.new("s", "SUBSURF").render_levels = 1; silindir("tp", r * .92, .004, MZ["topr"], (x, y, zt - .004), n=32)
RENK = [(.115, .018, .022), (.020, .046, .100), (.018, .062, .042), (.150, .090, .034), (.052, .026, .014), (.210, .170, .110), (.030, .030, .036), (.120, .044, .018), (.070, .070, .076), (.055, .015, .045), (.190, .110, .030), (.022, .075, .085)]
def kitaplar(x0, x1, y, z, h, tohum, dol=1., der=.19, egik=True):
    """rafta kitap dizisi; y sırtların düzlemi (önü), z raf üstü"""
    q = random.Random(tohum); L = []; x = x0
    while x < x0 + (x1 - x0) * dol:
        t = q.choice((.016, .020, .024, .028, .034, .042, .05)); takim = q.randint(2, 6) if q.random() < .16 else 1; hb = h * q.uniform(.68, .96); r = q.choice(RENK); k = q.uniform(.75, 1.25); rn = q.random(); d = der * q.uniform(.78, 1.); iy = q.uniform(0, .018)
        for _ in range(takim):
            if x + t > x1: break
            L.append(((x + t / 2, y + iy + d / 2, z + hb / 2), (t - .0015, d, hb), tuple(c * k for c in r), (0, 0, 0), rn)); x += t
        if egik and q.random() < .05: a = q.uniform(.10, .22); hb = h * .8; x += math.sin(a) * hb * .5 + .012; L.append(((x, y + d / 2, z + hb / 2 * math.cos(a) + .008), (.024, d, hb), q.choice(RENK), (0, a, 0), q.random())); x += math.sin(a) * hb * .5 + .014
        elif q.random() < .035: x += q.uniform(.03, .12)
    if L: return kutular("kt", L, MZ["cilt"], .0022)
def yigin_kitap(x, y, z, n, tohum=1, w=.24, d=.17):
    q = random.Random(tohum); L = []
    for i in range(n): t = q.uniform(.018, .042); L.append(((x + q.uniform(-.012, .012), y + q.uniform(-.01, .01), z + t / 2), (w * q.uniform(.85, 1.), d * q.uniform(.88, 1.), t - .001), tuple(c * q.uniform(.8, 1.3) for c in q.choice(RENK)), (0, 0, q.uniform(-.14, .14)), .9)); z += t
    kutular("ky_", L, MZ["renkli"], .002); return z
def acikkitap(w, h, kal=.026, mal="kagit"):
    """yatık, ortası oyuk açık defter; ölçü iki sayfa eni (x) ve sayfa boyu (y); yüzey takımı z=0"""
    n = 14; v, f, uv = [], [], []
    for s in (-1, 1):
        a = len(v)
        for i in range(n + 1):
            t = i / n; x = s * w / 2 * t; zz = kal * (.30 + 1.05 * math.sin(min(1, t * 1.25) * math.pi * .5) ** .7 * (1 - .42 * t * t)) if t > 0 else kal * .22
            for y in (-h / 2, h / 2): v.append((x, y, zz)); uv.append((.5 + s * t / 2, y / h + .5))
            for y in (-h / 2, h / 2): v.append((x * 1.004, y * 1.004, 0)); uv.append((0, 0))
        for i in range(n): b = a + 4 * i; q = [(b, b + 4, b + 5, b + 1), (b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3)]; f += q if s > 0 else [t_[::-1] for t_ in q]
        b = a + 4 * n; f.append((b, b + 2, b + 3, b + 1) if s > 0 else (b, b + 1, b + 3, b + 2))
    o = nesne("ak", v, f, MZ[mal], True, uv=uv); [setattr(p, "use_smooth", abs(p.normal.z) > .5) for p in o.data.polygons]; kutu("akk", (w + .018, h + .016, .006), (0, 0, -.003), MZ["bordod"], .002); return o
def masalamba(x, y, z, don=0., mal="pirinc", sapka="siyah", guc=9., k=2850, tur=0):
    """tur 0 konik başlık, 1 yeşil camlı masa lambası"""
    with Yer((x, y, z), don):
        silindir("lt", .075, .018, MZ[mal], pah=.005, n=48); silindir("ls", .0075, .30, MZ[mal], (0, 0, .016), n=20)
        if tur == 0: torna("lb", yumusak([(.052, .135), (.055, .135), (.098, .0), (.095, 0), (.052, .13)], 2), MZ[sapka], (0, 0, .27), n=56); torna("la", yumusak([(.0001, -.03), (.022, -.02), (.026, .01), (.0001, .045)], 4), parla("la%.2f%.2f%.2f" % (x, y, z), kelvin(k), 40.), (0, 0, .325), n=28); nokta_((0, 0, .315), guc, kelvin(k), .025)
        else:
            m = M("yesilcam%.2f" % x); m.set(renk=(.012, .12, .050), puruz=.10, vernik=.8, vpuruz=.04, isik=(.02, .30, .09), isikg=.55); PAR.setdefault(ODA_AD[0], []).append((m.m, .55)); n = 20; v, f = [], []
            for i in range(n + 1): a = math.pi * i / n; [v.append((s * .135 * (1 - .06 * math.sin(a)), .068 * math.cos(a), .052 * math.sin(a))) for s in (-1, 1)]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; o = nesne("yc", v, f, m.m); o.location = (0, 0, .305); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .004; [nesne("yk", [(q * .134, .066 * math.cos(math.pi * i / 16), .050 * math.sin(math.pi * i / 16)) for i in range(17)], [tuple(range(17))], m.m, False).__setattr__("location", (0, 0, .305)) for q in (-1, 1)]; kutu("ycl", (.22, .016, .010), (0, 0, .322), parla("ycl%.2f" % x, kelvin(k), 30.), .002); lamba((0, 0, .310), (0, -.02, 0), .22, .06, guc, kelvin(k), 2.6)
def yerlamba(x, y, h=1.62, mal="siyah", guc=22., k=2750, sap="krem"):
    silindir("yt", .14, .022, MZ[mal], (x, y, 0), pah=.006, n=48); silindir("ys", .010, h - .2, MZ[mal], (x, y, .02), n=20); m = M("abajur%.2f%.2f" % (x, y)); m.set(renk=(.62, .50, .34), puruz=.9, isik=(1., .60, .28), isikg=.85); PAR.setdefault(ODA_AD[0], []).append((m.m, .85)); torna("ya", [(.115, .27), (.185, 0), (.182, 0), (.112, .27)], m.m, (x, y, h - .27), n=64); nokta_((x, y, h - .12), guc, kelvin(k), .05); spot((x, y, h - .24), (x, y, 0), guc * 1.6, kelvin(k), 100, .6, .05)
FORM = {}
def forma(i, yer, don=0., ol=1., boyali=True, mal=None, mal2=None, duz_=False):
    """askıda duran forma (kumasform.py benzetimi); üç kıvrım, iki ayna"""
    k = (i % 6, boyali, mal and mal.name)
    if k not in FORM or FORM[k].name not in bpy.data.objects:
        z = np.load(KUMAS); a = z["v%d" % (i % 3)].astype("f8").copy(); ff = [tuple(int(c) for c in q) for q in z["f3"]] + [tuple(int(c) for c in q) for q in z["f4"]]; duz = z["duz"]; ko = np.concatenate([duz, duz])
        if i % 2: a[:, 0] *= -1; ff = [q[::-1] for q in ff]
        o = nesne("forma", [tuple(q) for q in a], ff, mal or MZ["bez"]); o.data.materials.append(mal2 or MZ["bezs"])
        for p in o.data.polygons:
            c = ko[list(p.vertices)].mean(0); kolu = (abs(c[0]) - .30) * .88 + (-c[1] - .262) * .62
            if (abs(c[0]) < .095 and c[1] > -.055 + .35 * abs(c[0])) or c[1] < -.752 or (abs(c[0]) > .27 and kolu > .040): p.material_index = 1
        s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0012; s = o.modifiers.new("b", "SUBSURF"); s.levels = s.render_levels = 1; pisir(o); o.hide_render = True; o.location = (0, 0, -50); FORM[k] = o; o.parent = None; o["sabit"] = 1
    o = kop(FORM[k], yer, (0, 0, don), ol); o.name = "f_"; aski(yer, don); return o
def aski(yer, don=0.):
    p = [(-.165, -.050), (-.09, -.022), (0, .006), (.09, -.022), (.165, -.050), (.168, -.066), (.09, -.044), (0, -.022), (-.09, -.044), (-.168, -.066)]; n = len(p); v = [(a, b, c) for a, c in p for b in (-.0075, .0075)]; f = [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * n), (2 * k + 2) % (2 * n)) for k in range(n)] + [tuple(range(0, 2 * n, 2))[::-1], tuple(range(1, 2 * n, 2))]
    with Yer(yer, don): nesne("as", v, f, MZ["mese"], False); boru("at", [(0, 0, 0), (0, 0, .045), (.018, 0, .062), (.004, 0, .082), (-.012, 0, .07)], .0022, MZ["celik"], cöz=3)
def topg(yer, r=.11, don=(.5, .9, .3), acik=(.66, .64, .58), koyu=(.016, .017, .020)):
    k = "top" + str(acik) + str(koyu)
    if k not in FORM or FORM[k].name not in bpy.data.objects: o = top_((0, 0, -50), 1., (0, 0, 0), acik, koyu); C.view_layer.update(); pisir(o); o.hide_render = True; FORM[k] = o; o["sabit"] = 1
    return kop(FORM[k], yer, don, r)
def bardak(x, y, z, tur=0, mal="beyaz"):
    if tur == 0: torna("cb", yumusak([(.0001, .004), (.022, .003), (.027, .008), (.030, .050), (.038, .088), (.036, .088), (.028, .050), (.024, .012), (.0001, .010)], 2), camsi("cbc%.2f%.2f" % (x, y), (1, 1, 1), 0., 1.45), (x, y, z + .006), n=36); torna("cs", [(.0001, .012), (.0235, .012), (.0275, .050), (.034, .074), (.0001, .074)], M("cay%.2f%.2f" % (x, y)).set(renk=(.42, .075, .010), gecir=.75, puruz=.05, ior=1.33), (x, y, z + .006), n=36); torna("ct", yumusak([(.0001, .002), (.040, .002), (.056, .010), (.058, .010), (.042, 0), (.0001, 0)], 2), MZ["beyaz"], (x, y, z), n=40)
    else: torna("kp", yumusak([(.0001, .003), (.036, .003), (.041, .010), (.042, .092), (.039, .092), (.037, .012), (.0001, .010)], 2), MZ[mal] if isinstance(mal, str) else mal, (x, y, z), n=44); boru("kk", [(x + .040, y, z + .075), (x + .068, y, z + .078), (x + .072, y, z + .045), (x + .060, y, z + .022), (x + .040, y, z + .022)], .0055, MZ[mal] if isinstance(mal, str) else mal, cöz=4)
def ekran(w, h, isikr=(.35, .55, .85), guc=1.6, ad="ek", dosya=None):
    """duvar takımında merkezi (0,0) olan parlak ekran"""
    kutu("ec", (w + .024, .030, h + .024), (0, .004, 0), MZ["siyah"], .006)
    if dosya: m = resim(ad, dosya, isik=guc); PAR.setdefault(ODA_AD[0], []).append((m, guc))
    else: m = parla(ad, isikr, guc)
    return dort("ey", [(-w / 2, -.0125, -h / 2), (w / 2, -.0125, -h / 2), (w / 2, -.0125, h / 2), (-w / 2, -.0125, h / 2)], m)
def paketler_():
    """mühürlü folyo paket: yastık gibi şişkin, iki ucu tırtıklı"""
    L = []
    for i in range(8):
        w, h, n, m = .066, .100, 18, 26; v, f, uv = [], [], []
        for s in (1, -1):
            for j in range(m + 1):
                for k in range(n + 1):
                    a, b = k / n * 2 - 1, j / m * 2 - 1; uc = max(0, (abs(b) - .86) / .14); e = (1 - abs(a) ** 3.4) * (1 - min(1, abs(b) / .88) ** 5); y = s * (.0085 * e ** .55 + .0004) if uc == 0 else s * .0006 + .0006 * math.sin(k * 3.14); v.append((a * w / 2 * (1 - .035 * e), y, b * h / 2)); uv.append(((a + 1) / 2 if s > 0 else 1 - (a + 1) / 2, (b + 1) / 2))
        N = (n + 1) * (m + 1)
        for s in (0, 1):
            for j in range(m):
                for k in range(n): a = s * N + j * (n + 1) + k; q = (a, a + 1, a + n + 2, a + n + 1); f.append(q[::-1] if s == 0 else q)
        o = nesne("pk%d" % i, v, f, folyo("fo%d" % i, f"{DK}/kart{i}.png"), True, uv=uv); o.modifiers.new("w", "WELD").merge_threshold = .0002; o.modifiers.new("s", "SUBSURF").render_levels = 1; o.hide_render = True; o.location = (0, 0, -50); o["sabit"] = 1; L.append(o)
    return L
def igne(u, z, renk): bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.0075, location=(u, -.022, z)); o = C.object; o.data.materials.append(renk); [setattr(p, "use_smooth", True) for p in o.data.polygons]
def not_(u, z, w, h, don, mal, tohum=1):
    """panoya iğnelenmiş, altı hafif kalkık kâğıt (duvar takımı)"""
    n = 8; v = [(a * w / 2, -.004 - .020 * (j / n) ** 2 - .0015 * math.sin(a * 2 + tohum), h / 2 - h * j / n) for j in range(n + 1) for a in (-1, 0, 1)]; f = [(3 * j + c, 3 * j + 3 + c, 3 * j + 4 + c, 3 * j + 1 + c) for j in range(n) for c in (0, 1)]; o = nesne("nt", v, f, mal); o.location = (u, -.006, z); o.rotation_euler = (0, don, 0); return o
