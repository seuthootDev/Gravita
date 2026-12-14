# T132c 마지막 구간: 웜홀 출구에서 새로 출발(가족 대표 속도) → 행성 M + Goal + 둘째 밀기 N2 칸 지도
import numpy as np, sim33, sys
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
FAM = [(-182, -267, 0.92), (-159, -284, 0.83), (-170, -251, 0.81), (-152, -237, 0.72), (-140, -283, 0.74), (-126, -258, 0.65)]  # n0 20 다발(a 222~234)
C2 = np.arange(0, 61, 6); N2 = np.arange(0, 61, 2)
CN = np.array([(c, n) for c in C2 for n in N2])
def band(X, PM, Gp, v):
    l = dict(ship=X, v0=v, wb=(0, 0, 1440, 756), fuel=1.0, margin=0, vmax=600., planets=[dict(p=PM, cls=1)], G=Gp)
    r = sim33.run(l, CN[:, 0], CN[:, 0]+CN[:, 1], maxf=600)
    return r['res'] == 1, r
out = []
for it in range(int(sys.argv[2]) if len(sys.argv) > 2 else 300):
    X = (rng.uniform(1150, 1400), rng.uniform(380, 720))
    PM = (rng.uniform(900, 1380), rng.uniform(80, 500)); Gp = (rng.uniform(900, 1400), rng.uniform(60, 400))
    if np.hypot(PM[0]-820, PM[1]-380) < 360 or np.hypot(Gp[0]-PM[0], Gp[1]-PM[1]) < 120 or np.hypot(X[0]-820, X[1]-380) < 360: continue
    sc = 0; info = []
    for vx, vy, fe in FAM:
        w, r = band(X, PM, Gp, (vx, vy))
        if not w.any(): info.append(None); continue
        W = w.reshape(len(C2), len(N2))
        idle = W[:, 0].any()
        lo = [N2[row].min() for row in W if row.any()]; hi = [N2[row].max() for row in W if row.any()]
        full = W[:, -1].any()
        need = fe*60
        good = (not idle) and (not full)
        sc += good; info.append((min(lo), max(hi), int(W.sum()), round(need)))
    if sc: out.append((sc, np.round(X), np.round(PM), np.round(Gp), info))
out.sort(key=lambda o: -o[0])
for o in out[:6]: print(o)
