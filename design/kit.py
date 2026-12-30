# 외눈 수호 기사 - 모양 도구. 단위 mm, 앞 = -Y, 위 = +Z
import bpy, bmesh, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V, Matrix as M, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
rad = math.radians
MAT = {}
def mat(n, c, rough=.42, metal=0, emit=0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*c, 1); MAT[n] = m
mat('navy', (.010, .021, .066)); mat('white', (.62, .61, .57)); mat('frame', (.045, .048, .055), .38, .55)
mat('orange', (.85, .17, .015)); mat('eye', (1, .16, .01), .2, 0, 1.1); mat('ink', (.006, .007, .01), .8)
mat('steel', (.33, .34, .36), .3, .85)
COUNT = {}; J = {}; LW = .085
def joint(n, loc, parent=None):
    e = bpy.data.objects.new('J_' + n, None); bpy.context.collection.objects.link(e)
    J[n] = (e, V(loc))
    if parent: e.parent = J[parent][0]; e.location = V(loc) - J[parent][1]
    else: e.location = loc
    e.rotation_mode = 'XYZ'
SC = {'kn': (1.13, 1.12, 1), 'an': (1.16, 1.16, 1.12), 'hi': (1.1, 1.1, 1), 'sh': (1.04, 1.06, 1.03)}
def fat(bm, j, rigid=False):   # 관절 기준으로 부위를 굵게. 원통은 위치만 옮긴다
    f = SC.get(j[:2])
    if not f or j in ('head',): return
    p = J[j][1]; g = lambda c: V([p[i]+(c[i]-p[i])*f[i] for i in range(3)])
    if rigid:
        c = sum((v.co for v in bm.verts), V())/len(bm.verts); d = g(c)-c
        for v in bm.verts: v.co += d
    else:
        for v in bm.verts: v.co = g(v.co)
def finish(bm, name, color, j, bev=.35, panels=(), s=1, rigid=False, flat=1.5):
    if s < 0:
        for v in bm.verts: v.co.x = -v.co.x
    fat(bm, j, rigid)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(flat), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(12)]
        bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=2, profile=.6, affect='EDGES', clamp_overlap=True)
    for d, m, area in panels:  # 패널선: 방향, 가장자리 여백, 최소 넓이
        d = V(d).normalized()
        if s < 0: d.x = -d.x
        for f in [f for f in bm.faces if f.normal.dot(d) > .8 and f.calc_area() > area and len(f.verts) > 3]:
            bmesh.ops.inset_region(bm, faces=[f], thickness=m, use_even_offset=True)
            r = bmesh.ops.inset_region(bm, faces=[f], thickness=.16, depth=-.3, use_even_offset=True)['faces']
            r += bmesh.ops.inset_region(bm, faces=[f], thickness=.10, depth=.3, use_even_offset=True)['faces']
            for g in r: g.material_index = 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(MAT[color]); me.materials.append(MAT['ink'])
    e, p = J[j]; o.parent = e; o.location = -p
    o['j'] = j; COUNT[j] = COUNT.get(j, 0) + (name[:4] != 'det_')
    return o
def hull(pts, name, color, j, s=1, **k):
    bm = bmesh.new()
    for p in pts: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    x = [g for g in set(r['geom_interior'] + r['geom_unused']) if isinstance(g, bmesh.types.BMVert) and g.is_valid]
    if x: bmesh.ops.delete(bm, geom=x, context='VERTS')
    k.setdefault('flat', 9)
    return finish(bm, name, color, j, s=s, **k)
def R(z, x0, x1, yf, yb, cf=2, cb=2, sy=0):
    q = [(x0+cf, yf), (x1-cf, yf), (x1, yf+cf), (x1, yb-cb), (x1-cb, yb), (x0+cb, yb), (x0, yb-cb), (x0, yf+cf)]
    return [(x, y, z + sy*y) for x, y in q]
def T(loc=(0, 0, 0), rot=(0, 0, 0)):
    return M.Translation(loc) @ Euler([rad(a) for a in rot]).to_matrix().to_4x4()
