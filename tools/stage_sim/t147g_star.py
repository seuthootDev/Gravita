# T147g 별 자리 후보: 이긴 길들의 별/WIN 0.15~0.35, 기본 길에서 45 넘게. python t147g_star.py [x y L ...] = 그 자리의 별 해법 격자
import sys, numpy as np, t147g_g as g, t147g_lay as LY, t147g_grid as gr
l = LY.base(); S = LY.SOL
if len(sys.argv) > 1:
    lc = dict(l, star=(float(sys.argv[1]), float(sys.argv[2])))
    for L in sys.argv[3:]: print(L, *gr.best(lc, int(L), np.arange(150, 250, 2), np.arange(5, 110, 6), np.arange(3, 34, 3), got=True), flush=True)
else:
    X = g.samples(l, S, 72000, 3, 15); V = g.wins(X, g.res(l, X, maxf=1200) == 1); r = np.random.default_rng(0); V = V[r.permutation(len(V))[:700]]; T = [g.xy(l, v.tolist())[1][:, :2] for v in V]; P0 = g.xy(l, S)[1][:, :2]; out = []; SR = g.F.M.STAR_R
    for x in range(560, 1560, 14):
        for y in range(60, 680, 12):
            c = np.array((x, y)); d0 = np.hypot(*(P0 - c).T).min()
            if not 42 < d0 < 130 or min(g.dist(c, q['p']) for q in l['planets']) < 80 or g.dist(c, l['turret'][0]['p']) < 60 or min(g.dist(c, q) for q in g.poly(l)) < 45: continue
            h = np.array([np.hypot(*(t - c).T).min() < SR for t in T]); 
            if .12 < h.mean() < .38: out.append((round(float(h.mean()), 2), (x, y), round(float(d0)), np.unique(V[h][:, 0]).tolist()[:30]))
    print('SR', SR, 'n', len(V), len(out)); print(*sorted(out, key=lambda o: -o[2])[:14], sep='\n')
