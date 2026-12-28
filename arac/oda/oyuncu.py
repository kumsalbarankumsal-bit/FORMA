"""SAHADAKİ MAÇ · yağmurda oynayan iki takım, uzaktan. Koşu, eklem açılarından kurulur; bütün hareket T saniyede kendine kapanır, bu yüzden film dikişsiz döner.
python oyuncu.py <klasör> <en> <örnek> <ilk> <son> [adım]   (yol.py aynı maçı koridordan çıkarken gösterir)"""
import sys, os, time, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np; from ortak import *; import disari
FPS, T = 24, 12.0; N = int(FPS * T); G0 = disari.G0; TAU = 2 * math.pi
rng = np.random.default_rng(12); t_ = np.arange(N) / N  # 0..1
def yumusat(a, k):
    """periyodik alçak geçiren süzgeç: k. harmonikten sonrası sönümlenir"""
    F = np.fft.rfft(a, axis=0); n = np.arange(F.shape[0]); w = np.exp(-(n / k) ** 2); return np.fft.irfft(F * (w[:, None] if a.ndim > 1 else w), n=a.shape[0], axis=0)
def salinim(gen, k=3): return sum(gen / (1 + j) * np.sin(TAU * ((j + 1) * t_ + rng.random())) for j in range(k))
# oyunun aktığı yer: kapalı bir eğri (saha orta çizgisi x=0, uzak kenar y=82)
uc = np.array([(-16, 40), (-4, 31), (9, 35), (17, 47), (8, 58), (-6, 52), (-15, 60), (-20, 49)], float)
def kapali(p, n):
    k = len(p); o = np.zeros((n, 2))
    for i in range(n): u = i / n * k; a = int(u); f = u - a; q = [p[(a + j) % k] for j in (-1, 0, 1, 2)]; o[i] = .5 * (2 * q[1] + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (-q[0] + 3 * q[1] - 3 * q[2] + q[3]) * f ** 3)
    return o
B0 = yumusat(kapali(uc, N), 9)
DIZ = [(-24, 26), (-25, 40), (-25, 55), (-23, 70), (-9, 30), (-11, 45), (-10, 60), (6, 34), (9, 50), (5, 66)]  # biz: soldan sağa
RAK = [(22, 28), (24, 42), (24, 55), (21, 69), (8, 38), (11, 47), (9, 62), (-5, 36), (-7, 50), (-3, 64)]
def takim(diz):
    P = []
    for x, y in diz:
        b = np.stack([x + (B0[:, 0]) * .46 + salinim(1.7), y + (B0[:, 1] - 47) * .42 + salinim(1.5)], 1); d = B0 - b; u = np.linalg.norm(d, axis=1); w = .62 * np.exp(-(u / 9.) ** 2); P.append(b + d * w[:, None])
    return P
P = takim(DIZ) + takim(RAK) + [np.stack([B0[:, 0] * .7 + 5 + salinim(1.2), B0[:, 1] * .7 + 9 + salinim(1.2)], 1)]
# birbirinin içinden geçmesinler
for _ in range(60):
    for i in range(21):
        for j in range(i + 1, 21): d = P[i] - P[j]; u = np.linalg.norm(d, axis=1) + 1e-6; k = np.clip(1.5 - u, 0, None) * .25; e = d / u[:, None] * k[:, None]; P[i] = P[i] + e; P[j] = P[j] - e
P = [yumusat(p, 10) for p in P]
# top: her pasta en yakın takım arkadaşı
pas = [0, 38, 74, 112, 150, 186, 222, 256]; tut = []; son = -1
for k in pas: d = [np.linalg.norm(P[i][(k + 10) % N] - B0[(k + 10) % N]) + (99 if i == son else 0) for i in range(10)]; son = int(np.argmin(d)); tut.append(son)
if tut[-1] == tut[0]: tut[-1] = int(np.argsort([np.linalg.norm(P[i][pas[-1]] - B0[pas[-1]]) + (99 if i in (tut[0], tut[-2]) else 0) for i in range(10)])[0])
HIZ = [np.roll(p, -1, 0) - np.roll(p, 1, 0) for p in P]; HIZ = [h * FPS / 2 for h in HIZ]; TOP = np.zeros((N, 3)); UCUS = 17; VUR = {i: [] for i in range(21)}
for s, k in enumerate(pas):
    a, b = tut[s], tut[(s + 1) % len(pas)]; son_ = pas[(s + 1) % len(pas)] + (N if s == len(pas) - 1 else 0); VUR[a].append((son_ - UCUS) % N)
    onu = lambda i, f: P[i][f % N] + HIZ[i][f % N] / (np.linalg.norm(HIZ[i][f % N]) + 1.2) * .62
    for f in range(k, son_):
        if f < son_ - UCUS: q = onu(a, f); z = .11 + .03 * abs(math.sin(f * .5))
        else: u = (f - son_ + UCUS) / UCUS; q = onu(a, son_ - UCUS) * (1 - u) + onu(b, son_) * u; z = .11 + (1.1 if s % 3 == 1 else .10) * 4 * u * (1 - u)
        TOP[f % N] = (q[0], q[1], z)
