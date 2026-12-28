"""PENCERENİN DIŞI · yağmurlu gecede bekleyen saha. python dis.py <çıktı.exr> <en> <örnek> <ışık|hepsi>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import oda
G0 = -6.0; YAPRAK = 0; YAN = 0; YEN = (1.4, .80); SU = 1.; CIM = 8.0; DIR = ((-38., 109), (38., 110), (-64, 4), (64, 4)); SIRA = 12; KULE = 14.8; KX = 38.; SKOR = (-3., 19., G0 + 12.6, G0 + 17.4, 97.)  # tribün sırası, projektör yüksekliği ve yeri
def kur():
    temizle(); S = bpy.context.scene; col = S.collection; R = random.Random(3); w = bpy.data.worlds.new("d"); S.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]
    # gökyüzü: şafakta ufuktan yukarı turuncu, gül, mavi; altı aydınlanan bulut şeritleri
    N = t.nodes.new; tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Generated"], sx.inputs[0]); rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements
    for q in ((.02, (1., .36, .10)), (.075, (.95, .42, .30)), (.15, (.42, .34, .52)), (.30, (.10, .20, .48)), (.8, (.020, .055, .20))): x = e.new(q[0]); x.color = (*q[1], 1)
    e.remove(e[0]); e.remove(e[-1]) if e[-1].position == 1. else None; t.links.new(sx.outputs[2], rp.inputs[0]); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2, 1.2, 9.); t.links.new(tc.outputs["Generated"], mp.inputs[0]); ns = N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 9; ns.inputs["Roughness"].default_value = .62; t.links.new(mp.outputs[0], ns.inputs[0]); cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .46; cr.color_ramp.elements[1].position = .66; t.links.new(ns.outputs[0], cr.inputs[0]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (.20, .13, .19, 1); t.links.new(cr.outputs[0], mx.inputs[0]); t.links.new(rp.outputs[0], mx.inputs[6]); t.links.new(mx.outputs[2], bg.inputs[0])
    # ── çim: ıslak, biçilmiş, yıpranmış ──
    m = M("cim"); v = m.kor((1, 1, 1)); sp = m.n("SeparateXYZ"); m.l(m.k.outputs["Object"], sp.inputs[0]); eg = m.mat("MULTIPLY", m.mat("SUBTRACT", m.gur(v, .9, 3), .5), .5); band = m.ramp(m.mat("FRACT", m.mat("DIVIDE", m.mat("ADD", sp.outputs["X"], eg), 10.5)), (.0, 0.), (.012, 1.), (.488, 1.), (.512, 0.), (1., 0.)); ince = m.gur(m.kor((1, .55, 1)), 34, 6, .75); tel = m.gur(m.kor((1, .30, 1)), 150, 3, .7); buy = m.gur(v, .11, 5, .6); tut = m.gur(m.kor((1, .42, 1)), 5.2, 8, .82); r = m.kar(band, (.012, .070, .0065), (.026, .132, .012)); r = m.kar(1., r, m.ramp(tut, (.36, .46), (.50, .95), (.64, 1.6)), "MULTIPLY"); r = m.kar(.8, r, m.ramp(ince, (.30, .52), (.68, 1.40)), "MULTIPLY"); r = m.kar(.7, r, m.ramp(tel, (.30, .45), (.70, 1.55)), "MULTIPLY"); r = m.kar(.75, r, m.ramp(buy, (.32, .60), (.68, 1.25)), "MULTIPLY"); r = m.kar(m.ramp(m.gur(v, .55, 7, .75), (.60, 0.), (.72, .55)), r, (.060, .070, .014))
    # kale önü ve orta: yıpranmış toprak
    def yk_(cx, cy, rx, ry): u = m.mat("DIVIDE", m.mat("SUBTRACT", sp.outputs["X"], cx), rx); w_ = m.mat("DIVIDE", m.mat("SUBTRACT", sp.outputs["Y"], cy), ry); return m.mat("ADD", m.mat("MULTIPLY", u, u), m.mat("MULTIPLY", w_, w_))
    yp = m.mat("MINIMUM", m.mat("MINIMUM", yk_(-50, 48, 5, 7), yk_(50, 48, 5, 7)), yk_(0, 48, 2.6, 2.2)); yp = m.mat("ADD", yp, m.mat("MULTIPLY", m.gur(v, 1.7, 7, .7), 1.6)); r = m.kar(m.ramp(yp, (.55, .85), (1.30, 0.)), r, (.030, .022, .011))
    su = m.ramp(m.mat("ADD", m.gur(m.kor((1, 2.4, 1)), .19, 6, .62), m.mat("MULTIPLY", tut, .10)), (.388, SU), (.436, 0.)); r = m.kar(m.mat("MULTIPLY", su, .7), r, (.006, .010, .008)); eğ = m.n("CombineXYZ"); m.l(m.mat("MULTIPLY", m.mat("SUBTRACT", band, .5), .34), eğ.inputs[1]); ge = m.n("NewGeometry"); ek = m.n("VectorMath", operation="ADD"); m.l(ge.outputs["Normal"], ek.inputs[0]); m.l(eğ.outputs[0], ek.inputs[1]); nn = m.n("VectorMath", operation="NORMALIZE"); m.l(ek.outputs[0], nn.inputs[0]); nb = m.kab(tel, 1., .035, m.kab(ince, .8, .05, nn.outputs[0])); nk = m.n("Mix", data_type="VECTOR"); m.l(su, nk.inputs[0]); m.l(nb, nk.inputs[4]); m.l(m.kab(m.gur(m.kor((1, .5, 1)), 9, 3, .6), .35, .02), nk.inputs[5]); m.set(renk=r, puruz=m.mat("SUBTRACT", .66, m.mat("MULTIPLY", su, .54)), normal=nk.outputs[1], yansi=m.mat("ADD", .16, m.mat("MULTIPLY", su, .5))); cim = m.m
    def duz(ad, x0, x1, y0, y1, z, mal): return nesne(ad, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mal, False)
    duz("cim", -70, 70, 6, 90, G0, cim); bet = boya("beton", (.075, .075, .072), .7, .5, 3, .3, (.03, .032, .03)); duz("yol", -300, 300, 5, 600, G0 - .03, bet); cz = boya("cizgi", (.50, .52, .48), .75, .5, 300, .5, (.05, .10, .04)); y0, y1 = 14., 82.; ym = 48.
    for q in ((-52.5, 52.5, y0, y0 + .12), (-52.5, 52.5, y1 - .12, y1), (-52.5, -52.38, y0, y1), (52.38, 52.5, y0, y1), (-.06, .06, y0, y1)): duz("c", *q, G0 + .004, cz)
    for s_ in (-1, 1):
        for d, g in ((16.5, 20.16), (5.5, 9.16)): x = s_ * (52.5 - d); duz("c", x - .06, x + .06, ym - g, ym + g, G0 + .004, cz); [duz("c", min(x, s_ * 52.5), max(x, s_ * 52.5), ym + k * g - .06, ym + k * g + .06, G0 + .004, cz) for k in (-1, 1)]
    boru("orta", [(9.15 * math.cos(i * math.pi / 16), ym + 9.15 * math.sin(i * math.pi / 16), G0 - .02) for i in range(32)], .065, cz, True); dir_ = boya("direk", (.62, .63, .62), .35, .05, 40, .3, (.2, .2, .2)); fil = M("file"); fil.set(renk=(.5, .5, .5), alfa=.13, puruz=1.); fil = fil.m
    for s_ in (-1, 1): x = s_ * 52.5; [boru("dk", [(x, ym + k * 3.66, G0), (x, ym + k * 3.66, G0 + 2.44)], .06, dir_) for k in (-1, 1)]; boru("ust", [(x, ym - 3.66, G0 + 2.44), (x, ym + 3.66, G0 + 2.44)], .06, dir_); X = x + s_ * 2.; nesne("file", [(x, ym - 3.66, G0 + 2.44), (x, ym + 3.66, G0 + 2.44), (X, ym + 3.66, G0), (X, ym - 3.66, G0), (x, ym - 3.66, G0), (x, ym + 3.66, G0)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2)], fil, False)
    # öndeki çim: tek tek yapraklar (yalnız saha kenarından bakılırken)
    if YAPRAK:
        rr = random.Random(8); v, f = [], []
        for i in range(11):
            a, e_, h_, g_ = rr.uniform(0, 6.28), rr.uniform(0, .030), rr.uniform(.030, .052), rr.uniform(.0016, .0026); ex, ey = e_ * math.cos(a * 3), e_ * math.sin(a * 3); q = len(v); yx, yy_ = math.cos(a), math.sin(a); eg_ = rr.uniform(.2, .9)
            for t_ in (0, .5, 1): w_ = g_ * (1 - t_ * .85); v += [(ex - yy_ * w_ + yx * h_ * eg_ * t_ * t_, ey + yx * w_ + yy_ * h_ * eg_ * t_ * t_, h_ * t_), (ex + yy_ * w_ + yx * h_ * eg_ * t_ * t_, ey - yx * w_ + yy_ * h_ * eg_ * t_ * t_, h_ * t_)]
            f += [(q, q + 1, q + 3, q + 2), (q + 2, q + 3, q + 5, q + 4)]
        mt = M("yaprak"); oi = mt.n("ObjectInfo"); mt.set(renk=mt.ramp(oi.outputs["Random"], (0., (.020, .100, .010)), (.55, (.036, .165, .016)), (1., (.075, .170, .022))), puruz=.42, yansi=.35); mm = mt.m; tuf = nesne("tutam", v, f, mm, False); n_ = YAPRAK; pt = []
        while len(pt) < n_:
            y_ = CIM + 34. * rr.random() ** 2.5; x_ = rr.uniform(-1, 1) * ((y_ - CIM) * YEN[1] + YEN[0] * YEN[1])
            pt.append((x_, y_, G0 - .004))
        r2 = random.Random(9); m_ = 0  # tünelden çıkarken yanlardan da görünen çim: kendi zarıyla, öndeki yaprakların yeri değişmez
        while m_ < YAN:
            y_ = CIM + 26. * r2.random() ** 2.1; ic = (y_ - CIM) * YEN[1] + YEN[0] * YEN[1]; x_ = r2.uniform(-1, 1) * (7.4 + .8 * (y_ - CIM))
            if abs(x_) > ic: pt.append((x_, y_, G0 - .004)); m_ += 1
        ns = bpy.data.meshes.new("nokta"); ns.from_pydata(pt, [], []); no = bpy.data.objects.new("nokta", ns); col.objects.link(no); g = bpy.data.node_groups.new("ek", "GeometryNodeTree"); g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput"); ip = g.nodes.new("GeometryNodeInstanceOnPoints"); ob = g.nodes.new("GeometryNodeObjectInfo"); ob.inputs[0].default_value = tuf; ob.inputs["As Instance"].default_value = True; rv = g.nodes.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"; rv.inputs[0].default_value = (-.12, -.12, 0); rv.inputs[1].default_value = (.12, .12, 6.28); rs = g.nodes.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; ak = lambda l: [q for q in l if q.enabled and q.type == "VALUE"]; ak(rs.inputs)[0].default_value = .65; ak(rs.inputs)[1].default_value = 1.25; L_ = g.links.new; L_(gi.outputs[0], ip.inputs["Points"]); L_(ob.outputs["Geometry"], ip.inputs["Instance"]); L_(rv.outputs[0], ip.inputs["Rotation"]); L_(ak(rs.outputs)[0], ip.inputs["Scale"]); L_(ip.outputs[0], go.inputs[0]); no.modifiers.new("ek", "NODES").node_group = g; tuf.hide_render = True
    # ── karşı tribün ── basamaklar, koltuklar, çatı makası
    ty, tz = 88., G0 + 1.1; kon = boya("tbeton", (.10, .10, .098), .8, .5, 2.2, .45, (.04, .045, .04)); sira = SIRA; dr, yk = .82, .47; v, f = [], []
    for i in range(sira): a = len(v); v += [(-58, ty + i * dr, tz + i * yk), (58, ty + i * dr, tz + i * yk), (58, ty + i * dr, tz + (i + 1) * yk), (-58, ty + i * dr, tz + (i + 1) * yk), (58, ty + (i + 1) * dr, tz + (i + 1) * yk), (-58, ty + (i + 1) * dr, tz + (i + 1) * yk)]; f += [(a, a + 1, a + 2, a + 3), (a + 3, a + 2, a + 4, a + 5)]
    nesne("basamak", v, f, kon, False); kutu("onduvar", (116, .25, 1.3), (0, ty - .1, G0 + .55), kon, .02); ren = boya("koltukA", (.30, .30, .30), .42, .05, 5, .3, (.12, .12, .12), .2), boya("koltukB", (.42, .41, .38), .42, .05, 5, .3, (.2, .2, .18), .2); vv, ff = ([], []), ([], []); yazi = "FORMA"; 
    for i in range(sira):
        for k in range(226):
            x = -56.5 + k * .5; blk = (k % 38) in (0, 1, 2)
            if blk: continue
            c = 1 if ((k // 38) + (i > 6)) % 2 else 0
            if R.random() < .012: continue
            V, F = vv[c], ff[c]; yb, zb = ty + i * dr + .30, tz + (i + 1) * yk + .40; a = len(V); kap = R.random() < .93; V += [(x - .21, yb + .05, zb - .02), (x + .21, yb + .05, zb - .02), (x + .21, yb + .10, zb + .40), (x - .21, yb + .10, zb + .40)]; F.append((a, a + 1, a + 2, a + 3)); a = len(V)
            V += [(x - .21, yb + .04, zb), (x + .21, yb + .04, zb), (x + .21, yb - .02, zb + .36), (x - .21, yb - .02, zb + .36)] if kap else [(x - .21, yb + .04, zb), (x + .21, yb + .04, zb), (x + .21, yb - .38, zb + .02), (x - .21, yb - .38, zb + .02)]; F.append((a, a + 1, a + 2, a + 3))
    for c in (0, 1): nesne("koltuk%d" % c, vv[c], ff[c], ren[c], False)
    cel = boya("catı", (.050, .055, .060), .5, .1, 3, .5, (.09, .06, .045)); ust = ty + sira * dr; cz_ = tz + sira * yk + 3.1; kutu("cati", (118, 13, .20), (0, ust - 4.8, cz_ + .8), cel, .02, (math.radians(-5), 0, 0)); kutu("alin", (118, .3, .9), (0, ust - 11.3, cz_ + .25), cel, .03); kutu("arkaduvar", (118, .3, 7), (0, ust + .4, cz_ - 2.9), kon, 0)
    for i in range(13): x = -57 + i * 9.5; kutu("kolon", (.24, .24, 6), (x, ust - .4, cz_ - 2.6), cel, .02); boru("makas", [(x, ust - .4, cz_ - 1.3), (x, ust - 11.1, cz_ + .3)], .08, cel); boru("makas2", [(x, ust - .4, cz_ + .5), (x, ust - 11.1, cz_ + .45)], .06, cel); [boru("capraz", [(x, ust - 1.5 - 3.2 * j, cz_ + .5), (x, ust - 3.1 - 3.2 * j, cz_ - 1.2 + .45 * (j + 1))], .04, cel) for j in range(3)]
    # skor tabelası: yazısı uygulamada canlı çizilir
    sk = boya("tabelakasa", (.012, .013, .015), .45, .06, 3, .3, (.05, .04, .03), .2); X0, X1, Z0, Z1, YS = SKOR; kutu("tabela", (X1 - X0 + .7, .5, Z1 - Z0 + .7), ((X0 + X1) / 2, YS + .3, (Z0 + Z1) / 2), sk, .05); kutu("tabelaust", (X1 - X0 + 1.1, .9, .12), ((X0 + X1) / 2, YS + .1, Z1 + .50), sk, .03); [boru("tabeladirek", [(x, YS + .3, cz_), (x, YS + .3, Z0)], .14, cel) for x in (X0 + 2, (X0 + X1) / 2, X1 - 2)]; [boru("tabelabag", [(x, YS + .5, cz_ + .6), (x, YS + 2.6, cz_ + .6), (x, YS + .5, Z1 - .5)], .06, cel) for x in (X0 + 2, X1 - 2)]
    # tribün altındaki sıcak lambalar: ilerledikçe çoğalır
    tl = isiyan("tlamba", kelvin(2900), 26.); 
    for i in range(12): kutu("tl%d" % i, (.9, .12, .06), (-52.2 + i * 9.5, ust - 3.2, cz_ + .0), tl, .01)
    kb0 = boya("panokasa", (.02, .022, .025), .5); pan = [boya("pano%d" % i, c, .35, .02, 5, .1, (.1, .1, .1), .3) for i, c in enumerate(((.30, .02, .03), (.45, .43, .40), (.02, .05, .16), (.03, .12, .07), (.38, .22, .02)))]
    import oda as _o; nesne("pano", [(-52, 84.55, G0 + .06), (52, 84.55, G0 + .06), (52, 84.60, G0 + 1.02), (-52, 84.60, G0 + 1.02)], [(0, 1, 2, 3)], resim("panoisik", _o.DK + "/pano.png", isik=2.4), False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); kutu("panoarka", (104.4, .3, 1.05), (0, 84.85, G0 + .54), kb0, .02)
    kb = boya("kulube", (.03, .035, .04), .3, .02, 5, .2, (.1, .1, .1), .4)
    for x in (-12, 12): kutu("kulube", (8, 1.6, .08), (x, 85.4 + .6, G0 + 2.0), kb, .02); kutu("kulubearka", (8, .08, 1.7), (x, 86.7, G0 + 1.1), kb, .02); kutu("bank", (7.4, .45, .10), (x, 86.2, G0 + .5), ren[1], .02)
    # ── kasaba ve tepeler ──
    ev = M("ev"); br = ev.n("TexBrick"); br.inputs["Scale"].default_value = 1.; br.inputs["Brick Width"].default_value = 2.6; br.inputs["Row Height"].default_value = 3.; br.inputs["Mortar Size"].default_value = .95; br.inputs["Color1"].default_value = (0, 0, 0, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1); br.offset = 0; cx = ev.n("CombineXYZ"); sq = ev.n("SeparateXYZ"); ev.l(ev.k.outputs["Object"], sq.inputs[0]); oi = ev.n("ObjectInfo"); ev.l(ev.mat("ADD", ev.mat("ADD", sq.outputs[0], sq.outputs[1]), ev.mat("MULTIPLY", oi.outputs["Random"], 700.)), cx.inputs[0]); ev.l(sq.outputs[2], cx.inputs[1]); ev.l(cx.outputs[0], br.inputs["Vector"]); ya = ev.ramp(br.outputs[0], (.80, 0.), (.86, 1.)); ev.set(renk=(.035, .036, .042), puruz=.8, isik=ev.ramp(oi.outputs["Random"], (0., (1., .52, .18)), (.6, (1., .68, .36)), (1., (.70, .82, 1.))), isikg=ev.mat("MULTIPLY", ya, 1.3)); ev = ev.m
    for i in range(170): d = R.uniform(150, 520); x = R.uniform(-1, 1) * d * .95; h = R.uniform(7, 17) + (R.random() < .10) * R.uniform(8, 22) + (d - 150) * .035; kutu("ev", (R.uniform(9, 20), R.uniform(9, 16), h), (x, d, G0 + h / 2 + (d - 150) * .030), ev, 0)
    tp = boya("tepe", (.010, .014, .016), .95, .2, .05); n = 120; v, f = [], []
    for k, (d, hh, oz) in enumerate(((720, 46, 1.), (1300, 105, 2.))):
        a = len(v)
        for i in range(n + 1): x = (i / n - .5) * d * 2.6; h = hh * (.55 + .75 * noise.fractal(Vector((x * .0035 + oz * 9, oz, 0)), 1., 2., 6)); v += [(x, d, G0 - 5), (x, d, G0 + max(4, h))]
        f += [(a + 2 * i, a + 2 * i + 2, a + 2 * i + 3, a + 2 * i + 1) for i in range(n)]
    nesne("tepeler", v, f, tp, False)
    # ── projektör direkleri ──
    I = {"projektor": [], "gece": [], "safak": [], "tribun": []}; lm = isiyan("plamba", (.82, .93, 1.), 260.)
    for x, yy in DIR:
        z = G0 + (KULE if yy > 50 else 26.5); P = bos("direk", (x, yy, z)); he = Vector((x * .25, 48, G0)); q = (he - Vector((x, yy, z))).to_track_quat("-Y", "Z").to_euler(); P.rotation_euler = q
        for k in (-.7, .7): boru("govde", [(x + k, yy, G0), (x + k * .5, yy, z)], .20, cel)
        for j in range(9 if yy > 50 else 17): zz = G0 + 1 + j * 1.45; boru("cap", [(x - .7, yy, zz), (x + .6, yy, zz + 1.4)], .05, cel)
        bag(kutu("pkasa", (5.6, .25, 3.4), (0, .25, 0), cel, .03), P)
        for a in range(6):
            for b in range(4): g = bag(kutu("pl", (.62, .10, .52), (-2.15 + a * .86, 0, -1.2 + b * .80), lm, .02), P); g.visible_diffuse = g.visible_glossy = False if yy < 50 else True; g.visible_shadow = False; g.visible_diffuse = False; g.visible_volume_scatter = False
        l = bpy.data.lights.new("spot", "SPOT"); l.energy = 420000; l.spot_size = math.radians(92); l.spot_blend = .8; l.shadow_soft_size = 1.6; l.color = (.80, .92, 1.); o = bpy.data.objects.new("spot", l); col.objects.link(o); o.location = Vector((x, yy, z)) + (he - Vector((x, yy, z))).normalized() * .8; o.rotation_euler = (he - Vector((x, yy, z))).to_track_quat("-Z", "Y").to_euler(); I["projektor"].append(o)
    I["gece"] = [alan("ay", (-60, 30, 160), (0, 60, 0), 90, 90, 60000, (.18, .30, .75))]
    for i in range(12): I["tribun"].append(alan("tr", (-52.2 + i * 9.5, ust - 3.2, cz_ - .2), (-52.2 + i * 9.5, ust - 6, tz), 1.2, .4, 420, kelvin(2900)))
    # sis
    hz = bpy.data.materials.new("sis"); hz.use_nodes = True; tt = hz.node_tree; tt.nodes.clear(); vo = tt.nodes.new("ShaderNodeVolumePrincipled"); vo.inputs["Density"].default_value = .00068; vo.inputs["Anisotropy"].default_value = .55; vo.inputs["Color"].default_value = (.85, .90, 1., 1); tt.links.new(vo.outputs[0], tt.nodes.new("ShaderNodeOutputMaterial").inputs["Volume"]); b = kutu("sis", (420, 330, 70), (0, 168, G0 + 34), hz, 0); I["sis"] = [b]
    k = bpy.data.cameras.new("goz"); k.lens = 20.; k.sensor_width = 36; k.clip_end = 3000; ko = bpy.data.objects.new("goz", k); col.objects.link(ko); ko.location = (.0, -.660, 1.300); ko.rotation_euler = (Vector((.0, .5, .900)) - Vector(ko.location)).to_track_quat("-Z", "Y").to_euler(); S.camera = ko; return I
def cizim(cik, en, ornek, isik, I):
    S = bpy.context.scene; hep = isik == "hepsi"; n = lambda a: hep or a in isik.split(","); S.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0 if n("safak") else .0; b = bpy.data.materials
    def g(ad, v): [q for q in b[ad].node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = v
    g("plamba", 260. if n("projektor") else 0.); g("tlamba", 26. if n("tribun") else 0.); g("panoisik", 2.4 if n("tribun") else 0.)
    if isik != 'maske' and not n("gece"): [b["ev"].node_tree.links.remove(l) for l in list(b["ev"].node_tree.links) if l.to_socket.name == "Emission Strength"]; g("ev", 0.)
    if isik == "maske":
        siy, bey = isiyan("ms", (0, 0, 0), 0.), isiyan("mb", (1, 1, 1), 1.); siy_, bey_ = siy, bey
        for o in bpy.data.objects:
            if o.type in ("MESH", "CURVE", "FONT"): o.data.materials.clear(); o.data.materials.append(bey if o.name.startswith("koltuk0") else siy)
        n = lambda a: False; ornek = 32
    sis = I.pop("sis"); S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = ornek; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.volume_bounces = 0; c.transparent_max_bounces = 8; c.volume_max_steps = 64; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6.; S.render.film_transparent = False; sis[0].hide_render = not n("projektor")
    for ad, l in I.items():
        for o in l: o.hide_render = not n(ad)
    S.render.resolution_x = en; S.render.resolution_y = round(en * .625); S.render.use_border = True; S.render.use_crop_to_border = True; S.render.border_min_x = 0; S.render.border_max_x = 1; S.render.border_min_y = .50; S.render.border_max_y = 1.; f = S.render.image_settings; f.file_format = "OPEN_EXR"; f.color_depth = "16"; S.view_settings.view_transform = "Standard"; S.render.filepath = cik; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    import time; t = time.time(); I = kur(); cizim(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], I); print("SÜRE", round(time.time() - t, 1))
