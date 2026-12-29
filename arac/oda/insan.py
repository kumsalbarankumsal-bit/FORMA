"""İNSAN · salondaki hocalar. MakeHuman verisinden (temel ağ, hedefler, kıyafet, saç, ten) kişi kurar; pozu ve hareketi sayıyla verir.
Veri depoda değildir: MH ortam değişkeni makehuman-data paketinin data klasörünü gösterir (Ubuntu: makehuman-data 1.1.1). Çizilen resimler serbesttir (bkz. public/salon/KAYNAK.txt).
Yerel düzen: x kişinin solu, -y baktığı yön, z yukarı; birim metre."""
import bpy, json, math, os
import numpy as np
from ortak import C, M
MH = os.environ.get("MH", "/home/user/wt/v84/insan/mh/usr/share/makehuman/data") + "/"
_B = {}
def _yukle():
    if _B: return _B
    b = np.load(MH + "3dobjs/base.npz"); _B["v"] = b["coord"].astype(np.float64); _B["fv"] = b["fvert"].astype(int); _B["fu"] = b["fuvs"].astype(int); _B["uv"] = b["texco"]
    ad = []; s = b["fgstr"].tobytes().decode("latin1"); i = list(b["fgidx"]) + [len(s)]; ad = [s[i[k]:i[k + 1]] for k in range(len(i) - 1)]; _B["grup"] = np.array(ad)[b["group"]]
    _B["t"] = np.load(MH + "targets.npz"); _B["ts"] = set(k[:-6] for k in _B["t"].files if k.endswith(".index"))
    k = json.load(open(MH + "rigs/default.mhskel")); _B["kem"] = k["bones"]; _B["ek"] = {a: np.array(q) for a, q in k["joints"].items()}; w = json.load(open(MH + "rigs/default_weights.mhw"))["weights"]
    n = len(_B["v"]); _B["kad"] = KEM; W = np.zeros((n, len(KEM)))
    for a, l in w.items():
        h = KEMNO[_es(a)]
        if l: l = np.array(l); np.add.at(W[:, h], l[:, 0].astype(int), l[:, 1])
    top = W.sum(1); W[top <= 0, KEMNO["root"]] = 1; W /= W.sum(1, keepdims=True); _B["w"] = W
    return _B
SPINE = ["spine05", "spine04", "spine03", "spine02", "spine01"]; BOYUN = ["neck01", "neck02", "neck03"]
KEM = ["root"] + SPINE + BOYUN + ["head", "jaw", "eye.L", "eye.R", "orbicularis03.L", "orbicularis03.R"]
for _s in ("L", "R"): KEM += [f"clavicle.{_s}", f"shoulder01.{_s}", f"kol1.{_s}", f"kol2.{_s}", f"on1.{_s}", f"on2.{_s}", f"el.{_s}", f"but.{_s}", f"bal.{_s}", f"ayak.{_s}"] + [f"finger{i}-{j}.{_s}" for i in range(1, 6) for j in range(1, 4)]
KEMNO = {a: i for i, a in enumerate(KEM)}
def _es(a):
    if a in KEMNO: return a
    s = a[-2:] if a[-2:] in (".L", ".R") else ""; k = a[:-2] if s else a
    e = {"upperarm01": "kol1", "upperarm02": "kol2", "lowerarm01": "on1", "lowerarm02": "on2", "wrist": "el", "upperleg01": "but", "upperleg02": "but", "lowerleg01": "bal", "lowerleg02": "bal", "foot": "ayak"}
    if k in e: return e[k] + s
    if k.startswith("metacarpal"): return "el" + s
    if k.startswith("toe"): return "ayak" + s
    if k == "breast": return "spine02"
    if k == "pelvis": return "root"
    return "head"
def _hedef(v, ad, g):
    B = _B; a = "targets/" + ad
    if a not in B["ts"]: raise KeyError(ad)
    v[B["t"][a + ".index"].astype(int)] += B["t"][a + ".vector"].astype(np.float64) * 1e-3 * g
