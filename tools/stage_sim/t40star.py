# T40 별 자리 탐색: 창 L(1프레임) × 길이 전부의 WIN 궤적을 그려, 점마다 별 good L 최장 연속(30~80)과
# 별 안 지나는 WIN의 good L 최장 연속(≥ 90)을 잰다. python t40star.py "<lay>" L0 L1
import sys, numpy as np, sim11 as S, t40 as T
from sim9 import REACH
lay = eval(sys.argv[1]); L0, L1 = int(sys.argv[2]), int(sys.argv[3])
F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1); Ls = np.arange(L0, L1)
SX, SY = np.meshgrid(np.arange(40, 1112, 8), np.arange(40, 600, 8)); SX = SX.ravel(); SY = SY.ravel()
R = 16 + REACH
P = np.zeros((len(Ls), F+1, len(SX)), bool); W = np.zeros((len(Ls), F+1), bool)
for i, L in enumerate(Ls):
    o = S.run(lay, np.full(F+1, L), L+lens, L=int(L), maxf=int(L)+900, trace=True)
    W[i] = o['res'] == 1
    for j in np.nonzero(W[i])[0]:
        n = o['fr'][j]-L
        X = np.array([t[0][j] for t in o['tr'][:n]]); Y = np.array([t[1][j] for t in o['tr'][:n]])
        X = X[::2]; Y = Y[::2]
        d2 = (X[:, None]-SX[None, :])**2 + (Y[:, None]-SY[None, :])**2
        P[i, j] = (d2 < R*R).any(0)
pu = lay['pulsar'][0]['p']; G = lay['G']; sh = lay['ship']
out = []
for k in range(len(SX)):
    x, y = SX[k], SY[k]
    if np.hypot(x-pu[0], y-pu[1]) < 60 or np.hypot(x-G[0], y-G[1]) < 90 or np.hypot(x-sh[0], y-sh[1]) < 120: continue
    if (x < 400 and y < 120) or (x > 640 and y > 440) or y > 560: continue
    gs = np.array([T.good_row(W[i] & P[i, :, k]) for i in range(len(Ls))])
    gb = np.array([T.good_row(W[i] & ~P[i, :, k]) for i in range(len(Ls))])
    ls = T.longest(Ls, gs); lb = T.longest(Ls, gb)
    if ls is None or lb is None: continue
    ws = ls[1]-ls[0]+1; wb = lb[1]-lb[0]+1
    if 30 <= ws <= 80 and wb >= 90: out.append((wb + 0*ws, ws, int(x), int(y), ls, lb, int(gs.sum())))
out.sort(key=lambda r: (-min(r[0], 120), r[1]))
for r in out[:40]: print(r)
print('n', len(out))
