# T132c 태양 뒤 다발이 모이는 칸(웜홀 입구 후보)
import numpy as np, sim33, sys, t132c_sun as U
S = (float(sys.argv[1]), float(sys.argv[2]))
r = sim33.run(U.base(S), 0*U.G[:, 0], U.G[:, 0], A2=U.G[:, 1], B2=U.G[:, 1]+U.G[:, 2], maxf=1100, trace=True)
tr = r['tr']; X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])
d = np.hypot(X-S[0], Y-S[1]); dmin = d.min(0); im = d.argmin(0)
ok = np.where((dmin > 108) & (dmin < 148))[0]
cnt = {}
for k in ok:
    end = r['fr'][k] if r['res'][k] else len(tr)
    cells = set()
    for f in range(im[k]+20, min(end, len(tr))):
        cx, cy = int(X[f, k]//40), int(Y[f, k]//40)
        if 0 <= cx < 36 and 0 <= cy < 19 and np.hypot(X[f,k]-S[0], Y[f,k]-S[1]) > 200 and np.hypot(X[f,k]-300, Y[f,k]-420) > 260: cells.add((cx, cy))
    for c in cells: cnt.setdefault(c, []).append(k)
top = sorted(cnt.items(), key=lambda kv: -len(kv[1]))[:10]
for (cx, cy), ks in top:
    g = U.G[ks]
    print((cx*40+20, cy*40+20), len(ks), 'n0', sorted(set(g[:, 0].tolist())), 'a', g[:, 1].min(), g[:, 1].max(), 'n1', g[:, 2].min(), g[:, 2].max())
