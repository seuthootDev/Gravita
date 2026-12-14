# T132c 행성 M·Goal 자리 탐색(전체 사슬, 앞 구간 재사용): 이긴 조작마다 n2 띠가 하한 > 0, 상한 < 꾹
import numpy as np, sim33, t132c_lay as T, t132c_ch as C, sys, time
rng = np.random.default_rng(int(sys.argv[1])); its = int(sys.argv[2])
T.X = (float(sys.argv[3]), float(sys.argv[4]))
if len(sys.argv) > 6: T.E = (float(sys.argv[5]), float(sys.argv[6]))
l0 = T.lay(fuel=2.0, sun=dict(T.SUN, period=0), pm=False)
P, wf, _ = C.first(l0)
k = np.where(wf >= 0)[0]
N2 = np.arange(0, 61, 3)
Q = np.array([(i, n2) for i in k for n2 in N2]); p = P[Q[:, 0]]; w0 = wf[Q[:, 0]]
best = []
t0 = time.time()
for it in range(its):
    PM = (rng.uniform(1080, 1400), rng.uniform(60, 700)); Gp = (rng.uniform(1080, 1410), rng.uniform(40, 716))
    if np.hypot(PM[0]-Gp[0], PM[1]-Gp[1]) < 120 or np.hypot(PM[0]-T.X[0], PM[1]-T.X[1]) < 100 or np.hypot(Gp[0]-T.X[0], Gp[1]-T.X[1]) < 150: continue
    l = T.lay(fuel=2.0, sun=dict(T.SUN, period=0), pm=dict(p=PM, cls=1), G=Gp)
    r = sim33.run(l, 0*p[:, 0], p[:, 0], A2=p[:, 1], B2=p[:, 1]+p[:, 2], A3=w0+6, B3=w0+6+Q[:, 1], maxf=1500)
    W = ((r['res'] == 1) & (r['warped'] == 1)).reshape(len(k), len(N2))
    idle = W[:, 0]; full = W[:, -1]
    good = 0; bad = int(idle.sum())
    for row in W[~idle & ~full]:
        if row.any():
            nn = N2[row]; 
            if nn.min() >= 6 and nn.max() - nn.min() >= 6: good += 1
    best.append((good - 2*bad - int(full.sum()), good, bad, int(full.sum()), np.round(PM).tolist(), np.round(Gp).tolist()))
best.sort(key=lambda b: -b[0])
print('time', round(time.time()-t0), 'ctrl', len(k))
for b in best[:8]: print(b)
