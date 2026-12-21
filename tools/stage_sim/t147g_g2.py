# T147g 생성 2: 길 입구와 Goal을 표본 궤적의 "통과 지도"로 고름(다 밀면 닿고, 밀기 하나를 빼면 못 닿는 칸).
# python t147g_g2.py gen <seed> <secs> | opt <seed> <secs> in.json ... → t147g_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147g_g as g
from numba import njit
F = g.F; W, H = g.W, g.H; CS = 20; NX, NY = W//CS, H//CS; CC = np.array([((i+.5)*CS, (j+.5)*CS) for i in range(NX) for j in range(NY)]); NL = 18
@njit(cache=True)
def _mark(tr, f0, f1, Li, nL, R, CS, NX, NY):  # tr (프레임, 5, n) → (출발, 칸)마다 지나간 표본 수
    n = tr.shape[2]; out = np.zeros((nL, NX*NY), np.int32); st = np.full(NX*NY, -1, np.int64); K = int(R/CS) + 1
    for e in range(n):
        for f in range(f0[e], f1[e], 2):
            x = tr[f, 0, e]; y = tr[f, 1, e]; ci = int(x//CS); cj = int(y//CS)
            for i in range(max(0, ci-K), min(NX, ci+K+1)):
                for j in range(max(0, cj-K), min(NY, cj+K+1)):
                    c = i*NY + j
                    if st[c] != e and (x - (i+.5)*CS)**2 + (y - (j+.5)*CS)**2 < R*R: st[c] = e; out[Li[e], c] += 1
    return out
def tmap(l, X, R, post):  # post = 길 출구 뒤만(길을 탄 표본만), 2 = 길을 안 탄 표본만
    Ls = X[0]; m = len(X[1]); q, _ = g.go(l, [np.repeat(Ls, m)] + [np.tile(x, len(Ls)) for x in X[1:]], trace=True); tr = np.ascontiguousarray(np.stack([a[:5] for a in q['tr']]) if isinstance(q['tr'], list) else q['tr'])
    n = tr.shape[2]; f1 = np.where(q['res'] > 0, q['fr'], len(tr)); f1 = np.minimum(f1, len(tr)); f0 = np.where(q['exit_f'] >= 0, q['exit_f'] + 1, len(tr)) if post == 1 else np.zeros(n, int)
    if post == 2: f0 = np.where(q['exit_f'] >= 0, len(tr), 0)
    return _mark(tr.astype(np.float64), f0.astype(np.int64), f1.astype(np.int64), np.repeat(np.arange(len(Ls)), m), len(Ls), float(R), CS, NX, NY)
def smp(l, S, n, seed=5): return g.samples(l, S, n, seed, 900//NL)
def z(X, *ii):
    X = list(X)
    for i in ii: X[2*i] = np.zeros_like(X[2*i])
    return X
def field(l, S, R, post, n=2700, pushes=(1, 3)):
    X = smp(l, S, n); full = tmap(l, X, R, post); A = full > 0; dr = [((tmap(l, z(X, i), R, post) > 0) & A).sum(0)/np.maximum(A.sum(0), 1) for i in pushes]
    m = len(X[1]); return A.mean(0), full.sum(0)/np.maximum(A.sum(0), 1)/m, dr
def goal(l, S, n=2700, lo=.2):  # 가장 좋은 Goal 칸
    l = dict(l); l.pop('G', None); Lw, dens, dr = field(l, S, 43., True, n); P = [q['p'] for q in l['planets']]; ex = g.poly(l)[-1]; v = np.minimum(1, Lw/lo)*(1 - np.clip(Lw - .5, 0, 1))*np.minimum(1, (dens/.04)**.7)
    by = tmap(l, smp(l, S, n), 43., 2).sum(0)/np.maximum(dens*Lw*n, 1e-9); v = v*(1 - .95*np.minimum(1, by))
    for d in dr: v = v*(1 - .9*d)
    for p in P: v[np.hypot(*(CC - p).T) < 100] = 0
    v[(np.hypot(*(CC - ex).T) < 235) | (CC[:, 0] < 60) | (CC[:, 0] > W-60) | (CC[:, 1] < 60) | (CC[:, 1] > H-60)] = 0
    if l['turret']: v[np.hypot(*(CC - l['turret'][0]['p']).T) < 75] = 0
    c = int(np.argmax(v)); return float(v[c]), g.rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr])
