import os, sys, json, numpy as np
import t115t as T
from t115x import LAY, tab
T.Ls = np.arange(0, 240, 10); T.N1s = np.arange(0, 46, 3); T.N2s = np.arange(0, 46, 3)
# 한 번 궤적을 그려 별 후보 자리마다 셈: 별 = 반경 34(STAR_R) 안
import sim28 as S
from t115x import chf
LL, NN1, DD, NN2 = (v.ravel() for v in np.meshgrid(T.Ls, T.N1s, T.D2s, T.N2s, indexing='ij'))
c = chf(LAY, LL, NN1); A2 = np.where(c >= 0, c + 1 + DD, 10**6)
win = np.zeros(len(LL), bool); hitc = {}
cand = [(x, y) for x in range(780, 1260, 20) for y in range(330, 720, 20) if np.hypot(x-990, y-502) > 50+40 and np.hypot(x-1212, y-660) > 80]
cand = np.array(cand, float); HIT = np.zeros((len(LL), len(cand)), bool)
for l in np.unique(LL):
    m = np.where(LL == l)[0]
    o = S.run(LAY, np.full(len(m), l), l + NN1[m], L=int(l), A2=A2[m], B2=A2[m] + NN2[m], maxf=int(l) + 1500, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); fr = o['fr'] - l
    win[m] = o['res'] == 1
    alive = np.arange(X.shape[0])[:, None] <= fr[None, :]
    for k, (cx, cy) in enumerate(cand):
        HIT[m, k] = (alive & (np.hypot(X - cx, Y - cy) < S.STAR_R)).any(0)
nW = win.sum(); out = []
Lw = LL.reshape(len(T.Ls), -1)
for k in range(len(cand)):
    sw = (HIT[:, k] & win).reshape(len(T.Ls), -1)
    r = sw.sum()/nW; swl = T.circ(sw.any(1))*10
    if 0.1 <= r <= 0.4 and swl >= 20: out.append((round(r, 3), swl, int(cand[k][0]), int(cand[k][1])))
out.sort(); print(len(out)); [print(o) for o in out[:60]]
