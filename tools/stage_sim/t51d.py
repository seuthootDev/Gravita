# T51 분석: H1b 표(A1 step 12 × N1 step 3 × d step 2, 남은 연료 끝까지 꾹), lag 0·1 둘 다 WIN.
#  쌍마다 d 연속 창(프레임), 첫 추진 끝 위치(구름 배치용), WIN 궤적 래스터로 별 칸 후보(WIN 중 3~25%가 지남, Goal·행성에서 떨어짐).
import sys, numpy as np, sim12 as S, t51c
from t50s import C, GX, GY
from scipy.ndimage import binary_dilation
from t50s import disc
t51c.setup(sys.argv[1] if len(sys.argv) > 1 else 'H1b'); L = t51c.LAY; LF = t51c.LF; F = t51c.F
As = np.arange(0, 109, 12); N1s = np.arange(40, F-5, 3)
AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
w0, w1 = t51c.warpf(LF+A, LF+A+N); ok = (w0 >= 0) & (w1 >= 0); A, N, w0 = A[ok], N[ok], w0[ok]
ds = np.arange(30, 140, 2)
R = np.array([(LF+a, LF+a+n, w+d, w+d+F-n, i, d) for i, (a, n, w) in enumerate(zip(A, N, w0)) for d in ds])
res = t51c.runrows(R[:, :4])[0]; res1 = t51c.runrows(R[:, :4], lag=1)[0]
W = ((res == 1) & (res1 == 1)).reshape(len(A), len(ds))
best = []
for i in range(len(A)):
    run = cur = 0; st = bs = -1
    for j, v in enumerate(W[i]):
        if v: cur += 1; st = j if cur == 1 else st
        else: cur = 0
        if cur > run: run = cur; bs = st
    best.append((run*2, ds[bs] if bs >= 0 else -1))
o = S.run(L, LF+A, LF+A+N, L=LF, maxf=LF+250, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
for i in range(len(A)):
    if best[i][0] >= 8:
        e = A[i]+N[i]
        print('A1 %3d N1 %2d  d-run %3d from d=%3d (after warp)  release at (%d,%d)' % (A[i], N[i], best[i][0], best[i][1], X[e, i], Y[e, i]))
np.save('_t51d.npy', dict(A=A, N=N, w0=w0, ds=ds, W=W), allow_pickle=True)
