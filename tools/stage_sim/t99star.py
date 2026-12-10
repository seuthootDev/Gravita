# T99 별 자리 훑기(t98star 바탕): Goal 넣은 WIN 계획(A A0~AM × N) 궤적에서 별 후보마다 별 WIN 수·A 줄 수·기본 해법(BASE "A,N") 지남 여부.
#  사용: python t99star.py x0 x1 y0 y1 [step]   env T99(G 포함), A0·AM, BASE
import sys, os, numpy as np, sim23 as S
LAY = eval(os.environ['T99']); LAY.pop('star', None); F = int(round(LAY['fuel']*60)); A0 = int(os.environ.get('A0', 0)); AM = int(os.environ.get('AM', 160))
BA, BN = map(int, os.environ.get('BASE', '0,46').split(','))
AA, NN = np.meshgrid(np.arange(A0, AM+1), np.arange(0, F+1), indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(LAY, A, A+N, L=0, maxf=1400, trace=True); W = (o['res'] == 1) & (o['used'] >= 0.7)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
al = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr'], len(X))[None, :]
bi = int(np.nonzero((A == BA) & (N == BN))[0][0]); print('wins70', int(W.sum()), 'base win', bool(W[bi]))
x0, x1, y0, y1 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 10; res = []
for sx in range(x0, x1+1, st):
    for sy in range(y0, y1+1, st):
        if np.hypot(sx-LAY['G'][0], sy-LAY['G'][1]) < 90: continue
        if any(np.hypot(sx-p['p'][0], sy-p['p'][1]) < S.PLANET[p['cls']][0] + 50 for p in LAY['planets']): continue
        h = ((np.hypot(X-sx, Y-sy) < 34) & al).any(0) & W
        if h[bi] or h.sum() < 0.15*W.sum() or h.sum() > 0.5*W.sum(): continue
        ra = sorted(set(A[h].tolist()))
        res.append((int(h.sum()), len(ra), (ra[0], ra[-1]), sx, sy))
res.sort(key=lambda r: (r[1], r[0]), reverse=True)
for r in res[:15]: print(r)
