# T98 별 자리 훑기: Goal 넣은 WIN 계획(A 0~AM × N)의 궤적에서 별 후보마다 별 WIN 수·A 0줄 별 N 구간·기본 해법(BASE "A,N") 지남 여부.
import sys, os, numpy as np, sim23 as S
LAY = eval(os.environ['T98']); LAY.pop('star', None); F = int(round(LAY['fuel']*60)); AM = int(os.environ.get('AM', 100))
BA, BN = map(int, os.environ.get('BASE', '0,46').split(','))
AA, NN = np.meshgrid(np.arange(0, AM+1), np.arange(0, F+1), indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(LAY, A, A+N, L=0, maxf=1400, trace=True); W = o['res'] == 1
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
al = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr'], len(X))[None, :]
bi = int(np.nonzero((A == BA) & (N == BN))[0][0]); print('wins', int(W.sum()), 'base win', bool(W[bi]))
x0, x1, y0, y1 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 10; res = []
for sx in range(x0, x1+1, st):
    for sy in range(y0, y1+1, st):
        if np.hypot(sx-LAY['G'][0], sy-LAY['G'][1]) < 90: continue
        if any(np.hypot(sx-p['p'][0], sy-p['p'][1]) < S.PLANET[p['cls']][0] + 50 for p in LAY['planets']): continue
        h = ((np.hypot(X-sx, Y-sy) < 34) & al).any(0) & W
        if h[bi] or h.sum() < 0.15*W.sum() or h.sum() > 0.5*W.sum(): continue
        n0 = N[(A == 0) & h]
        if len(n0) < 3: continue
        res.append((int(h.sum()), len(set(A[h].tolist())), (int(n0.min()), int(n0.max()), len(n0)), sx, sy))
res.sort(key=lambda r: (r[2][2], r[0]), reverse=True)
for r in res[:12]: print(r)
