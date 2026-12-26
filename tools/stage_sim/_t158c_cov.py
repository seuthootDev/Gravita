# 층 3 입구 반경별 최대 L 덮음(허리케인 있음 밀기 1 다발, 허리케인 없는 다발 칸 밖) + 블랙홀 B 자리 덮음
import json, numpy as np, t158c_g as g, t158c_g3b as b
l = json.load(open('t158c_l12_r2_fix0.json'))[0]; l['fu'][2] = round(l['fu'][1] + .35, 2); t = g.tk(l, 3)
r = np.random.default_rng(7); n = 8000; P = np.c_[r.integers(0, 3600, n), r.integers(0, 211, n), r.integers(3, t - 5, n)]; z = np.zeros(n, int)
X = b.bundle(l, 3000, t); z3 = np.zeros(3000, int); NoHU = g.dil(g.dens_(b.go5(l, *X, z3, z3, elA=None, elB=None, maxf=900, trace=True)) > 0, 1) > 0
q = b.go5(l, P[:, 0], P[:, 1], P[:, 2], z, z, elB=None, maxf=900, trace=True); tr = q['tr']; nf = len(tr)
xs = np.array([tr[f][0] for f in range(nf)]); ys = np.array([tr[f][1] for f in range(nf)]); alive = np.array([(q['res'] == 0) | (q['fr'] > f) for f in range(nf)])
Lb = P[:, 0]//8
for R in (40, 60, 80):
    best = (0, None)
    for cx in range(100, 1500, 20):
        for cy in range(100, 800, 20):
            if NoHU[cx//40, cy//40] or any(g.dist((cx, cy), p['p']) < 140 for p in l['planets']): continue
            hit = (alive & (np.hypot(xs - cx, ys - cy) < R))[60:].any(0); c = len(set(Lb[hit].tolist()))
            if c > best[0]: best = (c, (cx, cy))
    print('R', R, 'best L buckets', best[0], 'of 450 =', round(best[0]/450, 3), best[1], flush=True)
print('HB', l['HB'])
