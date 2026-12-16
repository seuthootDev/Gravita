# T137d 방 ▲ 자리: 긴 밀기(◆ 띠 뒤) 궤적이 많이 지나고 ◆로 가는 궤적·다른 포인트와 먼 칸
import numpy as np, sim34, t137d_lay as Y
R = Y.ROOM; NF = 60
def lay(goal=None):
    return dict(ship=R['entry'], v0=R['vel'], wb=(0, 0, 1152, 648), fuel=NF/60, planets=[dict(p=R['pc'], cls=R['pcls'])],
                moons=[dict(c=R['pc'], **m) for m in R['moons']], G=goal or (-999, -999), GR=44.0)
Es = range(36, 110, 4); Ns = np.arange(0, 56)
C = 24; H = np.zeros((1152//C, 648//C)); Dm = np.zeros_like(H, bool)
for E in Es:
    o = sim34.run(lay(Y.PTS_L[2]), E+0*Ns, E+Ns, L=E, maxf=E+700); d = np.flatnonzero(o['res'] == 1)
    if len(d) == 0: continue
    for n in Ns:
        q = sim34.run(lay(), [E], [E+n], L=E, maxf=E+700, trace=True); P = np.array([[t[0][0], t[1][0]] for t in q['tr']])
        P = P[(P[:, 0] >= 0) & (P[:, 0] < 1152) & (P[:, 1] >= 0) & (P[:, 1] < 648)]
        ij = np.unique((P//C).astype(int), axis=0)
        if d.min() <= n <= d.max(): Dm[ij[:, 0], ij[:, 1]] = True
        elif n < d.min() - 3: H[ij[:, 0], ij[:, 1]] += 1
X, Yy = np.meshgrid((np.arange(H.shape[0])+.5)*C, (np.arange(H.shape[1])+.5)*C, indexing='ij')
from scipy.ndimage import binary_dilation
bad = binary_dilation(Dm, iterations=1) | (X < 70) | (X > 1080) | (Yy < 80) | (Yy > 570)
for p in Y.PTS_L[0], Y.PTS_L[2], R['pc'], R['entry']: bad |= np.hypot(X-p[0], Yy-p[1]) < 130
bad |= np.abs(np.hypot(X-R['pc'][0], Yy-R['pc'][1]) - R['moons'][0]['R']) < 45
print("H", H.sum(), "Dm", Dm.sum(), "bad", bad.sum(), bad.size)
S = np.where(bad, 0, H); idx = np.dstack(np.unravel_index(np.argsort(-S.ravel())[:8], S.shape))[0]
for i, j in idx: print('cand (%d,%d) hits %d' % (X[i, j], Yy[i, j], S[i, j]))
