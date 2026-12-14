import numpy as np, sys, t132c_gc as G
X = np.array([float(sys.argv[2]), float(sys.argv[3])]); v = np.array([-159., -284.]); u = v/np.linalg.norm(v); nl = np.array([u[1], -u[0]])
need = float(sys.argv[1]); res = []
for s in range(150, 451, 50):
    for off in range(-190, -89, 20):
        PM = X + u*s + nl*off
        if not (60 < PM[1] < 700 and 60 < PM[0] < 1400): continue
        cm = G.cellmap(tuple(X), tuple(v), tuple(PM))
        for c, ks in cm.items():
            gx, gy = c[0]*30+15, c[1]*30+15
            if gx < 1080 or np.hypot(gx-PM[0], gy-PM[1]) < 110 or not (40 < gx < 1400 and 40 < gy < 716) or np.hypot(gx-X[0], gy-X[1]) < 200: continue
            sc = G.score(ks, need)
            if sc: res.append((sc, s, off, np.round(PM).tolist(), (gx, gy)))
res.sort(key=lambda r: (-r[0][0], -r[0][2]))
print(len(res))
for r in res[:10]: print(r)
