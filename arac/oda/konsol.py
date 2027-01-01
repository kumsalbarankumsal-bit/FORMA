"""OYUN ODASI · kulübün oyun odası. Köşeden bakılır: solda koltuktaki hocalar ve skor tabelası, sağ duvarda oynanan maçın ekranı.
   python konsol.py plaka <çıktı.exr> [en] [örnek] [klip] [an]              üç ışık katmanı tek dosyada (lamba, gok, ekran)
   python konsol.py dongu <oyna|gol|ara> <klasör> <ilk> <son> <adım> [en] [örnek]   hocaların kareleri
   python konsol.py derin <çıktı.exr> [en]                                  derinlik
   python konsol.py veri <konsol.json>                                      arayüzün tutunduğu yerler
İnsan, duruş ve çekim araçları salon.py'nindir; burada yalnız oda ve hareketler vardır. Düzen: x sağ, y ileri, z yukarı."""
import sys
import salon as SL
from salon import *
SL.GOZ, SL.EGIM, SL.LENS = (-1.90, -2.0, 1.42), -5.0, 22.; YAW = -37.
SL.KATMAN = KATMAN = ["lamba", "gok", "ekran"]; XD, YD, HT = 1.75, 2.35, 2.95      # sağ duvar, arka duvar, tavan
EKR = (-.85, 1.25, .80, 1.98)                                                     # sağ duvardaki ekran: y0 y1 z0 z1
KOLT = (-.55, 1.86)                                                                # üçlü koltuk
OTUR = {"samir": (-1.28, 1.84, .58), "viktor": (-.54, 1.86, .52), "lucia": (.20, 1.84, .50), "kwame": (-1.66, .62, 1.36)}; AYAK = {"ingrid": (.98, 1.93, .34)}
PADLI = {"samir": "petrol", "lucia": "amber", "kwame": "petrol"}
def kamera(en): SL_kamera(en); o = C.scene.camera; o.rotation_euler = (math.radians(90 + SL.EGIM), 0, math.radians(YAW)); o.data.dof.focus_distance = 3.7
SL_kamera = SL.kamera; SL.kamera = kamera
def kanepe(x, y, don, w, mal="konyak"):
    m = MZ[mal]
    with Yer((x, y, 0), don):
        kutu("kg", (w, .80, .20), (0, .02, .27), m, .045, par=5); [kutu("kk", (.17, .84, .40), (s * (w / 2 - .02), 0, .41), m, .070, par=6) for s in (-1, 1)]; kutu("ks", (w, .19, .60), (0, .37, .55), m, .080, (-.16, 0, 0), 6); n = 3; g = (w - .22) / n
        for i in range(n): u = (i - 1) * g; yastik("ko", (g - .012, .62, .16), (u, -.07, .45), m, .035); q = yastik("kyy", (g - .02, .46, .15), (u, .24, .71), m, .045); q.rotation_euler = (1.36, 0, 0)
        for a in (-1, 1): [silindir("ka", .020, .17, MZ["ceviz"], (a * (w / 2 - .12), b * .31, 0), n=20) for b in (-1, 1)]
def serity(x, y, z, boy, guc, renk, egim=0., yay=2.4):
    """y boyunca uzanan, aşağı bakan ince ışık"""
    l = alan("sy", (x, y, z), (x, y, z - 1), .03, boy, guc, renk); l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = .03, boy; l.rotation_euler = (0, egim, 0); l.data.spread = yay; l.visible_camera = False; isik(l); return grupla("lamba", l)
