# T50 Goal 자리 훑기(12px 칸, 좋음 반경 3칸 ≈ 44, 나쁨 4칸): 쌍 (A1 0..120 step 12, N1 Nsat..F-12 step 9) × d 0..198 step 2.
#  칸마다: 창 있는 쌍 수 / 쌍마다 가장 긴 연속 d 창(프레임) 중앙값·최소, 한 번 밀기(A 0..299 step 3, N 0..F step 3) 닿는 수,
#  자기장 → 보통 행성 닿는 쌍 수. 출력: 한 번 밀기 0 · 자기장 끔 0인 칸을 (쌍 수, 창 중앙값) 순.
#  사용: python t50goal.py <t50lays 이름> [창 상한]
import sys, numpy as np, sim12 as S
from t50s import ras, C, GX, GY
from t50r import hidden
from t50lays import *
lay = dict(eval(sys.argv[1])); lay.pop('G', None); cap = int(sys.argv[2]) if len(sys.argv) > 2 else 999
F = int(round(lay['fuel']*60)); ns = int(np.ceil((lay['vmax']-np.hypot(*lay['v0']))/S.TH*60))
AA, NN = np.meshgrid(np.arange(0, 121, 12), np.arange(ns, F-11, 9), indexing='ij'); A = AA.ravel(); N = NN.ravel()
bf = S.run(lay, A, A+N, maxf=2400)['bounce_f']; assert (bf >= 0).all()
ds = np.arange(0, 200, 2); npair = len(A)
R = np.array([(a, a+n, b+d, b+d+F-n) for a, n, b in zip(A, N, bf) for d in ds])
H = ras(lay, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3).reshape(GY, GX, npair, len(ds))
P1, M = lay['planets']; Mq = {k: v for k, v in M.items() if k not in ('ab', 'spin')}
Hm = ras(dict(lay, planets=[P1, Mq]), R[:, 0], R[:, 1], R[:, 2], R[:, 3], 4).reshape(GY, GX, npair, len(ds)).any(3).sum(2)
SA, SN = np.meshgrid(np.arange(0, 300, 3), np.arange(0, F+1, 3), indexing='ij'); z = np.zeros(SA.size, int)
Hs = ras(lay, SA.ravel(), SA.ravel()+SN.ravel(), z, z, 4).sum(2)
ys, xs = np.mgrid[0:GY, 0:GX]*C
ok = (xs >= 60) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & ~np.vectorize(hidden)(xs, ys)
for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0]+50
print("ok", ok.sum(), "H", (ok & H.any((2, 3))).sum(), "Hs<=3", (ok & (Hs <= 3)).sum(), "Hm<=3", (ok & (Hm <= 3)).sum(), "both", (ok & (Hs <= 3) & (Hm <= 3) & H.any((2, 3))).sum())
out = []
for gy, gx in zip(*np.nonzero(ok & (Hs <= 3) & (Hm <= 3) & H.any((2, 3)))):
    w = H[gy, gx].astype(int); best = []
    for r in w:
        run = mx = 0
        for v in r: run = run+1 if v else 0; mx = max(mx, run)
        best.append(mx*2)
    best = np.array(best); good = best >= 20
    if good.sum() < npair*0.2: continue
    out.append((int(good.sum()), int(np.median(best[good])), int(best[good].min()), int(Hs[gy, gx]), int(Hm[gy, gx]), int(gx*C), int(gy*C)))
out = [o for o in out if o[1] <= cap]
out.sort(key=lambda o: (o[3] == 0 and o[4] == 0, o[0], o[1]), reverse=True)
print('pairs', npair)
for o in out[:25]: print(o)
