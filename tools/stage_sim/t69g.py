# T69 탐색 3: 배치 하나의 Goal 칸 지도(1프레임 A × N 0~30). 칸마다 A 창·꾹 비율(좋은 A 중 N 30 WIN)·이른 WIN.
#  사용: T69="..." python t69g.py   (T69의 Goal은 무시)
import os, sys, numpy as np
from t69c import LAY, P0
from t69r import cover, hudmask
lay = dict(LAY); lay.pop('G', None); lay.pop('star', None)
p = P0[0]
As = np.arange(p-12, p+130); NS = np.arange(0, 31)
H = cover(lay, As, NS)
Ae = np.arange(0, p-12, 3); He = cover(lay, Ae, NS).any(axis=(0, 1))
hm = hudmask(*He.shape); out = []
for iy, ix in zip(*np.where(H.any(axis=(0, 1)) & ~He & ~hm)):
    W = H[:, :, iy, ix]
    early = sum(W[i, j] for i, A in enumerate(As) for j, N in enumerate(NS) if N == 0 or A + N <= p - 20)
    if early: continue
    good = np.array([w[3:].sum() >= 3 for w in W]); r = m = 0
    for g in good: r = r+1 if g else 0; m = max(m, r)
    if m < 15: continue
    hold = W[good, 30].mean(); nmax = [np.where(w)[0].max() for w in W[good]]; nmin = [np.where(w)[0].min() for w in W[good]]
    aw = np.where(W[:, 3:].sum(axis=1) >= 3)[0]; amax = int(As[aw.max()] - p)
    out.append((amax, round(float(hold), 2), -m, ix*24+12, iy*24+12, int(W.sum()), int(np.median(nmin)), int(np.median(nmax))))
out.sort()
for o in out[:40]: print(o)
print('n', len(out))
