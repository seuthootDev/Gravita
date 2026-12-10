# T96n 요정 자리 흔들기: P를 격자로 옮기며 모으는 점(흘러가는 길 피함) 점수 + X2 후보 몇 곳의 흘러가는 줄 나쁨 최소. 사용: T96N_TURN=40 python t96n_pv.py
import sys, time, numpy as np, t96n as K, t96n_r as Rr, t96n_r2 as R2
E, P0, fan, Sn = (1786, 236), (1917, 164), 214.0, (1531, 496); Rr.DRIFT[0] = True
R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 300, replace=False)]; D = K.drift_rows(); t0 = time.time()
X2s = [(x, y) for x in range(1500, 1800, 50) for y in (60, 100, 140)] + [(x, y) for x in (1300, 1350, 1400) for y in (400, 480, 560)]
for dx in (-20, 0, 20):
    for dy in (0, 20, 40, 60):
        P = (P0[0]+dx, P0[1]+dy); s, c2 = Rr.score(E, P, fan, Sn, sub, R2.RC); arr = Rr.ARR[0]
        if c2 is None: continue
        best = (99, None)
        for X2 in X2s:
            if not R2.x2ok(X2, E, P, Sn, c2): continue
            l = R2.build(E, P, fan, Sn, X2, c2, arr); q = K.run(l, D, maxf=4000); b = int(((q['res'] == 1) | (q['res'] == 0)).sum())
            if b < best[0]: best = (b, X2, l['G'])
        print('P', P, 'score %.3f' % s, 'c2', c2, 'arr %.0f' % arr, 'min bad', best, '%.0fs' % (time.time()-t0), flush=True)
