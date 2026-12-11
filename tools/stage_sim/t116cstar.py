# T116c Stage 68 별 자리 고르기(sim29, 후보 c1): 궤적 한 번으로 별 후보 자리마다 셈(별 = 반경 STAR_R 안, 죽기 전).
#  출력: (별/WIN, 별 출발 창, 별 WIN 중 빙결 비율, 별 WIN의 A 가운데, x, y)
import numpy as np
import sim29 as S
from t116cc import LAY, run_L, nf
from t111g import circ
As = np.arange(0, 151, 2); Ns = np.arange(0, nf + 1); AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
OBST = [((691, 246), 110), ((925, 245), 95), ((1020, 84), 90), ((698, 518), 50), ((336, 188), 50), ((550, 129), 70)]
cand = np.array([(x, y) for x in range(380, 1110, 16) for y in range(110, 620, 16)
                 if all(np.hypot(x - p[0], y - p[1]) > r for p, r in OBST)], float)
Ls = np.arange(0, 240, 5)
G = np.zeros((len(Ls), len(cand)), int); GF = np.zeros(len(cand), int); GA = np.zeros(len(cand)); WN = 0
for i, L in enumerate(Ls):
    o = run_L(LAY, L, AA, AA + NN, trace=True); w = o['res'] == 1
    if not w.any(): continue
    WN += w.sum(); dead = o['fr']; idx = np.where(w)[0]
    X = np.array([t[0][idx] for t in o['tr']]); Y = np.array([t[1][idx] for t in o['tr']])
    al = np.arange(len(X))[:, None] < (dead[idx] - 1)[None, :]
    fz = o['frz_n'][idx] > 0
    for c, (cx, cy) in enumerate(cand):
        h = (al & (np.hypot(X - cx, Y - cy) < S.STAR_R)).any(0)
        G[i, c] = h.sum(); GF[c] += (h & fz).sum(); GA[c] += AA[idx][h].sum()
tot = G.sum(0); res = []
for c in range(len(cand)):
    if tot[c] == 0: continue
    r = tot[c]/WN; wl = circ(G[:, c] > 0)*5
    res.append((round(r, 3), wl, round(GF[c]/tot[c], 2), int(GA[c]/tot[c]), int(cand[c][0]), int(cand[c][1])))
res = [r for r in res if 0.12 <= r[0] <= 0.45 and r[1] >= 20]
res.sort(key=lambda r: (r[0]))
print('WIN', WN)
for r in res[:40]: print(r)
