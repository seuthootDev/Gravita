# T132c 웜홀 입구 자리별 떠나기 길이 n1 폭(L 414·n0 26·n2 20 고정, a 236~284)
import numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, sys
rng = np.random.default_rng(1); L = 414
A = np.repeat(np.arange(236, 285, 2), 31); N = np.tile(np.arange(14, 45), 25)
def ev(E, R=22.0):
    T.E = E
    lb = T.lay(fuel=5.0, sun=dict(T.SUN, period=0), tanker=None, seal=None); lb['worm'][0]['r'] = R
    r = sim33.run(lb, 0*A, 26+0*A, A2=A, B2=A+N, maxf=750, trace=True); tr = r['tr']
    Xs = np.array([t[0] for t in tr]); Ys = np.array([t[1] for t in tr]); h = np.hypot(Xs-T.X[0], Ys-T.X[1]) < 3
    W = np.where(h.any(0), h.argmax(0), -1); ok = W >= 0
    if not ok.any(): return 0, 0
    l = T.lay(fuel=Lc.F); l['worm'][0]['r'] = R
    rr = sim33.run(l, L+0*A[ok], L+26+0*A[ok], A2=L+A[ok], B2=L+A[ok]+N[ok], A3=L+W[ok]+5, B3=L+W[ok]+25, L=L, maxf=L+1500)
    w = np.zeros(len(A), bool); w[np.where(ok)[0][rr['res'] == 1]] = True
    best = 0
    for a in np.unique(A):
        m = w[A == a]; run = 0
        for v in m: run = run+1 if v else 0; best = max(best, run)
    return int(w.sum()), best
print('cur', ev((700.0, 90.0)))
res = []
for it in range(int(sys.argv[1])):
    E = (700+rng.normal(0, 70), max(40, 90+rng.normal(0, 60))); R = float(rng.choice([22.0, 30.0]))
    res.append((ev(E, R), np.round(E).tolist(), R))
res.sort(key=lambda r: (-r[0][1], -r[0][0])); print(res[:8])