def pre(r):  # 출발~거대 플레어~길 입구
    c = g.st0(r, None)
    for f, n in ((g.st_m0, 6), (g.st_fl, 14)):
        for _ in range(n):
            x = f(r, copy.deepcopy(c))
            if x: break
        else: return
        c = x
    l, S, e = c; Lw, dens, dr = field(l, S, 38., False, 1800, (1,)); v = np.minimum(1, Lw/.4)*np.minimum(1, dens/.12)*(1 - .95*dr[0]); fl = l['planets'][1]['p']
    v[(np.hypot(*(CC - fl).T) < 165) | (CC[:, 0] < 420) | (CC[:, 0] > 1150) | (CC[:, 1] < 70) | (CC[:, 1] > H-70) | (np.hypot(*(CC - l['planets'][0]['p']).T) < 165)] = 0
    c = int(np.argmax(v))
    if v[c] < .25: return
    p = CC[c]; h = math.degrees(math.atan2(p[1]-fl[1], p[0]-fl[0]))
    for _ in range(20):
        l['rail'] = [dict(pts=g.rail(p, h + r.uniform(-30, 30), r))]; P = g.poly(l)
        if all(g.inb(q, 60) for q in P) and P[-1][0] < 1300 and min(g.dist(q, o['p']) for q in P for o in l['planets']) > 85: break
    else: return
    X = smp(l, S, 3600); q = g.run(l, X); k = np.flatnonzero(q['exit_f'] >= 0)
    if len(k) < 60: return
    V = np.stack([np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]], 1)[k[r.integers(len(k))]].tolist(); return float(v[c]), l, V
def turrets(l, S, r, T, ex, k=10):
    best = None; n0 = int((g.res(l, smp(l, S, 3600)) == 1).sum())
    for _ in range(80):
        i = min(ex + int(r.uniform(-30, 60)), len(T)-2); h = math.degrees(math.atan2(T[i, 3], T[i, 2])) + r.uniform(-14, 14); D = r.uniform(120, 420); tp = T[i, :2] + g.u(h)*D; per = int(r.choice([100, 150, 180]))  # 길을 마주 쏨
        l['turret'] = [dict(p=g.rd(tp), kind='shell', aim=round((h + 180) % 360, 1), reach=round(min((per - 31)/60*260 + 16, D + r.uniform(20, 160))), period=per, phase=round(r.uniform(0, per/60), 2))]
        if not g.ok(l): continue
        if g.idle(l, 20): return
        w = g.res(l, smp(l, S, 3600)) == 1; n, L = int(w.sum()), float(w.any(1).mean()); v = min(1, L/.17)*(1 - min(1, n/max(n0, 1))*.6) if n > 20 else 0
        k -= 1; best = max(best or (0,), (v, copy.deepcopy(l['turret'])), key=lambda o: o[0])
        if k == 0: break
    return best and len(best) > 1 and best[1]
def post(r, l, S):  # 길 뒤 요소 무작위 → Goal 지도 → 포대
    l = copy.deepcopy(l); S = list(S); ex = int(g.go(l, S)[0]['exit_f'][0])
    for f, n in ((g.st_wm, 12),):
        for _ in range(n):
            x = f(r, copy.deepcopy((l, S, ex)))
            if x: break
        else: return
    l, S, e = x; q, T = g.xy(l, S); ks = [k for k in range(e + 5, min(len(T)-2, e + 170)) if g.inb(T[k], 60)]
    if not ks: return
    for _ in range(12):
        p, h = g.side(T, ks[r.integers(len(ks))], r.choice([-1, 1])*r.uniform(75, 150))
        if g.inb(p, 50) and min(g.dist(p, o['p']) for o in l['planets']) > 152: break
    else: return
    l['planets'].append(dict(p=g.rd(p), cls=0)); v, G, info = goal(l, S, 1800)
    if v < .12: return
    l['G'] = G; t = turrets(l, S, r, T, ex)
    if not t: return
    l['turret'] = t; return v, info, l, S
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); np_ = nq = 0
    if md == 'gen':
        C = []; PR = []
        while time.time() - t0 < secs*.93:
            if len(PR) < 4 or r.random() < .3:
                np_ += 1; x = pre(r)
                if not x: continue
                PR.append(x); PR.sort(key=lambda o: -o[0]); PR = PR[:8]
            _, l, S = PR[r.integers(len(PR))]; nq += 1; y = post(r, l, S)
            if y: o = g.score(y[2], y[3]); C.append((dict(o, v=round(y[0], 2), info=y[1]), y[2], o.get('sol', y[3])))
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('pre', np_, [round(x[0], 2) for x in PR], 'post', nq, 'scored', len(C))
    else:
        pool = sorted([(g.score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True); it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = g.mut(l, S, r, r.choice([.3, 1, 2])); it += 1
            if not g.ok(l2): continue
            if r.random() < .25: v, G, _ = goal(l2, S, 1800); l2['G'] = G if v > 0 else l2['G']
            if not g.ok(l2): continue
            o2 = g.score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S))
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't147g_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print({k: v for k, v in o[0].items() if k not in ('v', 'info', 'idle')}, [q['cls'] for q in o[1]['planets']])
