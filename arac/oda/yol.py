"""MASADAN SAHAYA · koridor, tünel, saha. Tek çekim, kesintisiz. python yol.py <klasör> <en> <örnek> <ilk> <son> [adım]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import disari, oda
FPS, SURE = 24, 7.0; N = int(FPS * SURE)
def kalabalik():
    """karşı tribünü dolduran seyirci: uzaktan insan gibi okunan basit gövde, baş ve kollar"""
    R = random.Random(9); G0 = disari.G0; ty, tz = 88., G0 + 1.1; dr, yk = .82, .47; V, F = [[] for _ in range(7)], [[] for _ in range(7)]
    def pr(k, x, y, z, rx, ry, h, n=6, ust=.7):
        v, f = V[k], F[k]; a = len(v); v += [(x + rx * math.cos(6.283 * i / n), y + ry * math.sin(6.283 * i / n), z) for i in range(n)] + [(x + rx * ust * math.cos(6.283 * i / n), y + ry * ust * math.sin(6.283 * i / n), z + h) for i in range(n)]; f += [(a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i) for i in range(n)] + [tuple(range(a + n, a + 2 * n))]
    for i in range(21):
        for k in range(226):
            if (k % 38) in (0, 1, 2) or R.random() < .07: continue
            x = -56.5 + k * .5 + R.uniform(-.05, .05); y, z = ty + i * dr + .22, tz + (i + 1) * yk; ay = R.random() < .72; h = (.86 if ay else .52) * R.uniform(.92, 1.08); c = R.choices(range(5), (30, 22, 20, 16, 12))[0]; pr(c, x, y, z + (.62 if ay else .36), .19, .12, h * .62, ust=.86); pr(5, x, y, z + (.62 if ay else .36) + h * .64, .085, .095, .20, 7, .72)
            if ay: pr(6, x, y, z, .14, .11, .64, 5, 1.1)
            if ay and R.random() < .34:
                for q in (-1, 1): pr(5 if R.random() < .5 else c, x + q * .20, y - .05, z + .62 + h * .52, .04, .04, .50, 5, .9)
    K = [boya("k%d" % i, c, .8, .1, 40) for i, c in enumerate(((.42, .40, .37), (.020, .022, .028), (.30, .02, .025), (.03, .05, .14), (.16, .13, .09)))] + [boya("ten", (.32, .18, .12), .6, .05, 40), boya("bacak", (.022, .026, .040), .8, .05, 40)]
    for i in range(7): nesne("seyirci%d" % i, V[i], F[i], K[i], False)
    tf = isiyan("telisik", (.85, .93, 1.), 34.); vv, ff = [], []
    for _ in range(330): x, i = R.uniform(-56, 56), R.randrange(21); y, z = ty + i * dr - .02, tz + (i + 1) * yk + 1.42; a = len(vv); vv += [(x - .035, y, z), (x + .035, y, z), (x + .035, y, z + .07), (x - .035, y, z + .07)]; ff.append((a, a + 1, a + 2, a + 3))
    nesne("telefonlar", vv, ff, tf, False)
def tunel():
    G0 = disari.G0; R = random.Random(5); bg = 1.35; y0, y1, y2 = -20.5, -5.4, 4.2; h = 2.62
    ust = boya("dbadana", (.42, .41, .37), .75, .35, 26, .55, (.20, .17, .13)); alt = boya("dyagli", (.022, .050, .046), .30, .10, 34, .60, (.10, .12, .11), .35); zm = boya("dzemin", (.085, .085, .082), .30, .22, 18, .5, (.03, .032, .032), .25); tv = boya("dtavan", (.16, .16, .15), .8, .3, 20, .5, (.05, .05, .05)); sac = boya("sac", (.018, .020, .024), .35, .12, 30, .7, (.10, .075, .05), .15); cel = metal("dcelik", (.42, .43, .44), .34, .7, .25, 30)
    kutu("dz", (bg * 2, y1 - y0, .1), (0, (y0 + y1) / 2, G0 - .02), zm, 0); kutu("dt", (bg * 2, y1 - y0, .1), (0, (y0 + y1) / 2, G0 + h + .05), tv, 0); kutu("arka", (bg * 2, .1, h), (0, y0 - .05, G0 + h / 2), ust, 0)
    for s in (-1, 1): kutu("dua", (.1, y1 - y0, 1.22), (s * (bg + .05), (y0 + y1) / 2, G0 + .61), alt, 0); kutu("duu", (.1, y1 - y0, h - 1.22), (s * (bg + .05), (y0 + y1) / 2, G0 + 1.22 + (h - 1.22) / 2), ust, 0); kutu("serit", (.012, y1 - y0, .045), (s * (bg - .004), (y0 + y1) / 2, G0 + 1.23), boya("serit%d" % s, (.42, .30, .05), .4, .05, 40, .5, (.2, .15, .05)), .003); kutu("supurge", (.02, y1 - y0, .11), (s * (bg - .01), (y0 + y1) / 2, G0 + .055), sac, .003)
    # borular, kablo tavası
    for x, r in ((-1.12, .055), (-.98, .032), (1.10, .045)): boru("boru", [(x, y0, G0 + h - .10), (x, y0 + 4, G0 + h - .10), (x, y1 - 1, G0 + h - .10), (x, y1, G0 + h - .10)], r, cel if r > .04 else metal("bakir", (.45, .18, .08), .3))
    for y in range(int(y0) + 1, int(y1), 2): kutu("kelepce", (.34, .03, .02), (-1.05, y, G0 + h - .03), sac, .002)
    # floresanlar: biri kısık
    I = []; 
    for i, y in enumerate([y0 + 1.6 + 2.75 * k for k in range(6)]): g = (1., .95, .16, 1., .9, .8)[i]; kutu("fkasa", (.17, 1.26, .05), (0, y, G0 + h - .03), sac, .006); [kutu("ftup", (.026, 1.18, .026), (x, y, G0 + h - .075), isiyan("fl%d" % i, (.90, 1., .90), 9. * g), .01) for x in (-.04, .04)]; l = alan("fl", (0, y, G0 + h - .10), (0, y, G0), .10, 1.18, 17. * g, (.90, 1., .88)); I.append(l)
    # kapılar, pano, askılar, sıra, top filesi
    kp = ahsap("dkapi", (.012, .010, .008), (.040, .030, .020), (.080, .060, .040), tahta=9.)
    for s, y in ((-1, -18.0), (1, -15.2), (-1, -12.4), (1, -8.6)): kutu("kapi", (.05, .92, 2.06), (s * (bg - .01), y, G0 + 1.03), kp, .004); [kutu("kasa", (.07, .06, 2.12), (s * (bg - .02), y + q * .49, G0 + 1.06), sac, .004) for q in (-1, 1)]; kutu("kasau", (.07, 1.04, .06), (s * (bg - .02), y, G0 + 2.10), sac, .004); boru("kkol", [(s * (bg - .05), y + .36, G0 + 1.02), (s * (bg - .10), y + .36, G0 + 1.02), (s * (bg - .10), y + .25, G0 + 1.02)], .009, cel); kutu("tekme", (.055, .86, .20), (s * (bg - .012), y, G0 + .14), cel, .002); kutu("tabela", (.012, .24, .09), (s * (bg - .035), y, G0 + 1.62), boya("tabela", (.55, .53, .46), .4), .002)
    pn = boya("mantarpano", (.30, .17, .08), .9, .6, 160); kutu("pano", (.03, 1.5, .95), (bg - .015, -11.9, G0 + 1.68), pn, .004); [kutu("cer", (.045, 1.56, .04), (bg - .02, -11.9, G0 + 1.68 + q * .49), kp, .004) for q in (-1, 1)]
    for i in range(9): kutu("pk", (.003, R.uniform(.16, .26), R.uniform(.2, .32)), (bg - .034, -12.45 + (i % 5) * .28, G0 + 1.86 - (i // 5) * .38 + R.uniform(-.03, .03)), kagit("pk%d" % i, ((.72, .68, .58), (.70, .52, .14), (.66, .66, .64), (.60, .26, .22))[i % 4]), 0, (R.uniform(-.06, .06), 0, 0))
    kutu("sira", (.36, 2.3, .045), (-(bg - .20), -15.0, G0 + .45), kp, .008); [kutu("sbacak", (.30, .05, .43), (-(bg - .20), -15.0 + q, G0 + .215), sac, .004) for q in (-.95, .95)]
    yl = (kumas("yelekA", (.62, .20, .01), 300), kumas("yelekB", (.02, .20, .30), 300)); kutu("askit", (.03, 2.3, .09), (-(bg - .012), -15.0, G0 + 1.72), kp, .004)
    for i in range(7):
        y = -16.0 + i * .33; v, f, n = [], [], 26
        for j in range(15):
            t = j / 14
            for q in range(n): a = 6.283 * q / n; k = 1 + (.10 + .35 * t) * math.sin(5 * a + i) * .5; v.append((.045 * math.cos(a) * k + .05, (.05 + .10 * min(1, t * 3)) * math.sin(a) * (1 + .1 * k), -t * .62))
        o = nesne("yelek", v, [(j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q) for j in range(14) for q in range(n)], yl[i % 3 == 1], uv=[(p[1] * 4, p[2] * 2) for p in v]); o.location = (-(bg - .03), y, G0 + 1.69)
    # tünel ağzı: oluklu sac, yeşil halı, tavanda yazı
    v, f = [], []; ns = int((y2 - y1) / .045)
    for s in (-1, 1):
        a = len(v)
        for i in range(ns + 1): x = s * (bg + .16 + (.022 if i % 4 in (0, 1) else 0)); y = y1 + i * (y2 - y1) / ns; v += [(x, y, G0), (x, y, G0 + 2.75)]
        f += [(a + 2 * i, a + 2 * i + 2, a + 2 * i + 3, a + 2 * i + 1) for i in range(ns)]
    nesne("oluk", v, f, sac, False); kutu("tt", (3.2, y2 - y1, .08), (0, (y1 + y2) / 2, G0 + 2.79), sac, 0); ha = boya("hali", (.012, .060, .018), .95, .9, 260); kutu("hali", (3.1, y2 - y1 + 1.2, .02), (0, (y1 + y2) / 2 + .6, G0 + .0), ha, 0)
    kutu("alinlik", (3.2, .10, .62), (0, y1 + .02, G0 + 2.49), sac, .01); tx = bpy.data.curves.new("yz", "FONT"); tx.body = "BİR BLOK DAHA"; tx.size = .245; tx.align_x = "CENTER"; tx.align_y = "CENTER"; tx.extrude = .006; to = bpy.data.objects.new("yz", tx); bpy.context.scene.collection.objects.link(to); tx.materials.append(isiyan("yzi", (1., .62, .24), 5.)); to.location = (0, y1 - .045, G0 + 2.36); to.rotation_euler = (math.pi / 2, 0, 0)
    for s in (-1, 1): [kutu("tled", (.02, y2 - y1 - .3, .025), (s * (bg + .13), (y1 + y2) / 2, G0 + z), isiyan("tled%d" % (z * 100), (1., .62, .26), 2.6), .004) for z in (.18,)]; kutu("dikme", (.16, .16, 2.8), (s * 1.55, y2, G0 + 1.4), sac, .01)
    I.append(alan("tl", (0, (y1 + y2) / 2, G0 + 2.7), (0, (y1 + y2) / 2, G0), .3, 5., 9., (1., .70, .42))); return I
def kur():
    I = disari.kur(); kalabalik(); I["ic"] = tunel(); S = bpy.context.scene; k = S.camera; k.data.lens = 21; k.data.clip_start = .03; G0 = disari.G0
    K = [(0, (0, -20.0, 1.62), (0, -12, 1.55)), (.16, (.05, -17.6, 1.60), (.10, -9, 1.55)), (.40, (-.06, -11.6, 1.60), (0, -2, 1.66)), (.62, (.04, -5.2, 1.62), (0, 12, 1.75)), (.80, (0, 1.4, 1.64), (0, 60, 3.2)), (1.0, (0, 7.6, 1.72), (0, 88, 5.4))]
    def ara(t, j):
        for (a, *A), (b, *B) in zip(K, K[1:]):
            if t <= b: i = K.index((a, *A)); P = [K[max(0, i - 1)], K[i], K[i + 1], K[min(len(K) - 1, i + 2)]]; u = (t - a) / (b - a); return Vector([.5 * ((2 * P[1][j][q]) + (-P[0][j][q] + P[2][j][q]) * u + (2 * P[0][j][q] - 5 * P[1][j][q] + 4 * P[2][j][q] - P[3][j][q]) * u * u + (-P[0][j][q] + 3 * P[1][j][q] - 3 * P[2][j][q] + P[3][j][q]) * u ** 3) for q in range(3)])
        return Vector(K[-1][j])
    k.rotation_mode = "QUATERNION"; son = None
    for f in range(-1, N + 2):
        t = max(0, min(1, f / (N - 1))); t = t * t * (3 - 2 * t) * .35 + t * .65; ad = 2 * math.pi * 2.05 * f / FPS; hz = 1 - max(0, (f / N - .86) / .14); p = ara(t, 1) + Vector((.020 * math.sin(ad / 2) * hz, 0, .024 * abs(math.sin(ad / 2)) * hz)); b = ara(t, 2) + Vector((.05 * math.sin(ad / 2 + .6) * hz, 0, .05 * math.sin(ad) * hz)); p.z += G0; b.z += G0; k.location = p; q = (b - p).to_track_quat("-Z", "Y"); q = q if son is None or q.dot(son) > 0 else -q; son = q; k.rotation_quaternion = q; k.keyframe_insert("location", frame=f); k.keyframe_insert("rotation_quaternion", frame=f)
    return I
if __name__ == "__main__":
    C_, en, orn, a, b = sys.argv[1], *map(int, sys.argv[2:6]); ad = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(C_, exist_ok=True); I = kur(); S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = orn; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.volume_bounces = 0; c.transparent_max_bounces = 6; c.volume_max_steps = 48; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 40.; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .42; S.render.use_persistent_data = True; S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.
    for l in I["safak"]: l.hide_render = True
    S.render.resolution_x = en; S.render.resolution_y = round(en * .625); f = S.render.image_settings; f.file_format = "OPEN_EXR"; f.color_depth = "16"; S.view_settings.view_transform = "Standard"
    for i in range(a, b, ad):
        d = f"{C_}/k{i:04d}.exr"
        if os.path.exists(d): continue
        t = time.time(); S.frame_set(i); S.render.filepath = C_ + "/_gec.exr"; bpy.ops.render.render(write_still=True); os.rename(C_ + "/_gec.exr", d); print("KARE", i, round(time.time() - t, 1), flush=True)
