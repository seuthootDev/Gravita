# T137d 별: 이긴 궤적(L 0, 고운 격자 표본) 칸 빈도 → 기본 해법이 안 지나는 칸 중 빈도 15~35% → 별 + 별 해법(별 먹은 이긴 칸 중 가장 깊은 점)
import numpy as np, sim34, t137d_lay as Y
from scipy.ndimage import distance_transform_edt
W = np.load('_t137d_m2W.npy'); Ls = np.arange(-40, 41, 2); A = np.arange(0, 151, 2); N = np.arange(0, 49, 1)
l = Y.main2(Y.ANSWER); i0 = list(Ls).index(0); ks = np.argwhere(W[i0]); rng = np.random.default_rng(0); ks = ks[rng.permutation(len(ks))[:400]]
def tr(a, n):
    q = sim34.run(l, [a], [a+n], L=0, maxf=1300, trace=True); return np.array([[t[0][0], t[1][0]] for t in q['tr']])
C = 20; H = {}
for a_, n_ in ks:
    P = tr(A[a_], N[n_]); cells = set(map(tuple, (P//C).astype(int)))
    for c in cells: H[c] = H.get(c, 0) + 1
Pb = tr(54, 31); bodies = [Y.G, Y.LAVA['p'], Y.LN2['p'], Y.J1['p'], Y.J2['p'], Y.J3['p'], Y.J4['p'], Y.FREEZE['p'], Y.REFL['p'], Y.SHIP]
cand = []
for (i, j), v in H.items():
    p = np.array([(i+.5)*C, (j+.5)*C]); f = v/len(ks)
    if not (0.08 <= f <= 0.45) or not (60 < p[0] < 1380 and 60 < p[1] < 696): continue
    if np.hypot(*(Pb - p).T).min() < 32: continue
    if min(np.hypot(*(p - np.array(b))) for b in bodies) < 70: continue
    cand.append((f, tuple(p)))
cand.sort(reverse=True); print(cand[:10])
