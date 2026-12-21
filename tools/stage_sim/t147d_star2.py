# T147d 별 자리(밀기 시작 띠가 넓은 곳): python t147d_star2.py <secs>
import sys, json, math, time, numpy as np, t147d_fin as F, t147d_g as g, t147d_fast as fast
SOL = (200, 110, 25); r = np.random.default_rng(3); A = np.arange(0, 126); N = np.arange(2, 49, 2); Ls = np.arange(172, 238, 8); a, n = g.mk(A, N)
o = fast.run(F.L0, a, n, Ls, 800, trace=True); W = o['res'] == 1; X = np.array([t[0] for t in o['tr']], np.float32); Y = np.array([t[1] for t in o['tr']], np.float32); e = o['fr']; X[np.arange(len(X))[:, None] >= e[None] - 1] = np.nan
X = X[:, W][120::2]; Y = Y[:, W][120::2]; w = json.load(open('_t147d_wrsel.json')); OB = F.OB + [w['wind']['p']] + [q['p'] for q in w['worm']]; idx = np.flatnonzero(W)
gx, gy = np.meshgrid(np.arange(640, 1540, 22.), np.arange(66, 700, 22.), indexing='ij'); P = [(float(p), float(q)) for p, q in zip(gx.ravel(), gy.ravel()) if all(math.dist((p, q), v) > 90 for v in OB)]; out = []
for p in P:
    q = np.nanmin(np.hypot(X - p[0], Y - p[1]), 0) < 34; z = q.mean()
    if not 0.13 <= z <= 0.36: continue
    M = np.zeros(W.size, bool); M[idx[q]] = True; M = M.reshape(len(Ls), len(A), len(N)); S = np.minimum(F.rl(M, 1), 2*F.rl(M, 2)); out.append((int(S.max()), round(float(z), 2), p))
out.sort(reverse=True); print(len(out), out[:8]); t0 = time.time(); A1 = np.arange(0, 126); N1 = np.arange(2, 49); L1 = np.arange(170, 240, 2)
for s, z, p in out[:14]:
    if time.time() - t0 > float(sys.argv[1]): break
    W1, G1, FU, _ = F.fine(dict(F.L0, star=p), A1, N1, L1); b = fast.run(dict(F.L0, star=p), np.array([110]), np.array([25]), np.array([200]), 900)['got'][0]
    print(p, round(float((W1 & G1).sum()/W1.sum()), 3), 'base takes star', bool(b), F.pick(W1 & G1, FU, L1, A1, N1, 2), flush=True)
