"""Askıda duran üç forma: gerçek kumaş benzetimiyle (Blender cloth). python kumasform.py <çıktı.npz>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import *; import numpy as np; from mathutils.geometry import delaunay_2d_cdt
R = random.Random(3); AR = .0105
# yarım çerçeve (x, z): yaka ortasından etek ortasına; ucu açık parçalar "a" (yaka, kol ağzı, etek)
YARIM = [((0., -.030), "a"), ((.040, -.026), "a"), ((.072, -.008), "a"), ((.086, .012), "o"), ((.150, -.006), "o"), ((.222, -.036), "o"), ((.262, -.072), "o"), ((.402, -.262), "a"), ((.300, -.338), "o"), ((.236, -.232), "o"), ((.242, -.42), "o"), ((.252, -.62), "o"), ((.262, -.770), "a"), ((.13, -.782), "a"), ((0., -.785), "a")]
def cerceve():
    sag = [(p, t) for p, t in YARIM]; sol = [((-p[0], p[1]), None) for p, t in reversed(YARIM[1:-1])]; P = [p for p, _ in sag] + [p for p, _ in sol]; T = [t for _, t in sag][:-1]; T = T + T[::-1]; n, tip = [], []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; u = math.dist(a, b); k = max(1, round(u / AR))
        for j in range(k): s = j / k; n.append((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)); tip.append(T[i])
    return n, tip
def ic(p, c):
    x, y = p; r = False; j = len(c) - 1
    for i in range(len(c)):
        if (c[i][1] > y) != (c[j][1] > y) and x < (c[j][0] - c[i][0]) * (y - c[i][1]) / (c[j][1] - c[i][1]) + c[i][0]: r = not r
        j = i
    return r
def govde():
    c, tip = cerceve(); n = len(c); ca = np.array(c); ek = []
    h = AR * .866; z = -.80; k = 0
    while z < .02:
        x = -.42 + (AR / 2 if k % 2 else 0)
        while x < .42:
            q = (x + R.uniform(-.1, .1) * AR, z + R.uniform(-.1, .1) * AR)
            if ic(q, c) and np.min(np.hypot(ca[:, 0] - q[0], ca[:, 1] - q[1])) > AR * .62: ek.append(q)
            x += AR
        z += h; k += 1
    v = [Vector(p) for p in c + ek]; V, E, F, *_ = delaunay_2d_cdt(v, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6); return [tuple(p) for p in V], [tuple(f) for f in F], n, tip
def benzet(tohum, V, F, n, tip):
    temizle(); rr = random.Random(tohum); S = bpy.context.scene; m = len(V); D = lambda x: .012 + .046 * max(0, 1 - abs(x) / .27); vs = [(x, -D(x), z) for x, z in V] + [(x, D(x), z) for x, z in V]; fs = [f for f in F] + [(b + m, a + m, c + m) for a, b, c in F]
    fs += [(i, (i + 1) % n, (i + 1) % n + m, i + m) for i in range(n) if tip[i] == "o"]; o = nesne("forma", vs, fs); g = o.vertex_groups.new(name="tut"); om = [i for i, (x, z) in enumerate(V) if .06 < abs(x) < .225 and z > -.036 - .0 - .02 and z > (-.006 if abs(x) < .15 else -.006 - (abs(x) - .15) * .42) - .012]; g.add(om + [i + m for i in om], 1., "REPLACE")
    # askı: omuzlar içeri toplanır, fazla kumaş kıvrım olur
    o.shape_key_add(name="t"); k = o.shape_key_add(name="as"); k.value = 1.
    for i in om + [i + m for i in om]: q = k.data[i].co; q.x *= .80 + rr.uniform(-.012, .012); q.y *= .60; q.z += -.002 - .010 * abs(q.x) / .2
    k.value = 0; k.keyframe_insert("value", frame=1); k.value = 1; k.keyframe_insert("value", frame=22)
    c = o.modifiers.new("k", "CLOTH"); s = c.settings; s.quality = 9; s.mass = .13; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 4; s.bending_stiffness = .035; s.air_damping = 1.2; s.tension_damping = s.compression_damping = 6; s.shear_damping = 4; s.bending_damping = .4; s.vertex_group_mass = "tut"; s.pin_stiffness = 1.; cs = c.collision_settings; cs.use_self_collision = True; cs.self_distance_min = .0022; cs.collision_quality = 3; c.point_cache.frame_end = 110; S.frame_end = 110
    bpy.ops.object.effector_add(type="TURBULENCE", location=(rr.uniform(-1, 1), .3, -.4)); f = bpy.context.object.field; f.strength = 9.; f.size = .16; f.noise = 1.; f.seed = tohum; f.keyframe_insert("strength", frame=30); f.strength = 0; f.keyframe_insert("strength", frame=52)
    for i in range(1, 111): S.frame_set(i)
    d = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(d).to_mesh(); a = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", a); return a.reshape(-1, 3), fs, m
if __name__ == "__main__":
    import time; t = time.time(); V, F, n, tip = govde(); print(len(V), "nokta"); K = {}
    for i in range(3): a, fs, m = benzet(11 + i * 7, V, F, n, tip); K[f"v{i}"] = a; print(i, a.min(0), a.max(0), round(time.time() - t, 1), flush=True)
    K["duz"] = np.array(V, "f4"); K["m"] = m; K["f3"] = np.array([f for f in fs if len(f) == 3]); K["f4"] = np.array([f for f in fs if len(f) == 4]); np.savez_compressed(sys.argv[1], **K)
