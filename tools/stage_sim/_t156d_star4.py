# 138 (D) 방식: 기본 길 곁 R+6..R+24 떨어진 자리 중, 띠 넓은(±3 모두 이김) 입력이 이웃까지 모두 별을 먹는 곳
import sys, json, math, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; B0 = [int(x) for x in sys.argv[2].split(',')]; T = g.tk(l); R_ = g.M.STAR_R
Ls = np.arange(0, g.PER, 1); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, T + 1, 2), indexing='ij')]
X = g.fl_((Ls, a, n, a*0, a*0)); q = g.go(l, X); w = q['res'] == 1; V = np.stack([x[w] for x in X], 1)
good = np.ones(len(V), bool)
for k in range(3):
    for d in (-3, -2, -1, 1, 2, 3):
        U = V.copy(); U[:, k] = (U[:, k] + d) % g.PER if k == 0 else np.maximum(U[:, k] + d, 1); good &= g.go(l, list(U.T))['res'] == 1
G = V[good]
def tr(vs):
    z = g.go(l, [np.array(c) for c in np.array(vs).T], trace=True); x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); f = np.arange(len(x))[:, None]; x[f >= z['fr'][None]] = np.nan; return x, y, z
r = np.random.default_rng(2); VV = V[r.permutation(len(V))[:3000]]; xa, ya, _ = tr(VV); xb, yb, zb = tr([B0 + [0, 0]])
NB = []
for v in G:
    for k in range(3):
        for d in (-3, 3):
            u = v.tolist(); u[k] = (u[k] + d) % g.PER if k == 0 else max(u[k] + d, 1); NB.append(u)
xg, yg, _ = tr(G.tolist()); xn, yn, _ = tr(NB)
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G'], l['ship'], l['pulsar'][0]['p'], tuple(g.dep_c(l['turret'][0]))]; out = []
fb = int(zb['fr'][0])
for j in range(20, fb, 4):
    h = math.atan2(yb[j + 1, 0] - yb[j, 0], xb[j + 1, 0] - xb[j, 0])
    for sd in (-1, 1):
        for off in range(int(R_) + 4, int(R_) + 26, 3):
            p = (xb[j, 0] - sd*off*math.sin(h), yb[j, 0] + sd*off*math.cos(h))
            if not g.inb(p, 60) or min(math.dist(p, o_) for o_ in ob) < 80 or math.dist(p, l['GE_']['p']) < l['GE_']['r'] + 30: continue
            if np.nanmin(np.hypot(xb - p[0], yb - p[1])) <= R_ + 3: continue
            pg = np.nanmin(np.hypot(xg - p[0], yg - p[1]), 0) < R_ - 2; pn = (np.nanmin(np.hypot(xn - p[0], yn - p[1]), 0) < R_ - 2).reshape(len(G), 6).all(1); ok = pg & pn
            if ok.any():
                hc = float((np.nanmin(np.hypot(xa - p[0], ya - p[1]), 0) < R_).mean()); out.append((round(hc, 3), (round(p[0], 1), round(p[1], 1)), int(ok.sum()), G[ok][0].tolist(), j))
print('cands', len(out))
for o_ in sorted(out, key=lambda t: (abs(t[0] - .25), -t[2]))[:15]: print(o_)
json.dump(out, open('_t156d_star4.json', 'w'), default=float)
