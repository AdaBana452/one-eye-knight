from assemble import *
PIV = {'pelvis': (None, (0,0,94)), 'torso': ('pelvis', (0,0,102)), 'head': ('torso', (0,0,160))}
for s, n in ((1,'L'),(-1,'R')):
    PIV.update({'thigh'+n: ('pelvis', (s*10.6,0,87)), 'knee'+n: ('thigh'+n, (s*10.5,1,58)), 'shin'+n: ('knee'+n, (s*10.5,1,50.5)), 'foot'+n: ('shin'+n, (s*11,1,9.5)), 'arm'+n: ('torso', (s*19.5,0,141)), 'fore'+n: ('arm'+n, (s*32.4,0,114)), 'hand'+n: ('fore'+n, (s*32.4,0,91.8)), 'wing'+n: ('torso', (s*14,22,144))})
PIV['shield'] = ('foreL', (0,0,0)); PIV['lance'] = ('handR', (0,0,0))
P1 = {'torso': (3,0,8), 'head': (4,0,-14), 'armR': (-4,8,-10), 'foreR': (-88,0,0), 'handR': (0,0,0), 'armL': (-8,-11,-26), 'foreL': (-24,0,0), 'wingL': (-6,0,0), 'wingR': (-6,0,0),
      'thighL': (-9,-9,12), 'kneeL': (4,0,0), 'shinL': (6,0,0), 'footL': (-1,9,0), 'thighR': (3,10,-14), 'kneeR': (1,0,0), 'shinR': (0,0,0), 'footR': (-4,-10,0)}
def mats(P):
    out = {}
    def g(s):
        if s in out: return out[s]
        pa, c = PIV[s]; c = np.array(c, float); R = euler(*P.get(s, (0,0,0))); t = c-R@c
        if pa: Rp, tp = g(pa); R, t = Rp@R, Rp@t+tp
        out[s] = (R, t); return out[s]
    for s in PIV: g(s)
    return out
def check(P):
    m = mats(P); A = [(s, p.name, tf(p.M, *m[s])) for s, v in SEG.items() for p in v]; bad = []
    for i, (s, n, M) in enumerate(A):
        for t, k, N in A[i+1:]:
            if t != s and near(M, N, 0):
                v = (M ^ N).volume()
                if v > .1: bad.append((round(v, 1), n, k))
    return A, sorted(bad, reverse=True)
best = None
for zz in range(-30, 31, 2):
    for xx in range(-12, 13, 2):
        P1['handR'] = (xx, 0, zz); d = mats(P1)['lance'][0]@np.array([0, -1., 0]); q = math.hypot(d[0], d[1]+.02)
        if best is None or q < best[0]: best = (q, xx, zz)
P1['handR'] = (best[1], 0, best[2])
if __name__ == '__main__':
    print('손목', best)
    A, bad = check(P1); print('자세 충돌', len(bad), bad[:20]); z = {k: min(M.bounding_box()[2] for s, n, M in A if n.startswith(k)) for k in ('sole', 'lance_butt')}; zr = [round(M.bounding_box()[2], 2) for s, n, M in A if n.startswith('sole')]; print(z, zr)
    pickle.dump({'slide': z['lance_butt']-min(zr), 'pose': {k: v for k, v in mats(P1).items()}}, open('pose.pkl', 'wb'))
