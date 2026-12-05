# T35 변형 훑기: 기준 배치에서 연료·얼음 자리(dx,dy)를 바꾸고 Goal 후보마다 창(A 칸 수)·WIN·서리 필요·얼음 끔 닿음을 센다.
# 사용: python t35sw.py fuel dx dy   (기준 = Stage 20 후보 A, +60,+40 옮김)
import sys, numpy as np, sim12 as S, t33goal as G, t33r as Q
fu, dx, dy = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); AMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 40
lay = {'ship': (649, 308), 'v0': (0, -160), 'fuel': fu, 'planets': [{'p': (503, 308), 'cls': 1, 'ab': 'fire'}, {'p': (234+dx, 289+dy), 'cls': 0, 'ab': 'ice'}]}
F = int(round(fu*60)); AA, NN = np.meshgrid(np.arange(0, AMAX+1, 2), np.arange(0, F+1)); A = AA.ravel(); N = NN.ravel()
Hn, o = G.reach(lay, A, N); Hi, _ = G.reach(Q.strip(lay, 'ice'), A, N)
ok70 = o['used'] >= 0.7; out = []
ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * G.C
for gy, gx in zip(*np.nonzero(Hn.any(2))):
    x, y = xs[gy, gx], ys[gy, gx]
    if x < 60 or x > 1090 or y < 140 or y > 560 or (x > 660 and y > 450): continue
    if any(np.hypot(x-p['p'][0], y-p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
    h = Hn[gy, gx]; W = h & ok70; ioff = int(Hi[gy, gx].sum())
    if W.sum() < 15 or ioff > 0: continue
    low = int((h & ~ok70).sum()); nA = len(set(A[W].tolist()))
    out.append((nA - low - 3*int(h.sum() - W.sum() > 0), nA, int(W.sum()), low, (int(A[W].min()), int(A[W].max())), int(x), int(y)))
out.sort(reverse=True)
for r in out[:3]: print(fu, dx, dy, r)
