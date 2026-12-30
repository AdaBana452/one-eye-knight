# 조립 엔진: 겉모양 -> 끼워 맞추는 부품. 단위 mm
import pickle, math, numpy as np, manifold3d as m3, trimesh
from scipy.ndimage import minimum_filter, maximum_filter
Mf = m3.Manifold
GAP = .08      # 붙는 면 틈(한쪽)
PIN = .05      # 핀 구멍 반지름 여유
JG = .20       # 움직이는 부위 사이 틈
RAW, JO, NEUTRAL, HERO, PARENT = pickle.load(open('raw.pkl', 'rb'))
def unit(d): d = np.array(d, float); return d/np.linalg.norm(d)
def mk(v, f): return Mf(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
def pts(M): return np.asarray(M.to_mesh().vert_properties)[:, :3]
def hullp(p): return Mf.hull_points(np.asarray(p, np.float32))
def union(l): return Mf.batch_boolean(list(l), m3.OpType.Add) if len(l) else Mf()
D14 = np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]+[[a,b,c] for a in(.577,-.577) for b in(.577,-.577) for c in(.577,-.577)])
def fatten(M, g):
    p = pts(M.hull()); return hullp((p[:, None]+D14[None]*g).reshape(-1, 3))
def sweep(H, d, L=80): p = pts(H); return hullp(np.vstack([p, p+unit(d)*L]))
def rotm(a, b=(0, 0, 1)):   # a축을 b로 돌리는 행렬
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a@b
    if c < -.99999: return np.diag([1, -1, -1.]) if abs(a[2]) > .9 else np.diag([-1, -1, 1.])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
def tf(M, R=np.eye(3), t=(0, 0, 0)): return M.transform(np.hstack([R, np.array(t, float).reshape(3, 1)]))
def rod(p, q, r, r2=None, seg=32):
    p, q = np.array(p, float), np.array(q, float); h = np.linalg.norm(q-p)
    return tf(Mf.cylinder(h, r, r if r2 is None else r2, seg), rotm((0, 0, 1), q-p), p)
def ball(c, r): return Mf.sphere(r, 40).translate(tuple(map(float, c)))
def box(x0, x1, y0, y1, z0, z1): return Mf.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
def euler(rx, ry, rz):
    x, y, z = map(math.radians, (rx, ry, rz)); c, s = math.cos, math.sin
    X = np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]); Y = np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]); Z = np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
    return Z@Y@X
def about(M, R, c): c = np.array(c, float); return tf(M, R, c-R@c)
def biggest(M, name=''):
    b = M.decompose()
    if len(b) < 2: return M
    b.sort(key=lambda x: -x.volume()); lost = sum(x.volume() for x in b[1:])
    if lost > .06*b[0].volume(): LOG.append(f'{name}: 조각 {len(b)}개로 갈라져 {lost:.1f}mm3 버림 (남은 {b[0].volume():.1f})')
    return b[0]
LOG = []; CUTS = {}
def raw(base, joint, side=0):
    """그려 둔 모양 + 새긴 디테일. side: 1 왼쪽(+x), -1 오른쪽, 0 전부"""
    out = []
    for r in RAW:
        if r['name'].split('.')[0] != base or r['joint'] != joint or r['host']: continue
        if side and np.sign((r['v'][:, 0].min()+r['v'][:, 0].max())/2) != side: continue
        M = mk(r['v'], r['f']); kids = [q for q in RAW if q['host'] == r['name']]
        cutl = [mk(q['v'], q['f']) for q in kids if q['name'][:8] in ('det_line', 'det_vent')]
        addl = [mk(q['v'], q['f']) for q in kids if q['name'][:8] not in ('det_line', 'det_vent', 'det_hatc')]
        if cutl: M = M-union(cutl)
        if addl: M = biggest(M+union(addl))
        out.append((M, r['color'], hullp(r['v'])))
    if not out: raise KeyError((base, joint, side))
    return union([o[0] for o in out]), out[0][1], [o[2] for o in out]
def hatches(base, joint, side=0):
    out = []
    for r in RAW:
        if r['name'].split('.')[0] != base or r['joint'] != joint or r['host']: continue
        c = (r['v'].min(0)+r['v'].max(0))/2
        if side and np.sign(c[0]) != side: continue
        for q in RAW:
            if q['host'] == r['name'] and q['name'].startswith('det_hatch'):
                w = q['v']-q['v'].mean(0); n = np.linalg.svd(w, full_matrices=False)[2][2]; n = n if n@(q['v'].mean(0)-c) > 0 else -n
                out.append((mk(q['v'], q['f']), q['color'], n))
    return out
class Part:
    def __init__(s, name, M, color, seg, d, cx): s.name, s.M, s.color, s.seg, s.d, s.cx, s.pins = name, M, color, seg, unit(d), cx, 0
