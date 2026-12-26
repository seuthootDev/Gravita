# T156d 별(넷째 바퀴, 138 (D) 방식): 띠 넓은 이긴 칸(±3 모두 이김)마다 L·A·N ±9 이웃 궤적을 한 번 그리고, 지도 격자 자리마다
#  "이김 & 별 먹음" 연속 띠(세 축 최소)를 셈. 기본 해법은 별을 안 먹음(STAR_R + 3 밖). python t156d_star5.py <in.json> L,A,N → t156d_star5.json
import sys, json, math, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; B0 = [int(x) for x in sys.argv[2].split(',')]; T = g.tk(l); R_ = g.M.STAR_R; BD = np.arange(-9, 10)
Ls = np.arange(0, g.PER, 1); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, T + 1, 2), indexing='ij')]
X = g.fl_((Ls, a, n, a*0, a*0)); w = g.go(l, X)['res'] == 1; V = np.stack([x[w] for x in X], 1)
good = np.ones(len(V), bool)
for k in [int(c) for c in __import__('os').environ.get('GK', '012')]:
    for d in (-3, -2, -1, 1, 2, 3):
        U = V.copy(); U[:, k] = (U[:, k] + d) % g.PER if k == 0 else np.maximum(U[:, k] + d, 1); good &= g.go(l, list(U.T))['res'] == 1
G = V[good]; G = G[np.random.default_rng(4).permutation(len(G))[:int(__import__('os').environ.get('NG', 80))]]; print('robust cells', int(good.sum()), 'used', len(G), flush=True)
P = []
for v in G:
    for k in range(3):
        for d in BD:
            u = v.tolist(); u[k] = (u[k] + d) % g.PER if k == 0 else max(u[k] + d, 0 if k == 1 else 1); P.append(u)
z = g.go(l, [np.array(c) for c in np.array(P).T], trace=True); win = z['res'] == 1
x = np.array([t[0] for t in z['tr']], np.float32); y = np.array([t[1] for t in z['tr']], np.float32); f = np.arange(len(x))[:, None]; x[f >= z['fr'][None]] = np.nan
zb = g.go(l, [[c] for c in B0 + [0, 0]], trace=True); xb = np.array([t[0][0] for t in zb['tr']]); yb = np.array([t[1][0] for t in zb['tr']]); xb = xb[:int(zb['fr'][0])]; yb = yb[:int(zb['fr'][0])]
r = np.random.default_rng(2); VV = V[r.permutation(len(V))[:2500]]; za = g.go(l, list(VV.T), trace=True); xa = np.array([t[0] for t in za['tr']], np.float32); ya = np.array([t[1] for t in za['tr']], np.float32); xa[np.arange(len(xa))[:, None] >= za['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G'], l['ship'], l['pulsar'][0]['p'], tuple(g.dep_c(l['turret'][0]))]
def run(h):
    if not h[9]: return 0
    i = j = 9
    while i > 0 and h[i-1]: i -= 1
    while j < 18 and h[j+1]: j += 1
    return j - i + 1
out = []
import os; RG = [float(v) for v in os.environ.get('RG', '80,1520,70,690,10').split(',')]
for px in np.arange(RG[0], RG[1], RG[4]):
    for py in np.arange(RG[2], RG[3], RG[4]):
        if min(math.dist((px, py), o_) for o_ in ob) < 75 or math.dist((px, py), l['GE_']['p']) < l['GE_']['r'] + 25: continue
        if not __import__('os').environ.get('NOB') and np.min(np.hypot(xb - px, yb - py)) < R_ + 3: continue
        got = (np.nanmin(np.hypot(x - px, y - py), 0) < R_) & win
        if not got.any(): continue
        H = got.reshape(len(G), 3, 19); best = max(((min(run(H[i, k]) for k in range(3)), i) for i in range(len(G))))
        if best[0] >= int(__import__('os').environ.get('BMIN', 5)):
            hc = float((np.nanmin(np.hypot(xa - px, ya - py), 0) < R_).mean()); bb = [run(H[best[1], k]) for k in range(3)]
            out.append((best[0], round(hc, 3), (float(px), float(py)), G[best[1]].tolist(), bb)); print(out[-1], flush=True)
out.sort(key=lambda t: (-min(t[0], 8), abs(t[1] - .3))); json.dump(out, open(__import__('os').environ.get('OUT', 't156d_star5.json'), 'w'), default=int); print('best', out[:5])
