# T152e 4바퀴: 연사 위상(·자리) 훑기 — 넓은 표본에서 창(연사 켬)·연사 끄면 새로 이김·끈 창
import sys, json, copy, time, numpy as np, t152e_g as g
P = json.load(open(sys.argv[1])); o, l, S = P[int(sys.argv[2])]; M = int(sys.argv[3]); step = int(sys.argv[4]); t0 = time.time()
r = np.random.default_rng(3); t = int(round(l['fuel']*60)); n1 = r.integers(2, t + 1, M)
X = [np.arange(0, 720, 4), r.integers(0, 151, M), n1, r.integers(0, 221, M), np.maximum(0, (r.random(M)*(t - n1 + 1)).astype(int))]
off = g.res(g.off(l, ('turret', 0)), X) == 1; print('off win', round(float(off.any(1).mean()), 3), 'n', int(off.sum()))
la = l['turret'][0]; ph0 = la['phase']
for d in range(0, 240, step):
    l2 = copy.deepcopy(l); l2['turret'][0]['phase'] = round((ph0 + d/60) % 4, 4); w = g.res(l2, X) == 1
    if not w.any(): continue
    print(d, 'win', round(float(w.any(1).mean()), 3), 'n', int(w.sum()), 'new_off', round(float((off & ~w).sum()/w.sum()), 2), flush=True)
print('secs', round(time.time() - t0))