def plate(prof, th, name, color, j, m=M(), ch=.6, s=1, face=None, **k):
    """prof (u,v) 다각형을 XZ 평면에서 앞(-Y)으로 두께. face=(여백,넓이): 앞면 패널선"""
    bm = bmesh.new(); n = len(prof)
    if sum(prof[i][0]*prof[(i+1) % n][1] - prof[(i+1) % n][0]*prof[i][1] for i in range(n)) < 0: prof = prof[::-1]
    def inset(d):
        out = []
        for i in range(n):
            p0, p1, p2 = V(prof[i-1]), V(prof[i]), V(prof[(i+1) % n])
            e1 = (p1-p0).normalized(); e2 = (p2-p1).normalized()
            n1 = V((-e1.y, e1.x)); n2 = V((-e2.y, e2.x))
            out.append(p1 + (n1+n2) / max(.35, 1 + n1.dot(n2)) * d)
        return out
    L = [[bm.verts.new(m @ V((u, y, v))) for u, v in q] for q, y in ((prof, 0), (prof, -(th-ch)), (inset(ch), -th))]
    bm.faces.new(L[0]); bm.faces.new(L[2])
    for A, B in zip(L, L[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i+1) % n], B[(i+1) % n], B[i]))
    if face: k['panels'] = [(tuple(m.to_3x3() @ V((0, -1, 0))), *face)]
    return finish(bm, name, color, j, s=s, **k)
AX = {'x': T(rot=(0, 90, 0)), 'y': T(rot=(90, 0, 0)), 'z': M()}
def lathe(prof, name, color, j, m=M(), seg=40, s=1, smooth=True, **k):
    bm = bmesh.new(); rows = []
    for r, h in prof:
        if r > 1e-6: rows.append([bm.verts.new(m @ V((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), h))) for i in range(seg)])
        else: rows.append([bm.verts.new(m @ V((0, 0, h)))])
    for A, B in zip(rows, rows[1:]):
        for i in range(seg):
            u = []
            for v in (A[i % len(A)], A[(i+1) % len(A)], B[(i+1) % len(B)], B[i % len(B)]):
                if v not in u: u.append(v)
            if len(u) > 2: bm.faces.new(u)
    k.setdefault('bev', 0); k.setdefault('rigid', True)
    o = finish(bm, name, color, j, s=s, **k)
    if smooth: o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=rad(28))
    return o
def cyl(c, ax, r, h, name, color, j, s=1, e=.5, seg=40):
    return lathe([(0, -h/2), (r-e, -h/2), (r, -h/2+e), (r, h/2-e), (r-e, h/2), (0, h/2)], name, color, j, T(c) @ AX[ax], seg, s)
def disc(c, m, r, name, j, s=1, core='orange'):
    mm = T(c) @ m
    lathe([(0, -1), (r, -1), (r, .7), (r-.35, 1), (r*.72, 1), (r*.66, .5), (0, .5)], name+'_ring', 'steel', j, mm, s=s)
    lathe([(0, .3), (r*.6, .3), (r*.6, .7), (r*.45, .95), (0, 1.05)], name+'_core', core, j, mm, s=s)
def nozzle(c, m, r, l, name, j, s=1):
    mm = T(c) @ m
    lathe([(0, 0), (r*.55, 0), (r*.6, l*.18), (r*.8, l*.45), (r*.97, l*.8), (r, l), (r*.88, l), (r*.7, l*.5), (r*.45, l*.3), (0, l*.3)], name, 'steel', j, mm, s=s)
    for q in (.42, .6, .78):
        a = r*(.62+q*.42)
        lathe([(a-.8, l*q-.4), (a+.25, l*q-.4), (a+.25, l*q+.4), (a-.8, l*q+.4), (a-.8, l*q-.4)], name+'_rib', 'frame', j, mm, s=s)
    lathe([(0, l*.3), (r*.4, l*.3), (r*.3, l*.55), (0, l*.62)], name+'_in', 'orange', j, mm, s=s)
def cut(o, pts, s=1, raw=False):
    bm = bmesh.new()
    for p in pts: bm.verts.new((p[0]*s, p[1], p[2]))
    if not raw: fat(bm, o['j'])
    bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); me.materials.append(MAT['ink'])
    c = bpy.data.objects.new('CUT', me); bpy.context.collection.objects.link(c); c.parent = o; c.hide_render = True
    d = o.modifiers.new('cut', 'BOOLEAN'); d.operation = 'DIFFERENCE'; d.solver = 'EXACT'; d.object = c; d.material_mode = 'TRANSFER'
