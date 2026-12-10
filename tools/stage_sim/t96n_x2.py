# T96n 둘째 출구 X2 고르기: 격자 X2마다 전체 배치(t96n_r2.build) → 흘러가는 퍼즐 줄 나쁨 0인 것 중 Goal 비율(표본) 상위 → 전체·퍼즐 검사.
#  사용: T96N_TURN=40 python t96n_x2.py "E:P:fan:Sn"
import sys, time, numpy as np, t96n as K, t96n_r as Rr, t96n_r2 as R2, t96n_chk as Ch
p = sys.argv[1].split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 300, replace=False)]
Rr.DRIFT[0] = True; s, c2 = Rr.score(E, P, fan, Sn, sub, R2.RC); arr = Rr.ARR[0]; print('collector', c2, '%.3f' % s, 'arrive %.0f' % arr)
D = K.drift_rows(); out = []
for X in range(1290, 1961, 30):
    for Y in range(60, 600, 30):
        if not R2.x2ok((X, Y), E, P, Sn, c2): continue
        l = R2.build(E, P, fan, Sn, (X, Y), c2, arr); G = l['G']
        if not (40 <= G[0] <= 1960 and 40 <= G[1] <= 608): continue
        q = K.run(l, D, maxf=4000); bad = int(((q['res'] == 1) | (q['res'] == 0)).sum())
        if bad: continue
        g = (K.run(l, sub, maxf=4000)['res'] == 1).mean(); out.append((g, (X, Y), G))
out.sort(key=lambda t: -t[0]); print('ok X2', len(out), [(round(g, 3), x, G) for g, x, G in out[:8]])
for g, X2, G in out[:3]:
    l = R2.build(E, P, fan, Sn, X2, c2, arr); gr, sw, sn, c, q, CC, r0_, w_ = Ch.goal_rate(l); win = q['res'] == 1
    print('X2', X2, 'G', G, 'goal %.4f star %d/%d' % (gr, sw, sn), c, 'fin fr', np.percentile(q['fr'][win] - r0_['fr'][w_][win], [0, 50, 100]), 'puzzle', Ch.puzzle_check(l), flush=True)
