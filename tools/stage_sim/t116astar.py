# T116a Stage 66 별 자리 고르기(sim29, 후보 c4): 궤적 한 번으로 별 후보 자리마다 셈(별 = 반경 STAR_R 안, 죽기 전).
#  출력: 자리, 별/WIN, 별 출발 창, 별 WIN 중 빙결 비율 — 빙결 길(일부러 맞기)에만 있는 별을 찾는다.
import numpy as np
import sim29 as S
from t116ac import LAY, run_L, nf
from t111g import circ
As = np.arange(0, 151, 2); Ns = np.arange(0, nf + 1); AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
cand = np.array([(x, y) for x in range(300, 1100, 16) for y in range(150, 620, 16)
                 if np.hypot(x - 635, y - 376) > 50 + 50 and np.hypot(x - 278, y - 264) > 80 and np.hypot(x - 1068, y - 540) > 90 and np.hypot(x - 462, y - 465) > 50], float)
Ls = np.arange(0, 240, 5)
G = np.zeros((len(Ls), len(cand)), int); GF = np.zeros(len(cand), int); WN = 0
for i, L in enumerate(Ls):
    o = run_L(LAY, L, AA, AA + NN, trace=True); w = o['res'] == 1
    if not w.any(): continue
    WN += w.sum(); dead = o['fr']; idx = np.where(w)[0]
    X = np.array([t[0][idx] for t in o['tr']]); Y = np.array([t[1][idx] for t in o['tr']])
    al = np.arange(len(X))[:, None] < (dead[idx] - 1)[None, :]
    fz = o['frz_n'][idx] > 0
    for c, (cx, cy) in enumerate(cand):
        h = (al & (np.hypot(X - cx, Y - cy) < S.STAR_R)).any(0)
        G[i, c] = h.sum(); GF[c] += (h & fz).sum()
tot = G.sum(0); res = []
for c in range(len(cand)):
    if tot[c] == 0: continue
    r = tot[c]/WN; wl = circ(G[:, c] > 0)*5
    res.append((round(r, 3), wl, round(GF[c]/tot[c], 2), int(cand[c][0]), int(cand[c][1])))
res = [r for r in res if 0.15 <= r[0] <= 0.45 and r[1] >= 20]
res.sort(key=lambda r: (-r[2], r[0]))
print('WIN', WN)
for r in res[:25]: print(r)