def bx(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def tb(m, pts): return [tuple(m @ V(p)) for p in pts]
SIDES = ((1, 'L'), (-1, 'R'))
def pose(d):
    for n, (e, _) in J.items(): e.rotation_euler = [rad(a) for a in d.get(n, (0, 0, 0))]

def det(o, d, items, s=1, pick=0):
    n0 = set(bpy.data.objects.keys())
    det_(o, d, items, s, pick)
    for x in set(bpy.data.objects.keys())-n0: bpy.data.objects[x]['host'] = o.name
def det_(o, d, items, s=1, pick=0):
    """부품의 한 면에 새기는 디테일. (u,v)는 그 면 가운데에서 mm. 별도 조각이 아니라 부품에 새겨짐"""
    d = V((d[0]*s, d[1], d[2])).normalized()
    fs = sorted([f for f in o.data.polygons if f.normal.dot(d) > .72 and f.material_index == 0], key=lambda f: -f.area)
    if not fs: print('DET 면 없음', o.name); return
    f = fs[min(pick, len(fs)-1)]; n = f.normal.copy(); j = o['j']
    up = V((0, 0, 1))-n*n.z
    if up.length < .3: up = V((0, 1, 0))-n*n.y
    up.normalize(); rt = up.cross(n)
    B = M(((rt.x, -n.x, up.x, f.center.x), (rt.y, -n.y, up.y, f.center.y), (rt.z, -n.z, up.z, f.center.z), (0, 0, 0, 1)))
    sv = SC.copy(); SC.clear()
    tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])
    def on(u, v):   # 면 위로 투영
        c, nn, i, _ = tree.ray_cast(B @ V((u*s, -4, v)), -n, 9)
        return (c, nn, i) if c and nn.dot(n) > .7 else None
    def frame(c, nn):
        a = up-nn*nn.dot(up); a.normalize(); b = a.cross(nn)
        return M(((b.x, -nn.x, a.x, c.x), (b.y, -nn.y, a.y, c.y), (b.z, -nn.z, a.z, c.z), (0, 0, 0, 1)))
    for it in items:
        kd, u, v = it[:3]; a = it[3:]; h0 = on(u, v)
        if not h0 and kd != 'line': continue
        m = frame(h0[0], h0[1]) if h0 else None
        if kd == 'bolt':
            r = a[0] if a else .7
            lathe([(0, -.4), (r, -.4), (r, .1), (r-.15, .25), (r*.55, .25), (r*.45, .02), (0, .02)], 'det_bolt', 'steel', j, m @ AX['y'], seg=20)
        elif kd == 'vent':
            w, h, c = a[0], a[1], (a[2] if len(a) > 2 else 'frame'); N = max(2, round(h/1.1))
            hull(tb(m, bx(-w/2, w/2, -.05, .5, -h/2, h/2)), 'det_vent', 'ink', j, bev=0)
            for i in range(N): hull(tb(m @ T((0, -.12, -h/2+(i+.5)*h/N), (35, 0, 0)), bx(-w/2-.35, w/2+.35, -.32, .32, -.16, .16)), 'det_slat', c, j, bev=0)
        elif kd == 'hatch':
            w, h, c = a[0], a[1], (a[2] if len(a) > 2 else 'steel'); q = min(w, h)*.28
            plate([(-w/2+q, h/2), (w/2, h/2), (w/2, -h/2+q), (w/2-q, -h/2), (-w/2, -h/2), (-w/2, h/2-q)], .75, 'det_hatch', c, j, m @ T((0, .3, 0)), ch=.18, bev=.06)
        elif kd == 'line':   # 꺾인 패널선: 점 목록
            P = a[0]
            run = []
            def flush():
                if len(run) > 1 and (run[-1][0]-run[0][0]).length > .15:
                    c0, c1, nn = run[0][0], run[-1][0], run[0][1]; dr = (c1-c0); L = dr.length; dr.normalize(); w = nn.cross(dr)
                    hull([c0+dr*x+w*y+nn*z for x in (-.06, L+.06) for y in (-LW, LW) for z in (-.3, .018)], 'det_line', 'ink', j, bev=0)
                run.clear()
            for (x0, z0), (x1, z1) in zip(P, P[1:]):
                N = max(2, int(math.hypot(x1-x0, z1-z0)/.15))
                for q in range(N+1):
                    t = q/N; hh = on(u+x0+(x1-x0)*t, v+z0+(z1-z0)*t)
                    if not hh or (run and hh[1].dot(run[0][1]) < .9995): flush()
                    if hh: run.append(hh)
                flush()
    SC.update(sv)
