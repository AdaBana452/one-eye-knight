# 외눈 수호 기사: 부품 순서, 빼는 방향, 관절
from engine import *
import sys
def put(base, joint_, seg, d, mode='pin', side=0, name=None, pre=None, color=None, **k):
    M, col, cx = raw(base, joint_, side)
    if pre: M = pre(M)
    d = (d[0]*(side or 1), d[1], d[2])
    nm = name or base+({1: '_L', -1: '_R'}.get(side, '')); P = add(nm, M, color or col, seg, d, mode, cx=cx, **k)
    for i, (H, hc, n) in enumerate(hatches(base, joint_, side)): add(nm+'_hatch%d' % i, H, hc, seg, n, 'inlay', sink=.35)
    return P
def merge(items, joint_, side=0):
    a = [raw(b, joint_, side) for b in items]; return union([x[0] for x in a]), a[0][1], sum([x[2] for x in a], [])
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); nX, nY, nZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
mir = lambda p: (-p[0], p[1], p[2])
# ================= 골반
put('pelvis', 'root', 'pelvis', Z, 'base'); put('belt', 'root', 'pelvis', Z, pre=lambda M: M ^ box(-30, 30, -30, 30, 90, 103.7))
put('tabard', 'root', 'pelvis', nY); put('tail', 'root', 'pelvis', Y); put('tabard_mark', 'root', 'pelvis', nY, 'inlay', sink=.5)
TH = {s: raw('thigh', 'hip'+n)[0] for s, n in ((1, 'L'), (-1, 'R'))}
for s in (1, -1):
    y = lambda M: yieldto(M, [TH[s]], (s*10.5, 0, 87), ((0, 0, 0), (-12, 0, 0), (12, 0, 0), (0, 0, 15), (0, 0, -15)), name='치마')
    for nm, d in (('f', (.27, -.93, .24)), ('b', (.27, .93, .24)), ('s', (.98, 0, .2))):
        put('tasset_'+nm, 'root', 'pelvis', d, side=s, pre=y, gmax=8); put('tasset_'+nm+'2', 'root', 'pelvis', d, side=s, into=['tasset_%s_%s' % (nm, 'L' if s > 0 else 'R')])
    put('tasset_bolt_ring', 'root', 'pelvis', (.98, 0, .2), 'inlay', side=s, sink=.2); put('tasset_bolt_core', 'root', 'pelvis', (.98, 0, .2), 'inlay', side=s, sink=.5)
# ================= 몸통
M, col, cx = raw('chest_core', 'waist'); blk = box(-20, 20, -5.7, 5.7, 134, 146.6); add('chest_core', M+blk, col, 'torso', Z, 'base', cx=cx+[blk])
M2 = raw('piston', 'waist')[0]
for i in (2, 1, 0):
    r, c_, cx = raw('rib%d' % i, 'waist'); b = r.bounding_box(); add('rib%d' % i, r+(M2 ^ box(-20, 20, -20, 20, b[2]+.02, b[5]-.02)), c_, 'torso', nZ, 'none', cx=cx)
    put('abs%d' % i, 'waist', 'torso', nY, 'inlay')
HD = [raw(b, 'head')[0] for b in ('beak', 'skull')]+[raw('cheek', 'head', s)[0] for s in (1, -1)]
yaw = [(0, 0, a) for a in (0, -25, 25)]+[(8, 0, 0)]
for s in (1, -1): put('rib_armor', 'waist', 'torso', nY, side=s)
for s in (1, -1): put('breast', 'waist', 'torso', nY, side=s)
for s in (1, -1): put('side_armor', 'waist', 'torso', X, side=s)
put('sternum', 'waist', 'torso', nY); put('cockpit', 'waist', 'torso', nY)
for s in (1, -1):
    put('intake', 'waist', 'torso', nY, side=s)
    a, b = raw('intake_in', 'waist', s), raw('louver', 'waist', s); add('louver_'+'LR'[s < 0], a[0]+b[0], 'orange', 'torso', nY, 'inlay', cx=a[2], sink=.3)
put('heart_ring', 'waist', 'torso', (0, -1, .25), 'inlay', sink=.2); put('heart_core', 'waist', 'torso', (0, -1, .25), 'inlay', sink=.6)
for s in (1, -1):
    g = lambda M: yieldto(M, HD, (0, 0, 160), yaw, name='목가리개')
    put('gorget', 'waist', 'torso', (.2, -.6, .8), side=s, pre=g); put('gorget_back', 'waist', 'torso', (.1, .3, .95), side=s, pre=g)