def bl(v): v = np.asarray(v); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1) * .1
def birim(v): v = np.asarray(v, float); return v / max(1e-9, np.linalg.norm(v))
def don(eks, a):
    x, y, z = birim(eks); c, s = math.cos(a), math.sin(a); t = 1 - c
    return np.array([[t * x * x + c, t * x * y - s * z, t * x * z + s * y], [t * x * y + s * z, t * y * y + c, t * y * z - s * x], [t * x * z - s * y, t * y * z + s * x, t * z * z + c]])
RX = lambda a: don((1, 0, 0), a); RY = lambda a: don((0, 1, 0), a); RZ = lambda a: don((0, 0, 1), a)
def cer(u, n): u = birim(u); n = np.asarray(n, float); n = birim(n - u * (n @ u)); return np.stack([u, n, np.cross(u, n)], 1)
def kuat(R):
    t = np.trace(R)
    if t > 0: s = math.sqrt(t + 1) * 2; return np.array([.25 * s, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s])
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2; q = np.zeros(4); q[0] = (R[k, j] - R[j, k]) / s; q[1 + i] = .25 * s; q[1 + j] = (R[j, i] + R[i, j]) / s; q[1 + k] = (R[k, i] + R[i, k]) / s; return q
def kcarp(a, b): w1, v1, w2, v2 = a[..., :1], a[..., 1:], b[..., :1], b[..., 1:]; return np.concatenate([w1 * w2 - (v1 * v2).sum(-1, keepdims=True), w1 * v2 + w2 * v1 + np.cross(v1, v2)], -1)
def _mhclo(d):
    f = [x for x in os.listdir(MH + d) if x.endswith(".mhclo")][0]; al = {}; V = []; sil = []; dur = ""
    for s in open(f"{MH}{d}/{f}", encoding="latin1"):
        p = s.split()
        if not p or s[0] == "#": continue
        if p[0] == "verts": dur = "v"; continue
        if p[0] == "delete_verts": dur = "d"; continue
        if dur == "v" and (p[0].lstrip("-").isdigit()):
            V.append([int(p[0])] * 3 + [1, 0, 0, 0, 0, 0] if len(p) == 1 else [float(q) for q in p[:9]]); continue
        if dur == "d" and p[0].isdigit():
            i = 0
            while i < len(p):
                if i + 2 < len(p) and p[i + 1] == "-": sil += range(int(p[i]), int(p[i + 2]) + 1); i += 3
                else: sil.append(int(p[i])); i += 1
            continue
        al[p[0]] = p[1:]
    return al, np.array(V, float), sil, f[:-6]
def _mhmat(d, ad):
    r = {}
    for s in open(f"{MH}{d}/{ad}", encoding="latin1"):
        p = s.split()
        if len(p) > 1 and p[0] in ("diffuseTexture", "normalmapTexture"): r[p[0]] = os.path.normpath(f"{MH}{d}/{p[1]}")
    return r
def _resim(m, yol, renk=True):
    t = m.n("TexImage"); t.image = bpy.data.images.load(yol, check_existing=True); t.image.colorspace_settings.name = "sRGB" if renk else "Non-Color"; m.l(m.k.outputs["UV"], t.inputs[0]); return t