def yon(i):
    v = HIZ[i]; s = np.linalg.norm(v, axis=1); top = TOP[:, :2] - P[i]; top /= np.linalg.norm(top, axis=1)[:, None] + 1e-6; w = np.clip(s / 2.4, 0, 1)[:, None]; d = v / (s[:, None] + .3) * w + top * (1 - w) * .9; d = yumusat(d, 22); return np.unwrap(np.arctan2(d[:, 1], d[:, 0])), s
# ── gövde ── eklemler: kalça, diz, omuz, dirsek. Boy 1,80
UST, ALT, AYAK = .44, .43, .085
def kapsul(ad, p, mal, ex=1., ey=1., n=12):
    """p: (z, r[, x çarpanı]) kesitleri, aşağı doğru"""
    v = [(q[1] * ex * (q[2] if len(q) > 2 else 1.) * math.cos(TAU * i / n), q[1] * ey * math.sin(TAU * i / n), q[0]) for q in p for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(p) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(p) - 1) * n, len(p) * n))[::-1]]; o = nesne(ad, v, f, mal); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return o
def oyuncu(no, mf, ms, mc, mt, mk, sac):
    """mf forma, ms şort, mc çorap, mt ten, mk krampon. Döner: parçalar sözlüğü"""
    o = {}; A = f"o{no}"
    o["kalca"] = kapsul(A + "kalca", [(.13, .125), (.08, .150), (-.02, .168), (-.10, .165)], ms, 1., .74); o["govde"] = kapsul(A + "govde", [(.60, .055), (.565, .105), (.53, .172), (.44, .186), (.30, .168), (.15, .152, 1.20), (.02, .162, 1.58), (-.035, .162, 1.64)], mf, .66, 1.06, 16); o["bas"] = kapsul(A + "bas", [(.285, .02), (.27, .062), (.22, .090), (.15, .094), (.09, .078), (.055, .058), (.02, .052), (-.03, .060)], mt, 1., .84); s = kapsul(A + "sac", [(.295, .02), (.282, .068), (.235, .097), (.17, .099), (.13, .090)], sac, 1.02, .88); s.parent = o["bas"]; s.location = (-.010, 0, 0)
    for y in "SG":
        o["ust" + y] = kapsul(A + "ust" + y, [(.03, .085), (-.06, .098), (-.20, .088), (-.34, .066), (-UST, .058)], mt, 1.05, .95); q = kapsul(A + "sort" + y, [(.05, .100), (-.05, .118), (-.18, .118), (-.27, .114)], ms, 1.05, .98); q.parent = o["ust" + y]
        o["alt" + y] = kapsul(A + "alt" + y, [(.02, .056), (-.06, .062), (-.15, .066), (-.26, .054), (-.38, .040), (-ALT, .040)], mc, 1.05, .95); o["ayak" + y] = kapsul(A + "ayak" + y, [(.10, .036), (.03, .046), (-.04, .050), (-.12, .046), (-.175, .026)], mk, .80, 1., 10)
        o["kol" + y] = kapsul(A + "kol" + y, [(.03, .050), (-.03, .058), (-.12, .052), (-.20, .043), (-.29, .038)], mt); q = kapsul(A + "yen" + y, [(.045, .058), (-.03, .072), (-.12, .070), (-.19, .068)], mf); q.parent = o["kol" + y]; o["on" + y] = kapsul(A + "on" + y, [(.02, .038), (-.06, .042), (-.17, .034), (-.25, .028), (-.29, .036), (-.35, .034), (-.40, .020)], mt)
    return o
