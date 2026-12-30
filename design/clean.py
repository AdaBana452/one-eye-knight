import trimesh, numpy as np, manifold3d as m3
def tm(M):
    me = M.to_mesh(); v = np.round(np.asarray(me.vert_properties)[:, :3].astype(np.float64), 4).astype(np.float32); t = trimesh.Trimesh(v, me.tri_verts, process=True); t.merge_vertices(); t.update_faces(t.nondegenerate_faces()); t.remove_unreferenced_vertices(); return t
def ok(t): return t.is_watertight and t.is_winding_consistent and t.volume > 0
def clean(M, name=''):
    """STL로 저장해도 막힌 입체가 되는 상태로 정리"""
    v0 = M.volume(); best = None
    for tol in (.002, .005, .01, .015, .02, .03, .04):
        for sh in ((0, 0, 0), (.0137, .0071, .0093), (.31, .17, .23)):
            S = M.translate(sh).simplify(tol); b = S.decompose(); S = sum(sorted([x for x in b if x.volume() > .01], key=lambda x: -x.volume())[1:], sorted(b, key=lambda x: -x.volume())[0]); t = tm(S)
            if ok(t) and abs(t.volume-v0) < .01*v0+.05:
                return t
    return None
