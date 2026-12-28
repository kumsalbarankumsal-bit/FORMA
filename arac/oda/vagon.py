"""GECE TRENİ · kompartımanın içi. python vagon.py <iş> <çıktı.exr|json> [en] [örnek]
   iş: gun (pencereden giren gök ışığı) · lamba (masa lambası, aplik) · gec0-2 (yanından geçilen direk ışığı: sol, orta, sağ) · maske (B 1/uzaklık) · veri (json) · hepsi (bakmak için)
   Pencerenin camı saydam bırakılır; manzarayı uygulama canlı çizer (src/dunya/sahne/tren.js)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import mekan as MK
from mekan import goz, nk, yastik, kutu, dik
G = {"gun": [], "lamba": [], "gec0": [], "gec1": [], "gec2": []}; PAR = {k: [] for k in G}
def isik(g, *o): G[g] += list(o); return o[0]
def parla(ad, renk, guc, g): m = isiyan(ad, renk, guc); PAR[g].append((m, guc)); return m
WX, WZ0, WZ1, WY, RK = .80, .93, 1.86, .44, .085   # pencere: yarı en, alt, üst, düzlem, köşe
def yuvarlak(hx, z0, z1, r, n=10):
    p = []
    for cx, cz, a0 in ((hx - r, z1 - r, 0), (-hx + r, z1 - r, 90), (-hx + r, z0 + r, 180), (hx - r, z0 + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); p.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return p
def delikli(ad, hx, z0, z1, r, X, Z0, Z1, y, kal, mal):
    """ortası yuvarlak köşeli açık levha"""
    ic = yuvarlak(hx, z0, z1, r); cx, cz = 0, (z0 + z1) / 2; dis = []
    for x, z in ic:
        dx, dz = x - cx, z - cz; k = min((X / abs(dx)) if abs(dx) > 1e-6 else 1e9, ((Z1 - cz) / dz if dz > 0 else (Z0 - cz) / dz) if abs(dz) > 1e-6 else 1e9); dis.append((cx + dx * k, cz + dz * k))
    n = len(ic); kose = [(X, Z1), (-X, Z1), (-X, Z0), (X, Z0)]; v = [(x, y, z) for x, z in ic] + [(x, y, z) for x, z in dis]; f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):  # köşe üçgenleri
        pass
    # köşeleri kapat: dış noktalar köşeyi atladığı yerde üçgen
    for i in range(n):
        a, b = dis[i], dis[(i + 1) % n]
        if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:
            q = min(kose, key=lambda c: (c[0] - (a[0] + b[0]) / 2) ** 2 + (c[1] - (a[1] + b[1]) / 2) ** 2); v.append((q[0], y, q[1])); f.append((n + i, n + (i + 1) % n, len(v) - 1))
    o = nesne(ad, v, f, mal, False); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = kal; s.offset = 0; return o
def halka(ad, hx, z0, z1, r, y, kal, mal, n=10):
    o = boru(ad, [(x, y, z) for x, z in yuvarlak(hx, z0, z1, r, n)], kal, mal, True, 5); o.data.splines[0].order_u = 2; return o
def perde(ad, yon, mal, x0, z0, z1, bag_z, tohum):
    """toplanmış kadife perde: üstte geniş, bağda dar, altta yeniden açılır"""
    q = random.Random(tohum); fz = [q.uniform(0, 6.28) for _ in range(5)]; v, f, uv = [], [], []; n, m = 150, 90
    for j in range(m + 1):
        t = j / m; z = z1 + (z0 - z1) * t; b = math.exp(-((z - bag_z) / .17) ** 2); alt = max(0, (bag_z - z) / (bag_z - z0)); en = .30 - .185 * b - .06 * alt * (1 - b) + .03 * (1 - t); ic = x0 - .115 * (1 - t) ** 1.4 * (1 - b) + .055 * b
        for i in range(n + 1):
            u = i / n; kiv = .030 * (1 - .45 * b); d = kiv * math.sin(u * 2 * math.pi * 6.5 + fz[0] + .5 * math.sin(t * 3 + fz[1])) + .010 * math.sin(u * 2 * math.pi * 14 + fz[2] + t * 2.2) + .012 * b * math.cos(u * 6.28 * 3)
            v.append((yon * (ic + en * u), WY - .085 + d - .028 * b, z + .006 * math.sin(u * 40 + fz[3]) * (t > .985))); uv.append((u * 3, t * 5))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1))
    o = nesne(ad, v, f, mal, uv=uv); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .004; return o
def kapitone(ad, y0, y1, z0, z1, x, yon, mal, dug):
    """düğmeli deri sırtlık: baklava dikişli, yumuşak"""
    ny, nz = 5, 5; N, K = 230, 150; v, f = [], []; gy, gz = (y1 - y0) / ny, (z1 - z0) / nz
    def bom(y, z):
        a, b = (y - y0) / gy, (z - z0) / gz; u, w = a + b * 1., a - b * 1.; fu, fw = abs(u - round(u)), abs(w - round(w)); e = min(fu, fw); return .036 * (1 - math.exp(-(e / .13) ** 1.15))
    for j in range(K + 1):
        for i in range(N + 1):
            y, z = y0 + (y1 - y0) * i / N, z0 + (z1 - z0) * j / K; ken = min(i / N, 1 - i / N, j / K, 1 - j / K); k = 1 - math.exp(-ken * 26); v.append((x - yon * (bom(y, z) * k + .030 * k), y, z))
    for j in range(K):
        for i in range(N): a = j * (N + 1) + i; q = (a, a + 1, a + N + 2, a + N + 1); f.append(q if yon > 0 else q[::-1])
    nesne(ad, v, f, mal)
    for i in range(-ny, 2 * ny):
        for j in range(0, nz * 2 + 1):
            u, w = i, i - j; a, b = (u + w) / 2, (u - w) / 2; y, z = y0 + a * gy, z0 + b * gz
            if y0 + .02 < y < y1 - .02 and z0 + .02 < z < z1 - .02: o = torna("%sd%d_%d" % (ad, i, j), [(.0001, .010), (.006, .009), (.0095, .005), (.0105, 0)], dug, (x - yon * .030, y, z), (0, -yon * math.pi / 2, 0), 18)
def kur():
    S = MK.sahne()
    ceviz = ahsap("ceviz", (.018, .0085, .0042), (.070, .034, .016), (.150, .082, .040), tahta=9.); kok = M("kok"); g = kok.gur(kok.kor((1, 1, 1)), 3.2, 9, .66, 2.4); g2 = kok.gur(kok.kor((2, 2, 7)), 6., 8, .7, 3.4); kok = kok.set(renk=kok.kar(.6, kok.ramp(g, (.28, (.028, .012, .005)), (.50, (.115, .052, .022)), (.72, (.215, .112, .050))), kok.ramp(g2, (.3, .55), (.62, 1.25)), "MULTIPLY"), puruz=.22, vernik=.7, vpuruz=.07, yansi=.5); koyu = ahsap("koyu", (.009, .0048, .003), (.030, .016, .009), (.060, .034, .019), tahta=9.); pirinc = metal("pirinc", (.72, .47, .18), .20, .5, .20, 70); pirincm = metal("pirincm", (.60, .40, .17), .34, .5, .22, 60); celik = metal("celik", (.56, .57, .58), .2, .8, .2, 90); krem = boya("krem", (.52, .47, .37), .5, .12, 50, .05, (.30, .26, .2)); siyah = boya("siyah", (.010, .010, .011), .4, .1, 100); deriK = deri("derik", (.105, .036, .014), .40); deriS = deri("deris", (.090, .030, .012), .42)
    m = M("kadife"); w = m.gur(m.kor((1, 1, 1)), 60, 5, .6); w2 = m.gur(m.kor((1, 1, 1)), 6, 5, .6); kadife = m.set(renk=m.kar(.5, (.010, .062, .058), m.ramp(w2, (.3, .5), (.7, 1.3)), "MULTIPLY"), puruz=.9, kadife=1., normal=m.kab(w, .25, .001), yansi=.18)
    m = M("hali"); w = m.gur(m.kor((1, 1, 1)), 240, 4, .7); hali = m.set(renk=(.050, .012, .013), puruz=.95, kadife=.5, normal=m.kab(w, .6, .002), yansi=.1)
    # ── kabuk ──
    kutu("zemin", (2.4, 3.6, .06), (0, -1.1, -.03), hali, 0); kutu("tavan", (2.4, 3.6, .06), (0, -1.1, 2.33), krem, 0); kutu("arkad", (2.4, .06, 2.5), (0, -2.75, 1.15), ceviz, 0)
    for s in (-1, 1):
        kutu("yan%d" % s, (.05, 3.6, 2.5), (s * 1.10, -1.1, 1.15), ceviz, 0)
        # yan duvarda kök kaplama panolar, ince pirinç çizgiler
        for k, (y0, y1) in enumerate(((-1.05, -.42), (-.36, .30))):
            kutu("pano%d%d" % (s, k), (.010, y1 - y0, .50), (s * 1.071, (y0 + y1) / 2, 1.70), kok, .004)
            for a, b, c, d in ((y0, y1, 1.45, 1.45), (y0, y1, 1.95, 1.95)): kutu("cz%d%d%.2f" % (s, k, c), (.006, b - a, .0045), (s * 1.066, (a + b) / 2, c), pirinc, .001)
            for a in (y0, y1): kutu("cd%d%d%.2f" % (s, k, a), (.006, .0045, .50), (s * 1.066, a, 1.70), pirinc, .001)
    # ── pencere duvarı ──
    delikli("duvar", WX + .055, WZ0 - .055, WZ1 + .055, RK + .05, 1.12, -.02, 2.34, WY + .010, .030, ceviz); delikli("cerceve", WX, WZ0, WZ1, RK, WX + .062, WZ0 - .062, WZ1 + .062, WY - .012, .030, kok); halka("ph1", WX + .002, WZ0 - .002, WZ1 + .002, RK, WY - .028, .0065, pirinc); halka("ph2", WX + .060, WZ0 - .060, WZ1 + .060, RK + .050, WY - .026, .0045, pirinc)
    delikli("disoyuk", WX - .012, WZ0 + .012, WZ1 - .012, RK, 1.12, -.02, 2.34, WY + .085, .060, siyah)   # dış kasa
    for k, (z0, z1) in enumerate(((-.02, .62), (2.18, 2.34))): kutu("dolgu%d" % k, (2.24, .030, z1 - z0), (0, WY + .012, (z0 + z1) / 2), ceviz, 0); kutu("doldis%d" % k, (2.24, .060, z1 - z0), (0, WY + .087, (z0 + z1) / 2), siyah, 0)
    bz = 1.605; kutu("kayit", (2 * WX, .026, .026), (0, WY + .012, bz), koyu, .005); kutu("kayitp", (2 * WX, .006, .007), (0, WY - .003, bz), pirinc, .002); [silindir("mandal%d" % s, .009, .030, pirinc, (s * .46, WY - .004, bz + .020), (math.pi / 2, 0, 0), .002, 24) for s in (-1, 1)]; [boru("tutamak%d" % s, [(s * .46 - .035, WY - .030, bz + .020), (s * .46, WY - .036, bz + .020), (s * .46 + .035, WY - .030, bz + .020)], .0048, pirinc) for s in (-1, 1)]
    cam = camduz("cam"); [setattr(nesne("cam%d" % i, [(-WX - .02, y, WZ0 - .02), (WX + .02, y, WZ0 - .02), (WX + .02, y, WZ1 + .02), (-WX - .02, y, WZ1 + .02)], [(0, 1, 2, 3)], cam, False), "rotation_euler", (e, 0, 0)) for i, (y, e) in enumerate(((WY + .020, 0), (WY + .040, .0014)))]
    kutu("denizlik", (2 * WX + .20, .095, .026), (0, WY - .050, WZ0 - .072), kok, .007); kutu("denizlikp", (2 * WX + .20, .004, .006), (0, WY - .098, WZ0 - .072), pirinc, .001)
    # pencere altı: dikey lambri ve kalorifer ızgarası
    [kutu("lam%d" % i, (.092, .010, .80), (-1.05 + i * .0955, WY - .010, .42), ceviz, .003) for i in range(23)]; [kutu("iz%d" % i, (.008, .012, .20), (-.52 + i * .026, WY - .022, .20), pirincm, .001) for i in range(41)]
    # üstte emaye levha (yazısı canlı)
    kutu("levha", (.300, .008, .040), (0, WY - .034, WZ1 + .031), boya("levhae", (.012, .034, .060), .20, .02, 20, .10, (.20, .2, .2), .8), .004); kutu("levhac", (.312, .006, .052), (0, WY - .031, WZ1 + .031), pirincm, .003); [silindir("lv%d" % a, .0028, .003, pirinc, (a * .1505, WY - .034, WZ1 + .031), (math.pi / 2, 0, 0), .0008, 16) for a in (-1, 1)]
    # ── perdeler ──
    boru("korn", [(-1.06, WY - .085, WZ1 + .100), (1.06, WY - .085, WZ1 + .100)], .010, pirinc)
    for s in (-1, 1):
        perde("perde%d" % s, s, kadife, WX - .050, .60, WZ1 + .095, 1.16, 3 + s); boru("bagp%d" % s, [(s * (WX - .010), WY - .150, 1.155), (s * (WX + .055), WY - .165, 1.135), (s * (WX + .13), WY - .120, 1.165), (s * (WX + .19), WY - .055, 1.200)], .0085, metal("bagpm%d" % s, (.62, .42, .16), .4)); silindir("kanca%d" % s, .012, .030, pirinc, (s * (WX + .195), WY - .030, 1.205), (math.pi / 2, 0, 0), .003, 24)
        [silindir("hal%d%d" % (s, i), .0165, .006, pirinc, (s * (WX - .16 + i * .062), WY - .088, WZ1 + .100), (0, math.pi / 2, 0), .002, 24) for i in range(7)]
    # ── koltuklar ──
    for s in (-1, 1):
        yastik("otur%d" % s, (.56, 1.34, .17), (s * .80, -.62, .43), deriK, .030); kutu("otura%d" % s, (.54, 1.34, .30), (s * .82, -.62, .19), koyu, .006); kapitone("sirt%d" % s, -1.28, .10, .54, 1.30, s * 1.065, s, deriS, deri("dug%d" % s, (.070, .022, .009), .4)); kutu("sirtust%d" % s, (.075, 1.42, .040), (s * 1.045, -.59, 1.330), koyu, .010)
        # koltuğun pencere yanındaki kolçağı
        kutu("kolc%d" % s, (.060, .30, .30), (s * .985, .190, .62), koyu, .010); yastik("kolm%d" % s, (.080, .30, .050), (s * .975, .190, .790), deriK, .010, 10)
    # ── masa ──
    TZ = .785; o = torna("tabla", [(.0001, -.014), (.488, -.014), (.500, -.008), (.500, .006), (.494, .012), (.0001, .012)], kok, (0, WY - .06, TZ), n=128); o.scale = (1.06, 1.02, 1); o2 = torna("tablap", [(.5005, -.010), (.5045, -.004), (.5045, .004), (.5005, .009)], pirinc, (0, WY - .06, TZ), n=128); o2.scale = (1.06, 1.02, 1); TZ += .012; boru("masaayak", [(0, WY - .10, TZ - .03), (0, WY - .11, .40), (0, WY - .05, .10)], .018, pirincm)
    # lamba: pirinç gövde, ipek başlık
    lx, ly = .335, .175; torna("lt", yumusak([(.0001, .030), (.016, .028), (.030, .020), (.062, .014), (.070, .006), (.070, 0)], 4), pirinc, (lx, ly, TZ)); torna("lg", yumusak([(.010, .02), (.012, .04), (.008, .055), (.0075, .085), (.015, .105), (.018, .118), (.010, .132), (.0065, .150), (.0065, .200)], 4), pirinc, (lx, ly, TZ), n=48); bo = M("baslik"); pil = bo.n("TexWave", bands_direction="X"); bo.l(bo.kor((1, 1, 1), "UV"), pil.inputs[0]); pil.inputs["Scale"].default_value = 11.; bs = bo.set(renk=(.70, .46, .26), puruz=.8, gecir=0., normal=bo.kab(pil.outputs[1], .7, .004), isik=bo.kar(1., (1., .50, .20), bo.ramp(pil.outputs[1], (.0, .55), (1., 1.25)), "MULTIPLY"), isikg=1.15); PAR["lamba"].append((bs, 1.15)); n, K = 120, 14; v, f, uv = [], [], []
    for j in range(K + 1):
        t = j / K; z = .160 + .125 * t; r = .100 - .052 * t ** .82 + .004 * math.sin(t * math.pi)
        for i in range(n + 1): a = 2 * math.pi * i / n; k = 1 + .010 * math.cos(a * 40); v.append((r * k * math.cos(a), r * k * math.sin(a), z)); uv.append((i / n * 6.283, t))
    for j in range(K):
        for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1))
    q = nesne("baslik", v, f, bs, uv=uv); q.location = (lx, ly, TZ); [torna("bk%d" % i, [(r + .0016, z - .002), (r + .0030, z), (r + .0016, z + .002)], pirinc, (lx, ly, TZ), n=96) for i, (r, z) in enumerate(((.100, .160), (.0485, .285)))]; [boru("sac%d" % i, [(lx + .100 * math.cos(a), ly + .100 * math.sin(a), TZ + .159), (lx + .100 * math.cos(a), ly + .100 * math.sin(a), TZ + .147)], .0011, pirincm) for i in range(64) for a in (i / 64 * 6.283,)]
    a1 = alan("ampul", (lx, ly, TZ + .215), (lx, ly, 0), .030, .030, 9.5, kelvin(2600), "POINT"); a1.visible_camera = False; isik("lamba", a1); a2 = alan("ampulalt", (lx, ly, TZ + .165), (lx, ly, TZ), .15, .15, 3.6, kelvin(2500)); a2.visible_camera = False; isik("lamba", a2)
    tv = alan("tavan", (0, -.75, 2.26), (0, .1, .9), .9, .5, 9., kelvin(2700)); tv.visible_camera = False; tv.visible_glossy = False; isik("lamba", tv); a3 = alan("lambadolgu", (lx - .1, ly - .25, TZ + .42), (lx + .3, WY, 1.4), .3, .3, 2.6, kelvin(2500)); a3.visible_camera = False; a3.visible_glossy = False; isik("lamba", a3)
    # aplik: duvarda iki küçük lale
    for s in (-1, 1):
        boru("apk%d" % s, [(s * 1.065, .02, 1.42), (s * 1.01, .02, 1.40), (s * .985, .02, 1.45)], .006, pirinc); torna("apl%d" % s, yumusak([(.010, 0), (.030, .018), (.038, .050), (.034, .080), (.042, .096)], 4), parla("lale%d" % s, (1., .56, .26), 1.7, "lamba"), (s * .985, .02, 1.45), n=40); l = alan("apli%d" % s, (s * .985, .02, 1.50), (s * .5, -.2, 1.2), .05, .05, 2.2, kelvin(2500), "POINT"); l.visible_camera = False; isik("lamba", l)
    # çay: ince belli bardak, tabak, kaşık
    cx, cy = -.300, .080; torna("tabak", yumusak([(.0001, .004), (.028, .004), (.044, .007), (.057, .013), (.058, .0145), (.044, .0095), (.028, .0065), (.0001, .0062)], 2), boya("porselen", (.72, .70, .66), .12, .01, 20, 0, vernik=.8), (cx, cy, TZ), n=80); ck = [(.0001, .010), (.019, .0105), (.0225, .014), (.0215, .030), (.0185, .050), (.0190, .062), (.0235, .080), (.0285, .096)]; torna("bardak", yumusak(ck, 4) + [(q - .0014, z) for q, z in reversed(yumusak(ck, 4)) if z > .012], camsi("bardakc", (1, 1, 1), .0, 1.47), (cx, cy, TZ), n=72); cay = M("cay").set(renk=(.42, .075, .010), puruz=.0, gecir=.92, ior=1.33); torna("cayi", [(.0001, .0135), (.0195, .0138), (.0200, .030), (.0170, .050), (.0174, .062), (.0210, .0775), (.0001, .0775)], cay, (cx, cy, TZ), n=64); torna("halkab", [(.0287, .0935), (.0291, .0955), (.0287, .097)], pirinc, (cx, cy, TZ), n=72); kq = nesne("kasik", *(lambda n: ([(math.cos(a) * r * 1.5, math.sin(a) * r, -.0022 * (1 - (r / .0085) ** 2)) for r in (.0001, .003, .006, .0085) for a in [2 * math.pi * i / n for i in range(n)]], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]))(24), celik); kq.location = (cx + .040, cy - .020, TZ + .0165); kq.rotation_euler = (0, -.10, .5); boru("kasiks", [(cx + .051, cy - .014, TZ + .0170), (cx + .075, cy - .001, TZ + .0195), (cx + .098, cy + .011, TZ + .0165)], .0013, celik)
    for i, (x, y, r) in enumerate(((-.352, .022, .3), (-.338, .036, 1.1))): kutu("seker%d" % i, (.016, .013, .010), (x, y, TZ + .005), boya("seker", (.82, .81, .78), .7, .4, 900), .0014, (0, 0, r))
    # defter ve kalem
    D = bos("defter", (-.030, -.005, TZ), (0, 0, math.radians(3))); kap = deri("kapak", (.050, .014, .009), .42); kag = kagit("kag"); en, boy = .148, .208; bag(kutu("dk", (en * 2 + .012, boy + .010, .0026), (0, 0, .0013), kap, .001), D)
    for yon in (-1, 1):
        n, mm = 34, 14; v, f = [], []
        for j in range(mm + 1):
            for i in range(n + 1): t = i / n; v.append((yon * t * en, (j / mm - .5) * boy, .0026 + .0085 * (1 - math.exp(-t * 10)) * (1 - .40 * t ** 2) + .0040 * math.exp(-((t - .15) / .13) ** 2)))
        for j in range(mm):
            for i in range(n): a = j * (n + 1) + i; q = (a, a + 1, a + n + 2, a + n + 1); f.append(q if yon > 0 else q[::-1])
        o = nesne("sayfa%d" % yon, v, f, kag); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .0045; so.offset = -1; bag(o, D)
    mur = boya("mur", (.030, .040, .110), .7); q = random.Random(4)
    for r in range(15):  # sol sayfada el yazısı satırları
        x = -.134; y = .084 - r * .0115
        while x < -.020 - q.uniform(0, .05): w = q.uniform(.006, .020); p = [(x + w * k / 7, y + q.uniform(-.0015, .0019), .0152 - .0012 * abs((x + w * k / 7) + .06) / .1) for k in range(8)]; bag(boru("yz%d_%.3f" % (r, x), p, .00036, mur, cöz=1), D); x += w + .004
    K = bos("kalem", (.092, -.030, TZ + .017), (0, .02, math.radians(62))); bag(silindir("kg", .0046, .112, boya("kgm", (.012, .016, .030), .18, .01, 30, 0, vernik=.8), (-.056, 0, 0), (0, math.pi / 2, 0), .001, 32), K); bag(silindir("kb", .0050, .006, pirinc, (.0, 0, 0), (0, math.pi / 2, 0), .001, 32), K); bag(torna("ku", [(.0042, 0), (.0030, .012), (.0008, .022)], pirinc, (.056, 0, 0), (0, math.pi / 2, 0), 32), K); bag(kutu("kk", (.040, .0022, .0012), (-.036, 0, .0054), pirinc, .0004), K)
    # bilet: yazısı canlı, köşesi zımbalı
    B = bos("biletb", (.190, -.075, TZ + .0012), (0, 0, math.radians(-13))); bag(kutu("bilet", (.166, .078, .0007), (0, 0, 0), kagit("biletk", (.72, .60, .40)), .0003), B); bag(silindir("delik", .0042, .0010, siyah, (.070, .026, -.0002), (0, 0, 0), .0001, 24), B)
    # düdük
    Dd = bos("dudukb", (-.165, -.085, TZ + .011), (0, 0, .7)); bag(silindir("dud", .0105, .015, celik, (0, -.0075, 0), (-math.pi / 2, 0, 0), .002, 40), Dd); bag(kutu("duda", (.028, .013, .0075), (.0205, 0, .0062), celik, .0015), Dd); boru("ipd", [(-.175, -.092, TZ + .012), (-.200, -.105, TZ + .002), (-.235, -.060, TZ + .002), (-.225, .010, TZ + .002), (-.260, .060, TZ + .002), (-.225, .120, TZ + .002), (-.150, .130, TZ + .002)], .0016, kumas("ip", (.36, .022, .018), 300))
    # ── üst: bagaj rafı ve bavul ──
    for s in (-1, 1):
        for y in (-1.25, -.75, -.25, .20): boru("rk%d%.2f" % (s, y), [(s * 1.07, y, 2.02), (s * .90, y, 2.00), (s * .74, y, 2.03)], .008, pirinc)
        for x in (1.02, .95, .88, .81, .74): boru("rb%d%.2f" % (s, x), [(s * x, -1.4, 2.03), (s * x, .30, 2.03)], .0065, pirinc)
    kutu("bavul", (.26, .58, .19), (-.90, -.18, 2.135), deri("bavuld", (.120, .052, .020), .45), .020); [kutu("bvk%d" % i, (.268, .030, .198), (-.90, y, 2.135), deri("bvkd", (.045, .017, .008), .4), .012) for i, y in enumerate((-.36, .0))]; [kutu("bvt%d" % i, (.012, .034, .026), (-.768, y, 2.150), pirinc, .003) for i, y in enumerate((-.36, .0))]
    # askıda ceket (sağda) ve kasket
    # ── ışıklar ──
    for k, (x, y, z, en_, boy_, guc) in enumerate(((0, WY + .55, 1.62, 2.4, 1.5, 34.), (0, WY + .60, .75, 2.2, .5, 5.))): l = alan("gok%d" % k, (x, y, z), (0, -.9, .95), en_, boy_, guc, (1, 1, 1)); l.visible_camera = False; l.visible_glossy = False; isik("gun", l)
    for k, x in enumerate((-2.3, 0., 2.3)): l = alan("direk%d" % k, (x, WY + 2.4, 2.55), (-x * .15, -.6, .9), .10, .10, 620., (1., 1., 1.), "SPOT"); l.data.spot_size = 1.5; l.data.spot_blend = .6; l.visible_camera = False; l.visible_glossy = False; isik("gec%d" % k, l)
    goz((.0, -1.17, 1.345), (0, WY, 1.268), 23.4, 7.1, 1.30)
    kos = lambda P: [c for p in P for c in p]; Bw = lambda u, w: tuple(B.matrix_world @ Vector((u, w, .0006)))
    bpy.context.view_layer.update(); return {"levha": [kos([(x, WY - .0385, z) for x, z in ((-.146, WZ1 + .013), (.146, WZ1 + .013), (.146, WZ1 + .049), (-.146, WZ1 + .049))])], "bilet": [kos([Bw(-.080, -.037), Bw(.080, -.037), Bw(.080, .037), Bw(-.080, .037)])], "sayfa": [kos([tuple(D.matrix_world @ Vector((u, w, .0092))) for u, w in ((.012, -.098), (.142, -.098), (.142, .098), (.012, .098))])], "cam": [kos([(x, WY + .02, z) for x, z in ((-WX, WZ0), (WX, WZ0), (WX, WZ1), (-WX, WZ1))])], "nokta": [(0, 1e6, 1.345), (lx, ly, TZ + .20), (cx, cy, TZ + .10)]}
def yak(is_):
    for g, l in G.items():
        ac = is_ == g or (is_ == "hepsi" and g in ("gun", "lamba"))
        for o in l: o.hide_render = not ac
        for m, guc in PAR[g]: [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = guc if ac else 0.
if __name__ == "__main__":
    t = time.time(); is_, cik = sys.argv[1:3]; en = int(sys.argv[3]) if len(sys.argv) > 3 else 960; orn = int(sys.argv[4]) if len(sys.argv) > 4 else 24; D = kur(); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1600, 1000; bpy.context.view_layer.update()
    if is_ == "veri":
        dort = lambda l: [[c for k in range(0, 12, 3) for c in nk(q[k:k + 3])] for q in l]; O = {k: ([nk(p) for p in v] if k == "nokta" else dort(v)) for k, v in D.items()}; O["odak"] = round(1 / S.camera.data.dof.focus_distance, 4); O["lens"] = S.camera.data.lens / S.camera.data.sensor_width; json.dump(O, open(cik, "w"), separators=(",", ":")); print(O)
    elif is_ == "maske":
        MK.I = {}; [setattr(o, "hide_render", True) for l in G.values() for o in l]; [setattr(bpy.data.objects[q], "hide_render", True) for q in ("cam0", "cam1")]; S.render.film_transparent = True; MK.maske(cik, en)
    else:
        MK.ayar(en, orn); yak(is_); S.render.film_transparent = True; S.cycles.film_transparent_glass = True; S.cycles.max_bounces = 9; S.cycles.transmission_bounces = 9; S.cycles.transparent_max_bounces = 12; KS = os.environ.get("KESIT"); r_ = S.render; r_.image_settings.color_mode = "RGBA"
        if KS: r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = map(float, KS.split(","))
        r_.filepath = cik; bpy.ops.render.render(write_still=True)
    print("SÜRE", round(time.time() - t, 1))
