# T142f 별 자리: 좋은 해법 궤적 위 점 → 별/WIN 0.15~0.35 · 별 띠 깊이 최대. python t142f_star.py <src.json> <secs> → t142f_star.json
import sys, json, time, copy, numpy as np, t142f_g as g
l0 = json.load(open(sys.argv[1])); secs = float(sys.argv[2]); st = (3, 3, 1); r = np.random.default_rng(1)
ax, o, ex = g.lattice(l0, st); W = o['res'] == 1; Gd = W & (o['board'] >= 0) & (o['frost'] > 0)
pts = []
for i, j, k in np.argwhere(Gd)[::max(1, int(Gd.sum())//60)]:
    L = int(ax[0][i]); A = int(ex[i]) + int(ax[1][j]); N = int(ax[2][k])
    q, xy = g.tr(l0, L, A, N, maxf=L + 1400); e_ = int(ex[i]) - L
    pts += [xy[x] for x in range(A - L + N + 20, len(xy) - 30, 8) if g.inside(xy[x], 50)]
print('pts', len(pts), flush=True); best = []; t0 = time.time()
while time.time() - t0 < secs:
    p = pts[r.integers(len(pts))] + r.normal(0, 25, 2); l = copy.deepcopy(l0); l['star'] = g.rd(p)
    if not g.far(l, p, 70) or np.hypot(*(p - np.array(l['G']))) < 80: continue
    a2, o2, e2 = g.lattice(l, st); W2 = o2['res'] == 1; S = W2 & o2['got'] & (o2['board'] >= 0) & (o2['frost'] > 0)
    ratio = float(S.sum()/max(W2.sum(), 1))
    if not 0.15 <= ratio <= 0.35:
        continue
    s = dict(ratio=round(ratio, 3), S=int(S.sum()), dS=round(g.depth(S, st), 1), SL=round(float(S.any(axis=(1, 2)).mean()), 3))
    print(s, l['star'], flush=True); best.append((s, l)); best.sort(key=lambda o_: -o_[0]['dS']); json.dump(best[:10], open('t142f_star.json', 'w'), default=float)