class Insan:
    def __init__(s, ad, erkek=1., irk=(("caucasian", 1.),), yas=.3, kas=0., kilo=0., boy=0., yuz=(), ten="middleage_caucasian_male", tenkoyu=1., sac="short02", sacrenk=(1, 1, 1), sakal=0., kiyafet=(("male_elegantsuit01", (1, 1, 1), 1.),), ayakkabi="shoes03", kasi="eyebrow001", goz="brown", gozluk=False):
        B = _yukle(); v = B["v"].copy(); s.ad = ad; s.par = []; g = [("male", erkek), ("female", 1 - erkek)]; ya = [("young", 1 - yas), ("old", yas)]
        ks = [("minmuscle", max(0, -kas)), ("averagemuscle", 1 - abs(kas)), ("maxmuscle", max(0, kas))]; kl = [("minweight", max(0, -kilo)), ("averageweight", 1 - abs(kilo)), ("maxweight", max(0, kilo))]
        for gn, gw in g:
            for yn, yw in ya:
                if gw * yw < 1e-4: continue
                for i, iw in irk: _hedef(v, f"macrodetails/{i}-{gn}-{yn}", gw * yw * iw)
                for kn, kw in ks:
                    for ln, lw in kl:
                        w = gw * yw * kw * lw
                        if w < 1e-4: continue
                        _hedef(v, f"macrodetails/universal-{gn}-{yn}-{kn}-{ln}", w)
                        if abs(boy) > 1e-3:
                            try: _hedef(v, f"macrodetails/height/{gn}-{yn}-{kn}-{ln}-{'max' if boy > 0 else 'min'}height", w * abs(boy))
                            except KeyError: pass
        for a, w in yuz:
            try: _hedef(v, a, w)
            except KeyError: print("hedef yok:", a)
        s.mv = v; s.V = bl(v); s.V[:, 2] -= s.V[B["ek"]["foot.L____tail"], 2].min() - .02 if "foot.L____tail" in B["ek"] else s.V[:, 2].min()
        kay = bl(v)[:, 2] - s.V[:, 2]; s.J = lambda j: s.V[B["ek"][j]].mean(0); kb = lambda b, u="head": s.J(B["kem"][b][u])
        H = {"root": kb("root")}
        for b in SPINE + BOYUN + ["head", "jaw", "eye.L", "eye.R", "orbicularis03.L", "orbicularis03.R"]: H[b] = kb(b)
        for q in ("L", "R"):
            for b in ("clavicle", "shoulder01"): H[f"{b}.{q}"] = kb(f"{b}.{q}")
            H[f"kol1.{q}"] = H[f"kol2.{q}"] = kb(f"upperarm01.{q}"); H[f"on1.{q}"] = H[f"on2.{q}"] = kb(f"lowerarm01.{q}"); H[f"el.{q}"] = kb(f"wrist.{q}"); H[f"but.{q}"] = kb(f"upperleg01.{q}"); H[f"bal.{q}"] = kb(f"lowerleg01.{q}"); H[f"ayak.{q}"] = kb(f"foot.{q}")
            for i in range(1, 6):
                for j in range(1, 4): H[f"finger{i}-{j}.{q}"] = kb(f"finger{i}-{j}.{q}")
        s.H = H; s.uc = {f"{i}.{q}": kb(f"finger{i}-3.{q}", "tail") for i in range(1, 6) for q in ("L", "R")}
        s.ana = {"root": None, "spine05": "root", "spine04": "spine05", "spine03": "spine04", "spine02": "spine03", "spine01": "spine02", "neck01": "spine01", "neck02": "neck01", "neck03": "neck02", "head": "neck03", "jaw": "head", "eye.L": "head", "eye.R": "head", "orbicularis03.L": "head", "orbicularis03.R": "head"}

        # beden
        sil = set(); parca = []
        for k, renk, *k2 in kiyafet: al, X, dl, dos = _mhclo("clothes/" + k); sil |= set(dl); parca.append(("k", "clothes/" + k, al, X, dos, renk, k2))
        if ayakkabi: al, X, dl, dos = _mhclo("clothes/" + ayakkabi); sil |= set(dl); parca.append(("a", "clothes/" + ayakkabi, al, X, dos, (1, 1, 1), []))
        if sac: al, X, dl, dos = _mhclo("hair/" + sac); parca.append(("s", "hair/" + sac, al, X, dos, sacrenk, []))
        if kasi: al, X, dl, dos = _mhclo("eyebrows/" + kasi); parca.append(("b", "eyebrows/" + kasi, al, X, dos, sacrenk, []))
        al, X, dl, dos = _mhclo("eyelashes/eyelashes01"); parca.append(("b", "eyelashes/eyelashes01", al, X, dos, (.2, .15, .12), []))
        al, X, dl, dos = _mhclo("eyes/high-poly"); parca.append(("g", "eyes/high-poly", al, X, dos, (1, 1, 1), []))
        gv = B["grup"] == "body"; sd = np.zeros(len(v), bool); sd[list(sil)] = True; gv &= ~sd[B["fv"]].all(1); s._ag("ten", s.V, B["w"], B["fv"][gv], B["fu"][gv], B["uv"], s._ten(ten, tenkoyu, sakal), 1)
        for tur, d, al, X, dos, renk, k2 in parca:
            iv = X[:, :3].astype(int); w = X[:, 3:6]; o = X[:, 6:9].copy()
            for e, a in enumerate("xyz"):
                q = al.get(f"{a}_scale")
                if q: o[:, e] *= abs(v[int(q[0]), e] - v[int(q[1]), e]) / float(q[2])
            P = (v[iv] * w[..., None]).sum(1) + o; P = bl(P); P[:, 2] -= kay[0]; Wp = np.clip((B["w"][iv] * w[..., None]).sum(1), 0, None); Wp /= np.maximum(1e-9, Wp.sum(1, keepdims=True))
            if tur in ("s", "b"): Wp[:] = 0; Wp[:, KEMNO["head"]] = 1
            if tur == "b" and "lash" in d: ust = P[:, 2] > (H["eye.L"][2]); sol = P[:, 0] > 0; Wp[:] = 0; Wp[ust & sol, KEMNO["orbicularis03.L"]] = 1; Wp[ust & ~sol, KEMNO["orbicularis03.R"]] = 1; Wp[~ust, KEMNO["head"]] = 1
            if tur == "g": Wp[:] = 0; Wp[P[:, 0] > 0, KEMNO["eye.L"]] = 1; Wp[P[:, 0] <= 0, KEMNO["eye.R"]] = 1
            z = np.load(f"{MH}{d}/{dos}.npz"); s._ag(tur, P, Wp, z["fvert"].astype(int), z["fuvs"].astype(int), z["texco"], s._mal(tur, d, al, dos, renk, k2, goz), 1 if tur in ("k", "a", "g") else 0)
        s.kisa = {q: (np.linalg.norm(H[f"on1.{q}"] - H[f"kol1.{q}"]), np.linalg.norm(H[f"el.{q}"] - H[f"on1.{q}"]), np.linalg.norm(H[f"bal.{q}"] - H[f"but.{q}"]), np.linalg.norm(H[f"ayak.{q}"] - H[f"bal.{q}"])) for q in ("L", "R")}
        s.el0 = {}
        for q in ("L", "R"): h = birim(H[f"finger3-1.{q}"] - H[f"el.{q}"]); s.el0[q] = cer(h, H[f"finger2-1.{q}"] - H[f"finger5-1.{q}"])
    # ağ
    def _ag(s, tur, P, W, F, FU, UV, mal, sub):
        me = bpy.data.meshes.new(s.ad + tur); F = np.asarray(F); uc = F[:, 3] == F[:, 0]; say = np.where(uc, 3, 4); lo = np.concatenate([f[:n] for f, n in zip(F, say)]); lu = np.concatenate([f[:n] for f, n in zip(FU, say)])
        kul = np.unique(lo); es = np.full(len(P), -1); es[kul] = np.arange(len(kul)); P = P[kul]; W = W[kul]; lo = es[lo]
        me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(len(lo)); me.loops.foreach_set("vertex_index", lo.astype(np.int32)); me.polygons.add(len(F)); bas = np.concatenate([[0], np.cumsum(say)[:-1]]); me.polygons.foreach_set("loop_start", bas.astype(np.int32))
        try: me.polygons.foreach_set("loop_total", say.astype(np.int32))
        except Exception: pass
        L = me.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", np.asarray(UV)[lu].astype(np.float32).ravel()); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(mal)
        o = bpy.data.objects.new(s.ad + "_" + tur, me); C.scene.collection.objects.link(o)
        if sub: q = o.modifiers.new("s", "SUBSURF"); q.levels = 0; q.render_levels = sub
        N = np.argsort(-W, 1)[:, :6]; w = np.take_along_axis(W, N, 1); w /= w.sum(1, keepdims=True); s.par.append((o, P, N, w, tur))
    # malzeme
    def _ten(s, ten, koyu, sakal):
        f = [x for x in os.listdir(MH + "skins/" + ten) if x.endswith(".mhmat")][0]; r = _mhmat("skins/" + ten, f); m = M(s.ad + "ten"); t = _resim(m, r["diffuseTexture"]); c = m.kar(1., t.outputs[0], (koyu, koyu, koyu), "MULTIPLY"); k = m.kor((1, 1, 1)); g = m.gur(k, 240, 4, .6); g2 = m.gur(k, 14, 4, .6)
        if sakal > 0:
            ay = m.n("SeparateXYZ"); m.l(m.k.outputs["Object"], ay.inputs[0]); a = s.H["jaw"]; alt = m.ramp(ay.outputs[2], (0, 1), (1, 1)); z0 = float(a[2] - .012); f1 = m.n("MapRange"); f1.inputs[1].default_value = z0 + .016; f1.inputs[2].default_value = z0 - .02; m.l(ay.outputs[2], f1.inputs[0]); f2 = m.n("MapRange"); f2.inputs[1].default_value = z0 - .105; f2.inputs[2].default_value = z0 - .075; m.l(ay.outputs[2], f2.inputs[0]); f3 = m.n("MapRange"); y0 = float(s.H["head"][1]); f3.inputs[1].default_value = y0 + .012; f3.inputs[2].default_value = y0 - .03; m.l(ay.outputs[1], f3.inputs[0])
            s.sakalkutu = 1; w = m.mat("MULTIPLY", m.mat("MULTIPLY", f1.outputs[0], f2.outputs[0]), f3.outputs[0]); w = m.mat("MULTIPLY", w, m.mat("ADD", m.mat("MULTIPLY", g, .7), .45)); c = m.kar(m.mat("MULTIPLY", w, sakal), c, (.045, .032, .026))
        m.b.inputs["Subsurface Radius"].default_value = (1., .32, .16); m.b.inputs["Subsurface Scale"].default_value = .008
        return m.set(renk=c, puruz=m.mat("ADD", m.mat("MULTIPLY", g2, .16), .38), sss=.32, yansi=.42, normal=m.kab(g, .10, .0006))
    def _mal(s, tur, d, al, dos, renk, k2, goz):
        mm = al.get("material", [dos + ".mhmat"])[0]; r = {}
        try: r = _mhmat(d, mm)
        except OSError: pass
        m = M(s.ad + tur + dos)
        if tur == "g":
            y = f"{MH}eyes/materials/{goz}_eye.png"; t = _resim(m, y if os.path.exists(y) else r["diffuseTexture"]); return m.set(renk=t.outputs[0], puruz=.06, vernik=1., vpuruz=.02, alfa=t.outputs[1])
        t = _resim(m, r["diffuseTexture"]) if "diffuseTexture" in r else None
        if tur in ("s", "b"):
            k = t.outputs[0]
            if max(renk) > 2.5: q = m.n("RGBToBW"); m.l(k, q.inputs[0]); k = m.kar(.92, k, q.outputs[0])   # ağarmış saç: kahverengisi süzülür
            c = m.kar(1., k, renk, "MULTIPLY"); m.b.inputs["Anisotropic"].default_value = .35; g = m.gur(m.kor((90, 90, 14)), 6., 4, .7); return m.set(renk=m.kar(.55, c, m.ramp(g, (.30, .45), (.70, 1.35)), "MULTIPLY"), puruz=.62 if tur == "s" else .75, alfa=t.outputs[1], yansi=.16, normal=m.kab(g, .55, .0022))
        k = m.kor((1, 1, 1)); g = m.gur(k, 900, 3, .7); c = t.outputs[0] if t else m.kar(1., (1, 1, 1), (1, 1, 1))
        if tur == "k":
            gr = m.n("RGBToBW"); m.l(c, gr.inputs[0]); kk = k2[0] if k2 else 1.; tek = k2[1] if len(k2) > 1 else 0.; hs = m.kar(1., gr.outputs[0], renk, "MULTIPLY"); c = m.kar(tek, m.kar(1., c, renk, "MULTIPLY"), hs); c = m.kar(1., c, (kk, kk, kk), "MULTIPLY"); c = m.kar(.35, c, m.kar(1., c, m.ramp(g, (.3, .6), (.7, 1.25)), "MULTIPLY"))
        n = None
        if "normalmapTexture" in r and os.path.exists(r["normalmapTexture"]): q = m.n("NormalMap"); q.inputs[0].default_value = .8; m.l(_resim(m, r["normalmapTexture"], False).outputs[0], q.inputs[1]); n = q.outputs[0]
        return m.set(renk=c, puruz=.82 if tur == "k" else .38, kadife=.25 if tur == "k" else 0., normal=m.kab(g, .12, .0006, n), alfa=t.outputs[1] if t and tur == "k" else 1.)
    def yer(s, x, y, z=0., aci=0.):
        s.M = (np.array([x, y, z]), RZ(aci));
        for o, *_ in s.par: o.location = (x, y, z); o.rotation_euler = (0, 0, aci)
        return s
    def dunya(s, p): return s.M[0] + s.M[1] @ np.asarray(p)
    def ic(s, p): return s.M[1].T @ (np.asarray(p, float) - s.M[0])
    # poz: p sözlüğü. kalca (y, z), egil, don, yan, bas (eğ, dön, yat), eller {q: (bilek, yön, içyan, dirsek ipucu, kıvrım)}, ayak {q: (y, z, x)}
    def poz(s, p):
        H = s.H; R, T = {}, {}; k = np.array([p.get("kx", 0.), p.get("ky", 0.), p.get("kz", H["root"][2])]); R["root"] = RZ(p.get("kd", 0.)) @ RX(p.get("kegil", 0.)); T["root"] = k
        def cocuk(b, dR=np.eye(3)): a = s.ana.get(b) or s._ana(b); T[b] = R[a] @ (H[b] - H[a]) + T[a]; R[b] = R[a] @ dR
        eg, dn, ya = p.get("egil", 0.) / 5, p.get("don", 0.) / 5, p.get("yan", 0.) / 5; nf = p.get("nefes", 0.)
        for i, b in enumerate(SPINE): cocuk(b, RZ(dn) @ RY(ya) @ RX(eg * (1.25 - .125 * i) + (nf * .010 if i == 3 else 0)))
        be, bd, by = p.get("bas", (0, 0, 0))
        for b in BOYUN: cocuk(b, RZ(bd * .2) @ RY(by * .2) @ RX(be * .2))
        cocuk("head", RZ(bd * .4) @ RY(by * .4) @ RX(be * .4)); cocuk("jaw", RX(p.get("cene", 0.))); gx, gz = p.get("goz", (0., 0.)); kp = p.get("kapak", 0.)
        for q in ("L", "R"): cocuk(f"eye.{q}", RZ(gz) @ RX(gx)); cocuk(f"orbicularis03.{q}", RX(kp))
        for q, yo in (("L", 1), ("R", -1)):
            om = p.get("omuz", {}).get(q, (0., 0.)); cocuk(f"clavicle.{q}", RY(-yo * (om[0] + nf * .012)) @ RZ(yo * -om[1])); cocuk(f"shoulder01.{q}")
            a, b = s.kisa[q][:2]; S = R[f"shoulder01.{q}"] @ (H[f"kol1.{q}"] - H[f"shoulder01.{q}"]) + T[f"shoulder01.{q}"]
            e = p["eller"][q]; W = np.asarray(e[0], float); d = W - S; L = min(np.linalg.norm(d), (a + b) * .995); u = birim(d); W = S + u * L; c = (a * a + L * L - b * b) / (2 * L); h = math.sqrt(max(1e-6, a * a - c * c)); ip = np.asarray(e[3], float); ip = birim(ip - u * (ip @ u)); E = S + u * c + ip * h
            u0, f0 = birim(H[f"on1.{q}"] - H[f"kol1.{q}"]), birim(H[f"el.{q}"] - H[f"on1.{q}"]); n0 = birim(np.cross(u0, (0, -1, 0))); u1, f1 = birim(E - S), birim(W - E); n1 = birim(np.cross(u1, f1)); Ru = cer(u1, n1) @ cer(u0, n0).T; Rf = cer(f1, n1) @ cer(f0, n0).T; Re = cer(e[1], e[2]) @ s.el0[q].T
            def burgu(Ra, Rb, eks, k): D = Rb @ Ra.T; w = kuat(D); a_ = 2 * math.atan2(float(w[1:] @ eks), float(w[0])); a_ = (a_ + math.pi) % (2 * math.pi) - math.pi; return don(eks, a_ * k) @ Ra
            Rs = R[f"shoulder01.{q}"]; R[f"kol2.{q}"] = Ru; R[f"kol1.{q}"] = burgu(Ru, cer(u1, Rs @ n0) @ cer(u0, n0).T, u1, .55); T[f"kol1.{q}"] = T[f"kol2.{q}"] = S; R[f"on1.{q}"] = burgu(Rf, Re, f1, .22); R[f"on2.{q}"] = burgu(Rf, Re, f1, .70); T[f"on1.{q}"] = T[f"on2.{q}"] = E; R[f"el.{q}"] = Re; T[f"el.{q}"] = W
            kv = e[4] if len(e) > 4 else {}; yan0 = s.el0[q][:, 1]; dir0 = s.el0[q][:, 0]; nrm = np.cross(dir0, yan0);
            for i in range(1, 6):
                for j in range(1, 4):
                    v = kv.get(i, kv.get(0, (12, 16, 10))); ac = math.radians(v[j - 1]); ek = yan0 if i > 1 else birim(yan0 * .35 + nrm * yo * .9)
                    b_ = f"finger{i}-{j}.{q}"; an = f"el.{q}" if j == 1 else f"finger{i}-{j - 1}.{q}"; T[b_] = R[an] @ (H[b_] - H[an]) + T[an]; R[b_] = R[an] @ don(ek, -yo * ac if i > 1 else -yo * ac * 0 + ac * (-1 if q == "L" else 1) * .6)
            a, b = s.kisa[q][2:]; S = R["root"] @ (H[f"but.{q}"] - H["root"]) + T["root"]; ay = p.get("ayak", {}).get(q, (yo * .12, -.42, .09)); W = np.array(ay[:3], float); d = W - S; L = min(np.linalg.norm(d), (a + b) * .998); u = birim(d); W = S + u * L; c = (a * a + L * L - b * b) / (2 * L); h = math.sqrt(max(1e-6, a * a - c * c)); ip = np.array(p.get("diz", (yo * .10, -1., .75)) if not isinstance(p.get("diz"), dict) else p["diz"][q], float); ip = birim(ip - u * (ip @ u)); K = S + u * c + ip * h
            u0, f0 = birim(H[f"bal.{q}"] - H[f"but.{q}"]), birim(H[f"ayak.{q}"] - H[f"bal.{q}"]); n0 = np.array([1., 0, 0]); u1, f1 = birim(K - S), birim(W - K); n1 = birim(np.cross(f1, u1)) if np.linalg.norm(np.cross(f1, u1)) > .02 else n0; n1 = n1 if n1[0] > 0 else -n1
            R[f"but.{q}"] = cer(u1, n1) @ cer(u0, n0).T; T[f"but.{q}"] = S; R[f"bal.{q}"] = cer(f1, n1) @ cer(f0, n0).T; T[f"bal.{q}"] = K; R[f"ayak.{q}"] = RZ(yo * -.12 + (ay[3] if len(ay) > 3 else 0.)) @ RX(ay[4] if len(ay) > 4 else 0.); T[f"ayak.{q}"] = W
        s.R, s.T = R, T; Q = np.stack([kuat(R[b]) for b in KEM]); t = np.stack([T[b] - R[b] @ H[b] for b in KEM]); D = .5 * kcarp(np.concatenate([np.zeros((len(t), 1)), t], 1), Q)
        for o, P, N, w, tur in s.par:
            q = Q[N]; d = D[N]; i = np.sign((q * q[:, :1]).sum(-1, keepdims=True)); i[i == 0] = 1; q = (q * i * w[..., None]).sum(1); d = (d * i * w[..., None]).sum(1); n = np.linalg.norm(q, axis=1, keepdims=True); q /= n; d /= n
            v = q[:, 1:]; X = P + 2 * np.cross(v, np.cross(v, P) + q[:, :1] * P) + 2 * (q[:, :1] * d[:, 1:] - d[:, :1] * v + np.cross(v, d[:, 1:])); o.data.vertices.foreach_set("co", X.astype(np.float32).ravel()); o.data.update()
        return s
    def _ana(s, b):
        k, q = b.rsplit(".", 1); return {"clavicle": "spine01", "shoulder01": f"clavicle.{q}"}[k]
    def nokta(s, kemik, p): return s.R[kemik] @ (np.asarray(p) - s.H[kemik]) + s.T[kemik]
    def ucu(s, i, q): return s.nokta(f"finger{i}-3.{q}", s.uc[f"{i}.{q}"])
