"""KULÜP BİNASI · kesit görünüş: üç kat, on iki oda, ortada merdiven. bina_oda.py odaları, bina_esya.py eşyaları kurar.
   python bina.py veri <çıktı.json>                              eşyaların ve odaların ekrandaki yerleri
   python bina.py genel <çıktı.exr> <en> <örnek> hepsi|gece      bütün bina (ışıklar yanık ya da sönük)
   python bina.py oda <klasör> <en> <örnek> [oda…]               her odanın yakın çekimi"""
import sys, os, json, time, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bina_oda import *; import bina_oda as O, bina_esya as E, mekan as MK
W_ = 5.0; MER = 2.6; DUV = .24; KAT = [(0., 3.30), (3.60, 3.15), (7.05, 3.20)]; HT = 10.25; X1 = MER / 2 + DUV + W_ / 2; X2 = X1 + W_ + DUV; DIS = X2 + W_ / 2 + .36
PLAN = [["soyunma", "tunel", "pano", "magaza"], ["taktik", "analiz", "kasa", "hocalar"], ["yonetim", "muze", "kutuphane", "dinlenme"]]; XL = [-X2, -X1, X1, X2]
ODA = {ad: (XL[i], KAT[k][0], KAT[k][1]) for k, l in enumerate(PLAN) for i, ad in enumerate(l)}
DOL = dict(pano=(3100, 62.), magaza=(3200, 62.), soyunma=(3900, 46.), tunel=(5400, 44.), hocalar=(2900, 66.), taktik=(3700, 54.), analiz=(5000, 48.), kasa=(2800, 66.), muze=(3000, 58.), yonetim=(2900, 74.), kutuphane=(2800, 60.), dinlenme=(2600, 60.))
EN, BOY = 1600, 1000

