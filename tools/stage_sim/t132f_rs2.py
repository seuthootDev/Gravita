# T132f 무작위 배치 2: 구간 1·2(빙결탄·레이저·행성 M·건)를 정하고 방치 흐름을 따라 자기장 행성·TGF·Goal을 놓는다
# python t132f_rs2.py <seed> <count>
import sys, json, time, numpy as np, sim33
from sim9 import PLANET
W_, H_ = 1600, 756
def front(r):
    y0 = r.uniform(300, 460); v = r.uniform(85, 100)
    lay = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=round(r.uniform(0.8, 1.4), 2), margin=160.0)
    xm = r.uniform(560, 820); ym = y0 + r.choice([-1, 1])*r.uniform(150, 235)
    lay['planets'] = [dict(p=(xm, ym), cls=1)]
    xl = r.uniform(150, 330); s = r.choice([-1, 1]); ly = y0 + s*r.uniform(160, 240)
    th = r.uniform(0, 2*np.pi); dg = r.uniform(110, 160); gp = (xm + np.cos(th)*dg, ym + np.sin(th)*dg)
    lay['turret'] = [dict(kind='freeze', p=(30.0, y0), aim=0.0, reach=395.0, period=120, phase=round(r.uniform(0, 2), 4)),
                     dict(kind='laser', p=(xl, ly), aim=90.0 if s < 0 else -90.0, reach=round(abs(ly-y0)+r.uniform(60, 140), 1), period=240, phase=round(r.uniform(0, 4), 4)),
                     dict(kind='gun', p=gp, aim=float(np.degrees(np.arctan2(ym-gp[1], xm-gp[0]))), reach=round(dg-55, 1), period=240, phase=round(r.uniform(0, 4), 4), up=True, target=0)]
    return lay
def front2(r):
    # 빙결탄 포대를 출발 길 앞(맞은편)에 두고 뒤로 쏨 — 마주 오는 탄은 늘 맞음, 행성 M이 길을 포대 앞에서 꺾음
    y0 = r.uniform(250, 500); v = r.uniform(130, 175)
    lay = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=round(r.uniform(0.8, 1.4), 2), margin=160.0)
    xt = r.uniform(480, 640); sm = r.choice([-1, 1])
    xm = xt + r.uniform(-120, 120); ym = y0 + sm*r.uniform(150, 235)
    lay['planets'] = [dict(p=(xm, ym), cls=1)]
    xl = r.uniform(180, xt - 120); s = r.choice([-1, 1]); ly = y0 + s*r.uniform(160, 240)
    th = r.uniform(0, 2*np.pi); dg = r.uniform(110, 160); gp = (xm + np.cos(th)*dg, ym + np.sin(th)*dg)
    lay['turret'] = [dict(kind='freeze', p=(xt, y0 + r.uniform(-8, 8)), aim=180.0, reach=round(r.uniform(300, 400), 1), period=120, phase=round(r.uniform(0, 2), 4)),
                     dict(kind='laser', p=(xl, ly), aim=90.0 if s < 0 else -90.0, reach=round(abs(ly-y0)+r.uniform(60, 140), 1), period=240, phase=round(r.uniform(0, 4), 4)),
                     dict(kind='gun', p=gp, aim=float(np.degrees(np.arctan2(ym-gp[1], xm-gp[0]))), reach=round(dg-55, 1), period=240, phase=round(r.uniform(0, 4), 4), up=True, target=0)]
    return lay
