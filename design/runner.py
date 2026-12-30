# 런너판: 색깔별로 눕혀 배치하고 틀에 두 군데 이상 붙인다
from engine import *
import os, json, shutil
from clean import clean, tm
K = pickle.load(open('kit.pkl', 'rb')); W, Hmax, BAR, GAPY, GAPX = 128, 82, 3.0, 1.8, 2.2
DIRS = [unit((x, y, z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
def lay(M):
    H = M.hull(); me = H.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; f = np.asarray(me.tri_verts)
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); ar = np.linalg.norm(n, axis=1); idx = np.argsort(-ar)[:40]
    best = None
    for d in list(-n[idx]/ar[idx][:, None])+DIRS:
        q = v@rotm(d).T; h = np.ptp(q[:, 2]); foot = ar[(n/ar[:, None])@(-d) > .999].sum()/2
        s = h-min(foot, 60)*.02
        if best is None or s < best[0]: best = (s, d)
    Q = rotm(best[1]); q = (v@Q.T)[:, :2]; b2 = None
    for t in np.radians(range(0, 180, 3)):
        R2 = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]); e = np.ptp(q@R2[:2, :2].T, axis=0)
        if e[0] >= e[1] and (b2 is None or e[0]*e[1] < b2[0]): b2 = (e[0]*e[1], R2)
    M = tf(M, b2[1]@Q); b = M.bounding_box(); return M.translate((-b[0], -b[1], -b[2]))
it = []
for name, seg, col, d, v, f in K:
    M = lay(mk(v, f)); b = M.bounding_box(); it.append(dict(name=name, seg=seg, col={'ink': 'frame', 'eye': 'orange'}.get(col, col), M=M, w=b[3], h=b[5], d=b[4]))
def hity(M, x, y0, s, z):   # 막대에서 부품까지 y방향으로 쏜다
    r = M.ray_cast((x, y0, z), (x, y0+s*60, z)); return r
import inspect
plates = []; gates_bad = []
for col in ('navy', 'white', 'frame', 'steel', 'orange'):
    L = sorted([i for i in it if i['col'] == col], key=lambda i: (-i['d'], -i['w'])); rows = []
    for i in L:
        for r in rows:
            if r['x']+i['w'] <= W-2*BAR-2*GAPX: r['l'].append((i, r['x'])); r['x'] += i['w']+GAPX; break
        else: rows.append(dict(x=i['w']+GAPX, d=i['d'], l=[(i, 0)]))
    cur = None
    for r in rows:
        need = r['d']+2*GAPY+BAR
        if cur is None or cur['y']+need > Hmax: cur = dict(col=col, y=BAR, rows=[]); plates.append(cur)
        cur['rows'].append((cur['y'], r)); cur['y'] += need
OUT = 'runner'; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); num = 0; info = []; cnt = {}
KO = {'navy': 'A 남색', 'white': 'B 흰색', 'frame': 'C 검은회색', 'steel': 'D 은색', 'orange': 'E 주황'}
def bar(x0, x1, y0, y1): return box(x0, x1, y0, y1, 0, BAR)
for P in plates:
    H = P['y']; wd = max(r['x'] for _, r in P['rows'])+GAPX+2*BAR; body = [bar(0, wd, 0, BAR), bar(0, BAR, 0, H), bar(wd-BAR, wd, 0, H)]; gl = []; labels = []
    for y, r in P['rows']:
        top = y+r['d']+2*GAPY; body.append(bar(0, wd, top, top+BAR)); xx = BAR+GAPX+(W-2*BAR-2*GAPX-0)*0
        for i, x in r['l']:
            oy = y+GAPY+(r['d']-i['d'])/2; M = i['M'].translate((xx+x, oy, 0)); num += 1; labels.append((num, i['name'], xx+x+i['w']/2, oy+i['d']/2)); t = trimesh.Trimesh(pts(M), M.to_mesh().tri_verts, process=False); ng = 0
            for s, yb in ((1, y-.4), (-1, top+.4)):
                best = []
                for fx in np.linspace(.08, .92, 22):
                    for z in (1.5, 1.0, 2.2, 3.0, .6):
                        if z > i['h']-.25: continue
                        o = np.array([[xx+x+fx*i['w'], yb, z]]); loc = t.ray.intersects_location(o, [[0, s, 0]])[0]
                        if len(loc) < 2: continue
                        k = np.sort(np.abs(loc[:, 1]-yb)); 
                        if k[1]-k[0] < .7: continue
                        best.append((k[0]+abs(fx-(.3 if s > 0 else .7))*3+abs(z-1.5)*.5, fx, z, k[0]))
                if not best: continue
                best.sort(); use = [best[0]]
                if i['w'] > 28: 
                    far = [b for b in best if abs(b[1]-best[0][1]) > .45]; use += far[:1]
                for _, fx, z, k in use:
                    X = xx+x+fx*i['w']; h = yb+s*k; a = h-s*min(1.3, k*.6); g = [rod((X, yb, 1.5), (X, a, z), .9, seg=16), rod((X, a, z), (X, h+s*.3, z), .85, .42, seg=16)]; gl += g; ng += 1
            if ng < 1: gates_bad.append(i['name'])
            i['ng'] = ng; body.append(M)
    cnt[P['col']] = cnt.get(P['col'], 0)+1; nm = KO[P['col']]+str(cnt[P['col']]); U = union(body+gl); U = union([x for x in U.decompose() if x.volume() > .01]); parts = len(U.decompose())
    b = U.bounding_box(); tt = clean(U); print('' if tt is not None else '정리 실패 '+nm); (tt if tt is not None else tm(U)).export(f'{OUT}/{nm}.stl')
    info.append(dict(name=nm, col=P['col'], size=[round(b[3]-b[0]), round(b[4]-b[1]), round(b[5]-b[2], 1)], n=len(labels), bodies=parts, vol=round(U.volume()/1000, 1), labels=labels)); print(nm, info[-1]['size'], '부품', len(labels), '덩어리', parts, 'ml', info[-1]['vol'])
    exp = sum(i['M'].volume() for _, r in P['rows'] for i, _ in r['l'])
one = [i['name'] for i in it if i.get('ng') == 1]
print('판', len(info), '부품', num, '게이트 없음', gates_bad, '한 군데만', len(one), '총 ml', sum(i['vol'] for i in info), '가장 작은 치수', sorted((round(min(i['w'], i['d'], i['h']), 2), i['name']) for i in it)[:12])
json.dump(info, open('runner.json', 'w', encoding='utf8'), ensure_ascii=False)
