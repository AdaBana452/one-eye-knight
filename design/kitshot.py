import sys, os, pickle, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
exec(open('kit.py', encoding='utf8').read())
src = open('shot.py', encoding='utf8').read(); a = src.index("sc = bpy.context.scene"); b = src.index("def low()")
what = sys.argv[sys.argv.index('--')+1:]; scale = 1; exec(src[a:b])
sc.cycles.samples = 96
K = pickle.load(open('kit.pkl', 'rb')); PO = pickle.load(open('pose.pkl', 'rb'))['pose']; INF = json.load(open('runner.json', encoding='utf8')); NUM = {l[1]: l[0] for i in INF for l in i['labels']}
for m in MAT.values():   # 패인 곳을 어둡게(먹선 느낌)
    if m.name in ('floor', 'eye'): continue
    nt = m.node_tree; p = nt.nodes['Principled BSDF']; ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .45; ao.samples = 8
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = p.inputs['Base Color'].default_value[:]; rp.color_ramp.elements[0].position = .45; rp.color_ramp.elements[0].color = (*[x*.08 for x in c[:3]], 1); rp.color_ramp.elements[1].position = .72; rp.color_ramp.elements[1].color = c
    nt.links.new(ao.outputs['AO'], rp.inputs[0]); nt.links.new(rp.outputs[0], p.inputs['Base Color'])
OB = []
def clear():
    while OB: bpy.data.objects.remove(OB.pop())
def mesh(n, v, f, c):
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(MAT[c]); me.shade_smooth(); me.set_sharp_from_angle(angle=rad(22))
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); OB.append(o); return o
def shoot(fn, W, H): sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = os.path.join(HERE, fn); bpy.ops.render.render(write_still=True)
if 'hero' in what or 'heroq' in what:
    lo = 1e9; PS = pickle.load(open('pose.pkl', 'rb'))['slide']
    for n, s, c, d, v, f in K:
        R0, t = PO[s]; w = v@R0.T+t; lo = min(lo, w[:, 2].min()) if n.startswith('sole') else lo
        if s == 'lance': w = w-np.array(PO['lance'][0]@np.array([0, -1, 0]))*PS
        mesh(n, w, f, c)
    FL.location.z = lo
    look(24, 4, 900, (0, 0, 116), 76); shoot('k_hero.png', 1300, 1625); look(205, 12, 900, (0, 0, 116), 76); shoot('k_back.png', 1300, 1625); look(18, 3, 420, (0, -4, 144), 95); shoot('k_bust.png', 1400, 1250); clear()
from bpy_extras.object_utils import world_to_camera_view as w2c
SECT = [('1 머리', ['head'], 32, 8), ('2 몸통 앞', ['torso'], 28, 10), ('3 몸통 뒤', ['torso'], 205, 14), ('4 허리', ['pelvis'], 30, 14), ('5 날개 (왼쪽)', ['wingL'], 200, 10), ('6 팔 (왼쪽)', ['armL', 'foreL', 'handL'], 35, 10), ('7 다리 (왼쪽)', ['thighL', 'kneeL', 'shinL', 'footL'], 35, 10), ('8 방패', ['shield'], 62, 10), ('9 창', ['lance'], 60, 14)]
if 'explode' in what:
    res = {}; FL.hide_render = True; bg.inputs[0].default_value = (.72, .75, .8, 1); bg.inputs[1].default_value = .75
    for t, segs, az, el in SECT:
        P = []; dz = 0
        for s in segs:
            G = [k for k in K if k[1] == s]; base = G[0][4]; done = []
            for i, (n, _, c, d, v, f) in enumerate(G):
                off = np.zeros(3)
                if i and s != 'lance':
                    rk = sum(1 for e, u in done if e@d > .85 and np.linalg.norm((u-v.mean(0))-((u-v.mean(0))@d)*d) < 9); off = d*(13+9*rk+(9 if 'axle' in n else 0)-(26 if n.endswith('_cap') else 0))
                    done.append((d, v.mean(0)))
                if s == 'lance':
                    ordr = ['lance_butt', 'lance_shaft_low', 'lance_shaft_up', 'vamplate', 'lance_collar', 'lance_core']; q = ordr.index(n) if n in ordr else 5
                    off = np.array([0, -8.*q, 0])
                    if 'blade' in n: e = v.mean(0)-np.array([-32, 0, 79.6]); e[1] = 0; off = off+e/np.linalg.norm(e)*9
                P.append((n, c, v+off+[0, 0, dz], f))
            dz -= 26 if s != segs[-1] else 0
        A = np.vstack([p[2] for p in P]); cen = (A.min(0)+A.max(0))/2
        if t[0] == '3': P = [p for p in P if True]
        for n, c, v, f in P: mesh(n, v, f, c)
        W, H = (1700, 1300) if t[0] != '9' else (1900, 800)
        cam.data.type = 'ORTHO'; look(az, el, 700, cen, 80); bpy.context.view_layer.update()
        sc.render.resolution_x, sc.render.resolution_y = W, H; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = 100; bpy.context.view_layer.update()
        q = np.array([w2c(sc, cam, V(x))[:2] for x in A[::max(1, len(A)//4000)]]); ex = np.ptp(q, axis=0); mid = (q.max(0)+q.min(0))/2
        k = max(ex[0]*1.12, ex[1]*1.12); m_ = cam.matrix_world.to_3x3(); cam.location += m_@V(((mid[0]-.5)*100*W/H, (mid[1]-.5)*100, 0)); cam.data.ortho_scale = 100*k; bpy.context.view_layer.update()
        L = {}
        for n, c, v, f in P: x = w2c(sc, cam, V((v.min(0)+v.max(0))/2)); L[n] = (x[0]*W, (1-x[1])*H)
        fn = 'x_%s.png' % t[0]; shoot(fn, W, H); res[t] = dict(file=fn, labels=L); clear()
    json.dump(res, open('explode.json', 'w', encoding='utf8'), ensure_ascii=False)
if 'runner' in what:
    FL.hide_render = False; FL.location.z = -.5; import glob
    for i, r in enumerate(INF):
        bpy.ops.wm.stl_import(filepath=os.path.join(HERE, 'runner', r['name']+'.stl')); o = bpy.context.selected_objects[0]; o.data.materials.append(MAT[r['col']]); OB.append(o)
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=rad(22)); o.location = ((i % 4)*136-272, 200-(i//4)*88, 0)
    cam.data.type = 'PERSP'; look(0, 66, 1330, (-4, 95, 0), 78); shoot('k_runner.png', 2000, 1350)
