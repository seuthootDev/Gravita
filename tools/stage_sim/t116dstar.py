# T116d Stage 69 별 자리 후보(sim29): WIN 원소(L×A1×N1×N2, CFMAX 안 급유) 궤적이 지나는 24px 칸마다 비율 → 15~45% 칸 중
#  기준 해법 길에서 멀고 천체·Goal·포대에서 떨어진 자리. 사용: KEY=e2 GX GY python t116dstar.py L A1 N1 N2  (기준 해법)
import os, sys, numpy as np
import sim29 as S, t116dc as D
from t116bg import C, NX, NY
Ls = np.arange(0, 300, 10); As = np.arange(0, D.AMAX + 1, 3); nf = D.nf
W1, W2 = D.table(D.LAY, Ls, As)
inn = (np.arange(1, nf + 1)[None, None, :, None] + np.arange(1, D.N2MAX + 1)[None, None, None, :]) <= nf
W = W2 & ~inn; k = np.argwhere(W); print('WIN', len(k))
CNT = np.zeros(NX*NY); tot = 0
for i, L in enumerate(Ls):
    kk = k[k[:, 0] == i]
    if not len(kk): continue
    A1 = As[kk[:, 1]]; N1 = kk[:, 2] + 1; N2 = kk[:, 3] + 1
    o = D.run_L(D.LAY, L, A1, A1 + N1, trace=True)
    Fu = np.array([t[4] for t in o['tr']]); cf = np.diff(Fu, axis=0).argmax(0) + 1
    o2 = D.run_L(D.LAY, L, A1, A1 + N1, A2=cf + 1, B2=cf + 1 + N2, trace=True)
    X = np.array([t[0] for t in o2['tr']]); Y = np.array([t[1] for t in o2['tr']]); fr = o2['fr']
    for e in range(len(A1)):
        n = fr[e] - 1; x = X[:n, e]; y = Y[:n, e]; ok = (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
        CNT[np.unique((y[ok]//C).astype(int)*NX + (x[ok]//C).astype(int))] += 1
    tot += len(A1)
L0, a, n1, n2 = (int(v) for v in sys.argv[1:5])
o = D.run_L(D.LAY, L0, [a], [a + n1], trace=True); Fu = np.array([t[4][0] for t in o['tr']]); cf = int(np.diff(Fu).argmax()) + 1
o = D.run_L(D.LAY, L0, [a], [a + n1], A2=[cf + 1], B2=[cf + 1 + n2], trace=True); n = int(o['fr'][0]) - 1
P = np.array([(t[0][0], t[1][0]) for t in o['tr'][:n]])
fr_ = CNT/tot; out = []
for c in np.where((fr_ >= float(os.environ.get("F0", 0.12))) & (fr_ <= 0.5))[0]:
    x, y = (c % NX)*C + 12, (c//NX)*C + 12
    if np.hypot(P[:, 0] - x, P[:, 1] - y).min() < int(os.environ.get("PD", 60)): continue
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 50 for p in D.LAY['planets']): continue
    if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 50 for t in D.LAY['turret']): continue
    if np.hypot(x - D.LAY['G'][0], y - D.LAY['G'][1]) < 80 or not (40 < x < 1112 and 40 < y < 608): continue
    out.append((round(float(fr_[c]), 2), x, y))
out.sort(key=lambda r: -r[0]); print(out[:25])
