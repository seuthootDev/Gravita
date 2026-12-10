import sys, numpy as np, t96n as K, t96n_s as T, t96n_r as Rr
c = sys.argv[1]; p = c.split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 300, replace=False)]
for v in sys.argv[2].split(','):
    T.VMAX[0] = float(v) if v != '0' else None
    print(v, Rr.score(E, P, fan, Sn, sub))
