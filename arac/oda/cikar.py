"""Canlı katmanın ihtiyacı: sayfa/kadran/ekran ızgaraları (kare koordinatında), eşya kutuları, derinlik. cikar.py <json> <derinlik.exr>"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import oda; from bpy_extras.object_utils import world_to_camera_view as W
I = oda.kur(); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1600, 1000; bpy.context.view_layer.update(); k = S.camera; O = bpy.data.objects; yv = lambda q: [round(q.x, 5), round(q.y, 5)]
def izgara(ad):
    o = O[ad]; me = o.data; uv = {}; L = me.uv_layers[0].data
    for p in me.polygons:
        for li in p.loop_indices: uv[me.loops[li].vertex_index] = L[li].uv
    v = [W(S, k, o.matrix_world @ q.co) for q in me.vertices]; return {"p": [c for q in v for c in yv(q)], "z": [round(q.z, 4) for q in v], "uv": [round(c, 4) for i in range(len(me.vertices)) for c in uv[i]], "i": [i for p in me.polygons for t in ([p.vertices[0], p.vertices[1], p.vertices[2]], [p.vertices[0], p.vertices[2], p.vertices[-1]]) for i in t] if len(me.polygons[0].vertices) == 4 else [i for p in me.polygons for i in p.vertices]}
def kutu2(*adlar):
    n = [c for a in adlar for o in O if o.name == a or (o.parent and o.parent.name == a) for c in [W(S, k, o.matrix_world @ Vector(q)) for q in o.bound_box]]; return [round(min(q.x for q in n), 4), round(1 - max(q.y for q in n), 4), round(max(q.x for q in n), 4), round(1 - min(q.y for q in n), 4)]
nk = lambda x, y, z: yv(W(S, k, Vector((x, y, z))))
D = {"goz": {"lens": 22, "oran": 1.6, "dis": 20}, "izgara": {a: izgara(a) for a in ("sayfa_sol", "sayfa_sag", "saatkadran", "telekran")}, "kutu": {"defter": kutu2("defter"), "saat": kutu2("saat"), "telefon": kutu2("telefon"), "duduk": kutu2("duduk"), "pazubant": kutu2("pazubant"), "taktik": kutu2("taktik"), "kitap": kutu2("kitap0", "kitap1", "kitap2", "kitap3"), "mektup": kutu2("mektupy"), "kupa": kutu2("kupa", "kulp"), "anahtar": kutu2("anahtar", "an0", "an1", "an2"), "lamba": kutu2("baslik"), "kadro": kutu2("kagit1")}, "nokta": {"ampul": nk(*O["ampul"].matrix_world.translation), "buhar": nk(.425, .285, .76 + .10), "cambas": nk(-.83, .95, .95), "camson": nk(.83, .95, 2.3)}}
import disari; k.data.lens = 20; X0, X1, Z0, Z1, YS = disari.SKOR; D["skor"] = [c for q in ((X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)) for c in nk(q[0], YS + .04, q[1])]; D["kule"] = [nk(s_ * disari.KX, y_, disari.G0 + disari.KULE) for s_, y_ in ((1, 110), (-1, 109))]; k.data.lens = 22
json.dump(D, open(sys.argv[1], "w"), separators=(",", ":")); v = S.view_layers[0]; v.use_pass_z = True; S.render.engine = "CYCLES"; S.cycles.samples = 1; S.cycles.use_denoising = False; k.data.dof.use_dof = False
# derinlik: renk yerine uzaklık ışıması
m = bpy.data.materials.new("z"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); c = t.nodes.new("ShaderNodeCameraData"); dv = t.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[0].default_value = 1.; t.links.new(c.outputs["View Z Depth"], dv.inputs[1]); e = t.nodes.new("ShaderNodeEmission"); t.links.new(dv.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
for a in ("cam0", "cam1"): O[a].hide_render = True
v.material_override = m; f = S.render.image_settings; f.file_format = "OPEN_EXR"; f.color_depth = "32"; S.render.film_transparent = True; S.cycles.samples = 4; S.render.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True); print("TAMAM")
