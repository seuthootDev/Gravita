# INBOX 93: (n0, a, n1) 3차원 WIN 격자(L, c, n2 고정) → 칸마다 세 축 연속 띠, min 최대 자리
import sys, time, numpy as np, t93fix2_win as Wn
import os, t132c_lay as T
Wn.setup(); L, c, n2 = map(int, sys.argv[1:4]); t0 = time.time()
if os.environ.get('TKOFF'): T.TANKER = None
TAG = os.environ.get('TKOFF', '')
N0 = np.arange(10, 36); A = np.arange(170, 330); N1 = np.arange(4, 64)
g = np.zeros((len(N0), len(A), len(N1)), bool)
for i, n0 in enumerate(N0):
    aa, nn = np.meshgrid(A, N1, indexing='ij')
    o = Wn.play(L, n0, aa.ravel(), nn.ravel(), c, n2); g[i] = ((o['res'] == 1) & (o['warped'] == 1)).reshape(len(A), len(N1))
    if time.time()-t0 > 250: print('cut at', n0); break
np.save(f'_t93g{TAG}_{L}_{c}_{n2}.npy', g)
def runs(g, ax):
    g2 = np.moveaxis(g, ax, -1); out = np.zeros(g2.shape, int)
    for idx in np.ndindex(g2.shape[:-1]):
        row = g2[idx]; j = 0
        while j < len(row):
            if row[j]:
                k = j
                while k < len(row) and row[k]: k += 1
                out[idx][j:k] = k-j; j = k
            else: j += 1
    return np.moveaxis(out, -1, ax)
R = [runs(g, ax) for ax in range(3)]; m = np.minimum(np.minimum(R[0], R[1]), R[2])
print('wins', g.sum(), 'best min', m.max(), round(time.time()-t0))
for f in np.argsort(-m.ravel())[:15]:
    i, j, k = np.unravel_index(f, m.shape); print(dict(n0=int(N0[i]), a=int(A[j]), n1=int(N1[k])), 'n0', R[0][i, j, k], 'a', R[1][i, j, k], 'n1', R[2][i, j, k])