def Rz(a): return Matrix.Rotation(a, 4, "Z")
def Ry(a): return Matrix.Rotation(a, 4, "Y")
def Rx(a): return Matrix.Rotation(a, 4, "X")
def Tr(x, y, z): return Matrix.Translation((x, y, z))
def poz(o, x, y, bak, faz, v, egim, vur=0.):
    """bir karedeki bütün parçaların yeri. +X ileri. vur: şut/pas salınımı 0..1"""
    a = min(1., max(.0, v / 5.6)) ** .8; sn, cs = math.sin, math.cos; al = {}
    def bacak(f, vv):
        h = a * (math.radians(36) * sn(f) + math.radians(10)) + vv * math.radians(62); k = math.radians(9) + a * math.radians(92) * max(0., cs(f + .35)) ** 1.5 + abs(vv) * math.radians(28) * (vv < 0); b = -a * math.radians(30) * max(0., sn(f + 2.75)) ** 2 + math.radians(4); return h, k, b
    bS, bG = bacak(faz, vur), bacak(faz + math.pi, 0.); boy = lambda q: UST * cs(q[0]) + ALT * cs(q[0] - q[1]); z = max(boy(bS), boy(bG)) + AYAK + a * .030 * max(0, cs(2 * faz + .8)); kok = Tr(x, y, G0 + z) @ Rz(bak); M_ = {}
    kl = kok @ Rz(a * .16 * sn(faz)) @ Rx(egim); M_["kalca"] = kl; gv = kl @ Tr(0, 0, .09) @ Ry(a * .20 + .03) @ Rz(-a * .36 * sn(faz)); M_["govde"] = gv; M_["bas"] = gv @ Tr(.015, 0, .60) @ Ry(-a * .12) @ Rz(a * .20 * sn(faz))
    for y, s, b in (("S", 1, bS), ("G", -1, bG)):
        u = kl @ Tr(0, s * .092, -.03) @ Ry(-b[0]) @ Rx(-s * .03); M_["ust" + y] = u; l = u @ Tr(0, 0, -UST) @ Ry(b[1]); M_["alt" + y] = l; M_["ayak" + y] = l @ Tr(.035, 0, -ALT - .030) @ Ry(-math.pi / 2 + b[2] - (b[0] - b[1]) * .0) @ Tr(0, 0, 0)
        f = faz + (math.pi if s > 0 else 0); om = a * math.radians(40) * sn(f) - a * math.radians(6); dk = math.radians(22) + a * math.radians(66) + a * math.radians(16) * sn(f); q = gv @ Tr(0, s * .195, .50) @ Rx(s * (.11 + .06 * (1 - a))) @ Ry(-om); M_["kol" + y] = q; M_["on" + y] = q @ Tr(0, 0, -.29) @ Ry(-dk) @ Rx(-s * .30 * a)
    return M_
def kur_mac(kaydir=0, ilk=0, son=N):
    """oyuncuları ve topu kurar, ilk..son karelerine anahtar koyar. kaydir: sahne karesi f'de maçın (f + kaydir) karesi oynar"""
    R = random.Random(21); ten = [boya("ten%d" % i, c, .50, .05, 60, vernik=.25) for i, c in enumerate(((.42, .24, .16), (.30, .15, .09), (.10, .045, .025), (.50, .31, .22)))]; sac = [boya("sac%d" % i, c, .55, .3, 200) for i, c in enumerate(((.012, .009, .007), (.05, .028, .014), (.16, .10, .05)))]; fB, fR, fH = kumas("formaBiz", (.70, .70, .68), 260, guc=.3), kumas("formaRakip", (.34, .012, .020), 260, guc=.3), kumas("formaHakem", (.60, .52, .03), 260, guc=.3); kS, bS = kumas("sortKoyu", (.016, .018, .024), 260, guc=.3), kumas("sortBeyaz", (.46, .46, .45), 260, guc=.3); kr = [boya("krampon%d" % i, c, .3, .05, 60, vernik=.5) for i, c in enumerate(((.02, .02, .022), (.55, .55, .52), (.60, .16, .02)))]; ST = {}
    for i in range(21): biz, hk = i < 10, i == 20; ST[i] = oyuncu(i, fH if hk else fB if biz else fR, kS if biz or hk else bS, fB if biz else kS if hk else fR, R.choice(ten), R.choice(kr), R.choice(sac))
    top = nesne("top", *_kure(.11), boya("topb", (.72, .72, .70), .35, .05, 20, .4, (.03, .03, .035), .4)); D = {}
    for i in range(21):
        ac, h = yon(i); L = 1.25 + .40 * h; dq = h / FPS / L * TAU; tam = max(1, round(dq.sum() / TAU)); faz = np.concatenate([[0], np.cumsum(dq)[:-1]]) * (tam * TAU / dq.sum()) + i * 1.7; dv = yumusat((np.roll(ac, -1) - np.roll(ac, 1) + (np.roll(ac, -1) - np.roll(ac, 1) > 3) * -(ac[-1] - ac[0]) * 0) * FPS / 2, 12) if False else np.zeros(N); D[i] = (ac, h, faz)
    def vurus(i, m):
        s = 0.
        for k in VUR[i]: d = ((m - k + N / 2) % N) - N / 2; s += -math.exp(-((d + 5) / 2.6) ** 2) * .55 + math.exp(-((d - 1) / 3.0) ** 2) * .9
        return s
    es = {i: {} for i in range(21)}; sahne = bpy.context.scene
    kareler = range(ilk - 1, son + 2)
    for f in kareler:
        m = (f + kaydir) % N
        for i in range(21):
            ac, h, faz = D[i]; tur = math.floor((f + kaydir) / N)
            for ad, q in poz(ST[i], P[i][m, 0], P[i][m, 1], ac[m], faz[m] + tur * 0, h[m], 0., vurus(i, m) if i < 10 else 0.).items():
                e = es[i].setdefault(ad, []); lo, ro, _ = q.decompose()
                if e and e[-1][1].dot(ro) < 0: ro = -ro
                e.append((lo, ro))
        # top
    from bpy_extras import anim_utils
    def egri(o, veri, kr_):
        o.rotation_mode = "QUATERNION"; o.animation_data_create(); ac = bpy.data.actions.new(o.name); sl = ac.slots.new("OBJECT", o.name); o.animation_data.action = ac; o.animation_data.action_slot = sl; cb = ac.layers.new("k").strips.new(type="KEYFRAME").channelbag(sl, ensure=True)
        for yol_, ix, al in [("location", j, (lambda j: lambda q: q[0][j])(j)) for j in range(3)] + [("rotation_quaternion", j, (lambda j: lambda q: q[1][j])(j)) for j in range(4)]:
            fc = cb.fcurves.new(yol_, index=ix); fc.keyframe_points.add(len(veri)); c = np.empty(2 * len(veri), "f4"); c[0::2] = list(kr_); c[1::2] = [al(q) for q in veri]; fc.keyframe_points.foreach_set("co", c); fc.keyframe_points.foreach_set("interpolation", [1] * len(veri)); fc.update()
    kr_ = list(kareler)
    for i in range(21):
        for ad, v in es[i].items(): egri(ST[i][ad], v, kr_)
    ro = Matrix.Identity(3); vt = []
    for f in kr_: m = (f + kaydir) % N; p_ = Vector((*TOP[m][:2], G0 + TOP[m][2])); q_ = Vector(TOP[(m + 1) % N]) - Vector(TOP[m]); vt.append((p_, (Matrix.Rotation(-q_.x / .11 * .5, 3, "Y") @ Matrix.Rotation(q_.y / .11 * .5, 3, "X") @ ro).to_quaternion())); ro = vt[-1][1].to_matrix()
    egri(top, vt, kr_)
