# T49: 구간 1 배치 + 정거장 → 정거장을 먹는 (A, N) 계획들의 충전 프레임·위치·속도 요약. 사용: python t49info.py "<lay with charger>"
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60))
As = np.arange(0, 240, 2); lens = np.arange(1, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, maxf=1200, trace=True)
cf = o['charge_f']; h = cf >= 0
print('hit', h.sum(), 'of', len(A), ' A with hit', len(set(A[h].tolist())))
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']]); FU = np.array([t[4] for t in o['tr']])
idx = np.nonzero(h)[0]
for k in idx[::max(1, len(idx)//25)]:
    f = cf[k]; print('A %3d N %2d cf %4d pos (%4.0f,%4.0f) v (%4.0f,%4.0f) |v| %3.0f fuel %.2f' % (A[k], N[k], f, X[f, k], Y[f, k], VX[f, k], VY[f, k], np.hypot(VX[f, k], VY[f, k]), FU[f, k]))