for s in (1, -1): put('back_plate', 'waist', 'torso', Y, side=s)
put('pack_body', 'pack', 'torso', Y)
for s in (1, -1):
    put('pack_armor', 'pack', 'torso', Y, side=s); a = raw('main_jet', 'pack', s); b = raw('main_jet_rib', 'pack', s)
    dj = (0, -math.sin(math.radians(156)), math.cos(math.radians(156)))
    add('main_jet_'+'LR'[s < 0], a[0]+b[0], a[1], 'torso', (0, .2, -.98), 'inlay', cx=a[2]+[b[0].hull()], sink=1.5); put('main_jet_in', 'pack', 'torso', dj, 'inlay', side=s, sink=1.2)
    put('vernier', 'pack', 'torso', Y, 'inlay', side=s, sink=.3)
# ================= 머리
put('skull', 'head', 'head', Z, 'base'); put('visor_dark', 'head', 'head', nY, color='frame'); put('beak', 'head', 'head', nY)
for s in (1, -1): put('cheek', 'head', 'head', X, side=s)
put('brow', 'head', 'head', (0, -.2, 1)); put('crest', 'head', 'head', (0, -.35, 1), 'inlay'); put('crest_plume', 'head', 'head', (0, -.25, 1), 'inlay')
put('eye_ring', 'head', 'head', nY, 'inlay', sink=1.0); put('eye', 'head', 'head', nY, 'inlay', sink=.8)
for s in (1, -1):
    put('side_fin2', 'head', 'head', X, 'inlay', side=s, sink=.6); put('side_fin', 'head', 'head', X, side=s)
    put('ear_ring', 'head', 'head', X, 'inlay', side=s, sink=.4); put('ear_core', 'head', 'head', X, 'inlay', side=s, sink=.8)
# ================= 날개 (왼쪽을 만들고 오른쪽은 뒤집기)
nf = [(math.sin(math.radians(a)), -math.cos(math.radians(a)), .16) for a in (166, 152, 136)]
q = [np.array((13+5.8*i, 25-1.7*i, 149-1.5*i))-np.array(nf[i])*1.7 for i in range(3)]
hb = [hullp(np.vstack([[p+[dx, dy, dz] for dx in (-2.6, 2.6) for dy in (-1.6, 1.4) for dz in (-8, .5)] for p in (q[i], q[i+1])])) for i in (0, 1)]
hub = rod((14.0, 22, 144), (17, 22, 144), 3.5); neck = hullp(np.vstack([pts(hub), [q[0]+[dx, dy, dz] for dx in (-1, 2) for dy in (-1.2, .4) for dz in (-7.5, -1.5)]]))
add('wing_arm', union(hb+[neck]), 'frame', 'wingL', (-.35, -.94, 0), 'base', cx=hb+[neck])
w = ALL['wing_arm']; w.M = w.M+rod((5.2, 22, 144), (14.5, 22, 144), 2.0); w.cx.append(rod((5.2, 22, 144), (14.5, 22, 144), 2.0))
for i in (2, 1, 0): put('feather%d' % i, 'wingL', 'wingL', nf[i], into=['wing_arm'], gmax=2.5)
for i in (2, 1, 0): put('feather_top%d' % i, 'wingL', 'wingL', nf[i], into=['feather%d' % i], want=2); put('feather_mark%d' % i, 'wingL', 'wingL', nf[i], 'inlay', sink=.5)
for s in (1, -1): cutseg('torso', rod((s*4.6, 22, 144), (s*30, 22, 144), 2.05)); cutseg('torso', rod((s*13.8, 22, 144), (s*30, 22, 144), 3.8))
for s in (1, -1):
    for c in hb+[neck]:
        for t_ in (0, 8, -8): cutseg('torso', about(fatten(c if s > 0 else c.mirror((1, 0, 0)), .2), euler(t_, 0, 0), (0, 22, 144)))
