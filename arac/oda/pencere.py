"""PENCEREDEN MAÇ · masadan görünen dolu tribün ve oynanan maç. Kamera ve ışık disari.py ile aynıdır, bu yüzden boş kareyle üst üste oturur.
python pencere.py olc | python pencere.py dolu <çıktı.exr> <en> <örnek> | python pencere.py serit <klasör> <en> <örnek> <ilk> <son> [adım]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import disari, yol, oyuncu
from bpy_extras.object_utils import world_to_camera_view as gor
def aralik():
    """oyuncuların karedeki dikey aralığı"""
    S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1600, 1000; bpy.context.view_layer.update(); a, b = 1., 0.
    for i in range(21):
        for m in range(0, oyuncu.N, 6):
            for z in (-.1, 2.1): p = gor(S, S.camera, Vector((oyuncu.P[i][m, 0], oyuncu.P[i][m, 1], disari.G0 + z))); a, b = min(a, p.y), max(b, p.y)
    return a, b
is_ = sys.argv[1]
if is_ == "olc": I = disari.kur(); print("ARALIK", aralik()); sys.exit()
if is_ == "dolu": I = disari.kur(); yol.kalabalik(); disari.cizim(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), "projektor", I); sys.exit()
C, en, orn, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); I = disari.kur(); yol.kalabalik(); oyuncu.kur_mac(0, a, b); al, us = aralik(); al, us = max(.600, al - .012), min(1, us + .012)
S = bpy.context.scene; _r = bpy.ops.render.render
class _Bos: pass
# disari'nin ışık ve malzeme düzeni kurulur, ama çizim burada yapılır
import types; ks = S.render.filepath; os.makedirs(C, exist_ok=True); disari.cizim.__globals__["bpy"] = types.SimpleNamespace(context=bpy.context, data=bpy.data, ops=types.SimpleNamespace(render=types.SimpleNamespace(render=lambda **k: None))); disari.cizim(ks, en, orn, "projektor", I); disari.cizim.__globals__["bpy"] = bpy
c = S.cycles; c.adaptive_threshold = .03; c.max_bounces = 3; c.volume_max_steps = 32; S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.fps = oyuncu.FPS; S.render.border_min_y, S.render.border_max_y = al, us; json.dump({"alt": al, "ust": us}, open(C + "/yer.json", "w")); oyuncu.cek(C, a, b, int(sys.argv[7]) if len(sys.argv) > 7 else 1)