def kabukdis():
    """kesilmiş döşeme ve duvarlar, çatı, tabela, direkler, sokak"""
    Z = MZ; kes = boya("kesit", (.030, .031, .035), .62, .25, 30); tas = siva("distas", (.115, .108, .100), .8); y0, yd = -.05, D + .34
    g = (yd - y0); ym = (y0 + yd) / 2
    for a, b in ((-.42, -.03), (KAT[0][1], KAT[1][0] - .03), (KAT[1][0] + KAT[1][1], KAT[2][0] - .03), (HT, HT + .46)): 
        for s in (-1, 1): kutu("ds", (DIS - MER / 2 - .03, g, b - a - .02), (s * (DIS + MER / 2 + .03) / 2, ym, (a + b) / 2 + .01), kes, .004)
    for a, b in ((-.42, -.03), (HT, HT + .46)): kutu("ds", (MER, g, b - a), (0, ym, (a + b) / 2), kes, .004)
    for s in (-1, 1):
        for x, w in ((MER / 2 + DUV / 2, DUV - .05), (X1 + W_ / 2 + DUV / 2, DUV - .05), (X2 + W_ / 2 + .195, .34)): kutu("dd", (w, g, HT + .8), (s * x, ym, HT / 2), kes, .004)
        [kutu("sv", (.20, .42, .14), (s * (DIS + .06), ym - 1.2 + i * 1.5, z + .1), tas, .01) for i in range(3) for z in (3.45, 7.0)]
    kutu("ar", (2 * DIS, .3, HT + 1.), (0, D + 9., HT / 2), kes, 0)
    # çatı: korkuluk, tabela, direkler
    kutu("ko", (2 * DIS + .24, g + .24, .10), (0, ym, HT + .50), tas, .01); [kutu("kp", (.05, .05, .74), (-DIS + .2 + i * (2 * DIS - .4) / 22, .10, HT + .90), Z["siyah"], .004) for i in range(23) if abs(-DIS + .2 + i * (2 * DIS - .4) / 22) > 4.9]
    [boru("kt", [(s * 4.9, .10, HT + z), (s * (DIS - .2), .10, HT + z)], .018, Z["siyah"]) for s in (-1, 1) for z in (.78, 1.02, 1.27)]
    kutu("tb", (9.0, .22, 1.46), (0, .22, HT + 1.52), boya("tbz", (.010, .011, .014), .35, .1, 40), .02); [kutu("tc", (9.12, .26, .05), (0, .22, HT + 1.52 + s * .745), Z["pirinc"], .006) for s in (-1, 1)]; [boru("ta", [(x, .3, HT + .5), (x, .3, HT + .9)], .04, Z["siyah"]) for x in (-3.6, -1.2, 1.2, 3.6)]
    for x in (-3.4, -1.1, 1.1, 3.4): boru("tk", [(x, .1, HT + 2.24), (x, -.42, HT + 2.50), (x, -.62, HT + 2.44)], .016, Z["siyah"]); kutu("tl", (.62, .10, .05), (x, -.64, HT + 2.42), parla("tls", kelvin(3200), 5., "dis"), .01); lamba((x, -.62, HT + 2.38), (x, .1, HT + 1.4), .6, .06, 13., kelvin(3200), 1.9, "dis")
    kutu("bc", (1.1, 1.0, 1.0), (6.2, 2.6, HT + .95), tas, .02); boru("an", [(5.0, 2.8, HT + .5), (5.0, 2.8, HT + 3.1)], .018, Z["celik"]); [boru("an", [(4.6, 2.8, HT + z), (5.4, 2.8, HT + z)], .010, Z["celik"]) for z in (2.5, 2.75, 3.0)]
    # sokak: kaldırım, ıslak asfalt, sokak lambaları, bank
    m = M("asfalt"); g1 = m.gur(m.kor((1, 1, 1)), 1.7, 6, .62); g2 = m.gur(m.kor((1, 1, 1)), 220, 4, .7); ip = m.ramp(g1, (.30, .16), (.80, .46)); m.set(renk=m.ramp(g2, (.3, (.010, .0105, .012)), (.7, (.028, .028, .030))), puruz=ip, normal=m.kab(g2, .35, .004)); duzlem = nesne("yol", [(-90, -40, -.44), (90, -40, -.44), (90, 160, -.44), (-90, 160, -.44)], [(0, 1, 2, 3)], m.m, False)
    kutu("kl", (60, 3.0, .16), (0, -1.55, -.40), tas, .02); kutu("kb", (60, .14, .20), (0, -3.10, -.40), siva("bord", (.20, .19, .18)), .02)
    for x in (-15.2, 15.2):
        boru("sl", [(x, -2.3, -.35), (x, -2.3, 4.3), (x - .55 * (1 if x > 0 else -1), -2.3, 4.72)], .055, Z["siyah"]); q = x - .72 * (1 if x > 0 else -1); torna("sf", yumusak([(.0001, .24), (.10, .22), (.24, .06), (.25, 0), (.0001, 0)], 2), Z["siyah"], (q, -2.3, 4.62)); silindir("sc", .20, .02, parla("slb%d" % x, kelvin(2700), 30., "dis"), (q, -2.3, 4.61), n=32); spot((q, -2.3, 4.55), (q, -2.0, 0), 420., kelvin(2700), 118, .9, .12, "dis")
    # arkada stat ve şehir
    st = boya("stat", (.012, .013, .017), .8); N_ = 72; R1, R2 = 34., 26.; cx, cy = 0., 74.
    v, f = [], []
    for i in range(N_ + 1):
        a = i / N_ * 2 * math.pi; yk = 17. + 2.2 * math.cos(2 * a)
        for r, z in ((1., -.4), (1.10, yk * .62), (1.04, yk), (.74, yk - 1.2)): v.append((cx + math.cos(a) * R1 * r, cy + math.sin(a) * R2 * r, z))
    for i in range(N_):
        for j in range(3): a = i * 4 + j; f.append((a, a + 4, a + 5, a + 1))
    nesne("st", v, f, st, True); ic = parla("stic", kelvin(2700), 3.2, "dis"); [kutu("sg", (.9, .9, 2.0 if k else .35), (cx + math.cos(a) * R1 * (1.03 + .055 * (1 - k)), cy + math.sin(a) * R2 * (1.03 + .055 * (1 - k)), 1.4 if k else 8.6), ic if k else parla("stic2", (.62, .80, 1.), 3.2, "dis"), 0) for k in (0, 1) for a in [math.pi * (1.02 + i * .0400) for i in range(25)]]
    for s, t_ in ((-1, 0), (1, 0), (-.60, 1), (.60, 1)):
        x, y = s * 27, cy - 8 + t_ * 30; boru("sd", [(x, y, 0), (x, y, 27)], .34, st); kutu("sp", (6.2, .5, 3.4), (x, y, 28.5), st, .05); [kutu("spl", (.62, .1, .62), (x - 2.4 + i * .96, y - .4, 27.5 + j * 1.0), parla("spk", (.86, .93, 1.), 34., "dis"), .02) for i in range(6) for j in range(3)]
    q = random.Random(5); RK = [kelvin(2300), kelvin(3000), kelvin(4200), (.55, .75, 1.), (1., .30, .18)]; MS = [parla("sh%d" % i, c, 9., "dis") for i, c in enumerate(RK)]
    for i in range(230):
        x = q.uniform(-70, 70); y = q.uniform(70, 150); z = max(.4, abs(q.gauss(2, 6))); s = q.uniform(.10, .30); kutu("sh", (s, s, s), (x, y, z), MS[min(4, int(q.random() ** 1.6 * 5))], 0)
    for i in range(26): x = -66 + i * 5.3 + q.uniform(-1.5, 1.5); h_ = q.uniform(5, 15); kutu("bn", (q.uniform(3.5, 6.5), 6, h_), (x, 118 + q.uniform(-14, 14), h_ / 2 - .4), st, .05)
