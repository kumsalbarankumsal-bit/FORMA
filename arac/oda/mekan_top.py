"""maç topu: iki malzemeli, dikişli"""
from ortak import *
def top(yer, r=.11, don=(.5, .9, .3), acik=(.62, .60, .55), koyu=(.016, .017, .020)):
    import bmesh; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.object; o.name = "top"; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=.3512, offset_type="OFFSET", affect="VERTICES", segments=1, profile=.5); bm.to_mesh(o.data); bm.free(); o.data.materials.append(deri("topa", acik, .42)); o.data.materials.append(deri("topk", koyu, .42))
    for p in o.data.polygons: p.material_index = 1 if len(p.vertices) == 5 else 0; p.use_smooth = True
    x = o.modifiers.new("i", "EDGE_SPLIT"); x.split_angle = .01; s = o.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = s.render_levels = 4; o.modifiers.new("c", "CAST").factor = 1.; so = o.modifiers.new("so", "SOLIDIFY"); so.thickness = -.05; be = o.modifiers.new("be", "BEVEL"); be.width = .030; be.segments = 4; be.limit_method = "ANGLE"; be.angle_limit = .7; o.scale = (r,) * 3; o.location = yer; o.rotation_euler = don; return o
