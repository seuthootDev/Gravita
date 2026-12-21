# T147g 별 자리 2: L 하나의 (a1, N1, d3, N3) 이김 격자 × 별 후보 통과(전 경로) → 여유 가장 넓은 별 해법. python t147g_star2.py <L>
import sys, numpy as np, t147g_g as g, t147g_lay as LY, t147g_grid as gr
l = LY.base(); S = LY.SOL; L = int(sys.argv[1]) if len(sys.argv) > 1 else 850; t = g.tk(l); SR = g.F.M.STAR_R
a = np.arange(160, 246, 2); n1 = np.arange(3, t+1); d3 = np.arange(20, 100, 8); n3 = np.arange(4, 32, 4); G = np.meshgrid(a, n1, d3, n3, indexing='ij'); X = [x.ravel() for x in G]; sh = G[0].shape
w = g.go(l, [L, X[0], X[1], 0, 0, X[2], X[3]])[0]['res'] == 1; idx = np.flatnonzero(w); print('wins', len(idx), 'of', len(w), flush=True)
P0 = g.xy(l, S)[1][:, :2]; C = [(x, y) for x in list(range(840, 920, 14)) + list(range(1270, 1580, 14)) for y in range(90, 470, 8)]
C = np.array([c for c in C if np.hypot(*(P0 - c).T).min() > 38 and min(g.dist(c, q['p']) for q in l['planets']) > 78 and g.dist(c, l['turret'][0]['p']) > 55 and g.dist(c, l['G']) > 75 and min(g.dist(c, q) for q in g.poly(l)) > 40]); got = np.zeros((len(C), len(w)), bool)
for i in range(0, len(idx), 1500):
    j = idx[i:i+1500]; q, _ = g.go(l, [L, X[0][j], X[1][j], 0, 0, X[2][j], X[3][j]], trace=True); tr = np.stack([z[:2] for z in q['tr']]) if isinstance(q['tr'], list) else q['tr'][:, :2]; fr = q['fr']
    for k, c in enumerate(C):
        d = np.hypot(tr[:, 0] - c[0], tr[:, 1] - c[1]); d[np.arange(len(d))[:, None] >= fr[None]] = 1e9; got[k, j] = d.min(0) < SR - .5
O = []
for k, c in enumerate(C):
    r = got[k].sum()/len(idx)
    if not .1 < r < .4: continue
    W = got[k].reshape(sh); (A, As), (N, Ns), (D, Ds), (K, Ks) = [gr.runlen(W, i) for i in range(4)]; v = np.where(W, np.minimum.reduce([2*A, N, 8*D, 4*K]) + .3*np.minimum.reduce([2*As, Ns, 8*Ds, 4*Ks]), 0); 
    for _ in range(5):
        m = np.unravel_index(np.argmax(v), sh)
        if v[m] <= 0: break
        O.append((round(float(v[m]), 1), round(float(r), 2), tuple(c.tolist()), [L, int(a[m[0]]), int(n1[m[1]]), 0, 0, int(d3[m[2]]), int(n3[m[3]])])); v[max(0, m[0]-1):m[0]+2, max(0, m[1]-2):m[1]+3] = 0
O.sort(key=lambda o: -o[0]); R = []
for o in O[:45]: lc = dict(l, star=tuple(map(float, o[2]))); b = g.bands(lc, o[3], got=True); R.append((min(b), sum(b), b, o))
print(L, *sorted(R, reverse=True)[:3], sep='\n ', flush=True)