def _kure(r, n=20, m=12):
    v = [(r * math.sin(math.pi * j / m) * math.cos(TAU * i / n), r * math.sin(math.pi * j / m) * math.sin(TAU * i / n), r * math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)]; return v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
def ayar(en, orn, safak=False, bulanik=True):
    S = bpy.context.scene; n_ = int(os.environ.get("IPLIK", 0)); S.render.threads_mode, S.render.threads = ("FIXED", n_) if n_ else ("AUTO", 4); S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = orn; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.volume_bounces = 0; c.transparent_max_bounces = 6; c.volume_max_steps = 48; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 40.; S.render.use_motion_blur = bulanik; S.render.motion_blur_shutter = .42; S.render.use_persistent_data = True; S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.; S.render.fps = FPS; S.render.resolution_x = en; S.render.resolution_y = round(en * .625); f = S.render.image_settings; f.file_format = "OPEN_EXR"; f.color_depth = "16"; S.view_settings.view_transform = "Standard"
def cek(C_, a, b, ad):
    S = bpy.context.scene; os.makedirs(C_, exist_ok=True)
    for i in range(a, b, ad):
        d = f"{C_}/k{i:04d}.exr"
        if os.path.exists(d): continue
        t = time.time(); S.frame_set(i); S.render.filepath = C_ + "/_gec%d.exr" % os.getpid(); bpy.ops.render.render(write_still=True); os.rename(S.render.filepath, d); print("KARE", i, round(time.time() - t, 1), flush=True)
def goz_kenar():
    """saha kenarındaki son bakış: yürüyüşün bittiği yer"""
    k = bpy.context.scene.camera; k.data.lens = 28; k.data.clip_start = .03; k.location = (0, 7.6, G0 + 1.72); k.rotation_euler = (Vector((0, 88, G0 + 2.6)) - k.location).to_track_quat("-Z", "Y").to_euler(); k.data.dof.use_dof = True; k.data.dof.focus_distance = 38.; k.data.dof.aperture_fstop = 2.8
if __name__ == "__main__":
    import yol, json; disari.YAPRAK = 170000; I = disari.kur(); yol.kalabalik(); [setattr(l, "hide_render", True) for l in I["safak"]]; a, b = int(sys.argv[4]), int(sys.argv[5]); kur_mac(0, a, b); goz_kenar(); ayar(int(sys.argv[2]), int(sys.argv[3]))
    if os.environ.get("SERIT"): al, us = map(float, os.environ["SERIT"].split(",")); r = bpy.context.scene.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, al, us; os.makedirs(sys.argv[1], exist_ok=True); json.dump({"alt": al, "ust": us}, open(sys.argv[1] + "/yer.json", "w"))
    cek(sys.argv[1], a, b, int(sys.argv[6]) if len(sys.argv) > 6 else 1)
