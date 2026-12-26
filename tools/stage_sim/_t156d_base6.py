# 넷째 바퀴: 별 자리 후보(_t156d_star6.json)마다 별을 안 먹는 기본 해법(L ≤ 300, 띠 ≥ 6, 연료 ≤ 90%)을 찾음
import sys, json, math, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open('t156d_m4.json'))[0]; T = g.tk(l); C = json.load(open('_t156d_star6.json'))
Ls = np.arange(0, 301, 1); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, int(.9*T) + 1, 1), indexing='ij')]
X = g.fl_((Ls, a, n, a*0, a*0)); q = g.go(l, X); w = q['res'] == 1; V = np.stack([x[w] for x in X], 1)
good = np.ones(len(V), bool)
for k in range(3):
    for d in (-3, -2, -1, 1, 2, 3):
        U = V.copy(); U[:, k] = (U[:, k] + d) % g.PER if k == 0 else np.maximum(U[:, k] + d, 1); good &= g.go(l, list(U.T))['res'] == 1
G = V[good]; print('base cands (±3 all win, L<=300, fuel<=.9)', len(G))
z = g.go(l, [np.array(c) for c in G.T], trace=True); x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); x[np.arange(len(x))[:, None] >= z['fr'][None]] = np.nan
seen = set()
for bb, hc, p, sv, bands in sorted(C, key=lambda t: (-min(t[0], 9), abs(t[1] - .3))):
    k = (round(p[0], -1), round(p[1], -1))
    if k in seen: continue
    seen.add(k); dmin = np.nanmin(np.hypot(x - p[0], y - p[1]), 0); ok = dmin > g.M.STAR_R + 3
    if ok.any():
        i = np.where(ok)[0]; best = max(i, key=lambda j: (dmin[j] > g.M.STAR_R + 8, -G[j][2]))
        print(bb, hc, p, 'star', sv, bands, '| bases', int(ok.sum()), G[best].tolist(), 'dmin', round(float(dmin[best]), 1), flush=True)
