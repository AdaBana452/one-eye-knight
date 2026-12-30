import os, json, shutil, base64, io, re
from assemble import *
from PIL import Image, ImageDraw, ImageFont
D = 'out'; shutil.rmtree('pk', ignore_errors=True)
for q in ('1 먼저 뽑을 시험 조각', '2 런너판 STL', '3 낱개 STL', '제작 원본'): os.makedirs(f'{D}/{q}', exist_ok=True)
from clean import clean, tm
FAIL = []
def save(M, p):
    t = clean(M)
    if t is None: FAIL.append(os.path.basename(p)); t = tm(M)
    t.export(p)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', s)
# --- 시험 조각: 구멍 5종 + 핀, 실제 어깨 볼과 컵
gaps = [0, .03, .05, .08, .12]; pl = box(0, 62, 0, 20, 0, 5)
for i, g in enumerate(gaps):
    pl = pl-rod((8+i*11.5, 14, 1), (8+i*11.5, 14, 9), 1.0+g)-rod((8+i*11.5, 6.5, 1), (8+i*11.5, 6.5, 9), .65+g)
    for k in range(i+1): pl = pl-box(5.2+i*11.5+k*1.2, 5.9+i*11.5+k*1.2, -1, .8, 1, 6)
pins = union([box(0, 30, 26, 30, 0, 2.5)]+[rod((4+i*7, 28, 2), (4+i*7, 28, 6.5), 1.0) for i in range(2)]+[rod((18+i*7, 28, 2), (18+i*7, 28, 5.2), .65) for i in range(2)])
Q = rotm((1, 0, 0), (0, 0, -1)); cp = tf(ALL['shoulderL_cup'].M, Q); st = tf(ALL['shoulderL_stud'].M, Q); b = cp.bounding_box(); cp = cp.translate((40-b[0], 25-b[1], -b[2])); b = st.bounding_box(); st = st.translate((54-b[0], 26-b[1], -b[2]))
bl = box(0, 14, 36, 50, 0, 8)-rod((7, 43, 1.2), (7, 43, 20), 4.54)
T_ = union([pl, pins, cp, st, bl]); print('시험 조각 덩어리', len(T_.decompose()), T_.volume()); save(T_, D+'/1 먼저 뽑을 시험 조각/끼움 시험.stl')
# --- 런너판, 낱개
INF = json.load(open('runner.json', encoding='utf8')); NUM = {l[1]: l[0] for i in INF for l in i['labels']}; PL = {l[1]: i['name'] for i in INF for l in i['labels']}
for q in ('2 런너판 STL', '3 낱개 STL'):
    for f in os.listdir(f'{D}/{q}'): os.remove(f'{D}/{q}/{f}')
for i in INF: shutil.copy(f"runner/{i['name']}.stl", f"{D}/2 런너판 STL/{i['name']}.stl")
for v in SEG.values():
    for p in v: save(p.M, f'{D}/3 낱개 STL/{NUM[p.name]:03d} {p.name}.stl')
def b64(im, q=88): o = io.BytesIO(); im.convert('RGB').save(o, 'JPEG', quality=q); return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
RGB = dict(navy=(70, 92, 150), white=(225, 223, 214), frame=(120, 124, 132), steel=(170, 176, 184), orange=(240, 140, 60)); maps = []
for i in INF:
    t = trimesh.load(f"runner/{i['name']}.stl"); k = 11; W, H = int(i['size'][0]*k)+40, int(i['size'][1]*k)+40; im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    tr = t.vertices[t.faces]; n = t.face_normals; o = np.argsort(tr[:, :, 2].mean(1)); o = o[n[o, 2] > 0]
    for j in o: s = .35+.65*max(0, n[j]@np.array([-.35, .45, .82])); d.polygon([(20+x*k, H-20-y*k) for x, y, _ in tr[j]], fill=tuple(int(c*s) for c in RGB[i['col']]))
    for num, nm, x, y in i['labels']:
        x, y = 20+x*k, H-20-y*k; s = str(num); w = d.textlength(s, font=F(20)); d.rounded_rectangle((x-w/2-5, y-13, x+w/2+5, y+13), 7, fill='#111'); d.text((x, y-1), s, font=F(20), fill='white', anchor='mm')
    maps.append((i['name'], im))
