import sys, math, numpy as np
from _t156e_in import run
for v in map(float, sys.argv[1].split(',')):
    for r in np.arange(*map(float, sys.argv[2].split(','))):
        for tilt in map(float, sys.argv[3].split(',')):
            res, fr, w, dmin, k, X = run(v, r, tilt, T=900)
            d = np.hypot(X[:, 0], X[:, 1]); th = np.degrees(np.unwrap(np.arctan2(X[:, 1], X[:, 0])) - math.atan2(X[0,1], X[0,0]))
            sp = np.hypot(X[:, 2], X[:, 3])
            # 각 반 바퀴 구간의 최소·최대 반지름
            seg = [(int(a), round(float(d[(th>=a)&(th<a+180)].min())) if ((th>=a)&(th<a+180)).any() else None, round(float(d[(th>=a)&(th<a+180)].max())) if ((th>=a)&(th<a+180)).any() else None) for a in range(0, 900, 180)]
            # 반사판 후보: 감은 각 480~600 자리 중 앞 길(60f 전까지)과 가장 먼 곳
            best = None
            for j in np.where((th >= 470) & (th <= 610))[0]:
                if j < 80: continue
                m = float(np.hypot(*(X[:j-60, :2] - X[j, :2]).T).min())
                if best is None or m > best[1]: best = (int(j), round(m), round(float(th[j])), round(float(d[j])), round(float(sp[j])))
            print(v, r, tilt, 'res', res, fr, 'segs', seg, 'refl', best)
