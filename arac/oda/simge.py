"""uygulama simgesi: gece sahasında duran, üstünde dünya haritası olan deri top.
simge.py cizim.png en ornek · simge.py kur cizim.png KLASOR (png + icns) · ZEMIN=1 simge.py zemin.png 1680 64 · simge.py zemin zemin.png KLASOR (dmg) · simge.py tepsi KLASOR (menü çubuğu)"""
import sys, os, math, random
def ciz(cik, en, orn):
    from ortak import bpy, C, M, temizle, nesne, alan, isiyan, kelvin; from mathutils import Matrix, Vector; import bmesh; temizle()
    # ── deri top: karalar krem, denizler gece mavisi; dikiş yerleri gerçek oyuk
    K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/dunya/yuzey.png")
    m = M("top"); v = m.kor((1, -1, 1)); e = m.n("TexEnvironment"); e.image = bpy.data.images.load(os.path.abspath(K)); e.image.colorspace_settings.name = "Non-Color"; m.l(v, e.inputs[0]); s = m.n("SeparateColor"); m.l(e.outputs[0], s.inputs[0]); kara = m.ramp(s.outputs[1], (.40, 1.), (.62, 0.))
    p = m.kor(); ince = m.vor(p, 34); lek = m.gur(p, 3.2, 5); r1 = m.kar(m.ramp(lek, (.3, 0.), (.75, 1.)), (.72, .61, .43), (.92, .84, .68)); r2 = m.kar(m.ramp(lek, (.3, 0.), (.75, 1.)), (.012, .042, .115), (.024, .080, .190)); re = m.kar(kara, r2, r1)
    m.set(renk=re, puruz=m.mat("ADD", .30, m.mat("MULTIPLY", lek, .22)), normal=m.kab(m.mat("ADD", m.mat("MULTIPLY", ince, .5), m.mat("MULTIPLY", kara, .9)), .35, .010))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = C.object; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=.3512, offset_type="OFFSET", affect="VERTICES", segments=1, profile=.5); bm.to_mesh(o.data); bm.free(); o.data.materials.append(m.m)
    for q in o.data.polygons: q.use_smooth = True
    x = o.modifiers.new("i", "EDGE_SPLIT"); x.split_angle = .01; u = o.modifiers.new("s", "SUBSURF"); u.subdivision_type = "SIMPLE"; u.levels = u.render_levels = 5; o.modifiers.new("c", "CAST").factor = 1.; so = o.modifiers.new("so", "SOLIDIFY"); so.thickness = -.05; be = o.modifiers.new("be", "BEVEL"); be.width = .034; be.segments = 5; be.limit_method = "ANGLE"; be.angle_limit = .7
    ic = nesne("ic", *kure(.955), isiyan("ic", (0, 0, 0), 0)); boy, en_ = math.radians(24), math.radians(33)
    d = Matrix.Rotation(math.radians(-9), 4, "Y") @ Matrix.Rotation(en_, 4, "X") @ Matrix.Rotation(-(math.pi / 2 + boy), 4, "Z"); o.matrix_world = Matrix.Translation((0, 0, 1)) @ d @ Matrix.Scale(1.131, 4); ic.location = (0, 0, 1)
    # ── çim: yaprak yaprak, topun dibinde yatar
    R = random.Random(4); V, F = [], []
    for i in range(150000):
        y = -5.4 + 17 * R.random() ** 1.5; x_ = (R.random() - .5) * (1.6 + (y + 5.4) * 1.25); d2 = math.hypot(x_, y); h = R.uniform(.10, .19) * (1 if d2 > .42 else .35); a = R.uniform(0, 6.28); w = .010 + .002 * max(0, y); ex, ey = math.cos(a) * w, math.sin(a) * w; k = R.uniform(-.09, .09), R.uniform(-.09, .09); n = len(V)
        V += [(x_ - ex, y - ey, 0), (x_ + ex, y + ey, 0), (x_ + ex * .7 + k[0] * .4, y + ey * .7 + k[1] * .4, h * .6), (x_ - ex * .7 + k[0] * .4, y - ey * .7 + k[1] * .4, h * .6), (x_ + k[0], y + k[1], h)]; F += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]
    g = M("cim"); gp = g.kor(); se = g.n("SeparateXYZ"); g.l(g.k.outputs["Object"], se.inputs[0]); bant = g.mat("GREATER_THAN", g.mat("SINE", g.mat("MULTIPLY", se.outputs[1], 1.35)), 0); g.set(renk=g.kar(m2(g, gp), g.kar(bant, (.012, .062, .020), (.030, .125, .040)), (.050, .150, .045)), puruz=.55); nesne("cim", V, F, g.m, False)
    t = M("toprak"); t.set(renk=(.006, .020, .008), puruz=.9); nesne("yer", [(-30, -6, 0), (30, -6, 0), (30, 60, 0), (-30, 60, 0)], [(0, 1, 2, 3)], t.m, False)
    # ── arkada stat: karanlık tribün, iki projektör kümesi, tribün ışıkları
    tr = M("tribun"); tr.set(renk=(.006, .008, .014), puruz=.8); nesne("tribun", [(-40, 26, 0), (40, 26, 0), (40, 34, 7.2), (-40, 34, 7.2)], [(0, 1, 2, 3)], tr.m, False)
    tel = [isiyan("tel%d" % i, c, g_) for i, (c, g_) in enumerate((((1., .62, .28), 9.), ((1., .80, .55), 5.), ((.75, .85, 1.), 7.), ((1., .55, .22), 3.)))]
    for i in range(260): xx, a = R.uniform(-15, 15), R.random() ** .8; b_ = nesne("k%d" % i, *kure(R.uniform(.02, .05), 8, 5), R.choice(tel)); b_.location = (xx, 25.8 + 8 * a, .4 + 7. * a)
    pr = isiyan("pr", (1., .93, .80), 60.)
    for sx in (-1, 1):
        for i in range(4):
            for j in range(2): b_ = nesne("p", *kure(.15, 12, 8), pr); b_.location = (sx * (2.9 + i * .90), 33, 8.15 + j * .90)
    alan("ana", (-3.4, -4.2, 4.9), (0, 0, 1), 1.5, 1.5, 620, kelvin(3100)); alan("sol", (-4.6, 5.0, 4.2), (0, 0, 1.2), 1.1, 1.1, 1500, kelvin(6200)); alan("sag", (4.8, 4.4, 4.0), (0, 0, 1.2), 1.1, 1.1, 1900, kelvin(6600)); alan("dolgu", (3.8, -5, 1.4), (0, 0, 1), 4, 3, 60, kelvin(8000))
    w = bpy.data.worlds.new("w"); C.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .020, .045, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.
    k = bpy.data.cameras.new("k"); ko = bpy.data.objects.new("k", k); C.scene.collection.objects.link(ko); C.scene.camera = ko; k.lens = 70; ko.location = (0, -7.1, 1.12); ko.rotation_euler = (Vector((0, 0, 1.13)) - ko.location).to_track_quat("-Z", "Y").to_euler(); k.dof.use_dof = True; k.dof.focus_distance = 6.35; k.dof.aperture_fstop = .8
    S = C.scene; S.render.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = orn; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; S.render.resolution_x = en; S.render.resolution_y = en;
    if os.environ.get("ZEMIN"): o.hide_render = ic.hide_render = True; S.render.resolution_y = round(en / 1.4); k.lens = 50
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - High Contrast"; S.view_settings.exposure = .1; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "16"; S.render.filepath = cik; bpy.ops.render.render(write_still=True)
def kur(cizim, kl):
    """ışık taşması, karartma, yuvarlak köşe; png boyları ve icns"""
    import numpy as np; from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(cizim).convert("RGB"); e = im.width; im = im.crop((round(e * .065), round(e * .085), round(e * .935), round(e * .955))).resize((1024, 1024), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; par = np.clip(a - .62, 0, 1) * 1.9
    top = sum(g * np.asarray(Image.fromarray((np.clip(par, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(b)), np.float32) / 255 for b, g in ((7, .45), (26, .55), (80, 1.1))); a = 1 - (1 - a) * (1 - np.clip(top * (1., .93, .80), 0, 1))
    Y, X = np.mgrid[0:1024, 0:1024] / 1023 - .5; a *= (1 - .55 * np.clip(np.hypot(X, Y * 1.05) - .36, 0, 1) * 1.6)[..., None]; dolu = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    def kose(en, ic, yar, golge):
        K = 4; g = Image.new("L", (en * K, en * K), 0); b = (en - ic) // 2; n = 5.; t = np.linspace(0, 2 * math.pi, 720); r_ = ic / 2 * K; c = en * K / 2
        if yar: ImageDraw.Draw(g).polygon([(c + r_ * np.sign(math.cos(q)) * abs(math.cos(q)) ** (2 / n), c + r_ * np.sign(math.sin(q)) * abs(math.sin(q)) ** (2 / n)) for q in t], fill=255)
        else: ImageDraw.Draw(g).rectangle((0, 0, en * K, en * K), fill=255)
        g = g.resize((en, en), Image.LANCZOS); o = Image.new("RGBA", (en, en), (0, 0, 0, 0)); r2 = Image.new("RGBA", (en, en), (0, 0, 0, 0)); r2.paste(dolu.resize((ic, ic), Image.LANCZOS), (b, b)); r2.putalpha(g)
        if golge: s_ = Image.new("RGBA", (en, en), (0, 0, 0, 0)); s_.putalpha(g.filter(ImageFilter.GaussianBlur(en * .012)).point(lambda v: int(v * .42))); o.alpha_composite(s_, (0, round(en * .010)))
        o.alpha_composite(r2); return o
    os.makedirs(kl, exist_ok=True); mac = kose(1024, 824, True, True); mac.save(kl + "/mac-1024.png"); mac.save(kl + "/forma.icns", sizes=[(q, q) for q in (16, 32, 64, 128, 256, 512, 1024)]); web = kose(1024, 1024, True, False)
    for q in (192, 512): web.resize((q, q), Image.LANCZOS).save(f"{kl}/icon-{q}.png", optimize=True)
    dolu.resize((180, 180), Image.LANCZOS).save(kl + "/apple-touch-icon.png", optimize=True); dolu.resize((512, 512), Image.LANCZOS).save(kl + "/maskable-512.png", optimize=True); web.resize((64, 64), Image.LANCZOS).save(kl + "/favicon.png", optimize=True); dolu.save(kl + "/dolu.png")
def zemin(cizim, kl):
    """DMG penceresinin zemini: 840×600 ve iki katı, tek tiff"""
    import numpy as np, glob; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; from fontTools.merge import Merger
    N = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../node_modules/@fontsource-variable/")
    def yazi(kl_, w, boy, parca):
        yol = f"/tmp/{os.path.basename(kl_)}-{w}-{parca}.ttf"
        if not os.path.exists(yol): f = TTFont(f"{N}{kl_}/files/{os.path.basename(kl_)}-{parca}-wght-normal.woff2"); f.flavor = None; instancer.instantiateVariableFont(f, {"wght": w}).save(yol)
        return ImageFont.truetype(yol, boy)
    im = Image.open(cizim).convert("RGB").crop((160, 228, 1520, 1199)).resize((1680, 1200), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; tas = np.asarray(im.filter(ImageFilter.GaussianBlur(40)), np.float32) / 255; a = 1 - (1 - a * .8) * (1 - tas * .35); a *= (.30 + .70 * np.clip((np.arange(1200) - 130) / 190, 0, 1))[:, None, None]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    def yaz(x, y, t, kl_, w, boy, renk):
        E = yazi(kl_, w, boy, "latin-ext"); L = yazi(kl_, w, boy, "latin"); var = set(map(ord, "ğışİĞŞ›“”’")); lc = TTFont(L.path).getBestCmap(); par = [(c, L if ord(c) in lc else E) for c in t]; en = sum(f.getlength(c) for c, f in par); x -= en / 2
        for c, f in par: d.text((x, y), c, font=f, fill=renk, anchor="ls"); x += f.getlength(c)
    yaz(800, 112, "FORMA’yı Uygulamalar’a sürükle", "besley", 800, 60, (255, 248, 236, 255))
    d.line([(618, 428), (960, 428)], fill=(255, 178, 77, 255), width=12); d.polygon([(1016, 428), (948, 390), (948, 466)], fill=(255, 178, 77, 255))
    for x in (436, 1164): d.rounded_rectangle((x - 150, 566, x + 150, 624), 6, fill=(214, 203, 180, 255))
    d.rectangle((180, 700, 1420, 912), fill=(247, 240, 226, 255)); yaz(800, 768, "İlk açılışta Mac seni bir kez durdurur", "besley", 700, 38, (20, 23, 31, 255)); yaz(800, 824, "Uyarıyı kapat, Sistem Ayarları › Gizlilik ve Güvenlik sayfasını aç.", "atkinson-hyperlegible-next", 500, 31, (48, 52, 64, 255)); yaz(800, 870, "En alttaki “Yine de Aç” düğmesine bas. Bir daha sormaz.", "atkinson-hyperlegible-next", 500, 31, (48, 52, 64, 255))
    im = im.convert("RGB"); im.save(kl + "/arka.png"); im.resize((840, 600), Image.LANCZOS).save(kl + "/arka.tiff", save_all=True, append_images=[im.copy()], compression="tiff_lzw", dpi=(72, 72))
def tepsi(kl):
    """menü çubuğu simgesi: siyah top, saydam zemin"""
    from PIL import Image, ImageDraw
    B = 720; g = Image.new("L", (B, B), 0); d = ImageDraw.Draw(g); c = B / 2; r = B * .46; d.ellipse((c - r, c - r, c + r, c + r), fill=255); i = r - B * .062; d.ellipse((c - i, c - i, c + i, c + i), fill=0); P = lambda a, q: (c + q * math.sin(math.radians(a)), c - q * math.cos(math.radians(a)))
    d.polygon([P(72 * j, B * .165) for j in range(5)], fill=255)
    for j in range(5): d.line([P(72 * j, B * .15), P(72 * j, B * .33)], fill=255, width=round(B * .06)); d.polygon([P(72 * j - 21, r), P(72 * j - 17, B * .345), P(72 * j, B * .30), P(72 * j + 17, B * .345), P(72 * j + 21, r)], fill=255)
    for q, ad in ((18, "trayTemplate.png"), (36, "trayTemplate@2x.png")): m = g.resize((q, q), Image.LANCZOS); o = Image.new("RGBA", (q, q), (0, 0, 0, 0)); o.putalpha(m); o.save(f"{kl}/{ad}")
def m2(g, p): return g.ramp(g.gur(p, 7, 4), (.45, 0.), (.7, 1.))
def kure(r, n=32, m=20):
    T = math.tau; v = [(r * math.sin(math.pi * j / m) * math.cos(T * i / n), r * math.sin(math.pi * j / m) * math.sin(T * i / n), r * math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)]; return v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
if __name__ == "__main__": {"kur": kur, "zemin": zemin, "tepsi": tepsi}[sys.argv[1]](*sys.argv[2:]) if sys.argv[1] in ("kur", "zemin", "tepsi") else ciz(os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
