import sys, numpy as np
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
N0 = np.arange(10, 36); A = np.arange(170, 330); N1 = np.arange(4, 64)
for tag in sys.argv[1:]:
    on = np.load(f'_t93g_{tag}.npy'); off = np.load(f'_t93gx_{tag}.npy'); need = on & ~off
    R = [runs(on, ax) for ax in range(3)]; m = np.where(need, np.minimum(R[1], R[2]), 0)
    print(tag, 'need', need.sum(), 'best', m.max())
    for f in np.argsort(-m.ravel())[:6]:
        i, j, k = np.unravel_index(f, m.shape); print('  ', dict(n0=int(N0[i]), a=int(A[j]), n1=int(N1[k])), 'a', R[1][i, j, k], 'n1', R[2][i, j, k], 'n0', R[0][i, j, k])