def pad_(ad, renk):
    """kendi tasarımımız olan oyun kolu: gövde, iki kulp, iki çubuk, düğmeler"""
    L = [kutu("pdg", (.108, .060, .026), (0, 0, 0), MZ["padg"], .012, par=5)]
    for s in (-1, 1): L += [boru("pdk", [(s * .044, .002, .0), (s * .060, .034, -.008), (s * .068, .070, -.024)], .0165, MZ["padg"], cöz=6), silindir("pdc", .0085, .012, MZ["siyah"], (s * .020, .014, .010), n=20), silindir("pdt", .0115, .005, MZ["siyah"], (s * .020, .014, .021), n=24)]
    for i in range(4): a = i * pi / 2; L.append(silindir("pdd", .0042, .006, MZ["pd%d" % i], (.040 + .0098 * K(a), -.006 + .0098 * S(a), .011), n=14))
    L += [kutu("pdy", (.022, .0072, .005), (-.040, -.006, .013), MZ["siyah"], .001), kutu("pdy", (.0072, .022, .005), (-.040, -.006, .013), MZ["siyah"], .001)]; l = kutu("pdi" + ad, (.034, .010, .003), (0, -.014, .0135), parla("padi" + ad, renk, 2.2, "lamba"), .001); L.append(l); b = bos("pad" + ad, (0, 0, 0)); C.view_layer.update()
    for o in L: o.parent = b
    return b
