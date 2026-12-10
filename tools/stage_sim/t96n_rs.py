# T96n 무작위 탐색(모으는 점 점수, 피날레 상한 VMAX). 사용: python t96n_rs.py <seed> <sec> <vmax>
import sys, time, numpy as np, t96n as K, t96n_s as T, t96n_r as Rr
seed, sec, v = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]); T.VMAX[0] = v if v > 0 else None; Rr.DRIFT[0] = True; YM = float(sys.argv[4]) if len(sys.argv) > 4 else 9999
R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 150, replace=False)]
rng = np.random.default_rng(seed); t0 = time.time(); res = []
while time.time() - t0 < sec:
    E, P, fan, Sn = T.rnd(rng, 2000, 648)
    if P[1] > YM or Sn[1] > YM or not T.geom_ok(E, P, Sn, 2000, 648): continue
    s, g = Rr.score(E, P, fan, Sn, sub); res.append((s, E, P, fan, Sn, g))
res.sort(key=lambda t: -t[0])
for s, E, P, fan, Sn, g in res[:6]: print('%.3f "%.0f,%.0f:%.0f,%.0f:%.0f:%.0f,%.0f"' % (s, *E, *P, fan, *Sn), g)
print('tried', len(res))