# --- 설명서
EX = json.load(open('explode.json', encoding='utf8')); SEC = {'1': ['head'], '2': ['torso'], '3': ['torso'], '4': ['pelvis'], '5': ['wingL'], '6': ['armL', 'foreL', 'handL'], '7': ['thighL', 'kneeL', 'shinL', 'footL'], '8': ['shield'], '9': ['lance']}
NOTE = {'1': '먼저 해골 틀에 검은 눈판과 입가리개를 끼우고, 볼과 투구를 덮습니다. 목 컵은 목 축의 공에 먼저 끼운 다음 머리 구멍에 밀어 넣습니다.',
 '2': '가슴 틀에 허리 마디 3개를 아래에서 끼우고 허리 공 축을 꽂아 고정합니다. 어깨 컵은 팔의 공에 먼저 끼운 다음 가슴 구멍에 넣습니다.', '3': '등판, 추진기 몸통, 덮개, 추진기 순서로 끼웁니다.',
 '4': '엉덩이 공 축 2개를 가장 먼저 꽂고 벨트, 앞뒤 가리개, 치마 장갑을 끼웁니다.', '5': '날개 팔에 깃 3장을 끼웁니다. 안쪽 번호부터 순서대로 하세요. 옆의 둥근 축이 등 추진기 구멍에서 돌아갑니다.',
 '6': '팔꿈치는 두 부품을 겹친 뒤 옆에서 은색 축을 밀고 반대쪽에 마개를 끼웁니다. 어깨 장갑은 아래 겹부터 바깥쪽에서 끼웁니다.', '7': '무릎은 허벅지 심, 무릎 고리, 정강이 심을 겹치고 은색 축 2개로 잇습니다. 축에는 접착제를 쓰지 마세요.',
 '8': '방패 고리는 왼쪽 팔뚝 덮개 구멍에 끼웁니다. 떼었다 붙일 수 있습니다.', '9': '주황 심에 날 4장을 끼우고 목 고리로 묶은 뒤, 자루와 고리를 차례로 끼웁니다. 자루는 손에 먼저 통과시키고 끝마개를 끼우세요.'}
def label(k):
    e = EX[k]; im = Image.open(e['file']).convert('RGB'); L = [(n, *p) for n, p in e['labels'].items()]
    if k[0] in '23':
        back = lambda n: any(n.startswith(q) for q in ('back_plate', 'pack', 'main_jet', 'vernier', 'gorget_back')); L = [l for l in L if back(l[0]) == (k[0] == '3')]
    xs = np.array([[l[1], l[2]] for l in L]); c = xs.mean(0); pos = xs+(xs-c)/np.maximum(1, np.linalg.norm(xs-c, axis=1))[:, None]*34; ns = [str(NUM[l[0]])+(' · '+str(NUM[l[0]+'_R']) if l[0]+'_R' in NUM and not l[0].endswith('_L') else '') for l in L]
    d = ImageDraw.Draw(im); f = F(24); w = np.array([d.textlength(s, font=f)+16 for s in ns])
    for _ in range(400):
        mv = False
        for a in range(len(L)):
            for b_ in range(a):
                dx, dy = pos[a]-pos[b_]; ox, oy = (w[a]+w[b_])/2+4-abs(dx), 36-abs(dy)
                if ox > 0 and oy > 0:
                    mv = True
                    if oy < ox: s = (1 if dy >= 0 else -1)*oy/2; pos[a][1] += s; pos[b_][1] -= s
                    else: s = (1 if dx >= 0 else -1)*ox/2; pos[a][0] += s; pos[b_][0] -= s
        if not mv: break
    pos[:, 0] = np.clip(pos[:, 0], 50, im.width-50); pos[:, 1] = np.clip(pos[:, 1], 20, im.height-20)
    for p, q in zip(pos, xs): d.line((*p, *q), fill='#d9480f', width=2); d.ellipse((q[0]-4, q[1]-4, q[0]+4, q[1]+4), fill='#d9480f')
    for p, s, ww in zip(pos, ns, w): d.rounded_rectangle((p[0]-ww/2, p[1]-16, p[0]+ww/2, p[1]+16), 8, fill='#111'); d.text((p[0], p[1]-1), s, font=f, fill='white', anchor='mm')
    return im