# ================= 허벅지
PV = [ALL['pelvis'].cx[0], ALL['belt'].cx[0], ALL['tabard'].cx[0], ALL['tail'].cx[0]]
put('thigh', 'hipL', 'thighL', Z, 'base', pre=lambda M: yieldto(M, PV, (10.6, 0, 87), ((0, 0, 0), (18, 0, 0), (-18, 0, 0), (35, 0, 0), (-35, 0, 0), (0, 10, 0), (0, 0, 20), (0, 0, -20)), name='허벅지'))
put('thigh_side', 'hipL', 'thighL', X)
KY = 1.0; t = [rod((8, KY, 58), (13, KY, 58), 3.5), box(8, 13, -1.4, 3.4, 58, 66), rod((10.5, KY, 60), (10.5, KY, 74), 2.2)]
add('thigh_tongue', union(t), 'frame', 'thighL', nZ, 'inlay', cx=t, gap=.06)
# ================= 무릎 고리
pl = [hullp(np.vstack([pts(rod((a, KY, z), (b, KY, z), 4.2)) for z in (58, 50.5)])) for a, b in ((5.3, 7.8), (13.2, 15.7))]; web = box(5.3, 15.7, -6, -2.8, 52, 57)
add('knee_link', union(pl+[web]), 'frame', 'kneeL', Z, 'base', cx=pl+[web])
TB = [ALL['thigh'].M.hull()]
put('knee_cop', 'knL', 'kneeL', nY, pre=lambda M: yieldto(M, TB+[rod((7.9, KY, z), (13.1, KY, z), 3.7) for z in (58, 50.5)], (10.5, KY, 58), ((0, 0, 0), (-12, 0, 0)), name='무릎 덮개'))
put('knee_mark', 'knL', 'kneeL', (0, -.87, .5), 'inlay', sink=.4)
def axle(nm, seg, y, z, x0, x1, r, R):
    """축핀 + 반대쪽 마개"""
    a = rod((x0-1.1, y, z), (x1, y, z), r)+rod((x1, y, z), (x1+1.2, y, z), R, R-.4)-hullp([(x1+.7+.6*k, y+p, z+q_*.35) for k in (0, 1) for p in (-R*.7, R*.7) for q_ in (-1, 1)])
    c = rod((x0-1.8, y, z), (x0, y, z), R-.4, R)-rod((x0-1.2, y, z), (x0+1, y, z), r+.03)
    for n_, M in ((nm, a), (nm+'_cap', c)):
        P = Part(n_, M, 'steel', seg, X, [M.hull()]); SEG[seg].append(P); ALL[n_] = P
for k, z in (('up', 58), ('dn', 50.5)):
    cutseg('kneeL', rod((4, KY, z), (17, KY, z), 1.45)); cutseg('kneeL', rod((15.7, KY, z), (30, KY, z), 2.6)+rod((-9, KY, z), (5.3, KY, z), 2.6)); axle('knee_axle_'+k, 'kneeL', KY, z, 5.3, 15.7, 1.4, 2.4)
cutseg('thighL', rod((7, KY, 58), (14, KY, 58), 1.52))
# ================= 정강이
LK = ALL['knee_link'].cx+[ALL['knee_cop'].M.hull()]
flex = lambda M: yieldto(M, LK, (10.5, KY, 50.5), [(-a, 0, 0) for a in (0, 15, 30, 45, 60)], name='정강이')
put('greave', 'knL', 'shinL', Z, 'base', pre=flex)
t = [rod((8, KY, 50.5), (13, KY, 50.5), 3.5), box(8, 13, -1.4, 3.4, 40, 50.5), rod((10.5, KY, 33), (10.5, KY, 42), 2.2)]
add('shin_tongue', union(t), 'frame', 'shinL', Z, 'inlay', cx=t, gap=.06); cutseg('shinL', rod((7, KY, 50.5), (14, KY, 50.5), 1.52))
put('calf', 'knL', 'shinL', Y, pre=flex); a, b = raw('calf_jet', 'knL'), raw('calf_jet_rib', 'knL')
add('calf_jet', a[0]+b[0], a[1], 'shinL', (0, .6, -.8), 'inlay', cx=a[2]+[b[0].hull()], sink=1.2); put('calf_jet_in', 'knL', 'shinL', (0, -.5, -.87), 'inlay', sink=.8)
put('shin_ridge', 'knL', 'shinL', nY, pre=flex); put('greave_side', 'knL', 'shinL', X)
# ================= 발
put('sole', 'anL', 'footL', Z, 'base'); put('instep', 'anL', 'footL', Z); put('toe', 'anL', 'footL', (0, -.35, 1)); put('heel', 'anL', 'footL', (0, .35, 1))
for r_ in [r for r in RAW if r['joint'] == 'anL' and r['name'].startswith('ankle_disc')]:
    M = mk(r_['v'], r_['f']); s = np.sign(r_['v'][:, 0].mean()-11); add('ankle_disc_'+('out' if s > 0 else 'in'), M, 'steel', 'footL', (s, 0, 0), gmax=2.5)
