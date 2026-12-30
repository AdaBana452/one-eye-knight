import sys, os, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for f in ('kit.py', 'body.py', 'limbs.py'):
    src = open(os.path.join(HERE, f), encoding='utf8').read()
    if f == 'kit.py': src = src.replace('LW = .085', 'LW = .125')
    exec(src)
pose({}); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name[:3] == 'CUT': continue
    e = o.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.verts.index_update(); W = o.matrix_world
    v = np.array([W @ x.co for x in bm.verts]); f = np.array([[x.index for x in q.verts] for q in bm.faces])
    vol = np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()/6
    if vol < 0: f = f[:, ::-1]
    out.append(dict(name=o.name, joint=o.get('j'), host=o.get('host'), color=o.data.materials[0].name, v=v, f=f, open=sum(len(x.link_faces) != 2 for x in bm.edges)))
J2 = {n: tuple(e.matrix_world.translation) for n, (e, _) in J.items()}
pickle.dump((out, J2, NEUTRAL, HERO, {n: (e.parent.name[2:] if e.parent else None) for n, (e, _) in J.items()}), open(os.path.join(HERE, 'raw.pkl'), 'wb'))
print('OUT', len(out), 'open', [(x['name'], x['open']) for x in out if x['open']]); print(J2)