def back(r, lay):
    Ls = np.arange(0, 240, 8)
    tr = []
    for L in Ls:
        o = sim33.run(lay, [L], [L], L=int(L), maxf=int(L)+1100, trace=True)
        if not o['tr']: continue
        xy = np.array([[t[0][0], t[1][0], t[2][0], t[3][0]] for t in o['tr']]); tr.append((L, xy))
    xq = r.uniform(950, 1250)
    ok = [(L, xy) for L, xy in tr if (xy[:, 0] > xq).any()]
    if len(ok) < 3: return None
    L, xy = ok[r.integers(len(ok))]; k = int(np.argmax(xy[:, 0] > xq)); Q = xy[k, :2]; d = xy[k, 2:]/np.hypot(*xy[k, 2:]); n = np.array([-d[1], d[0]])
    cls = int(r.choice([1, 2])); b = PLANET[cls][0]
    side = r.choice([-1, 1]); M = Q + n*side*(b + r.uniform(15, 80))
    if not (80 < M[0] < W_-80 and 80 < M[1] < H_-80): return None
    T = Q + d*r.uniform(150, 320) + n*r.uniform(-160, 160)
    T = (float(np.clip(T[0], 900, 1540)), float(np.clip(T[1], 70, 686)))
    lay = dict(lay, planets=lay['planets'] + [dict(p=(float(M[0]), float(M[1])), cls=cls, ab='mag', spin=int(r.choice([-1, 1]))),
                                              dict(p=T, cls=0, ab='tgf', phase=round(r.uniform(0, 4), 4))])
    lay['G'] = (float(r.uniform(1280, 1530)), float(r.uniform(100, 656)))
    return lay, int(k)
def grid(k):
    LS = np.arange(0, 240, 3); AS = np.arange(max(0, k-140), k+121, 6); NS = np.arange(0, 61, 4)
    return np.array([(L, a, n) for L in LS for a in AS for n in NS]), LS, NS
def ev(lay, P, **kw):
    L = P[:, 0]; A = L + P[:, 1]; N = P[:, 2]
    res = np.zeros(len(P), int); fz = np.zeros(len(P), int); used = np.zeros(len(P))
    for L0 in np.unique(L):
        m = L == L0
        r = sim33.run(lay, A[m], A[m]+N[m], L=int(L0), maxf=int(L0)+1300, **kw)
        res[m] = r['res']; fz[m] = r['frz_n']; used[m] = r['used']
    return res, fz, used
def score(lay, k):
    P, LS, NS = grid(k); res, fz, used = ev(lay, P); W = res == 1
    if W.sum() < 150: return None
    idle = (W & (P[:, 2] == 0)).sum(); nofrz = (W & (fz == 0)).sum()
    Lw = len(set(P[W, 0])) / len(LS)
    g = {}
    for (L, a, n) in P[W]: g.setdefault((L, a), []).append(n)
    unb = sum(1 for v in g.values() if NS[-1] in v) / max(len(g), 1)
    lowfuel = (W & (used <= 0.9)).sum() / W.sum()
    import copy
    l2 = copy.deepcopy(lay); l2['planets'][1].pop('ab'); r2, _, _ = ev(l2, P); keep_m = ((r2 == 1) & W).sum() / W.sum()
    l3 = copy.deepcopy(lay); l3['planets'][2].pop('ab'); r3, _, _ = ev(l3, P); W3 = r3 == 1; dt = (W3 ^ W).sum() / W.sum()
    s = W.sum() * (1 - nofrz / W.sum())**2 * (1 - unb)**2 * lowfuel * (1.0 if Lw <= 0.6 else 0.6) * (0 if idle else 1) * (1 - keep_m) * min(1, dt*3)
    return dict(score=float(s), k=k, W=int(W.sum()), idle=int(idle), nofrz=int(nofrz), Lw=round(Lw, 3), unb=round(unb, 3), lowfuel=round(float(lowfuel), 3),
                keep_nomag=round(float(keep_m), 3), tgf_diff=round(float(dt), 3))
if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); r = np.random.default_rng(seed); best = []; t0 = time.time(); i = 0
    while i < cnt and time.time() - t0 < 260:
        i += 1
        f = front(r); o = back(r, f)
        if not o: continue
        lay, k = o; s = score(lay, k)
        if s and s['score'] > 0: best.append((s, lay))
    best.sort(key=lambda x: -x[0]['score'])
    for s, _ in best[:8]: print(s)
    json.dump([(s, l) for s, l in best[:20]], open(f't132f_rs2_{seed}.json', 'w'), default=float)
    print('tried', i, 'kept', len(best), 'sec', round(time.time()-t0, 1))
