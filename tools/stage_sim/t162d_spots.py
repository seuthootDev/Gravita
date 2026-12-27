# T162d 셋째 바퀴: 방 A 틀린 둘(강착류 띠 세로 220x90 · 붕괴 웜홀 입구 + 출구 셋) + 장식 둘(허리케인·검은 기둥 제트) 빈자리.
#  피하는 것 = 층 1·2·3 정석 길(웜홀 워프 전까지) · 피날레 길(t162d_fpath.json) · 모든 몸체·문·끌림 선 · 붕괴 블랙홀 700px.
#  python t162d_spots.py [save] -> save면 t162d_L3.json elemsA[1]·[2] 자리와 deco를 고쳐 씀.
import sys, json, math, copy, numpy as np, warnings, sim44 as M, t162b_g as G, t162c_g as g
from t162d_g3s import lay3, runX, FIN
warnings.simplefilter('ignore')
S = json.load(open('t162d_L3.json')); FIN['FU'] = S['fin']['FU']; l1 = S['l1']; l2 = S['l2']; l3 = S['l3']; C = l1['collapse']['p']
def tr(lay, L, A=0, N=0, maxf=900):
    q = M.run(lay, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); e = (int(q['fr'][0]) - L) if q['res'][0] > 0 else len(q['tr'])
    return np.array([(a[0][0], a[1][0]) for a in q['tr'][:e]])
T1 = tr(lay3(l3, 1), S['sol1'][0]); L, A, N = S['sol2'][:3]; T2 = tr(lay3(l3, 2), L, A, N)
L, A, N = S['sol3']; q = runX(lay3(l3), [[L], [A], [N]], 1600, trace=True); x, y = q['X'][:, 0], q['Y'][:, 0]; x, y = x[np.isfinite(x)], y[np.isfinite(y)]
jm = int(np.nonzero(np.hypot(np.diff(x), np.diff(y)) > 30)[0][0]); T3 = np.c_[x[:jm], y[:jm]]; F = np.c_[x[jm+1:], y[jm+1:]]
HB = l2['HB']; pull = [(HB[0] + (C[0] - HB[0])*s, HB[1] + (C[1] - HB[1])*s) for s in np.linspace(0, 1, 30)]
bodies = [l1['HA'], l1['ship'], l2['EA']['refl'][0]['p'], l3['EB']['wind'][0]['p'], FIN['E'][0], FIN['_g']['G']] + [p['p'] for p in l1['planets']] + [p['p'] for k in ('sun', 'worm', 'planets') for p in l3['L3'][k]]
for k, e in FIN['els']: bodies.append(e['p'])
PATH = np.vstack([T1, T2, T3, F, np.array(pull)]); BOD = np.array(bodies, float)
def clear(p): return min(float(np.hypot(PATH[:, 0] - p[0], PATH[:, 1] - p[1]).min()), float(np.hypot(BOD[:, 0] - p[0], BOD[:, 1] - p[1]).min()) - 40)
# 틀린 웜홀 = 입구 + 출구 셋(상대 자리 그대로: (-140,40)·(-20,-140)·(100,80)), 띠 = 한 점(가운데) + 위아래 끝
WO = [(0, 0), (-140, 40), (-20, -140), (100, 80)]; WI = [(0, -110), (0, 0), (0, 110)]
def score(c, offs): return min(clear((c[0] + a, c[1] + b)) for a, b in offs)
cand = []
for X in range(150, 2760, 10):
    for Y in range(110, 900, 10):
        if math.hypot(X - C[0], Y - C[1]) < 700: continue
        cand.append((X, Y))
best = {}
for nm, offs in (('worm', WO), ('wind', WI)):
    sc = sorted(((score(c, offs), c) for c in cand if all(80 <= c[0] + a <= 2720 and 60 <= c[1] + b <= 940 for a, b in offs)), reverse=True)
    best[nm] = sc[:6]; print(nm, [(round(s), c) for s, c in sc[:6]])
