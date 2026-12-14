# 반사판 + 길 입구 칸 탐색: 반사 뒤 입구(38px)에 닿는 (A,N) 집합. 방치 제외, N 띠.
import sys, json, time, numpy as np, sim33
from t132a_h import lay
P = {"sy":388.0,"vx":148.92,"vy":13.83,"fire":[686.0,281.66],"ice":[716.7,468.7],"fc":1,"ic":0}
A = np.arange(0, 120, 3); N = np.arange(0, 40, 1)
PA = np.repeat(A, len(N)); PN = np.tile(N, len(A))
def gates(l):
    r = sim33.run(l, PA, PA + PN, maxf=700, trace=True)
    T = len(r['tr']); X = np.array([r['tr'][t][0] for t in range(T)]); Y = np.array([r['tr'][t][1] for t in range(T)])
    return r, X, Y
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); best = []
CXs = np.arange(700, 1420, 20); CYs = np.arange(20, 740, 20)
while time.time() - t0 < float(sys.argv[2]):
    l = lay(**P)
    rp = (float(rng.uniform(900, 1150)), float(rng.uniform(40, 300))); ang = float(rng.uniform(0, np.pi)); ln = float(rng.uniform(90, 140))
    l['refl'] = [dict(p=rp, ang=ang, len=ln)]
    r, X, Y = gates(l)
    bf = r['bounce_f']
    hit = np.zeros((len(PA), len(CXs), len(CYs)), bool)
    for e in range(len(PA)):
        if bf[e] < 0: continue
        k0 = bf[e] - 0  # trace starts at frame 0 (L=0)
        xs = X[k0::2, e]; ys = Y[k0::2, e]
        d = np.hypot(xs[:, None, None] - CXs[None, :, None], ys[:, None, None] - CYs[None, None, :])
        hit[e] = (d < 38).any(0)
    for ix in range(len(CXs)):
        for iy in range(len(CYs)):
            w = hit[:, ix, iy]
            if w.sum() < 30 or w[PN == 0].any(): continue
            if np.hypot(CXs[ix] - rp[0], CYs[iy] - rp[1]) < 120: continue
            if min(np.hypot(CXs[ix] - 686, CYs[iy] - 281.7), np.hypot(CXs[ix] - 716.7, CYs[iy] - 468.7)) < 180: continue
            ns = PN[w]; nb = np.bincount(ns, minlength=40)
            cover = (nb >= 0.5 * len(A)).sum()
            if cover < 3: continue
            if ns.max() >= 30: continue
            best.append((int(w.sum()), int(cover), int(ns.min()), int(ns.max()), rp, round(ang, 3), round(ln), int(CXs[ix]), int(CYs[iy])))
best.sort(key=lambda t: -t[1]*1000 - t[0])
for b in best[:15]: print(b)