def oda():
    Z = malzemeler(); ODA_AD[0] = "lamba"; PT = (.030, .36, .36); AM = (1., .52, .14)
    Z["sivak"] = siva("sivak", (.034, .060, .062)); Z["tabela"] = boya("tabela", (.0065, .0070, .0085), .55, .10, 90); Z["mese2"] = tahta("mese2", (.050, .028, .014), (.140, .082, .042), (.225, .145, .080), .30); Z["pirinc"] = metal("pirinc", (.68, .45, .19), .19, .2, .07, 70); Z["hali"] = hali_("hali", (.020, .046, .044)); Z["halik"] = hali_("halik", (.24, .15, .050)); Z["padg"] = boya("padg", (.50, .51, .52), .42, .05, 40); Z["ekrc"] = boya("ekrc", (.004, .0042, .005), .16, .03, 60)
    for i, r in enumerate(((.02, .38, .34), (.80, .30, .05), (.62, .08, .10), (.70, .68, .60))): Z["pd%d" % i] = boya("pd%d" % i, r, .35, .05, 20)
    X0, Y0_ = -3.6, -3.4; kutu("zemin", (XD - X0, YD - Y0_, .04), ((X0 + XD) / 2, (Y0_ + YD) / 2, -.02), Z["balikk"], 0); kutu("tavan", (XD - X0, YD - Y0_, .04), ((X0 + XD) / 2, (Y0_ + YD) / 2, HT + .02), siva("tavanm", (.20, .19, .17)), 0); kutu("arka", (XD - X0, .1, HT), ((X0 + XD) / 2, YD + .05, HT / 2), Z["sivak"], 0); kutu("sag", (.1, YD - Y0_, HT), (XD + .05, (Y0_ + YD) / 2, HT / 2), Z["sivak"], 0); kutu("sol", (.1, YD - Y0_, HT), (X0 - .05, (Y0_ + YD) / 2, HT / 2), Z["sivak"], 0); kutu("on", (XD - X0, .1, HT), ((X0 + XD) / 2, Y0_ - .05, HT / 2), Z["sivak"], 0)
    # arka duvar: ahşap çıta; üstte ve altta ışık yuvası
    n = int((XD - X0) / .062); kutular("cta", [((X0 + .03 + i * .062, YD - .017, 1.36), (.030, .034, 2.52), (.5, .5, .5), (0, 0, 0), random.Random(i).random()) for i in range(n)], Z["mese2"], .003)
    kutu("spr", (XD - X0, .03, .12), ((X0 + XD) / 2, YD - .02, .06), Z["ceviz"], .003); kutu("spr", (.03, YD - Y0_, .12), (XD - .02, (Y0_ + YD) / 2, .06), Z["ceviz"], .003); kutu("yuva", (XD - X0, .14, .16), ((X0 + XD) / 2, YD - .07, HT - .08), Z["ceviz"], .006); kutu("yuva", (.14, YD - Y0_, .16), (XD - .07, (Y0_ + YD) / 2, HT - .08), Z["ceviz"], .006)
    grupla("lamba", lamba((-.9, YD - .11, HT - .175), (-.9, YD - .03, 0), 4.9, .03, 34, kelvin(2600), 2.6)); grupla("lamba", kutu("ser", (4.9, .012, .008), (-.9, YD - .125, HT - .163), parla("ser0", kelvin(2600), 7.), 0)); serity(XD - .11, .2, HT - .175, 4.2, 20, kelvin(2600), -.03, 2.6); grupla("lamba", kutu("ser", (.012, 4.2, .008), (XD - .125, .2, HT - .163), parla("ser1", kelvin(2600), 7.), 0))
    # sağ duvardaki ekran: yüzü siyah cam, görüntüsü uygulamadan canlı gelir; odaya vurduğu ışık ayrı katman
    y0, y1, z0, z1 = EKR; yc, zc, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0; kutu("ekk", (.050, w + .05, h + .05), (XD - .030, yc, zc), Z["siyah"], .010); dort("eky", [(XD - .0565, y1, z0), (XD - .0565, y0, z0), (XD - .0565, y0, z1), (XD - .0565, y1, z1)], Z["ekrc"]); yuzey("ekran", [(XD - .0565, y1, z1), (XD - .0565, y0, z1), (XD - .0565, y0, z0), (XD - .0565, y1, z0)]);
    # ekranın arkasından duvara vuran ışık
    for i in range(8): u = (i + .5) / 8; nl = lamba((XD - .045, y0 + w * u, z1 + .035), (XD - .005, y0 + w * u, z1 + .5), .24, .02, .75, (.10, .78, .76), 2.6); grupla("lamba", nl)
    for i in range(5):
        for yy, q in ((y0 - .035, -1), (y1 + .035, 1)): nl = lamba((XD - .045, yy, z0 + h * (i + .5) / 5), (XD - .005, yy + q * .5, z0 + h * (i + .5) / 5), .22, .02, .6, (.10, .78, .76), 2.6); grupla("lamba", nl)
    l = alan("ekisik", (XD - .062, yc, zc), (0, yc, zc), w, h, 46, (1, 1, 1)); l.visible_camera = False; isik(l); grupla("ekran", l)
    # ekranın altındaki dolap: konsollar, kol yuvası, kitaplar
    kutu("dlb", (.42, 2.9, .34), (XD - .23, .10, .27), Z["ceviz"], .008); kutu("dlu", (.45, 2.96, .028), (XD - .235, .10, .454), Z["mese2"], .005); [kutu("dlk", (.012, .94, .29), (XD - .446, .10 + (i - 1) * .962, .27), Z["ceviz"], .004) for i in range(3)]; [silindir("dlt", .006, .16, Z["pirinc"], (XD - .458, .10 + (i - 1) * .962 - .08, .37), (-pi / 2, 0, 0), n=14) for i in range(3)]; grupla("lamba", kutu("dli", (.012, 2.7, .008), (XD - .40, .10, .085), parla("dli", PT, 5.), 0)); serity(XD - .42, .10, .09, 2.7, 3.4, (.10, .80, .78), .5)
    for yy, a, b, c in ((.95, .28, .30, .062), (-.35, .17, .32, .085)): kutu("kns", (a, b, c), (XD - .22, yy, .470 + c / 2), Z["siyah" if yy > 0 else "beyaz"], .012, par=5); grupla("lamba", kutu("knl", (.004, .05, .004), (XD - .22 - a / 2 - .001, yy - .06, .470 + c * .6), parla("knl%.1f" % yy, AM if yy > 0 else PT, 7.), 0))
    yigin_kitap(XD - .20, .36, .468, 4, 9, .23, .16); topg((XD - .22, -.86, .468 + .095), .095)
    # raf: kupalar, top, saksı
    for i, z in enumerate((1.22, 1.62, 2.02)): kutu("rf", (.86, .22, .028), (1.16, YD - .145, z), Z["ceviz"], .004); grupla("lamba", kutu("rfl", (.80, .008, .006), (1.16, YD - .05, z - .018), parla("rfl%d" % i, kelvin(2700), 5.), 0)); grupla("lamba", lamba((1.16, YD - .07, z - .02), (1.16, YD - .10, z - .4), .78, .02, 1.7, kelvin(2700), 2.4))
    kupa_(.92, YD - .15, 1.234, .27); kupa_(1.20, YD - .15, 1.234, .22, "gumus"); kupa_(1.43, YD - .15, 1.234, .17, "bronz", False); topg((1.42, YD - .15, 1.634 + .095), .095, (.3, .2, 1.)); kitaplar(.80, 1.20, YD - .15, 1.634, .25, 5, .95, .16); bitki(1.40, YD - .15, 2.034, .55, 1, "comlek", 8); yigin_kitap(.96, YD - .15, 2.034, 3, 4, .20, .15)
    tabela_(); kanepe(KOLT[0], KOLT[1] + .02, 0., 2.55, "konyak"); koltuk(-1.68, .60, 1.28, "yesild"); yerlamba(-2.72, 1.72, 1.66, "pirinc", 24.); bitki(1.34, 1.72, 0, 1.45, 0, "sir", 12)
    with Yer((-.48, .62, 0), .06): kutu("hl", (2.9, 2.05, .012), (0, .05, .006), Z["hali"], .004); [kutu("hlk", (2.66, .035, .0125), (0, .05 + s * .90, .0068), Z["halik"], 0) for s in (-1, 1)]; [kutu("hlk", (.035, 1.83, .0125), (s * 1.33, .05, .0068), Z["halik"], 0) for s in (-1, 1)]
    # sehpa: benim kolum, çay, çerez
    with Yer((-.22, .58, 0), .05):
        kutu("sht", (1.16, .58, .036), (0, 0, .408), Z["mese2"], .010); kutu("sha", (1.02, .46, .020), (0, 0, .17), Z["ceviz"], .006); [boru("shy", [(a * .50, b * .22, 0), (a * .50, b * .22, .392)], .014, Z["siyah"]) for a in (-1, 1) for b in (-1, 1)]; yigin_kitap(.20, .02, .18, 3, 31, .26, .19)
        bardak(.36, -.13, .427, 0); bardak(-.05, .16, .427, 0); torna("cnk", yumusak([(.0001, 0), (.045, 0), (.085, .035), (.095, .060), (.091, .060), (.080, .036), (.040, .010), (.0001, .008)], 3), Z["sir"], (.14, .10, .427), n=48); r = random.Random(4); [torna("crz", yumusak([(.0001, -.008), (.008, -.004), (.009, .004), (.0001, .010)], 2), MZ["mese"], (.14 + .060 * r.random() * K(a), .10 + .060 * r.random() * S(a), .466 + .006 * r.random()), (r.random() * 3, r.random() * 3, 0), n=12) for a in np.linspace(0, 6.1, 26)]
    b = pad_("ben", kelvin(6500)); b.location = (-.52, .44, .445); b.rotation_euler = (0, 0, -.55)
    l = alan("gokon", (-3.3, -.9, 1.75), (.6, 1.3, .8), 2.2, 1.9, 120, (1, 1, 1)); l.visible_camera = False; grupla("gok", l); w_ = bpy.data.worlds.new("d"); C.scene.world = w_; w_.use_nodes = True; w_.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w_.node_tree.nodes["Background"].inputs[1].default_value = .0; GRUP["__dunya"] = "gok"
    grupla("lamba", lamba((-.9, .2, HT - .06), (-.9, .5, 0), 1.6, 1.2, 26, kelvin(2850))); l = lamba((-2.0, -1.9, 2.45), (-.9, 1.3, 1.0), 1.3, 1.0, 17, kelvin(2900)); l.visible_glossy = False; grupla("lamba", l)
