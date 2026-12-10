# T98 Goal 자리 훑기: 궤적 한 번(A 0~AM × N 0~F)으로 Goal 후보마다 WIN 수·A 0줄 N 폭·꾹/방치/반사판 끔/중력 끔 닿음.
#  사용: T98="<lay>" python t98goal.py x0 x1 y0 y1 [step]
import sys, os, numpy as np, sim23 as S
LAY = eval(os.environ['T98']); LAY.pop('G', None); LAY.pop('star', None); F = int(round(LAY['fuel']*60)); AM = int(os.environ.get('AM', 90))
def tr(**kw):
    AA, NN = np.meshgrid(np.arange(0, AM+1, 2), np.arange(0, F+1), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(LAY, A, A+N, L=0, maxf=1400, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    return A, N, X, Y, alive, o
A, N, X, Y, al, o = tr(); offs = [tr(refl_on=False), tr(grav=False)]
x0, x1, y0, y1 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 12
def hit(X, Y, al, g): return ((np.hypot(X-g[0], Y-g[1]) < 44) & al).any(0)
res = []
for gx in range(x0, x1+1, st):
    for gy in range(y0, y1+1, st):
        h = hit(X, Y, al, (gx, gy))
        if h[(N == 0)].any() or h[N == F].any(): continue
        bad = sum(int(hit(Xo, Yo, alo, (gx, gy)).sum()) for _, _, Xo, Yo, alo, _ in offs)
        if bad: continue
        w = h & (o['used'] >= 0.7); lo = int((h & (o['used'] < 0.7)).sum())
        n0 = N[(A == 0) & h]; aw = len(set(A[w].tolist()))
        res.append((int(w.sum()), aw*2, (int(n0.min()), int(n0.max())) if len(n0) else None, lo, gx, gy))
res.sort(key=lambda r: (r[0], r[1]), reverse=True)
for r in res[:12]: print(r)
