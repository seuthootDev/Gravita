# T132c 마지막 구간 Goal 칸 지도: 출구 X·속도 v·행성 M 자리마다 (c, n) 궤적이 지나는 칸 → 상·하한 있는 n 띠
import numpy as np, sim33, sys
C2 = np.arange(0, 49, 6); N2 = np.arange(0, 61, 2)
CN = np.array([(c, n) for c in C2 for n in N2])
def cellmap(X, v, PM, fuel=1.0, extra=None):
    l = dict(ship=X, v0=v, wb=(0, 0, 1440, 756), fuel=fuel, margin=0, vmax=600., planets=[dict(p=PM, cls=1), dict(p=(300, 420), cls=1, ab='sprite', fan=-90)], sun=[dict(p=(820, 380), period=0, on=1.2)])
    if extra: l.update(extra)
    r = sim33.run(l, CN[:, 0], CN[:, 0]+CN[:, 1], maxf=420, trace=True); tr = r['tr']
    Xs = np.array([t[0] for t in tr]); Ys = np.array([t[1] for t in tr])
    cells = {}
    for k in range(len(CN)):
        end = min(r['fr'][k], len(tr)) if r['res'][k] else len(tr)
        seen = set(zip((Xs[:end, k]//30).astype(int).tolist(), (Ys[:end, k]//30).astype(int).tolist()))
        for c in seen: cells.setdefault(c, set()).add(k)
    return cells
def score(ks, need):
    W = np.zeros((len(C2), len(N2)), bool)
    for k in ks: W[k//len(N2), k % len(N2)] = True
    if W[:, 0].any() or W[:, -1].any(): return None
    rows = [np.where(row)[0] for row in W if row.any()]
    if len(rows) < 3: return None
    lo = min(N2[r].min() for r in rows); wd = min(N2[r].max()-N2[r].min() for r in rows)
    if wd < 6 or lo < need: return None
    return (len(rows), int(lo), int(wd))
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); need = float(sys.argv[2])
    X = (1350., 600.); v = (-159., -284.)
    res = []
    for it in range(int(sys.argv[3])):
        PM = (rng.uniform(1000, 1420), rng.uniform(60, 560))
        if np.hypot(PM[0]-820, PM[1]-380) < 330 or np.hypot(PM[0]-X[0], PM[1]-X[1]) < 90: continue
        cm = cellmap(X, v, PM)
        for c, ks in cm.items():
            gx, gy = c[0]*30+15, c[1]*30+15
            if np.hypot(gx-PM[0], gy-PM[1]) < 110 or not (40 < gx < 1400 and 40 < gy < 716) or np.hypot(gx-X[0], gy-X[1]) < 200: continue
            s = score(ks, need)
            if s: res.append((s, np.round(PM).tolist(), (gx, gy)))
    res.sort(key=lambda r: (-r[0][0], -r[0][2]))
    for r in res[:10]: print(r)