# ================= 위팔
f = [rod((23.4, 0, 141), (34, 0, 141), 3.8), rod((32.4, 0, 120), (32.4, 0, 144), 3.6), box(27.1, 37.7, -3.8, 3.8, 118.6, 121.5)]+[hullp(np.vstack([pts(rod((a, 0, 114), (b, 0, 114), 4.0)), pts(box(a, b, -3.8, 3.8, 119, 121))])) for a, b in ((27.1, 29.7), (35.1, 37.7))]
add('arm_frame', union(f), 'frame', 'armL', Z, 'base', cx=f)
BD = [blk]+[ALL[n].M.hull() for n in ('side_armor_L', 'gorget_L', 'gorget_back_L', 'breast_L', 'pack_armor_L')]
sw = lambda M: yieldto(M, BD, (19.5, 0, 141), ((0, 0, 0), (25, 0, 0), (-25, 0, 0), (0, 4, 0)), name='어깨')
for p in ('pauldron3', 'pauldron2'): put(p, 'shL', 'armL', X, pre=sw)
put('pauldron', 'shL', 'armL', Z, pre=sw); put('sh_ridge', 'shL', 'armL', (.5, 0, .87), 'inlay', sink=.3); put('sh_spike', 'shL', 'armL', (.3, 0, .95), 'inlay')
for b, d in (('sh_disc', nY), ('sh_disc_b', Y)): put(b+'_ring', 'shL', 'armL', d, 'inlay', sink=.4); put(b+'_core', 'shL', 'armL', d, 'inlay', sink=.6)
tg = rod((29.7, 0, 114), (35.1, 0, 114), 4.3); half = lambda s: (lambda M: M ^ (box(0, 60, -20, -.05, 60, 160) if s < 0 else box(0, 60, .05, 20, 60, 160)))
for s, n in ((-1, 'front'), (1, 'back')):
    M, c_, cx = raw('uparm', 'shL'); add('uparm_'+n, yieldto(half(s)(M), [tg], name='위팔'), c_, 'armL', (0, s, 0), into=['arm_frame'])
cutseg('armL', rod((20, 0, 114), (45, 0, 114), 1.45)); axle('elbow_axle', 'armL', 0, 114, 27.1, 37.7, 1.4, 2.3)
# ================= 아래팔
f = [rod((29.9, 0, 114), (34.9, 0, 114), 4.0), box(29.9, 34.9, -2.8, 2.8, 102, 114), rod((32.4, 0, 97), (32.4, 0, 104), 3.2)]
add('forearm_frame', union(f)-rod((20, 0, 114), (45, 0, 114), 1.52), 'frame', 'foreL', Z, 'base', cx=f)
FK = ALL['arm_frame'].cx[2:]+[ALL['uparm_front'].M.hull(), ALL['uparm_back'].M.hull()]; el = [(a, 0, 0) for a in range(0, 100, 12)]
bend = lambda M: yieldto(M, FK, (32.4, 0, 114), el, name='아래팔')
for s, n in ((-1, 'front'), (1, 'back')):
    M, c_, cx = raw('gauntlet', 'elL'); add('gauntlet_'+n, bend(half(s)(M)), c_, 'foreL', (0, s, 0), into=['forearm_frame'])
put('cuff', 'elL', 'foreL', nZ, into=['gauntlet_front', 'gauntlet_back']); put('vambrace', 'elL', 'foreL', X, pre=bend, into=['gauntlet_front', 'gauntlet_back', 'cuff'], want=1)
put('elbow_cop', 'elL', 'foreL', Y, pre=bend, gmax=1.5)
# ================= 손
M, c_, cx = merge(['palm', 'finger1', 'finger2', 'finger3', 'thumb1', 'thumb2'], 'haL')
LX = mk(*[(r['v'], r['f']) for r in RAW if r['name'] == 'lance_shaft'][0]).mirror((1, 0, 0)); lb = LX.bounding_box(); LC = ((lb[0]+lb[3])/2, (lb[2]+lb[5])/2)
add('fist', biggest(M, '손')-rod((LC[0], -30, LC[1]), (LC[0], 30, LC[1]), 1.68), 'frame', 'handL', Z, 'base', cx=cx); put('hand_back', 'haL', 'handL', X, pre=lambda M: M-rod((LC[0], -30, LC[1]), (LC[0], 30, LC[1]), 1.68))
# ================= 관절
joint('waist', 'pelvis', 'torso', (0, 0, 102), Z, 3.8, 17)
joint('neck', 'head', 'torso', (0, 0, 160), nZ, 2.8, 17, collar=(5.6, 11.6, 3.6))
for s, n in ((1, 'L'), (-1, 'R')):
    joint('hip'+n, 'thighL', 'pelvis', (10.6, 0, 87), (-.6, 0, .8), 3.2, 9) if s > 0 else None
    joint('shoulder'+n, 'torso', 'armL', (19.5, 0, 141), X, 3.2, 10) if s > 0 else None