def k_(z): return 1 - .45 * min(1, z / 3.9)

def kur(odalar=None, dis=True):
    t = time.time(); temizle(); S = bpy.context.scene; w = bpy.data.worlds.new("gece"); S.world = w; w.use_nodes = True; n = w.node_tree; bg = n.nodes["Background"]; tc = n.nodes.new("ShaderNodeTexCoord"); sp = n.nodes.new("ShaderNodeSeparateXYZ"); cr = n.nodes.new("ShaderNodeValToRGB"); n.links.new(tc.outputs["Generated"], sp.inputs[0]); n.links.new(sp.outputs[2], cr.inputs[0]); n.links.new(cr.outputs[0], bg.inputs[0]); e = cr.color_ramp.elements; e[0].position = 0.; e[0].color = (.030, .034, .052, 1); e[1].position = .55; e[1].color = (.0022, .0034, .0085, 1); k = cr.color_ramp.elements.new(.10); k.color = (.014, .019, .036, 1); bg.inputs[1].default_value = 1.
    E.malzemeler()
    if dis: E.ODA_AD[0] = "dis"; kabukdis()
    for ad, (x, z, h) in ODA.items():
        if odalar and ad not in odalar: continue
        E.ODA_AD[0] = ad
        with Yer((x, 0, z)):
            getattr(O, ad)(W_, h); k, g = DOL[ad]; lamba((0, .30, h - .05), (0, 2.6, .5), W_ * .84, .22, g, kelvin(k), 2.7)
        print(ad, round(time.time() - t, 1), flush=True)
    if not odalar or "merdiven" in odalar:
        E.ODA_AD[0] = "merdiven"
        with Yer((0, 0, 0)): O.merdiven(MER, HT); [lamba((0, .3, z), (0, 3., z - 1.2), 1.6, .2, 20., kelvin(3000), 2.6) for z in (3.1, 6.6, 9.9)]
    bpy.context.view_layer.update(); print("KURULDU", len(bpy.data.objects), round(time.time() - t, 1), flush=True)
