# T156d 셋째 바퀴: 둘째 바퀴 앞선 후보(p_r2[0])에 펄서 on/off·phase만 바꿔 본 맵 1 코어 띠·본 맵 2 수를 잼
import sys, json, copy, numpy as np, t156d_g as g
o, l0, S = json.load(open('t156d_p_r2.json'))[0]
cnt = lambda l_, m, c=1: int((g.grid(l_, m)[3] == c).sum())
for on in [float(x) for x in sys.argv[1].split(',')]:
    for ph in [float(x) for x in sys.argv[2].split(',')]:
        l = copy.deepcopy(l0); pu = l['pulsar'][0]; pu['on'] = pu['off'] = on; pu['phase'] = round(ph, 3)
        Ls, a, n, R1 = g.grid(l, 1); c = R1 == 17; i, j = np.where(c)
        if len(i) == 0: print(on, ph, 'core 0', flush=True); continue
        V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1)
        bb = max((min(b), b) for v in V[np.random.default_rng(1).permutation(len(V))[:25]] for b in [g.bands(l, v.tolist(), 1, 17)])
        print(on, ph, 'core', int(c.sum()), 'Lc', round(float(c.any(1).mean()), 3), 'band1', bb, '| ans', cnt(l, 2), 'noans', cnt(l, 0), 'origC', cnt(g.worig(l), 2), 'idle', g.idle(l, 2), 'b2', g.bands(l, S), flush=True)
