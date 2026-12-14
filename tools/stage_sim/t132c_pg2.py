# T132c 행성 M·Goal 탐색(앞 구간도 행성 M 넣고 매번 다시): 좋은 조작 수 − 3×방치(출구 뒤 무추진) WIN
import numpy as np, sim33, t132c_lay as T, t132c_ch as C, sys, time
rng = np.random.default_rng(int(sys.argv[1])); its = int(sys.argv[2])
c0 = [float(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else None   # 주변 탐색: PMx PMy Gx Gy
N2 = np.arange(0, 61, 3); best = []; t0 = time.time()
for it in range(its):
    if c0: PM = (c0[0]+rng.normal(0, 40), c0[1]+rng.normal(0, 40)); Gp = (c0[2]+rng.normal(0, 40), c0[3]+rng.normal(0, 40))
    else: PM = (rng.uniform(1080, 1400), rng.uniform(300, 700)); Gp = (rng.uniform(980, 1410), rng.uniform(40, 716))
    if np.hypot(PM[0]-Gp[0], PM[1]-Gp[1]) < 120 or np.hypot(PM[0]-T.X[0], PM[1]-T.X[1]) < 100 or np.hypot(Gp[0]-T.X[0], Gp[1]-T.X[1]) < 150: continue
    l = T.lay(fuel=2.0, sun=dict(T.SUN, period=0), pm=dict(p=PM, cls=1), G=Gp)
    P, wf, _ = C.first(l, maxf=700)
    k = np.where(wf >= 0)[0]
    if not len(k): continue
    Q = np.array([(i, n2) for i in k for n2 in N2]); p = P[Q[:, 0]]; w0 = wf[Q[:, 0]]
    r = sim33.run(l, 0*p[:, 0], p[:, 0], A2=p[:, 1], B2=p[:, 1]+p[:, 2], A3=w0+6, B3=w0+6+Q[:, 1], maxf=1500)
    W = ((r['res'] == 1) & (r['warped'] == 1)).reshape(len(k), len(N2))
    pre = int(((r['res'] == 1) & (r['warped'] == 0)).sum())
    idle = W[:, 0]; full = W[:, -1]; good = 0
    for row in W[~idle & ~full]:
        if row.any():
            nn = N2[row]
            if nn.min() >= 6 and 6 <= nn.max() - nn.min() <= 18: good += 1
    best.append((good - 3*int(idle.sum()) - int(full.sum()) - pre, good, int(idle.sum()), int(full.sum()), pre, len(k), np.round(PM).tolist(), np.round(Gp).tolist()))
best.sort(key=lambda b: -b[0])
print('time', round(time.time()-t0))
for b in best[:6]: print(b)
