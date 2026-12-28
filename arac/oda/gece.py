"""FİNAL GECESİ · santra noktasından dolu tribüne bakış; tribünde yaklaşık on bin kişi. python gece.py <taban|isik|maske|veri> <çıktı> [en] [örnek]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import disari, yol, oyuncu, time
from bpy_extras.object_utils import world_to_camera_view as gor
t = time.time(); G0 = disari.G0; disari.SIRA = 46; disari.YAPRAK = 130000; disari.CIM = 46.35; disari.KULE = 44.; disari.DIR = ((-47., 131), (47., 132), (-64, 4), (64, 4)); disari.SKOR = (-15., 15., G0 + 28.6, G0 + 37.6, 113.); is_, cik = sys.argv[1:3]; en = int(sys.argv[3]) if len(sys.argv) > 3 else 1120; orn = int(sys.argv[4]) if len(sys.argv) > 4 else 24
I = disari.kur(); once = {o.name for o in bpy.data.objects}; yol.kalabalik(); bpy.data.objects["telefonlar"].hide_render = True; kalan = {o.name for o in bpy.data.objects} - once; S = bpy.context.scene
for i, r in enumerate(((.115, .115, .118), (.015, .017, .022), (.150, .014, .018), (.018, .028, .075), (.060, .048, .038))): o = bpy.data.objects.get('seyirci%d' % i); o.data.materials.clear(); o.data.materials.append(boya('kis%d' % i, r, .85, .15, 40))
import mekan_top; TP = mekan_top.top((0, 48.0, G0 + .108), .11, (.5, .9, .3), (.70, .68, .62), (.02, .02, .024))
k = S.camera; k.data.lens = 25.5; k.data.clip_start = .05; k.location = (.52, 46.0, G0 + .30); k.rotation_euler = (Vector((.3, 88, G0 + 11.6)) - k.location).to_track_quat("-Z", "Y").to_euler(); k.data.dof.use_dof = is_ != "maske"; k.data.dof.focus_distance = 7.; k.data.dof.aperture_fstop = 5.6
oyuncu.ayar(en, orn); S.render.use_motion_blur = False; S.cycles.adaptive_threshold = .012; b = bpy.data.materials
def g(ad, v): [q for q in b[ad].node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"].default_value = v
if is_ == "veri":
    bpy.context.view_layer.update(); f = lambda p: [round(q, 5) for q in ((lambda c: (c.x, 1 - c.y))(gor(S, k, Vector(p))))]; ty, tz = 88., G0 + 1.1; X0, X1, Z0, Z1, YS = disari.SKOR
    M_ = k.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=1600, y=1000) @ k.matrix_world.inverted(); json.dump({"kamera": [round(v, 6) for r in M_ for v in r], "sira": disari.SIRA, "ty": ty, "tz": tz, "dr": .82, "yk": .47, "ekran": [f((X0, YS, Z0)) + f((X1, YS, Z0)) + f((X1, YS, Z1)) + f((X0, YS, Z1))], "top": f((0, 48.0, G0 + .108))}, open(cik, "w")); sys.exit()
if is_ == "maske":
    siy, bey = isiyan("ms", (0, 0, 0), 0.), isiyan("mb", (1, 1, 1), 1.); I.pop("sis")[0].hide_render = True
    for l in I.values(): [setattr(o, "hide_render", True) for o in l]
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "FONT"): o.data.materials.clear(); o.data.materials.append(bey if o.name in kalan else siy)
    S.cycles.use_denoising = False
else:
    pr = is_ == "isik"; g("plamba", 260. if pr else 0.); g("tlamba", 0. if pr else 26.); g("panoisik", 0. if pr else 2.4)
    if pr: [b["ev"].node_tree.links.remove(l) for l in list(b["ev"].node_tree.links) if l.to_socket.name == "Emission Strength"]; g("ev", 0.)
    I.pop("sis")[0].hide_render = not pr
    for ad, l in I.items(): [setattr(o, "hide_render", ad not in (("projektor",) if pr else ("gece", "tribun"))) for o in l]
    if not pr:
        for o in I["gece"]: o.data.energy *= 3.2
        # tribünün yüzüne düşen serin dolgu ışığı: kalabalık karanlıkta da okunur
        a = alan("dolgu", (0, 40, G0 + 46), (0, 100, G0 + 12), 90, 20, 26000, (.42, .58, 1.)); a.visible_camera = False
S.render.filepath = cik; bpy.ops.render.render(write_still=True); print("SÜRE", round(time.time() - t, 1))