def tabela_(w=2.20, h=.66, x=-.55, z=2.16):
    y = YD - .10; kutu("tbk", (w + .12, .10, h + .12), (x, y, z), MZ["ceviz"], .014); kutu("tby", (w, .03, h), (x, y - .045, z), MZ["tabela"], .004); [kutu("tbp", (w + .02, .012, .012), (x, y - .060, z + s * (h / 2 + .005)), MZ["pirinc"], .002) for s in (-1, 1)]; [kutu("tbp", (.012, .012, h + .02), (x + s * (w / 2 + .005), y - .060, z), MZ["pirinc"], .002) for s in (-1, 1)]
    yuzey("skor", [(x - w / 2 + .02, y - .0605, z + h / 2 - .02), (x + w / 2 - .02, y - .0605, z + h / 2 - .02), (x + w / 2 - .02, y - .0605, z - h / 2 + .02), (x - w / 2 + .02, y - .0605, z - h / 2 + .02)])
KISI["ingrid"] = {**KISI["ingrid"], "kiyafet": (("male_casualsuit01", (.50, .15, .13), 1.3, 1.),)}
# ══ DURUŞLAR ══ sağ el verilir, sol el aynasıdır
def ayna(e): (x, y, z), (a, b, c), (d_, f, g), (p, q, r), el = e; return ((-x, y, z), (-a, b, c), (-d_, f, g), (-p, q, r), el)
def iki(e): return {"R": e, "L": ayna(e)}
ELP = {0: (38, 50, 28), 1: (6, 16, 14), 2: (26, 40, 24)}; PADE = ((-.126, -.395, .765), (.24, -.92, .30), (.55, .28, .79), (-.80, .25, -.55), ELP); DIZ = ((-.15, -.40, .655), (.10, -.98, -.10), (.75, .05, .65), (-.8, .3, -.5), EL["yatik"])
def O(**k): r = dict(kz=.575, kegil=-.02, egil=.24, bas=(.04, 0, 0), kapak=.10, goz=(.02, 0), ayak={"L": (.15, -.46, .09), "R": (-.15, -.40, .09)}); r.update(k); return r
SAMIR = O(egil=.44, bas=(-.22, .42, .05), eller=iki(PADE)); VIKTOR = O(egil=.50, bas=(-.34, .46, .0), kapak=.16, ayak={"L": (.19, -.34, .09), "R": (-.19, -.36, .09)}, eller=iki(((-.032, -.47, .700), (.52, -.82, .16), (.45, .35, .82), (-.85, .25, -.45), EL["tut"]))); LUCIA = O(kegil=-.10, egil=.06, bas=(.0, .40, -.04), ayak={"L": (.10, -.50, .09), "R": (-.11, -.55, .09)}, eller=iki(((-.126, -.350, .785), *PADE[1:]))); KWAME = O(kegil=-.06, egil=.16, bas=(-.08, .16, .0), eller=iki(((-.126, -.375, .775), *PADE[1:])), ayak={"L": (.17, -.44, .09), "R": (-.16, -.50, .09)})
INGRID = D(bas=(.02, .42, 0), goz=(.02, .1), eller={"R": ((-.10, -.26, 1.06), (.72, -.40, .30), (-.1, .3, .95), (-.7, .2, -.7), EL["tut"]), "L": FINCAN(1, 1.13)})
YUK = lambda z, x=.25: ((-x, -.10, z), (.06, .02, 1.), (.90, -.30, .05), (-.75, .45, .2), EL["yumruk"])
SEVIN = O(kegil=-.04, egil=.02, bas=(-.20, .34, .04), kapak=.34, eller=iki(YUK(1.60))); SEVINV = O(egil=.12, bas=(-.08, .30, 0), kapak=.30, eller={"R": YUK(1.50, .27), "L": ayna(DIZ)}); UZUL = O(kegil=-.14, egil=-.10, bas=(-.34, .10, -.06), kapak=.80, ayak=LUCIA["ayak"], eller=iki(((-.126, -.335, .725), *PADE[1:]))); KSEV = O(kegil=-.04, egil=.06, bas=(-.10, .36, 0), kapak=.28, eller={"R": ((-.10, -.36, .775), *PADE[1:]), "L": ayna(YUK(1.48, .24))}); ISEV = D(bas=(-.06, .36, 0), eller={"R": ((-.24, -.10, 1.86), (.05, .02, 1.), (.9, -.3, 0), (-.7, .5, .1), EL["yumruk"]), "L": FINCAN(1, 1.13)})
def sal(p, t, no, pay=1.):
    """oyunun içindeki gövde: topla birlikte yana yatar, öne sokulur"""
    w = 2 * pi * t / 8; r = dict(p); b = p["bas"]; r["egil"] = p["egil"] + pay * (.030 * S(w + no) + .016 * S(3 * w + no * 2)); r["bas"] = (b[0] + pay * .025 * S(2 * w + no), b[1] + pay * .05 * S(w + 1.3 * no), b[2] + pay * .055 * S(2 * w + 1.9 * no)); return r
