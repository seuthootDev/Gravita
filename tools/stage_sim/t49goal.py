# T49 배치 하나(P1 + 자기장 M + 정거장)의 Goal 칸 지도: 다른 끔(한 구간·정거장 끔·M 제거·P1 제거)은 엄격히 0,
#  자기장 끔은 개수로 센다. 출력 = (점수, 구간1 계획 수, 조합 수, 자기장 끔 조합 수, x, y). 사용: python t49goal.py "<lay>" [K]
import sys, numpy as np, sim12 as S, t49b as B
from t49lib import CELL
lay = eval(sys.argv[1]); K = int(sys.argv[2]) if len(sys.argv) > 2 else 12
p1, M = lay['planets']; F = int(round(lay['fuel']*60))
lay1 = dict(lay, planets=[p1]); A1, N1, cf, _ = B.plans1(lay1, K)
ds = np.arange(0, 220, 4); n2s = np.arange(2, F+1, 2)
R = np.array([(a, n, c+d, c+d+m, i) for i, (a, n, c) in enumerate(zip(A1, N1, cf)) for d in ds for m in n2s])
AA, NN = np.meshgrid(np.arange(0, 240, 4), np.arange(0, F+1, 3), indexing='ij')
single = np.stack([AA.ravel(), NN.ravel(), np.zeros(AA.size, int), np.zeros(AA.size, int), np.zeros(AA.size, int)], 1)
Hn = B.hmap(lay, R); bad = B.hmap(lay, single).any(2)
for kw, l, RR in ((dict(charger_on=False), lay, R), ({}, dict(lay, planets=[p1]), R), ({}, dict(lay, planets=[M]), R), ({}, dict(lay, planets=[M]), single)):
    bad |= B.hmap(l, RR, **kw).any(2)
Hm = B.hmap(lay, R, ability_on=False); Hms = B.hmap(lay, single, ability_on=False).any(2)
npl = np.zeros(Hn.shape[:2], int)
for i in range(len(A1)): npl += Hn[:, :, R[:, 4] == i].any(2)
ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * CELL
body = S.PLANET[M['cls']][0]
ok = ~bad & (xs >= 1300) & (xs <= 1980) & (ys >= 60) & (ys <= 690) & ~((xs > 1190) & (ys > 620)) & (np.hypot(xs-M['p'][0], ys-M['p'][1]) > body+70) & (npl >= 3)
out = []
for gy, gx in zip(*np.nonzero(ok)):
    c = int(Hn[gy, gx].sum()); m = int(Hm[gy, gx].sum()) + 1000*int(Hms[gy, gx])
    out.append((round(npl[gy, gx]*np.sqrt(c)/(1+10*m/max(c, 1)), 1), int(npl[gy, gx]), c, m, int(gx*CELL), int(gy*CELL)))
out.sort(reverse=True)
print('combos', len(R), 'plans1', len(A1))
for r in out[:15]: print(r)
