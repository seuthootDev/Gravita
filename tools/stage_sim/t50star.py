# T50 별 자리: WIN 계획(A1 0..120 step 6 × N1 40..F-5 step 3 × d 0..118 step 2 × N2 끝까지 꾹/짧게)의 궤적 래스터(12px, 반경 3칸 ≈ 별 닿음 34).
#  칸마다 지나는 WIN 비율과 (A1, N1) 쌍 수. 기본 해법(base)이 지나는 칸은 뺀다. 사용: python t50star.py <lay 이름> "a,b,c,d"(base, 시뮬 프레임)
import sys, numpy as np, sim12 as S
from t50s import ras, C, GX, GY
from t50lays import *
lay = dict(eval(sys.argv[1])); base = [int(v) for v in sys.argv[2].split(',')]; F = int(round(lay['fuel']*60))
AA, NN = np.meshgrid(np.arange(0, 121, 6), np.arange(40, F-4, 3), indexing='ij'); A = AA.ravel(); N = NN.ravel()
bf = S.run(lay, A, A+N, maxf=2400)['bounce_f']; ok = bf >= 0
R = np.array([(a, a+n, b+d, b+d+min(F-n, m), i) for i, (a, n, b) in enumerate(zip(A[ok], N[ok], bf[ok])) for d in range(0, 120, 2) for m in (999, 20, 12)])
W = np.zeros(len(R), bool)
for s in range(0, len(R), 20000):
    r = R[s:s+20000]; W[s:s+20000] = S.run(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], maxf=2400)['res'] == 1
R = R[W]; print('WIN rows', len(R))
H = ras(lay, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3)
Hb = ras(lay, np.array([base[0]]), np.array([base[1]]), np.array([base[2]]), np.array([base[3]]), 4)[:, :, 0]
frac = H.mean(2); ys, xs = np.mgrid[0:GY, 0:GX]*C
out = []
for gy, gx in zip(*np.nonzero(~Hb & (frac > 0.03) & (frac < 0.3))):
    h = H[gy, gx]; out.append((round(float(frac[gy, gx]), 3), len(set(R[h, 4].tolist())), int(gx*C), int(gy*C)))
out.sort(key=lambda o: -o[1])
for o in out[:30]: print(o)