def basla_(p, t, no, pay=1.):
    """başparmaklar çubukta ve düğmelerde, kol elde oynar"""
    w = 2 * pi * t / 8; r = dict(p); e = {}
    for q, f in (("R", 0.), ("L", 1.7)): (x, y, z), a, b, c, el = p["eller"][q]; el = dict(el); k = pay * S(7 * w + no + f); m = pay * S(5 * w + 2 * no + f); el[1] = tuple(v + 9 * k * (j > 0) for j, v in enumerate(el.get(1, (6, 16, 14)))); el[2] = tuple(v + 7 * max(0, m) for v in el.get(2, el[0])); e[q] = ((x + pay * .004 * S(3 * w + no), y + pay * .005 * S(2 * w + no), z + pay * .006 * S(4 * w + no)), a, b, c, el)
    r["eller"] = e; return r
def poz(ad, klip, t):
    w = 2 * pi * t / 8; no = {"samir": 1, "viktor": 2, "lucia": 3, "kwame": 4, "ingrid": 5}[ad]; P0 = {"samir": SAMIR, "viktor": VIKTOR, "lucia": LUCIA, "kwame": KWAME, "ingrid": INGRID}[ad]
    if klip == "ara":
        if ad == "samir": p = ara(O(kegil=-.05, egil=-.06, bas=(-.06, -.30, 0), eller=GER["eller"]), O(kegil=-.08, egil=-.16, bas=(-.22, -.24, .05), kapak=.7, eller=GER["eller"]), .5 - .5 * K(w))
        elif ad == "viktor": p = O(egil=.20, don=.10, bas=(.0, .46 + .06 * S(w), .03), kapak=.08, eller={"R": ((-.15 + .03 * S(w), -.42, 1.00 + .05 * S(2 * w)), (.25, -.88, .36), (.6, .25, .75), (-.7, .2, -.7), EL["yumusak"]), "L": ayna(DIZ)})
        elif ad == "lucia": ic = yum((t - 1.) / 1.4) * (1 - yum((t - 4.2) / 1.5)); p = ara(O(kegil=-.06, egil=.08, bas=(.02, -.36, .03), eller={"R": ((-.14, -.37, .86), (.60, -.72, .30), (.1, .3, .95), (-.7, .1, -.7), EL["tut"]), "L": ayna(DIZ)}), O(kegil=-.06, egil=.02, bas=(-.06, -.20, .03), kapak=.34, eller={"R": ((-.085, -.235, 1.155), (.72, -.38, .50), (.20, .30, .93), (-.62, -.10, -.75), EL["tut"]), "L": ayna(DIZ)}), ic)
        elif ad == "kwame": p = O(kegil=-.10, egil=-.02, bas=(-.02 + .10 * max(0, S(2 * w)) * (t < 4), -.86 + .05 * S(w), .03), kapak=.06, goz=(0, -.28), eller=iki(DIZ), ayak=KWAME["ayak"])
        else: p = D(bas=(.04, -.18 + .10 * S(w), 0), eller={"R": KOLASAGI(-1), "L": FINCAN(1, 1.16 + .03 * S(w))})
        return kipir(p, t, 20 + no)
    if klip == "gol" and ad in ("samir", "viktor", "lucia", "kwame", "ingrid"):
        G, a, b = {"samir": (SEVIN, 1.15, 4.4), "viktor": (SEVINV, 1.35, 3.9), "lucia": (UZUL, 1.45, 5.0), "kwame": (KSEV, 1.25, 3.9), "ingrid": (ISEV, 1.45, 3.7)}[ad]; f = .10 * S(5 * pi * max(0, min(1, (t - a - .5) / 1.6))) if a + .5 < t < a + 2.1 and ad != "lucia" else 0.; g = dict(G); g["egil"] = G["egil"] + f * .5; P0 = dict(P0)
        for q in (g, P0):
            if q["kz"] is None: q["kz"] = KUR[ad].ayakta - .006
        k = yum((t - a) / .55) * (1 - yum((t - b) / 1.7)); p = ara(sal(P0, t, no), g, k); p = basla_(p, t, no, 1 - k) if ad in PADLI else p; return kipir(p, t, no)
    p = sal(P0, t, no, 1. if ad in PADLI else .6); return kipir(basla_(p, t, no) if ad in PADLI else p, t, no)
