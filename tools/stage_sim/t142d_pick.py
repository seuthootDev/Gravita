# T142d 본 맵 2 해법 고르기: 고운 격자(L 1 · A 1 · N 1)에서 각 축 띠(그 칸을 지나는 연속 WIN 길이)의 최솟값이 가장 큰 칸.
# python t142d_pick.py [star] → 상위 칸
import sys, numpy as np, sim36, t142d_lay as Y
star = len(sys.argv) > 1 and sys.argv[1] == 'star'
A = np.arange(0, 91); N = np.arange(0, 37); AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]
l = Y.main2()
if star: l['star'] = tuple(Y.STAR)
Ls = [L for L in range(0, 720) if any(a <= L <= b for a, b in [(int(x), int(y)) for x, y in zip(sys.argv[2::2], sys.argv[3::2])])] if len(sys.argv) > 3 else list(range(0, 720))
W = np.zeros((len(Ls), len(A), len(N)), bool); FU = np.zeros_like(W, dtype=float)
for i, L in enumerate(Ls):
    o = sim36.run(l, L+AA, L+AA+NN, L=L, maxf=L+1100); ok = o['res'] == 1
    if star: ok &= o['got'].astype(bool)
    W[i] = ok.reshape(len(A), len(N)); FU[i] = o['fuel'].reshape(len(A), len(N))
def runlen(W, ax):
    M = np.moveaxis(W, ax, 0).astype(int); F = np.zeros_like(M); B = np.zeros_like(M)
    for k in range(M.shape[0]): F[k] = M[k]*((F[k-1] if k else 0) + 1)
    for k in range(M.shape[0]-1, -1, -1): B[k] = M[k]*((B[k+1] if k < M.shape[0]-1 else 0) + 1)
    return np.moveaxis(np.where(M > 0, F + B - 1, 0), 0, ax)
RL, RA, RN = runlen(W, 0), runlen(W, 1), runlen(W, 2)
S = np.minimum(np.minimum(RL, RA), RN); idx = np.argsort(-S.ravel())[:8]
print('cells', W.sum(), 'L with win', int(W.any((1, 2)).sum()))
for f in idx:
    i, a, n = np.unravel_index(f, S.shape); print('L', Ls[i], 'A', A[a], 'N', N[n], 'bands L/A/N', RL[i, a, n], RA[i, a, n], RN[i, a, n], 'fuel_left', round(FU[i, a, n], 3))