# 오른쪽 어깨 컵 자리와 오른쪽 엉덩이 축은 왼쪽 것을 뒤집어 넣는다
def mpart(p, seg, nm):
    q_ = Part(nm, p.M.mirror((1, 0, 0)), p.color, seg, (-p.d[0], p.d[1], p.d[2]), [c.mirror((1, 0, 0)) for c in p.cx]); q_.pins = p.pins; return q_
for nm, seg in (('shoulderL_cup', 'torso'), ('hipL_stud', 'pelvis')):
    p = ALL[nm]; q_ = mpart(p, seg, nm.replace('L_', 'R_')); c = p.cx[0].mirror((1, 0, 0)); w = CUTS['shoulderL'].mirror((1, 0, 0)) if 'cup' in nm else sweep(fatten(c, .05), q_.d, 40)
    cutseg(seg, w); SEG[seg].append(q_); ALL[q_.name] = q_
FT = [p.M.hull() for p in SEG['footL']]
put('ankle_guard', 'anL', 'shinL', (0, -.85, .53), pre=lambda M: yieldto(M, FT, (11, 1, 9.5), [(x, y, 0) for x in (0, 10, 20, -10) for y in (0, 8, -8)], name='발목 덮개'), mode='inlay', sink=.8)
if not pegs(ALL['ankle_guard'], [ALL['shin_ridge'], ALL['greave']], 1, 3): LOG.append('ankle_guard 핀 없음')
joint('ankle', 'footL', 'shinL', (11, 1, 9.5), Z, 2.8, 15, collar=(3.9, 8.0, 3.2))
joint('wrist', 'foreL', 'handL', (32.4, 0, 91.8), nZ, 2.2, 7.8)
for n_ in ('hipR_stud', 'hipL_stud'): p = ALL[n_]; SEG['pelvis'].remove(p); SEG['pelvis'].insert(1, p)
# ================= 방패 (왼 아래팔)
SEG['shield'] = []; mt = raw('shield_mount', 'elL')
add('shield_rim', *raw('shield_rim', 'elL')[:2], 'shield', X, 'base', cx=raw('shield_rim', 'elL')[2]); put('shield_face', 'elL', 'shield', X)
a = raw('petal', 'elL'); add('shield_flower', a[0], a[1], 'shield', X, 'inlay', cx=a[2], sink=1.4)
fl = ALL['shield_flower']; dsk = rod((fl.M.bounding_box()[0], 0, 0), (fl.M.bounding_box()[0]+1.0, 0, 0), 5.0)
e = raw('shield_eye_ring', 'elL')[0].bounding_box(); dsk = dsk.translate((0, (e[1]+e[4])/2, (e[2]+e[5])/2)); fl.M = fl.M+dsk; fl.cx.append(dsk); ALL['shield_face'].M = ALL['shield_face'].M-sweep(fatten(dsk, GAP), X); ALL['shield_rim'].M = ALL['shield_rim'].M-sweep(fatten(dsk, GAP), X)
put('shield_eye_ring', 'elL', 'shield', X, 'inlay', sink=.2); put('shield_eye_core', 'elL', 'shield', X, 'inlay', sink=.6); put('shield_bar', 'elL', 'shield', X, 'inlay', sink=1.0)
add('shield_mount', mt[0], 'frame', 'shield', nX, into=['shield_rim'], gmax=1.5)
# 팔뚝에 끼우는 핀: 방패는 떼었다 붙일 수 있음
P = ALL['shield_mount']; P2 = Part('tmp', P.M, 'frame', 'foreL', X, P.cx); SEG['foreL'].append(P2)
for q_ in SEG['foreL'][:-1]:
    for c in q_.cx:
        w = sweep(fatten(c, .1), nX)
        if near(P2.M, w, 0): P2.M = P2.M-w
