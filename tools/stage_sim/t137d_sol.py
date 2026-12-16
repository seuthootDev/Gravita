# T137d 본 맵 2 해법·별: L −40..+40(0 둘레) × A × N 고운 격자에서 경계와 가장 먼 점 → 해법, 이긴 궤적 칸 빈도 → 별 후보
import numpy as np, sim34, t137d_lay as Y
from scipy.ndimage import distance_transform_edt
l = Y.main2(Y.ANSWER); Ls = np.arange(-40, 41, 2); A = np.arange(0, 151, 2); N = np.arange(0, 49, 1)
AA, NN = [g.ravel() for g in np.meshgrid(A, N, indexing='ij')]
W = np.zeros((len(Ls), len(A), len(N)), bool)
for i, L0 in enumerate(Ls):
    L = int(L0 % 240); o = sim34.run(l, L+AA, L+AA+NN, L=L, maxf=L+1300); W[i] = (o['res'] == 1).reshape(len(A), len(N))
D = distance_transform_edt(np.pad(W, 1), sampling=(2, 2, 1))[1:-1, 1:-1, 1:-1]
i0 = list(Ls).index(0); k = np.unravel_index(np.argmax(D[i0]), D[i0].shape); print('L0 best A %d N %d depth %.1f' % (A[k[0]], N[k[1]], D[i0][k]))
k3 = np.unravel_index(np.argmax(D), D.shape); print('global best L %d A %d N %d depth %.1f' % (Ls[k3[0]], A[k3[1]], N[k3[2]], D[k3]))
for i in range(0, len(Ls), 4):
    if W[i].any(): a = A[W[i].any(1)]; n = N[W[i].any(0)]; print(' L%4d A %d-%d N %d-%d cnt %d maxdepth %.1f' % (Ls[i], a.min(), a.max(), n.min(), n.max(), W[i].sum(), D[i].max()))
np.save('_t137d_m2W.npy', W)
