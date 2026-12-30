# 끼울 수 있는지, 얼마나 움직이는지, 멋진 자세에서 부딪히는지
import sys
from assemble import *
print('부품', sum(map(len, SEG.values())), LOG)
bad=[]
for s, v in SEG.items():
    if s == 'lance': continue
    for i, p in enumerate(v):
        if p.name.endswith(('_cap','_cap_R')): continue
        prev = [q for q in v[:i]]
        for t in (.3, .8, 1.5, 2.5, 4, 6, 9, 13, 18, 25):
            M = p.M.translate(tuple(map(float,p.d*t))); o = [(q.name, round((M ^ q.M).volume(), 2)) for q in prev if near(M, q.M, 0)]; o = [x for x in o if x[1] > .05]
            if o: bad.append((s, p.name, t, o[:3])); break
print('빼는 길이 막힌 것', len(bad)); [print('  ', b) for b in bad]
C = {k: Mf.compose([p.M for p in v]) if hasattr(Mf,'compose') else union([p.M for p in v]) for k, v in SEG.items()}
PIV = {'head': ('torso', (0,0,160)), 'torso': ('pelvis', (0,0,102)), 'thighL': ('pelvis', (10.6,0,87)), 'kneeL': ('thighL', (10.5,1,58)), 'shinL': ('kneeL', (10.5,1,50.5)), 'footL': ('shinL', (11,1,9.5)), 'armL': ('torso', (19.5,0,141)), 'foreL': ('armL', (32.4,0,114)), 'handL': ('foreL', (32.4,0,91.8)), 'wingL': ('torso', (14,22,144))}
AX = {'앞(-x)': (-1,0,0), '뒤(+x)': (1,0,0), '벌림(-y)': (0,-1,0), '모음(+y)': (0,1,0), '돌림+': (0,0,1), '돌림-': (0,0,-1)}
def names(ch, pa, R, c):
    r = []
    for p in SEG[ch]:
        M = about(p.M, R, c)
        for q in SEG[pa]:
            if near(M, q.M, 0):
                v = (M ^ q.M).volume()
                if v > .1: r.append((round(v,1), p.name, q.name))
    return sorted(r, reverse=True)[:2]
for ch, (pa, c) in PIV.items():
    base = (C[ch] ^ C[pa]).volume(); row = []
    for n, a in AX.items():
        if ch in ('kneeL','shinL','foreL','wingL') and a[0] == 0: continue
        lim = 0; why = ''
        for k in range(5, 125, 5):
            R = euler(*(np.array(a)*k))
            if (about(C[ch], R, c) ^ C[pa]).volume() > base+.25: why = names(ch, pa, R, c)[:1]; break
            lim = k
        row.append(f'{n} {lim}° {why if lim < 45 else ""}')
    print(ch, '<-', pa, f'기본겹침 {base:.2f}', ' | '.join(row))
