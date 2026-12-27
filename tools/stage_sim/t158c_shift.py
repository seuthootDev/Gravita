# T158c 셋째 바퀴: 세 층 출발 대기 <= 360f(C22)가 되게 모든 박자 요소의 시계를 Δ프레임 앞당김(연사·확산·마그네타·TGF phase += Δ/60, 허리케인 공전 각 += ω·Δ/60).
# python t158c_shift.py <in.json> <idx> [D] -> D 없으면 훑어서 고름, 있으면 적용해 t158c_s.json 저장
import sys, json, copy, math, numpy as np, t158c_g as g, t158c_g3 as g3
l = json.load(open(sys.argv[1]))[int(sys.argv[2])]
def shifted(l, D):
    l = copy.deepcopy(l)
    for t in l['turret']: t['phase'] = round(t['phase'] + D/60, 4)
    for p in l['planets']:
        if 'phase' in p: p['phase'] = round(p['phase'] + D/60, 4)
    o = l['HU']['orbit']; o[4] = round((o[4] + o[3]*D/60) % (2*math.pi), 6); return l
if len(sys.argv) > 3:
    D = int(sys.argv[3]); l2 = shifted(l, D); l2['_i'] = dict(l['_i'], shift=D); json.dump([l2], open('t158c_s.json', 'w'), indent=0); print('saved shift', D); sys.exit()
Ls = np.arange(0, g.PER, 4); wins = []
for m in (1, 2, 3):
    if m < 3: G = g.grid1(l, m, sA=6, nA=36, sN=3, Ls=Ls)
    else: G = g3.grid3(l, l['_i']['Am'], sL=4, sA=6, sN=3)[0]
    wins.append(G.sum(axis=(1, 2)))
res = []
for D in range(0, g.PER, 4):
    idx = (np.arange(24, 336, 4) + D) % g.PER // 4; sc = [int(w[idx].max()) for w in wins]; tot = [int(w[idx].sum()) for w in wins]
    res.append((min(tot), D, tot, sc))
res.sort(key=lambda z: -z[0]); [print(z) for z in res[:12]]
