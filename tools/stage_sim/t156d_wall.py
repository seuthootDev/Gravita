# T156d 둘째 바퀴: 벽 먼저 마무리 — 바탕(st_O까지) → 넓은 입력 다발(답·답 없음·원본 캐링턴) → 나쁜 다발만 덮는 용암 → 행성 S → Goal(st_G) → 거친 격자.
# python t156d_wall.py <out.json> <seed> <secs> <base.json ...>   env: WTOP(후보 시뮬 수, 기본 6)
import sys, json, copy, time, os, numpy as np, t156d_g as g
M = g.M; V_ = np.array
def bundle(l, S, mode, upto):  # 넓은 입력(L 12f × 밀기 시작 3 × 길이 3) 궤적, 죽은 뒤 nan → (n, T, 2)
    Ls = np.arange(0, g.PER, 12); a = np.maximum(0, S[1] + V_([-15, 0, 15])); t = g.tk(l, mode); n = np.unique(np.clip(V_([S[2]//2, S[2], (S[2] + t)//2]), 1, t))
    X = [x.ravel() for x in np.meshgrid(Ls, a, n, indexing='ij')]; q = g.go(l, X + [X[0]*0, X[0]*0], mode, upto, trace=True)
    P = np.stack([np.stack([t_[0], t_[1]], 1) for t_ in q['tr']], 1).astype(float)
    for i in range(len(X[0])):
        if q['res'][i] not in (0, 1, 17): P[i, int(q['fr'][i]) + 1:] = np.nan
    return np.pad(P, ((0, 0), (0, max(0, upto + 1 - P.shape[1])), (0, 0)), constant_values=np.nan)[:, :upto + 1]
def frac_near(P, p, rr, f0):  # f0 프레임 뒤 rr 안을 지나는 궤적 비율
    Q = P[~np.isnan(P[:, f0, 0]), f0:]
    if len(Q) == 0: return 0.
    d = np.hypot(Q[..., 0] - p[0], Q[..., 1] - p[1]); return float((np.nan_to_num(d, nan=1e9).min(1) < rr).mean())
def sv3(l, S, upto):
    return g.surv(l, S, 2, upto), g.surv(l, S, 0, upto), g.surv(g.worig(l), S, 2, upto)
def st_wall(r, l, S, k0, cls, ab, tag):  # 나쁜 다발이 빽빽하고 답 다발이 드문 자리에 벽(용암 = 열 영역, 행성 S = 몸체)
    up = k0 + 200; Gd = bundle(l, S, 2, up); Bd = np.concatenate([bundle(l, S, 0, up), bundle(g.worig(l), S, 2, up)])
    R_ = M.PLANET[cls][0]; rr = (R_ + M.HEAT_MARGIN)*M.STRONG_ZONE if ab == 'fire' else R_ + 14
    C = Bd[:, k0:up:5].reshape(-1, 2); C = C[~np.isnan(C[:, 0])]
    if len(C) == 0: return g.no(tag + '0')
    C = C[r.permutation(len(C))[:500]]; best = []
    for p in C:
        p = p + r.uniform(0, .4*rr)*g.u(r.uniform(0, 360))
        if not g.inb(p, R_ + 30) or g.dist(p, l['ship']) < 250 or any(g.dist(p, q_['p']) < M.PLANET[q_['cls']][0] + R_ + 90 for q_ in l['planets']) or g.dist(p, l['O_']) < 180 \
                or g.dist(p, l['GE_']['p']) < l['GE_']['r'] + R_ + 30 or g.dist(p, l['turret'][g.DP]['p']) < R_ + 50 or g.dist(p, g.dep_c(l['turret'][g.DP])) < R_ + 90 or g.dist(p, l['pulsar'][0]['p']) < R_ + 80: continue
        kb = frac_near(Bd, p, rr, k0); kg = frac_near(Gd, p, rr + 25, k0); best.append((kb - 2.5*kg, p, kb, kg))
    if not best: return g.no(tag + '1')
    best.sort(key=lambda t: -t[0]); s0 = sv3(l, S, k0 + 150); W = int(os.environ.get('WTOP', 6)); done = []
    for v, p, kb, kg in best[:40]:
        if len(done) >= W or kb < .1: break
        if any(g.dist(p, d) < 40 for d in done): continue
        done.append(p); pl = dict(p=g.rd(p), cls=cls); pl.update(dict(ab=ab, strong=True) if ab else {}); l['planets'].append(pl)
        q2 = g.go(l, [[s] for s in S]); s1 = sv3(l, S, k0 + 150)
        if not g.alive(q2, k0 + 120) or g.go(l, [[s] for s in l['S1']], 1)['res'][0] != 17 or s1[0] < .5*s0[0]:
            l['planets'].pop(); g.no(tag + '2'); continue
        return s1
    return g.no(tag + '3')
def finish2(r, l, S, km, tries=3):
    base = copy.deepcopy(l)
    for _ in range(tries):
        l = copy.deepcopy(base); a = st_wall(r, l, S, km - 20, int(r.integers(0, 2)), 'fire', 'wl')
        if a is None: continue
        b = st_wall(r, l, S, km - 20, 0, None, 'ws')
        if b is None: continue
        if not g.st_G(r, l, S, km): continue
        if g.go(l, [[s] for s in S])['res'][0] != 1: g.no('G2'); continue
        cg = lambda l_, m: int((g.grid(l_, m, Ls=np.arange(0, g.PER, 12), A=np.arange(0, 151, 10), st=4)[3] == 1).sum())
        n2 = cg(l, 2); b0 = cg(l, 0); bw = cg(g.worig(l), 2)
        print('  wall', [round(x, 2) for x in a], [round(x, 2) for x in b], 'cg', n2, b0, bw, flush=True)
        if n2 < 8 or b0 > .35*n2 or bw > .35*n2: g.no('cg'); continue
        return l, S
    return None
if __name__ == '__main__':
    out_f, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); out = []
    for fn in sys.argv[4:]:
        for i, b in enumerate(json.load(open(fn))):
            if time.time() - t0 > secs: break
            x = finish2(r, copy.deepcopy(b['l']), b['S'], b['k'][2])
            if x:
                l, S = x; o = g.score(l); out.append((o, l, o.get('sol', S))); print(fn, i, round(o['s'], 4), {k: o.get(k) for k in ('n', 'Lw', 'g0', 'g1', 'gw', 'Lc', 'i2', 'i1', 'ch', 'band', 'fuel')}, flush=True)
            else: print(fn, i, 'x', round(time.time() - t0), g.FAIL, flush=True)
    out.sort(key=lambda o: -o[0]['s']); json.dump(out, open(out_f, 'w')); print(g.FAIL, round(time.time() - t0))