def hoca_kur(mod):
    L = {**OTUR, **AYAK}
    for ad, (x, y, a) in L.items():
        k = I.Insan(ad, **KISI[ad]); KUR[ad] = k; k.bas_esya = []; k.el_esya = []; k.yer(x, y, 0, a); k.ayakta = k.H["root"][2]
        if ad in PADLI: k.pad = pad_(ad, (.05, .85, .80) if PADLI[ad] == "petrol" else (1., .50, .10))
        if ad == "ingrid" or (ad == "lucia" and mod == "ara"): bardak(0, 0, 0, 1, "sir" if ad == "ingrid" else "beyaz"); k.fincan = [o for o in C.scene.collection.objects if o.name.startswith(("kp", "kk")) and not o.name.startswith("kk_")][-2:]
def kare(klip, t):
    for ad, k in KUR.items():
        p = poz(ad, klip, t)
        if p.get("kz") is None: p = dict(p); p["kz"] = k.ayakta - .006
        k.poz(p); g = k.M[1]; yaw = math.atan2(g[1, 0], g[0, 0])
        if hasattr(k, "pad"):
            if klip == "ara": L = {"samir": (.02, -.30, .665), "lucia": (.22, -.24, .655), "kwame": (-.02, -.31, .665)}[ad]; k.pad.location = k.dunya(np.array(L)); k.pad.rotation_euler = (.12, 0, yaw + .3)
            else:
                r, l = k.ucu(1, "R"), k.ucu(1, "L"); ay = np.linalg.norm(r - l); u = yum((ay - .14) / .16); a = (r + l) / 2 * (1 - u) + (r + np.array([.035, 0, 0])) * u if ad != "kwame" else (r + l) / 2 * (1 - u) + (r + np.array([.03, 0, 0])) * u; k.pad.location = k.dunya(a + np.array([0, .012, -.024])); k.pad.rotation_euler = (-.42 * (1 - u) - 1.3 * u * (ad != "kwame"), 0, yaw)
        if hasattr(k, "fincan"):
            q = "L" if ad == "ingrid" else "R"; a = (k.ucu(1, q) + k.nokta(f"finger3-2.{q}", k.H[f"finger3-2.{q}"])) / 2; e = k.dunya(a)
            for o in k.fincan: o.location = (e[0], e[1], e[2] - .055)
    C.view_layer.update()
