# T53 별 자리: N1 표의 WIN 줄 궤적을 12px 칸(2칸 팽창 ≈ 별 닿음 34)으로 그려 칸마다 별 WIN 수. 기본 해법이 안 지나고, WIN의 5~15%, 좋은 A1 수가 많은 칸.
#  사용: python t52star.py <배치> "<기본 해법 a,b,c,d>"
import sys, numpy as np, sim12 as S, t53c
from t50s import ras, C, GX, GY, disc
from scipy.ndimage import binary_dilation
from t50r import hidden
t53c.setup(sys.argv[1]); LAY = t53c.LAY; LF = t53c.LF
rows, W, got, used, fr, _, res = t53c.table()
Rw = rows[W]; print('WIN', len(Rw))
lay0 = dict(LAY, G=None)
H = np.zeros((GY, GX, len(Rw)), bool)
for s in range(0, len(Rw), 3000):
    r = Rw[s:s+3000]; o = S.run(LAY, r[:, 0]-LF, r[:, 1]-LF, A2=r[:, 2]-LF, B2=r[:, 3]-LF, maxf=1800, trace=True)  # Goal에서 멈춤, 출발 0 기준
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); end = np.where(o['fr'] > 0, o['fr']-1, len(X))
    al = np.arange(len(X))[:, None] < end[None, :]; gx = np.round(X/C).astype(int); gy = np.round(Y/C).astype(int)
    m = al & (gx >= 0) & (gx < GX) & (gy >= 0) & (gy < GY); fi, si = np.nonzero(m); h = np.zeros((GY, GX, len(r)), bool); h[gy[fi, si], gx[fi, si], si] = True
    H[:, :, s:s+3000] = binary_dilation(h, structure=disc(2)[:, :, None])
base = [int(v) for v in sys.argv[2].split(',')]
hb = ras(LAY, np.array([base[0]-LF]), np.array([base[1]-LF]), np.array([base[2]-LF]), np.array([base[3]-LF]), 3)[:, :, 0]
ys, xs = np.mgrid[0:GY, 0:GX]*C
frac = H.mean(2); nA = np.zeros((GY, GX), int)
for a in np.unique(Rw[:, 4]): nA += H[:, :, Rw[:, 4] == a].any(2)
G = LAY['G']; ok = (frac >= 0.04) & (frac <= 0.15) & ~hb & ~np.vectorize(hidden)(xs, ys) & (xs > 60) & (xs < 1668) & (ys > 60) & (ys < 696)
ok &= np.hypot(xs-G[0], ys-G[1]) > 80
for p in LAY['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0]+40
out = sorted([(int(nA[y, x]), round(float(frac[y, x])*100, 1), int(x*C), int(y*C)) for y, x in zip(*np.nonzero(ok))], reverse=True)
for o in out[:15]: print(o)
