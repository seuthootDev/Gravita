# 별 자리 훑기: A1 고정, 궤적 래스터 → 별 칸마다 (d0, N0, N1) 폭 (adapt 없음 = 보수적)
import sys, os, time, numpy as np, sim33
from scipy.ndimage import binary_dilation
from _t91q import lay, L
A1 = int(os.environ.get('A1', 450))
D0 = np.arange(0, 61); N0s = np.arange(1, 13); N1s = np.arange(34, 60)
C = 8; GX, GY = 1440 // C, 756 // C
R = sim33.STAR_R
l = lay(); l['star'] = None
t = time.time()
sh = (len(D0), len(N0s), len(N1s))
Wall = np.zeros(sh, bool); Uall = np.zeros(sh)
HIT = np.zeros(sh + (GX, GY), bool)
rr = int(np.ceil(R / C)); yy, xx = np.mgrid[-rr:rr+1, -rr:rr+1]; fp = (np.hypot(xx, yy) * C <= R - C * 0.75)
for i, d in enumerate(D0):
    N, M = (x.ravel() for x in np.meshgrid(N0s, N1s, indexing='ij'))
    A = np.full(N.size, L + d)
    r = sim33.run(l, A, A + N, A2=np.full(N.size, A1), B2=A1 + M, L=L, maxf=1100, trace=True)
    Wall[i] = (r['res'] == 1).reshape(sh[1:]); Uall[i] = r['used'].reshape(sh[1:])
    fr = r['fr']
    X = np.array([tt[0] for tt in r['tr']]); Y = np.array([tt[1] for tt in r['tr']])
    for k in range(N.size):
        if r['res'][k] != 1: continue
        n = min(fr[k] - L, X.shape[0])
        gx = np.clip((X[:n, k] / C).astype(int), 0, GX-1); gy = np.clip((Y[:n, k] / C).astype(int), 0, GY-1)
        g = np.zeros((GX, GY), bool); g[gx, gy] = True
        HIT[i, k // len(N1s), k % len(N1s)] = binary_dilation(g, structure=fp)
np.savez_compressed('_t91hit.npz', W=Wall, U=Uall, HIT=np.packbits(HIT, axis=-1), shape=np.array(HIT.shape))
print('time', round(time.time()-t, 1), 'wins', Wall.sum())
