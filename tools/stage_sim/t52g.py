# T52 Goal 칸 고르기(12px 칸, 지나감 = 3칸 원판 ≈ Goal 닿음 44): t52c 배치의 표 계획(A1 step 12 × N1 step 3 × d step 4, 끝까지 꾹)으로
#  칸마다 WIN 계획 수·좋은 A1 수(d 연속 3칸 = 12프레임 이상). 나쁨 = 방치·한 번 밀기·서리 끔·블랙홀 제거·행성 제거.
#  사용: python t52g.py <배치 이름>
import sys, numpy as np, sim12 as S, t52c
from t50s import ras, C, GX, GY
from t50r import hidden
t52c.setup(sys.argv[1]); LAY = dict(t52c.LAY); F = t52c.F; LF = t52c.LF
lay0 = dict(LAY, ship=LAY['ship'])
As = np.arange(0, 181, 12); N1s = np.arange(1, F, 3)
AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
fe = t52c.frost_exit(LF+A, LF+A+N); ok = fe >= 0
R = np.array([(a, a+n, w-LF+d, w-LF+d+F-n, a, n, d) for a, n, w in zip(A[ok], N[ok], fe[ok]) for d in range(0, 160, 4)])
print('rows', len(R))
H = ras(LAY, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3)
z = np.zeros(1, int)
SA, SN = np.meshgrid(np.arange(0, 300, 4), np.arange(0, F+1, 3), indexing='ij'); zz = np.zeros(SA.size, int)
bad = ras(LAY, SA.ravel(), SA.ravel()+SN.ravel(), zz, zz, 4).any(2)
for l, kw in ((LAY, dict(ability_on=False)), (dict(LAY, bh=[]), {}), (dict(LAY, planets=[]), {})):
    bad |= ras(l, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 4, **kw).any(2)
ys, xs = np.mgrid[0:GY, 0:GX]*C
P = LAY['planets'][0]; B = LAY['bh'][0]
good = ~bad & (xs >= 60) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & ~np.vectorize(hidden)(xs, ys)
good &= np.hypot(xs-P['p'][0], ys-P['p'][1]) > 110 & (True)
good &= np.hypot(xs-B[0], ys-B[1]) > 60
out = []
for gy, gx in zip(*np.nonzero(good & H.any(2))):
    h = H[gy, gx]; nA = 0; nwin = int(h.sum())
    for a in As:
        best = 0
        for n in N1s:
            m = (R[:, 4] == a) & (R[:, 5] == n); w = h[m]; run = mx = 0
            for v in w: run = run+1 if v else 0; mx = max(mx, run)
            best = max(best, mx)
        nA += best >= 3
    out.append((nA, nwin, int(gx*C), int(gy*C), int(np.hypot(gx*C-B[0], gy*C-B[1]))))
out.sort(reverse=True)
for o in out[:12]: print(o)
