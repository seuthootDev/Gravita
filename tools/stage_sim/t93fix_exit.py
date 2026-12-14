# INBOX 93 바늘: 입구 E의 도착 속도 다발로 출구 X·행성 M·Goal 탐색 — (n0,a)별 이기는 연속 n1(둘째 밀기 n2 자유) 최장
import numpy as np, sim33, t132c_lay as T, sys, time
def fam(E, n0s=(22, 26, 30), As=range(200, 300, 3), N1=range(4, 45)):
    N1 = np.array(N1); P = np.array([(n0, a, n1) for n0 in n0s for a in As for n1 in N1])
    lb = T.lay(fuel=0.4, sun=dict(T.SUN, period=0), tanker=None, seal=None, worm=False, G=None, pm=False)
    r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); VX = np.array([t[2] for t in tr]); VY = np.array([t[3] for t in tr])
    alive = np.arange(len(tr))[:, None] < np.where(r['res'] != 0, r['fr'], len(tr))[None, :]
    d = np.hypot(X-T.SUN['p'][0], Y-T.SUN['p'][1]); past = np.maximum.accumulate(d < 150, axis=0)
    h = (np.hypot(X-E[0], Y-E[1]) < 22) & alive
    hf = np.where(h.any(0), h.argmax(0), -1); k = np.where(hf >= 0)[0]
    k = k[past[hf[k], k]]
    return P, len(N1), k, np.c_[VX[hf[k], k], VY[hf[k], k]], hf[k]
C2 = (0, 6, 14); N2 = np.arange(0, 61, 3)
CN = np.array([(c, n) for c in C2 for n in N2])
def chain(Xp, PM, Gp, P, nN1, k, V):
    win = np.zeros(len(P), bool); idle = np.zeros(len(P), bool)
    for j, v in zip(k, V):
        l = dict(ship=Xp, v0=(float(v[0]), float(v[1])), wb=(0, 0, 1440, 756), fuel=2.0, margin=0, vmax=600., planets=[dict(T.SPR), dict(p=PM, cls=1)], sun=[dict(T.SUN, period=0)], G=Gp)
        r = sim33.run(l, CN[:, 0], CN[:, 0]+CN[:, 1], maxf=500)
        w = r['res'] == 1
        idle[j] = w[CN[:, 1] == 0].any(); win[j] = w[CN[:, 1] >= 9].any()
    good = (win & ~idle).reshape(-1, nN1); bad = idle.reshape(-1, nN1).any(1)
    runs = []
    for row in good:
        cur = mx = 0
        for v in row: cur = cur+1 if v else 0; mx = max(mx, cur)
        runs.append(mx)
    runs = np.array(runs)
    return int(((runs >= 6) & ~bad).sum()), int(runs.max()), int(bad.sum())
if __name__ == '__main__':
    import os
    if os.environ.get("SUN"): T.SUN = dict(T.SUN, p=tuple(map(float, os.environ["SUN"].split(","))))
    E = tuple(map(float, sys.argv[1].split(","))); seed = int(sys.argv[2]); its = int(sys.argv[3])
    c0 = [float(v) for v in sys.argv[4:10]] if len(sys.argv) > 9 else None
    rng = np.random.default_rng(seed); t0 = time.time()
    sub = os.environ.get('SUB'); P, nN1, k, V, hf = fam(E, n0s=(26,), As=range(200, 300, 6)) if sub else fam(E)
    sp = np.hypot(V[:, 0], V[:, 1]); ang = np.degrees(np.arctan2(V[:, 1], V[:, 0]))
    print('E', E, 'family', len(k), 'speed', np.round(np.percentile(sp, [10, 50, 90])), 'dir', np.round(np.percentile(ang, [10, 50, 90])))
    out = []
    for it in range(its):
        if c0: Xp, PM, Gp = [(c0[2*q]+rng.normal(0, 30), c0[2*q+1]+rng.normal(0, 30)) for q in range(3)]
        else:
            PM = (rng.uniform(60, 1380), rng.uniform(60, 700)); Gp = (rng.uniform(60, 1380), rng.uniform(60, 700))
            if os.environ.get('NEAR'):
                rr_, th_ = rng.uniform(55, 130), rng.uniform(0, 2*np.pi); Xp = (PM[0]+rr_*np.cos(th_), PM[1]+rr_*np.sin(th_))
            else: Xp = (rng.uniform(60, 1380), rng.uniform(60, 700))
        dd = lambda a, b: np.hypot(a[0]-b[0], a[1]-b[1])
        if dd(Xp, T.SUN['p']) < 240 or dd(PM, T.SUN['p']) < 260 or dd(Gp, T.SUN['p']) < 200 or dd(Xp, T.SPR['p']) < 220 or dd(PM, T.SPR['p']) < 250 or dd(Gp, T.SPR['p']) < 200: continue
        if dd(Xp, PM) < (50 if os.environ.get('NEAR') else 110) or dd(Gp, PM) < 120 or dd(Xp, Gp) < 250 or dd(Xp, E) < 250: continue
        ne = globals().get("ne", 0) + 1; globals()["ne"] = ne
        n6, mx, bad = chain(Xp, PM, Gp, P, nN1, k, V)
        if n6: out.append((n6, mx, bad, np.round(Xp).tolist(), np.round(PM).tolist(), np.round(Gp).tolist()))
    out.sort(key=lambda o: -o[0]); print("time", round(time.time()-t0), "tried", its, "evaluated", globals().get("ne", 0))
    for o in out[:6]: print(o)