P2.M = biggest(P2.M, '방패 고리'); n = pegs(P2, [ALL['vambrace']], 2, 1.5); SEG['foreL'].remove(P2); P.M = P2.M
if not n: LOG.append('방패 고리 핀 없음')
# ================= 오른쪽 복제 (방패 구멍은 왼팔만)
for sg in ('wing', 'thigh', 'knee', 'shin', 'foot', 'arm', 'fore', 'hand'):
    SEG[sg+'R'] = []
    for p in SEG[sg+'L']: q_ = mpart(p, sg+'R', p.name+'_R'); SEG[sg+'R'].append(q_); ALL[q_.name] = q_
# ================= 창 (오른손). 축 방향은 -Y
yy = lambda h: -4.3-h; Lx, Lz = -LC[0], LC[1]; ax = lambda h: (Lx, yy(h), Lz)
def lr(b): return raw(b, 'haR')
SEG['lance'] = []
def lp(nm, M, c_): P = Part(nm, M, c_, 'lance', nY, [M.hull()]); SEG['lance'].append(P); ALL[nm] = P
tube = rod(ax(-90), ax(60), 1.6+.05)
lp('lance_shaft_up', rod(ax(-54.5), ax(28.5), 1.6)-rod(ax(-56), ax(-50), .95), 'frame')
lp('lance_shaft_low', rod(ax(-102.5), ax(-54.6), 1.6)+rod(ax(-55), ax(-50.4), .9), 'frame')
bd = lr('lance_band')[0]
for i, b in enumerate(sorted(bd.decompose(), key=lambda b: b.bounding_box()[1])): lp('lance_band%d' % i, b-rod(ax(-200), ax(200), 1.65), 'steel')
lp('lance_butt', lr('lance_butt')[0]-rod(ax(-102.8), ax(0), 1.65), 'steel')
lp('vamplate', lr('vamplate')[0]-rod(ax(-200), ax(200), 1.65), 'white')
core = lr('lance_core')[0]+rod(ax(28.6), ax(33), 1.98); bl = lr('lance_blade'); bs = [r for r in RAW if r['name'].split('.')[0] == 'lance_blade']
lp('lance_collar', lr('lance_collar')[0]-rod(ax(-200), ax(28.55), 1.65)-rod(ax(28.5), ax(200), 2.03), 'navy'); vb = ALL['vamplate'].M.hull()
ALL['lance_collar'].M = biggest(ALL['lance_collar'].M-fatten(vb, .05), 'lance_collar')
for i, r in enumerate(bs):
    M = mk(r['v'], r['f']); c0 = (r['v'].max(0)+r['v'].min(0))/2; d = unit((c0[0]-Lx, 0, c0[2]-Lz)); core = core-sweep(fatten(M, .06), d, 20)
    ALL['lance_collar'].M = ALL['lance_collar'].M-fatten(M, .06); lp('lance_blade%d' % i, M, r['color'])
lp('lance_core', biggest(core, 'lance_core'), 'orange'); ALL['lance_collar'].M = biggest(ALL['lance_collar'].M, 'collar')
for v in SEG.values():
    for p in v: p.M = biggest(p.M, p.name)
from clean import clean as _cl
for v in SEG.values():
    for p in v:
        if _cl(p.M) is None:   # 면끼리 살짝 닿기만 한 곳을 0.01mm 부풀려 붙인다
            for e_ in (.008, .015, .03):
                o_ = hullp(np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])*e_+.0); q_ = biggest(p.M.simplify(.004).minkowski_sum(o_), p.name)
                if _cl(q_) is not None: p.M = q_; break
            else: LOG.append(p.name+' 정리 실패')
if __name__ == '__main__':
    n = sum(len(v) for v in SEG.values()); print('부품', n, {k: len(v) for k, v in SEG.items()}); print('\n'.join(LOG))
    nb = [p.name for v in SEG.values() for p in v if p.M.is_empty() or len(p.M.decompose()) != 1]; print('한 덩어리가 아닌 것:', nb)
    tot = 0; bad = []
    sg = list(SEG.items())
    allp = [(s, p) for s, v in sg for p in v]
    for i, (s, p) in enumerate(allp):
        for t_, q_ in allp[i+1:]:
            if near(p.M, q_.M, 0):
                v = (p.M ^ q_.M).volume()
                if v > .02: bad.append((round(v, 2), s, p.name, t_, q_.name, [round(x, 1) for x in (p.M ^ q_.M).bounding_box()]))
    bad.sort(reverse=True); print('겹침', len(bad)); [print(' ', b) for b in bad[:45]]
    pickle.dump([(p.name, p.seg, p.color, p.d, pts(p.M), np.asarray(p.M.to_mesh().tri_verts)) for _, p in allp], open('kit.pkl', 'wb'))