SEG = {}; ALL = {}
def near(A, B, pad=1.0):
    a, b = A.bounding_box(), B.bounding_box(); return all(a[i]-pad < b[i+3] and b[i]-pad < a[i+3] for i in range(3))
def grid_hits(M, Q, xs, ys):
    me = M.to_mesh(); t = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3]@Q.T, me.tri_verts, process=False)
    X, Y = np.meshgrid(xs, ys, indexing='ij'); o = np.stack([X.ravel(), Y.ravel(), np.full(X.size, 500.)], 1)
    loc, ray, _ = t.ray.intersects_location(o, np.tile([0, 0, -1.], (len(o), 1)), multiple_hits=True)
    H = [[] for _ in range(len(o))]
    for z, r in zip(loc[:, 2], ray): H[r].append(z)
    out = []
    for h in H:
        h = sorted(h); u = []
        for z in h:
            if not u or z-u[-1] > 1e-3: u.append(z)
        out.append(u if len(u) % 2 == 0 else [])
    return out
SIZES = ((1.25, 3.2), (1.0, 2.6), (.8, 2.0), (.65, 1.5), (.5, 1.1))
def pegs(A, hosts, want=2, gmax=.8, sizes=SIZES):
    """핀 자리를 찾아 핀은 A에, 구멍은 상대에. 상대 부품마다 want개까지"""
    Q = rotm(A.d); done = 0
    for h in hosts:
        pa, ph = pts(A.M)@Q.T, pts(h.M)@Q.T
        lo = np.maximum(pa.min(0), ph.min(0))[:2]; hi = np.minimum(pa.max(0), ph.max(0))[:2]
        if (hi-lo).min() < 1.2: continue
        st = .25; xs, ys = np.arange(lo[0]-.5, hi[0]+.5, st)+.0137, np.arange(lo[1]-.5, hi[1]+.5, st)+.0091
        ha, hh = grid_hits(A.M, Q, xs, ys), grid_hits(h.M, Q, xs, ys); n = len(ha)
        ab, at, ht, hd = np.full(n, np.nan), np.zeros(n), np.full(n, np.nan), np.zeros(n)
        for i in range(n):
            if len(ha[i]) < 2 or len(hh[i]) < 2: continue
            # A의 각 구간 바닥 아래에서 상대 윗면을 찾는다
            for k in range(0, len(ha[i]), 2):
                b, t = ha[i][k], ha[i][k+1]
                c = [(hh[i][q+1], hh[i][q+1]-hh[i][q]) for q in range(0, len(hh[i]), 2) if hh[i][q+1] < b+.25]
                if c: ab[i], at[i], (ht[i], hd[i]) = b, t-b, max(c); break
        sh = (len(xs), len(ys)); ab, at, ht, hd = (a.reshape(sh) for a in (ab, at, ht, hd)); bad = np.isnan(ab) | np.isnan(ht)
        got = 0
        for r, L in sizes:
            def fp(R): k = int(math.ceil(R/st)); a = np.arange(-k, k+1)*st; return np.hypot(*np.meshgrid(a, a)) <= R+.05
            big, sm = fp(r+.45), fp(r)
            amax = maximum_filter(np.where(bad, 1e6, ab), footprint=sm, mode='constant', cval=1e6)
            atop = minimum_filter(np.where(bad, -1e6, ab+at), footprint=sm, mode='constant', cval=-1e6)
            hmin = minimum_filter(np.where(bad, -1e6, ht), footprint=big, mode='constant', cval=-1e6)
            hflo = maximum_filter(np.where(bad, 1e6, ht-hd), footprint=big, mode='constant', cval=1e6)
            hmax = maximum_filter(np.where(bad, 1e6, ht), footprint=big, mode='constant', cval=1e6)
            ok = (atop-amax > .7) & (hmin-hflo > L*.8+.5) & (amax-hmin < gmax+.6) & (hmax-hmin < 2.0)
            I = np.argwhere(ok)
            if not len(I): continue
            P = np.stack([xs[I[:, 0]], ys[I[:, 1]]], 1); c = P.mean(0)
            i0 = np.argmax(np.hypot(*(P-c).T)) if want > 1 else np.argmin(np.hypot(*(P-c).T)); pick = [i0]
            if want > 1:
                dd = np.hypot(*(P-P[i0]).T); j = np.argmax(dd)
                if dd[j] > 2*r+1.2: pick.append(j)
            for i in pick:
                a, b = I[i]; dep = min(L, hmin[a, b]-hflo[a, b]-.5); z0 = hmin[a, b]-dep; z1 = amax[a, b]+min(1.6, (atop[a, b]-amax[a, b])*.75)
                f = lambda z: Q.T@np.array([P[i][0], P[i][1], z])
                A.M = A.M+rod(f(z0+.3), f(z1), r)+rod(f(z0), f(z0+.3), r-.25, r)
                hole = rod(f(z0-.35), f(z1+30), r+PIN)
                for q in SEG[A.seg]:
                    if q is not A and near(q.M, hole, 0): q.M = q.M-hole
                got += 1
            break
        done += got
    A.pins += done
    return done