h = ['<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>외눈 수호 기사 조립 설명서</title><style>body{font:16px/1.7 "Malgun Gothic",sans-serif;max-width:1000px;margin:0 auto;padding:24px;color:#1a1d22;background:#fff}h1{font-size:30px}h2{margin-top:44px;border-bottom:2px solid #14213d;padding-bottom:6px}img{width:100%;border-radius:8px}li{margin:4px 0}.w{background:#fff4e6;border-left:4px solid #d9480f;padding:10px 16px}figure{margin:18px 0}figcaption{font-weight:700}@media print{h2{break-before:page}}</style>']
n = sum(map(len, SEG.values())); h.append(f'<h1>외눈 수호 기사 조립 설명서</h1><img src="{b64(Image.open("k_hero.png"))}" alt="완성 모습"><p>부품 {n}개, 런너판 {len(INF)}장, 투구까지 약 18cm. 번호는 런너판 번호표의 번호입니다. <b>12 · 45</b>처럼 두 개면 왼쪽 · 오른쪽입니다.</p>')
h.append('<h2>뽑기 전에</h2><div class="w">아직 실물로 뽑아 보지 않은 설계입니다. 꼭 <b>끼움 시험.stl</b>부터 뽑아 주세요.</div><ol><li>시험판의 구멍은 옆면의 홈 개수(1~5)로 구별하고, 틈은 차례로 0, 0.03, 0.05, 0.08, 0.12mm입니다. 키트는 <b>3번(0.05mm)</b>으로 만들었습니다. 손으로 밀어 뻑뻑하게 들어가고 저절로 빠지지 않으면 맞습니다.</li><li>공을 컵에 먼저 끼운 다음, 컵을 네모 블록 구멍에 밀어 넣어 보세요. 뻑뻑하게 돌아가면 맞습니다.</li><li>런너판은 약 128×78mm입니다. 출력 프로그램에서 기울이고 받침대는 자동으로 넣되, 핀과 구멍 안쪽에는 받침대가 붙지 않게 하세요.</li><li>검은회색 판(뼈대, 관절)은 잘 안 깨지는 ABS형이나 질긴 레진을 권합니다.</li><li>세척하고 완전히 굳힌 뒤 떼세요. 장갑, 환기, 보안경이 필요합니다.</li></ol>')
h.append('<h2>런너판 번호표</h2>'+''.join(f'<figure><figcaption>{a}</figcaption><img src="{b64(im)}" alt="{a}"></figure>' for a, im in maps))
for k in EX:
    im = label(k); im.save(f'lab_{k[0]}.png'); segs = SEC[k[0]]; names = [p.name for s in segs for p in SEG[s]]
    h.append(f'<h2>{k}</h2><p>{NOTE[k[0]]}</p><img src="{b64(im)}" alt="{k} 분해도">'); 
    if k[0] != '9' and k[0] != '3': h.append('<p>끼우는 순서: '+' → '.join(str(NUM[x]) for x in names)+'</p>')
h.append('<h2>합치기</h2><p>발 → 정강이 → 무릎 → 허벅지 → 허리 → 몸통 → 머리 → 팔 → 날개 → 무기 순서로 합칩니다. 공이 들어가는 곳은 모두 <b>컵을 공에 먼저</b> 끼운 다음, 컵째 구멍에 밀어 넣습니다. 구멍이 컵을 조여서 빠지지 않습니다.</p>')
open(D+'/조립 설명서.html', 'w', encoding='utf8').write(''.join(h)+'</html>')
for a, b_ in (('k_hero', '완성 앞'), ('k_back', '완성 뒤'), ('k_bust', '완성 상체'), ('k_runner', '런너판 전체')): shutil.copy(a+'.png', f'{D}/{b_}.png')
for f in ('kit.py', 'body.py', 'limbs.py', 'export.py', 'engine.py', 'assemble.py', 'check.py', 'posing.py', 'clean.py', 'runner.py', 'kitshot.py', 'shot.py', 'pack2.py'): shutil.copy(f, D+'/제작 원본/'+f)
print('정리 못 한 것', FAIL); print(n, len(os.listdir(D+'/3 낱개 STL')), os.path.getsize(D+'/조립 설명서.html')//1000, 'KB', os.listdir(D))
