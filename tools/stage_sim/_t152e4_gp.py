# T152e 4바퀴: 중력건 period 바꿈 + 중력건·극저온 위상 2D 훑기(연사 끔 = 기본 창). argv: json i M step gunper
import sys, json, copy, time, numpy as np, t152e_g as g
P = json.load(open(sys.argv[1])); o, l, S = P[int(sys.argv[2])]; M = int(sys.argv[3]); step = int(sys.argv[4]); gp = int(sys.argv[5]); t0 = time.time()
r = np.random.default_rng(3); t = int(round(l['fuel']*60)); n1 = r.integers(2, t + 1, M)
X = [np.arange(0, 720, 4), r.integers(0, 151, M), n1, r.integers(0, 221, M), np.maximum(0, (r.random(M)*(t - n1 + 1)).astype(int))]
l = g.off(l, ('turret', 0)); l['turret'][1]['period'] = gp; R = []
for a in range(0, gp, step):
    for b in range(0, 240, step):
        l2 = copy.deepcopy(l); l2['turret'][1]['phase'] = round(a/60, 4); l2['turret'][2]['phase'] = round(b/60, 4)
        w = g.res(l2, X) == 1; R.append((round(float(w.any(1).mean()), 3), int(w.sum()), a, b))
R.sort(reverse=True); print(R[:12]); print('secs', round(time.time() - t0))
