# T132f Stage 96 무작위 배치 탐색: 빙결탄(뒤에서 따라옴)·레이저(길을 가로지름)·행성 M + 중력건·자기장 행성·TGF·Goal
# python t132f_rs.py <seed> <count>  → 점수 상위를 t132f_rs_<seed>.json에 저장
import sys, json, time, numpy as np, sim33
W_, H_ = 1600, 756
def mk(r):
    y0 = r.uniform(230, 530); v = r.uniform(85, 100)
    lay = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=round(r.uniform(0.8, 1.5), 2), margin=160.0)
    xm = r.uniform(620, 900); ym = y0 + r.choice([-1, 1])*r.uniform(70, 200)
    xg = r.uniform(960, 1250); yg = r.uniform(150, 610)
    xt = r.uniform(1150, 1450); yt = r.uniform(150, 610)
    lay['planets'] = [dict(p=(xm, ym), cls=1), dict(p=(xg, yg), cls=int(r.choice([1, 2])), ab='mag', spin=int(r.choice([-1, 1]))),
                      dict(p=(xt, yt), cls=0, ab='tgf', phase=round(r.uniform(0, 4), 4))]
    xl = r.uniform(140, 340); s = r.choice([-1, 1]); ly = y0 + s*r.uniform(150, 260)
    th = r.uniform(0, 2*np.pi); dg = r.uniform(110, 170)
    gp = (xm + np.cos(th)*dg, ym + np.sin(th)*dg)
    lay['turret'] = [dict(kind='freeze', p=(30.0, y0), aim=0.0, reach=round(r.uniform(385, 405), 1), period=120, phase=round(r.uniform(0, 2), 4)),
                     dict(kind='laser', p=(xl, ly), aim=90.0 if s < 0 else -90.0, reach=round(abs(ly-y0)+r.uniform(60, 160), 1), period=240, phase=round(r.uniform(0, 4), 4)),
                     dict(kind='gun', p=gp, aim=float(np.degrees(np.arctan2(ym-gp[1], xm-gp[0]))), reach=round(dg-55, 1), period=240, phase=round(r.uniform(0, 4), 4), up=True, target=0)]
    lay['G'] = (r.uniform(1350, 1530), r.uniform(110, 646))
    return lay
LS = np.arange(0, 240, 3); AS = np.arange(0, 481, 8); NS = np.arange(0, 61, 4)
P = np.array([(L, a, n) for L in LS for a in AS for n in NS])
def ev(lay, P=P, **kw):
    L = P[:, 0]; A = L + P[:, 1]; N = P[:, 2]
    out = {k: np.zeros(len(P), int) for k in ('res', 'frz_n')}; used = np.zeros(len(P))
    for L0 in np.unique(L):
        m = L == L0
        r = sim33.run(lay, A[m], A[m]+N[m], L=int(L0), maxf=int(L0)+1100, **kw)
        out['res'][m] = r['res']; out['frz_n'][m] = r['frz_n']; used[m] = r['used']
    return out['res'], out['frz_n'], used
def score(lay):
    res, fz, used = ev(lay); W = res == 1
    if W.sum() < 150: return None
    idle = (W & (P[:, 2] == 0)).sum(); nofrz = (W & (fz == 0)).sum()
    Lw = len(set(P[W, 0])) / len(LS)
    g = {}
    for (L, a, n) in P[W]: g.setdefault((L, a), []).append(n)
    unb = sum(1 for v in g.values() if NS[-1] in v) / max(len(g), 1)
    lowfuel = (W & (used <= 0.9)).sum() / W.sum()
    s = W.sum() * (1 - nofrz / W.sum())**3 * (1 - unb)**2 * (lowfuel) * (1.0 if Lw <= 0.6 else 0.5) * (0 if idle else 1)
    return dict(score=float(s), W=int(W.sum()), idle=int(idle), nofrz=int(nofrz), Lw=round(Lw, 3), unb=round(unb, 3), lowfuel=round(float(lowfuel), 3),
                codes={int(k): int(v) for k, v in zip(*np.unique(res, return_counts=True))})
if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); r = np.random.default_rng(seed); best = []; t0 = time.time()
    for i in range(cnt):
        lay = mk(r); s = score(lay)
        if s and s['score'] > 0: best.append((s, lay))
        if time.time() - t0 > 270: print('time stop at', i); break
    best.sort(key=lambda x: -x[0]['score'])
    for s, _ in best[:8]: print(s)
    json.dump([(s, l) for s, l in best[:20]], open(f't132f_rs_{seed}.json', 'w'), default=float)
    print('n', len(best), 'sec', round(time.time()-t0, 1))
