# T147h 별 자리: 출발 L 하나의 (a1, N1, a2, N2) 이김 격자 × 별 후보 통과 → 여유 가장 넓은 별 해법. python t147h_star.py <L>
import sys, numpy as np, t147h_g as g, t147h_lay as LY
from t147g_grid import runlen
l = LY.base(); S = LY.SOL; L = int(sys.argv[1]); t = g.tk(l); SR = g.F.M.STAR_R; MF = 1000
a = np.arange(60, 150, 2); n1 = np.arange(6, t+1); a2 = np.arange(116, 290, 6); n2 = np.arange(4, 37, 4); G = np.meshgrid(a, n1, a2, n2, indexing='ij'); sh = G[0].shape; X = [x.ravel() for x in G]; gap = X[2] - X[0] - X[1]
i0 = np.flatnonzero(gap >= 1); w = np.zeros(len(gap), bool); w[i0] = g.F.run(l, L, X[0][i0], X[1][i0], gap[i0], X[3][i0], maxf=MF)['res'] == 1; idx = np.flatnonzero(w); print('wins', len(idx), 'of', len(i0), flush=True)
B = [S] + [[L, *x] for x in ([int(s) for s in v.split(',')] for v in sys.argv[2:])]; P0 = g.xy(l, S)[1][:, :2]; sel = idx; V = np.stack([np.full(len(sel), L), X[0][sel], X[1][sel], gap[sel], X[3][sel]], 1); TR = []; FR = []
for i in range(0, len(sel), 1500): q = g.F.run(l, *V[i:i+1500].T, maxf=MF, trace=True); z = np.stack([c[:2] for c in q['tr']]); TR.append(z); FR.append(q['fr'])
r = np.random.default_rng(3); z = 9000; U = (np.arange(0, 300, 6), r.integers(40, 180, z), r.integers(3, t+1, z), r.integers(0, 170, z), r.integers(3, t+1, z)); W = g.wins(U, g.res(l, U, maxf=1500) == 1); q = g.go(l, W.T, 1500, trace=True); wt = np.stack([c[:2] for c in q['tr']]); wf = q['fr']; print('sample wins', len(W), 'loop share', (wf > 430).mean().round(2), 'L', len(set(W[:, 0]))/50, 'x>1300 min y', [round(float(np.nanmin(np.where((tr_ := wt[:fr_, :, e])[:, 0] > 1300, tr_[:, 1], 999)))) for e, fr_ in list(enumerate(wf)) if fr_ > 430][:12])
def hit(tr, fr, c): d = np.hypot(tr[:, 0] - c[0], tr[:, 1] - c[1]); d[np.arange(len(d))[:, None] >= fr[None]] = 1e9; return d.min(0) < SR - .4
O = []
for x in range(1100, 1560, 12):
    for y in range(36, 420, 8):
        c = (float(x), float(y)); d0 = float(np.hypot(*(P0 - c).T).min())
        if not 36.5 < d0 < 400 or min(g.dist(c, z['p']) for z in l['planets']) < 78 or g.dist(c, l['turret'][0]['p']) < 50 or g.dist(c, l['G']) < 70 or g.dist(c, l['sun'][0]['p']) < 165: continue
        k = hit(wt, wf, c).mean()
        if not .12 < k < .4: continue
        h = np.zeros(len(w), bool); h[sel] = np.concatenate([hit(tr, fr, c) for tr, fr in zip(TR, FR)]); h = h.reshape(sh); R = [runlen(h, i) for i in range(4)]
        v = np.where(h, np.minimum.reduce([np.minimum(2*R[0][0], 12), np.minimum(R[1][0], 12), np.minimum(6*R[2][0], 12), np.minimum(4*R[3][0], 12)]) + .3*np.minimum.reduce([2*R[0][1], R[1][1], 6*R[2][1], 4*R[3][1]]), 0)
        for _ in range(3):
            m = np.unravel_index(np.argmax(v), sh)
            if v[m] <= 0: break
            O.append((float(v[m]), round(float(k), 3), c, round(d0), [L, int(a[m[0]]), int(n1[m[1]]), int(a2[m[2]] - a[m[0]] - n1[m[1]]), int(n2[m[3]])])); v[max(0, m[0]-2):m[0]+3, max(0, m[1]-2):m[1]+3] = 0
O.sort(key=lambda o: -o[0]); R = []
for v, k, c, d0, s in O[:60]: b = g.bands(dict(l, star=c), s, 1500, got=True); R.append((min(b), sum(b), b, s, c, k, d0))
print(len(O), *sorted(R, reverse=True)[:14], sep='\n')