def genelgoz(): o = MK.goz((0, -47., 7.4), (0, 2., 6.15), 57.5, 2.2, 47.6); o.data.shift_y = .0; return o
def odagoz(ad): x, z, h = ODA[ad]; d = 6.4; o = MK.goz((x, -d, z + h * .50), (x, 1., z + h * .50), 36 * d / (W_ + .02), 11., d + 2.6); return o
def isikyak(acik):
    """acik: ışığı yanan odaların kümesi (dis = sokak ve çatı, hep yanar)"""
    for g, l in E.ISIK.items():
        for o in l: o.hide_render = g not in acik
    for g, l in E.PAR.items():
        for m, guc in l:
            m = getattr(m, "m", m)
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Strength"].default_value = guc if g in acik else 0.
                elif n.type == "EMISSION": n.inputs["Strength"].default_value = guc if g in acik else 0.
def ayar(en, orn):
    MK.ayar(en, orn); S = bpy.context.scene; S.render.resolution_y = round(en * BOY / EN); c = S.cycles; c.adaptive_threshold = .02; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.sample_clamp_direct = 30.; S.render.image_settings.color_mode = "RGB"; S.render.use_persistent_data = True
def dort_(P): xs = [p[0] for p in P]; ys = [p[1] for p in P]; return [round(min(xs), 4), round(min(ys), 4), round(max(xs), 4), round(max(ys), 4)]
def veri():
    S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = EN, BOY; V = {"oda": {}, "esya": {}, "yuzey": {}}; genelgoz(); bpy.context.view_layer.update()
    for ad, (x, z, h) in ODA.items(): V["oda"][ad] = dort_([MK.nk((x + s * W_ / 2, 0, z + k)) for s in (-1, 1) for k in (0, h)])
    V["oda"]["merdiven"] = dort_([MK.nk((s * MER / 2, 0, k)) for s in (-1, 1) for k in (0, HT)]); V["tabela"] = dort_([MK.nk((s * 4.5, .1, HT + 1.52 + k)) for s in (-1, 1) for k in (-.72, .72)])
    for ad in ODA:
        if ad not in E.ESYA: continue
        odagoz(ad); bpy.context.view_layer.update(); V["esya"][ad] = {}
        for k, q in E.ESYA[ad].items(): V["esya"][ad][k] = dort_([MK.nk((x, y, z)) for x in (q[0], q[3]) for y in (q[1], q[4]) for z in (q[2], q[5])]) + MK.nk(q[6:9])[:2]
        V["yuzey"][ad] = {k: [round(c, 4) for i in range(0, 12, 3) for c in MK.nk(q[i:i + 3])[:2]] for k, q in E.YUZEY.get(ad, {}).items()}
    return V
if __name__ == "__main__":
    A = sys.argv; is_ = A[1]; t = time.time(); S = None; HEP = set(ODA) | {"merdiven", "dis"}
    if is_ == "veri": kur(); json.dump(veri(), open(A[2], "w"), separators=(",", ":"))
    elif is_ == "genel": kur(); isikyak(HEP if A[5] == "hepsi" else {"dis"}); genelgoz(); ayar(int(A[3]), int(A[4])); bpy.context.scene.render.filepath = A[2]; bpy.ops.render.render(write_still=True)
    else:
        l = A[5:] or list(ODA); kur(l if len(l) == 1 else None, len(l) != 1); isikyak(HEP); ayar(int(A[3]), int(A[4]))
        for ad in l: odagoz(ad); bpy.context.scene.render.filepath = f"{A[2]}/{ad}.exr"; bpy.ops.render.render(write_still=True); print("ODA", ad, round(time.time() - t, 1), flush=True)
    print("SÜRE", round(time.time() - t, 1))
