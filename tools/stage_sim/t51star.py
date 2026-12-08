# T51 별 칸 탐색: 배치의 WIN 표(t51c.table, lag 0·1)를 래스터해 WIN 중 일부(4~30%)만 지나는 칸을 찾는다.
#  사용: FUEL=1.5 python t51star.py J1
import os, sys, numpy as np, t51c
from t50s import ras, C, GX, GY
from t50r import hidden
import sim12 as S
t51c.setup(sys.argv[1], **({"fuel": float(os.environ["FUEL"])} if os.environ.get("FUEL") else {})); L = t51c.LAY; LF = t51c.LF
rows, W, got, used, fr, _ = t51c.table()
ft = (fr[W]-LF)/60
print('WIN', W.sum(), 'flight pct 50/90/99/max', np.percentile(ft, [50, 90, 99, 100]).round(1), '>30s', (ft > 30).sum())
R = rows[W][::2]
H = ras(dict(L, G=None), R[:, 0], R[:, 1], R[:, 2], R[:, 3], 1, L=LF)
# Goal에 닿기 전까지만 보게: G=None이라 Goal 뒤 궤적도 포함 → Goal 근처 칸은 제외
frac = H.mean(2)
ys, xs = np.mgrid[0:GY, 0:GX]*C
ok = (frac > 0.04) & (frac < 0.30) & (np.hypot(xs-L['G'][0], ys-L['G'][1]) > 90) & ~np.vectorize(hidden)(xs, ys) & (xs > 40) & (xs < 1688) & (ys > 40) & (ys < 716)
for p in L['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0]+40
for c in L.get('clouds', []): ok &= np.hypot(xs-c['p'][0], ys-c['p'][1]) > c['r']+20
for w in L['worm']: ok &= np.hypot(xs-w['p'][0], ys-w['p'][1]) > 70
cand = sorted([(round(float(frac[gy, gx]), 3), int(gx*C), int(gy*C)) for gy, gx in zip(*np.nonzero(ok))], key=lambda t: -t[0])
print(len(cand)); print(cand[::max(1, len(cand)//40)][:40])
