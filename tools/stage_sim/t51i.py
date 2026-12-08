# T51 해법 확인: 기본·별 해법(출발 뒤 A1, N1, 출구 뒤 d, N2)과 끔 결과, 별 창(A1마다 별 WIN의 d 폭). 사용: python t51i.py
import numpy as np, t51c
t51c.setup('J3c', star=(1598, 270)); LF = t51c.LF; F = t51c.F
def plan(a, n, d, m):
    w = t51c.warpf(np.array([LF+a]), np.array([LF+a+n]))[0][0]; return [LF+a, LF+a+n, w+d, w+d+m], w
for name, p in (('base', (60, 34, 40, 20)), ('star', (60, 34, 124, F-34))):
    T, w = plan(*p)
    print(name, p, 'T', T, 'warp', w, 'lag0', t51c.one(T), 'lag1', t51c.one(T, lag=1))
    for k, l, kw in t51c.OFF: print('   ', k, t51c.one(T, l, **kw)[:2])
    print('    first only', t51c.one(T[:2]+[0, 0])[:2], ' all at once', t51c.one([T[0], T[0]+F, 0, 0])[:2])
rows, W, got, used, fr, _ = t51c.table(step=6, nstep=3, dmax=260); G = W & got
print('WIN', W.sum(), 'star', G.sum(), 'low', (W & (used < 0.7)).sum(), 'flight max %.1f' % ((fr[W].max()-LF)/60))
for a in (0, 30, 60, 90, 120):
    for n in (31, 34, 37, 40):
        m = (rows[:, 4] == a) & (rows[:, 5] == n)
        print('A1 %3d N1 %d  base d %s  star d %s' % (a, n, rows[W & m, 6].min() if (W & m).any() else '-', sorted(set(rows[G & m, 6].tolist()))))
