# 층 3(웜홀 없음) 출발만 길: 허리케인 있음/없음 차이 칸 -> 입구 후보(허리케인만 가는 칸) 비율
import json, sys, numpy as np, t158c_g as g
l = json.load(open(sys.argv[1]))[0]; L = np.arange(0, 3600, 4)
q = g.go(l, [L, 0, 0], 3, 900, elB=None, trace=True); q0 = g.go(l, [L, 0, 0], 3, 900, elA=None, elB=None, trace=True)
ch = (q['res'] != q0['res']) | (np.abs(q['fr'] - q0['fr']) > 3); print('changed L', round(float(ch.mean()), 3))
D = g.dens_(q); B = g.dil(g.dens_(q0) > 0, 1) > 0
c = sorted([(float(D[a, b]), ((a + .5)*40, (b + .5)*40)) for a in range(D.shape[0]) for b in range(D.shape[1]) if not B[a, b] and D[a, b] > .02], key=lambda z: -z[0])
print('HU-only cells', len(c), c[:12])
import collections
print('changed res HU', collections.Counter(q['res'][ch].tolist()), 'noHU', collections.Counter(q0['res'][ch].tolist()))
B0 = g.dens_(q0) > 0; c0 = sorted([(float(D[a, b]), ((a + .5)*40, (b + .5)*40)) for a in range(D.shape[0]) for b in range(D.shape[1]) if not B0[a, b] and D[a, b] > .005], key=lambda z: -z[0])
print('HU-only no-dil', len(c0), c0[:10])