def add(name, M, color, seg, d=(0, 0, 1), mode='pin', cx=None, sink=0, into=None, want=2, gmax=.8, gap=GAP):
    """mode base/pin/inlay/none. d = 다 조립한 상태에서 이 부품을 빼는 방향"""
    L = SEG.setdefault(seg, []); cx = cx or [M.hull()]; P = Part(name, M, color, seg, d, cx); d = P.d
    if mode == 'inlay':
        if sink:
            new = [hullp(np.vstack([pts(c), pts(c)-d*sink])) for c in cx]
            P.M = P.M+union([n-c for n, c in zip(new, cx)]); cx = P.cx = new
        for q in L:
            for c in cx:
                w = sweep(fatten(c, gap), d)
                if near(q.M, w, 0): q.M = q.M-w
    elif mode in ('pin', 'none'):
        v0 = P.M.volume()
        for q in L:
            for c in q.cx:
                w = sweep(fatten(c, gap), -d)
                if near(P.M, w, 0): P.M = P.M-w
        P.M = biggest(P.M, name)
        if P.M.is_empty() or P.M.volume() < .12*v0: LOG.append(f'{name}: 부피가 {v0:.1f} -> {P.M.volume():.1f}로 너무 줄었음')
        if mode == 'pin' and not P.M.is_empty():
            hs = [q for q in L if (into is None or q.name in into) and near(q.M, P.M, gmax+.5)]
            if into is None:   # 가장 크게 맞닿는 상대부터 찾아 두 개면 멈춘다
                n = 0
                for q in sorted(hs, key=lambda q: -q.M.volume()):
                    n += pegs(P, [q], want, gmax)
                    if n >= want: break
            else: n = pegs(P, hs, want, gmax)
            if not n: LOG.append(f'{name}: 핀 자리를 못 찾음')
    L.append(P); ALL[name] = P
    return P
def cutseg(seg, M):
    for q in SEG[seg]:
        if near(q.M, M, 0): q.M = biggest(q.M-M, q.name)
def joint(name, cup, stud, c, a, r, stem, collar=None, wall=1.3, studd=None, after=None):
    """볼 관절. cup 쪽 몸에 컵을 끼우고 stud 쪽 몸에 축을 박는다. a = 컵이 열린 방향"""
    c, a = np.array(c, float), unit(a); R = r+wall; b0, b1 = c-a*(r+.9), c+a*r*.55
    CUTS[name] = rod(b0, b1+a*12, R+.04)+rod(b1, b1+a*14, R*.86, R*.86+9); cutseg(cup, CUTS[name])
    C = rod(b0, b1, R)-ball(c, r+.03)-rod(c+a*r*.35, c+a*(r+3), r*.86, r*.86+1.6)
    p, _, _ = np.linalg.svd(a.reshape(3, 1)); u, w = p[:, 1], p[:, 2]
    for q in (u, w):
        s = hullp([c-a*r*.35+q*x*20+np.cross(a, q)*y+a*z for x in (-1, 1) for y in (-.3, .3) for z in (0, 20)]); C = C-s
    P = Part(name+'_cup', biggest(C), 'frame', cup, a, [rod(b0, b1, R)]); SEG[cup].append(P); ALL[P.name] = P
    rs = r*.56; e = c+a*stem; S = ball(c, r)+rod(c, e-a*.3, rs, seg=24)+rod(e-a*.3, e, rs, rs-.25, 24); cxs = [rod(c, e, rs, seg=24)]
    if collar: k = rod(c+a*collar[0], c+a*collar[1], collar[2]); S = S+k; cxs.append(k)
    for q in SEG[stud]:
        if near(q.M, S, 0): q.M = biggest(q.M-ball(c, r+.15), q.name)
        for k in cxs:
            w = sweep(fatten(k, PIN), studd if studd is not None else -a, 40) if not collar or k is cxs[0] else sweep(fatten(k, GAP), -a, 40)
            if near(q.M, w, 0): q.M = biggest(q.M-w, q.name)
    P = Part(name+'_stud', S, 'frame', stud, -a, cxs+[ball(c, r)]); SEG[stud].append(P); ALL[P.name] = P
def yieldto(M, winners, c=None, rots=((0, 0, 0),), g=JG, name=''):
    """다른 부위와 닿는 자리를 깎아 움직일 틈을 낸다"""
    v0 = M.volume()
    for W in winners:
        for r in rots:
            w = fatten(W, g)
            if any(r): w = about(w, euler(*r), c)
            if near(M, w, 0): M = M-w
    M = biggest(M, name)
    if M.volume() < .5*v0: LOG.append(f'{name}: 움직일 틈 때문에 {v0:.0f} -> {M.volume():.0f}')
    return M