SL.oda, SL.hoca_kur, SL.yuz_isigi, SL.benim_masam, SL.kare = oda, hoca_kur, lambda: None, lambda mod: None, kare; KUR = SL.KUR
def parcalar(k): return [o for o, *_ in k.par] + [o for o, _ in k.bas_esya] + (list(k.pad.children) if hasattr(k, "pad") else []) + list(getattr(k, "fincan", []))
def kutusu(klip, pay=22):
    s, c = C.scene, C.scene.camera; w, h = s.render.resolution_x, s.render.resolution_y; X, Y = [], []
    for t in range(0, SN * 2 + 1):
        kare(klip, min(SN - .01, t / 2))
        for k in KUR.values():
            for o in [q for q in parcalar(k) if hasattr(q.data, "vertices")]:
                n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", co); m = o.matrix_world
                for v in co.reshape(-1, 3)[::max(1, n // 50)]:
                    p = W2C(s, c, m @ Vector(v))
                    if p.z > .1: X.append(p.x * w); Y.append((1 - p.y) * h)
    return [int(max(0, min(X) - pay) // 8 * 8), int(max(0, min(Y) - pay) // 8 * 8), int(min(w, math.ceil((max(X) + pay) / 8) * 8)), int(min(h, math.ceil((max(Y) + pay) / 8) * 8))]
KIRP = (0, 0, 1920, 1080)
try: KIRP = tuple(json.load(open(os.environ.get("KONSOL_JSON", "/home/user/wt/v86/oda/konsol.json")))["kirp"])
except Exception: pass
if __name__ == "__main__":
    A = sys.argv[1:]
    if A[0] == "plaka":
        en = int(A[2]) if len(A) > 2 else 1280; orn = int(A[3]) if len(A) > 3 else 40; klip = A[4] if len(A) > 4 else "oyna"; an = float(A[5]) if len(A) > 5 else 0.; SL.kur(klip, en, orn); kare(klip, an); t = time.time(); f = SL.dugum(KATMAN)
        if os.environ.get("KUTU"): x0, y0, x1, y1 = map(float, os.environ["KUTU"].split(",")); r = C.scene.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
        SL.ciz(f, A[1]); print("çizildi", round(time.time() - t, 1), "sn", flush=True)
    elif A[0] == "dongu":
        klip, kl, a, b, ad = A[1], A[2], int(A[3]), int(A[4]), int(A[5]); en = int(A[6]) if len(A) > 6 else 1920; orn = int(A[7]) if len(A) > 7 else 8; os.makedirs(kl, exist_ok=True); SL.kur(klip, en, orn); r = C.scene.render; x0, y0, x1, y1 = [(q + e) / m for q, e, m in zip(KIRP, (.01, -.01, .01, -.01), (1920, 1080, 1920, 1080))]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0; f = SL.dugum(KATMAN)
        for i in range(a, b, ad):
            y = f"{kl}/{klip}-{i:03d}.exr"
            if os.path.exists(y) and os.path.getsize(y) > 1000: continue
            t = time.time(); kare(klip, i / FPS); SL.ciz(f, y); print(klip, i, round(time.time() - t, 1), flush=True)
    elif A[0] == "derin":
        SL.kur("oyna", int(A[2]) if len(A) > 2 else 1280, 1); kare("oyna", 0.); s = C.scene; s.camera.data.dof.use_dof = False; s.view_layers[0].use_pass_z = True; f = SL.dugum(["lamba"]); t = s.compositing_node_group; rl = next(n for n in t.nodes if n.bl_idname == "CompositorNodeRLayers"); f.file_output_items.new("FLOAT", "z"); t.links.new(rl.outputs["Depth"], f.inputs[2]); SL.ciz(f, A[1])
    elif A[0] == "veri":
        SL.kur("oyna", 1920, 8); s, c = C.scene, C.scene.camera; nk = lambda p: [round(q, 5) for q in (lambda r: (r.x, 1 - r.y))(W2C(s, c, Vector(p)))]; B = [kutusu(k) for k in ("oyna", "gol")]; kare("oyna", 0.); ayk = nk((-.96, YD - .11, 2.1)); Y = {a: [nk(p[i:i + 3]) for i in range(0, 12, 3)] for a, p in YUZEY["lamba"].items()}; bas = {a: nk(k.dunya(k.T["head"] + np.array([0, 0, .24]))) for a, k in KUR.items()}
        SL.kur("ara", 1920, 8); B.append(kutusu("ara")); D_ = dict(yuzey=Y, bas=bas, kirp=[min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)], fps=FPS, sn=SN, tab=ayk); json.dump(D_, open(A[1], "w"), separators=(",", ":")); print(json.dumps(D_))
