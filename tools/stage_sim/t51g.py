# T51 구름 자리: J3(연료 1.0) WIN 줄의 첫 추진 시작·끝 위치가 구름 안인 비율(구름 중심 후보별). 사용: FUEL=1.0 python t51g.py J3
import os, sys, numpy as np, sim12 as S, t51c
t51c.setup(sys.argv[1], fuel=float(os.environ.get('FUEL', 1.0))); L = t51c.LAY; LF = t51c.LF
rows, W, got, used, fr, _ = t51c.table()
R = rows[W]; A = R[:, 4]; N = R[:, 5]
o = S.run(L, LF+A, LF+A+N, L=LF, maxf=LF+260, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); i = np.arange(len(A))
sx, sy, ex, ey = X[A, i], Y[A, i], X[A+N, i], Y[A+N, i]
print('start x %d..%d  end x %d..%d  end y %d..%d' % (sx.min(), sx.max(), ex.min(), ex.max(), ey.min(), ey.max()))
for cx in range(380, 560, 30):
    for cy in (400, 420, 440):
        for r in (140, 150, 170):
            if np.hypot(cx-203, cy-431) < r+40: continue
            ein = np.hypot(ex-cx, ey-cy) < r; sin_ = np.hypot(sx-cx, sy-cy) < r
            pb = min(np.hypot(cx-p['p'][0], cy-p['p'][1]) - S.PLANET[p['cls']][0] for p in L['planets'])
            print(cx, cy, r, 'end in %.2f  start or end in %.2f  planet gap %d' % (ein.mean(), (ein | sin_).mean(), pb - r))
