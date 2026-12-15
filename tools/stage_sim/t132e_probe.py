# 진입 원 후보 자리 훑기: 진짜 2밀기 WIN(같은 a1·n1 한 번 밀기는 실패) · 그중 정거장 없이도 WIN
import numpy as np, t132e_s as Q, sys, time, os, json
xs = [int(v) for v in sys.argv[1].split(',')]; ys = [int(v) for v in sys.argv[2].split(',')]
A1 = range(100, 260, 6); N1 = range(4, 34, 2); A2 = range(10, 300, 8); N2 = range(4, 30, 3)
t = time.time()
for x in xs:
    for y in ys:
        lay = Q.play(); lay['G'] = (x, y); lay['GR'] = 50.0
        r = Q.grid([60], A1, N1, A2, N2, lay=lay)[0]
        r1 = Q.grid([60], A1, N1, [0], [0], lay=lay, two=False)[0]
        w1 = {(a, n) for a, n, rr in zip(r1[1], r1[2], r1[5]['res']) if rr == 1}
        true2 = np.array([rr == 1 and (a, n) not in w1 for a, n, rr in zip(r[1], r[2], r[5]['res'])])
        lc = dict(lay); lc.pop('charger'); rc = Q.grid([60], A1, N1, A2, N2, lay=lc)[0][5]
        nc = (true2 & (rc['res'] == 1)).sum()
        if true2.sum() < 30: continue
        k = np.where(true2)[0]
        print(x, y, 'T2', true2.sum(), 'W1', len(w1), 'noCH', nc, 'a1', np.unique(r[1][k]), 'heat', r[5]['peak_heat'][k].max().round(2), flush=True)
print(time.time() - t)