w = best['worm'][0][1]
for nm, sc in (('wind', best['wind']),):
    alt = [(s, c) for s, c in sc if min(math.hypot(c[0] - w[0] - a, c[1] - w[1] - b) for a, b in WO) > 180]; print('wind away from worm', [(round(s), c) for s, c in alt[:3]])
print('path lens', len(T1), len(T2), len(T3), len(F))
# 장식 둘: 가장자리(y 80~150 또는 850~920), 길·몸체·틀린 둘에서 가장 먼 자리. 제트 = cls 0 초거대(빔은 가장자리 바깥쪽으로)
used = [w] + [(w[0] + a, w[1] + b) for a, b in WO] + [best['wind'][0][1]]
def dclear(c): return min(clear(c), min(math.hypot(c[0] - u[0], c[1] - u[1]) for u in used) - 60)
edge = sorted(((dclear(c), c) for c in cand if c[1] <= 150 or c[1] >= 850), reverse=True); print('deco', [(round(s), c) for s, c in edge[:8]])
d1 = edge[0][1]; d2 = next(c for s, c in edge if math.hypot(c[0] - d1[0], c[1] - d1[1]) > 500); print('deco pick', d1, d2)
if l3['L3'].get('storm') and 'save' not in sys.argv: d1 = tuple(l3['L3']['storm'][0]['p']); d2 = tuple(next(p['p'] for p in l3['L3']['planets'] if p.get('ab') == 'giant')); print('deco saved', d1, d2)
if 'save' in sys.argv:
    EA = S['elemsA']; EA[1]['wind'][0]['p'] = [float(v) for v in best['wind'][0][1]]
    for i, (a, b) in enumerate(WO): EA[2]['worm'][i]['p'] = [float(w[0] + a), float(w[1] + b)]
    l3['L3'] = {k: v for k, v in l3['L3'].items()}; l3['L3']['planets'] = [p for p in l3['L3']['planets'] if p.get('ab') != 'giant']
    l3['L3']['storm'] = [dict(p=[float(d1[0]), float(d1[1])], r=40.0, strong=True, hyper=True, deco=True)]
    l3['L3']['planets'].append(dict(p=[float(d2[0]), float(d2[1])], cls=0, ab='giant', strong=True, hyper=True, dir=(90.0 if d2[1] >= 850 else -90.0), phase=0.0, deco=True))
    S['l3'] = l3; S['elemsA'] = EA; json.dump(S, open('t162d_L3.json', 'w'), indent=1); print('saved elemsA spots + deco')
# 방 B 틀린 둘(149처럼 방 A와 거울: 방 B 답 ▲ · 틀린 ● 초가속 반사판 · 틀린 붕괴 웜홀) — 방 A 틀린 둘·장식에서 떨어진 다음 빈자리
used2 = used + [d1, d2]
def eclear(c, offs): return min(min(clear((c[0] + a, c[1] + b)) for a, b in offs), min(math.hypot(c[0] + a - u[0], c[1] + b - u[1]) for a, b in offs for u in used2) - 90)
wB = max(((eclear(c, WO), c) for c in cand if all(80 <= c[0] + a <= 2720 and 60 <= c[1] + b <= 940 for a, b in WO)))[1]; used2 += [(wB[0] + a, wB[1] + b) for a, b in WO]
RO = [(-55, 0), (0, 0), (55, 0)]; rB = max(((eclear(c, RO), c) for c in cand))[1]; print('roomB wrong worm', wB, 'refl', rB, 'clear', round(eclear(wB, WO)), round(eclear(rB, RO)))
if 'saveB' in sys.argv:
    S['elemsB'] = [copy.deepcopy(l3['EB']), dict(refl=[dict(p=[float(rB[0]), float(rB[1])], ang=0.0, len=110.0, boost=True, hyper=True)]),
                   dict(worm=[dict(copy.deepcopy(S['elemsA'][2]['worm'][0]), p=[float(wB[0]), float(wB[1])])] + [dict(p=[float(wB[0] + a), float(wB[1] + b)], partner=-1, exit=True, hyper=True) for a, b in WO[1:]])]
    json.dump(S, open('t162d_L3.json', 'w'), indent=1); print('saved elemsB')
