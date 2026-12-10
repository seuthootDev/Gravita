# T96n 무작위 탐색 2: 전체 배치 점수(t96n_r2.full_score). 요정·태양 y ≤ YMAX(바닥으로 흘러가는 퍼즐 길을 안 당기게). 사용: python t96n_rs2.py <seed> <sec> [YMAX]
import sys, time, numpy as np, t96n as K, t96n_s as T, t96n_r2 as R2
seed, sec = int(sys.argv[1]), float(sys.argv[2]); YM = float(sys.argv[3]) if len(sys.argv) > 3 else 340
R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 150, replace=False)]
rng = np.random.default_rng(seed); t0 = time.time(); res = []; n = 0
while time.time() - t0 < sec:
    E, P, fan, Sn = T.rnd(rng, 2000, 648)
    if P[1] > YM or Sn[1] > YM or not T.geom_ok(E, P, Sn, 2000, 648): continue
    X2 = (rng.uniform(1450, 1960), rng.uniform(60, 588)); n += 1
    s, inf, _ = R2.full_score(E, P, fan, Sn, X2, sub)
    if inf: res.append((s, E, P, fan, Sn, X2, inf))
res.sort(key=lambda t: -t[0])
for s, E, P, fan, Sn, X2, inf in res[:6]: print('%.3f "%.0f,%.0f:%.0f,%.0f:%.0f:%.0f,%.0f" %.0f,%.0f' % (s, *E, *P, fan, *Sn, *X2), inf)
print('tried', n, len(res))
