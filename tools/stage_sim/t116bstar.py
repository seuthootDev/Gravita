# T116b Stage 67 별 자리 고르기(sim29, KEY 후보): WIN(탱크 넘는 두 번 밀기, 급유 + 1부터) 궤적으로 별 후보 자리마다 셈(별 = 반경 16+REACH).
#  출력: (별/WIN, 별 출발 창, x, y, 별 WIN의 A1 띠, N2 최소) — 기본 길과 갈리는(별/WIN 0.15~0.45) 자리.
import numpy as np
import sim29 as S
from t116bc import LAY, nf, cap_frame, N2MAX, MAXF
from t116bg import at_L
from t111g import circ, bands
SR = 16 + S.REACH
As = np.arange(0, 41, 2); N1s = np.arange(0, nf + 1); N2s = np.arange(0, N2MAX + 1)
AA, NN = (v.ravel() for v in np.meshgrid(As, N1s, indexing='ij'))
P = [(p['p'], S.PLANET[p['cls']][0]) for p in LAY['planets']]
cand = np.array([(x, y) for x in range(80, 1100, 16) for y in range(60, 600, 16)
                 if all(np.hypot(x - q[0], y - q[1]) > b + 45 for q, b in P) and np.hypot(x - LAY['G'][0], y - LAY['G'][1]) > 90
                 and all(np.hypot(x - t['p'][0], y - t['p'][1]) > 50 for t in LAY['turret']) and np.hypot(x - LAY['ship'][0], y - LAY['ship'][1]) > 120], float)
Ls = np.arange(0, 300, 5)
G = np.zeros((len(Ls), len(cand)), int); WN = 0; A1G = [[] for _ in cand]
for i, L in enumerate(Ls):
    cf = cap_frame(LAY, L, AA, AA + NN); idx = np.where(cf >= 0)[0]
    if not len(idx): continue
    I = np.repeat(idx, len(N2s)); N2 = np.tile(N2s, len(idx)); A2 = cf[I] + 1
    ok = NN[I] + N2 > nf; I = I[ok]; N2 = N2[ok]; A2 = A2[ok]
    o = S.run(at_L(LAY, int(L)), AA[I], AA[I] + NN[I], L=0, A2=A2, B2=A2 + N2, maxf=MAXF, trace=True); w = o['res'] == 1
    if not w.any(): continue
    WN += w.sum(); dead = o['fr']; e = np.where(w)[0]
    X = np.array([t[0][e] for t in o['tr']]); Y = np.array([t[1][e] for t in o['tr']])
    al = np.arange(len(X))[:, None] < (dead[e] - 1)[None, :]
    for c, (cx, cy) in enumerate(cand):
        h = (al & (np.hypot(X - cx, Y - cy) < SR)).any(0)
        G[i, c] = h.sum()
        if h.any(): A1G[c] += AA[I][e][h].tolist()
tot = G.sum(0); res = []
for c in range(len(cand)):
    if tot[c] == 0: continue
    r = tot[c]/WN; wl = circ(G[:, c] > 0)*5
    res.append((round(r, 3), wl, int(cand[c][0]), int(cand[c][1]), bands(np.array(A1G[c]), 2)))
res = [r for r in res if 0.10 <= r[0] <= 0.45 and r[1] >= 20]
res.sort(key=lambda r: r[0])
print('WIN', WN, '후보', len(res))
for r in res[::max(1, len(res)//30)]: print(r)
