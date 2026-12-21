# T147e 국소 탐색 2: 모든 기믹이 결과를 바꾸고(끔 비교), 밀기 하나로는 못 이기고, 강화 TGF가 새 승리를 막게. python t147e_opt.py <seed> <secs> <in.json> <index...> → t147e_o_<seed>.json
import sys, json, time, copy, numpy as np, t147e_g as g, t147e_an as an
clip = lambda x: max(0., min(1., x))
def score(l, S, cur=0., n=17280):
    X = g.samples(S, n); w = g.res(l, X) == 1; m = int(w.sum())
    if m < 15: return dict(s=0., n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(w.sum()/A.sum()/w.shape[1]); s1 = g.single(l, X).any(1); one = float((s1 & A).sum()/A.sum()); idl = int(g.idle(l, 3).sum())
    fr = g.res(l, X, 'fr'); i, j = np.where(w); h = np.bincount((X[0][i] + fr[i, j]) % 240, minlength=240); arr = float(np.convolve(np.r_[h, h], np.ones(100), 'valid').max()/h.sum())
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 3), one=round(one, 2), idle=idl, arr=round(arr, 2))
    s = min(1.5, (dens*min(1., 2*(1.02-one)))/.03)*clip(Lw/.18)*max(.05, 1-4*max(0, Lw-.36))*(1-.8*one)*(1 if idl == 0 else .4)*(.3+.7*clip((arr-.6)/.35)); o['s'] = s
    V5 = np.stack([X[0][i], X[1][j], X[2][j], X[3][j], X[4][j]], 1); sc = np.array([(np.abs(V5 - v) <= (20, 9, 5, 9, 6)).all(1).sum() for v in V5[:400]])
    B = [(min(b), b, V5[q].tolist()) for q in np.argsort(-sc)[:6] for b in [g.bands(l, V5[q].tolist())]]; b = max(B, key=lambda x: x[0]); o['band'] = b[1]; o['sol'] = b[2]; s *= clip((b[0]-2)/8); o['s'] = s
    if s*1.3 < cur: o['s'] = 0; return o
    V = dict(an.variants(l)); ch = {}
    for nm in ('tgf', 'refl', 'hu', 'car', 'jet', 'blue', 'frb'):
        w2 = g.res(V[nm], X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); Lw2 = float(w2.any(1).mean()); ch[nm] = (round(lost, 2), round(new, 2), round(Lw2, 2))
        if nm == 'tgf': f = .25+.75*clip((new+lost)/.35)
        elif nm == 'jet': f = .5+.5*clip((Lw2/Lw-1)/.35)
        elif nm == 'refl': f = .4+.6*clip((lost+.3*new)/.3)
        else: f = .5+.5*clip((lost+.3*new)/.4)
        s *= f*(1.3 if nm == 'tgf' else 1)
        if nm != 'frb' and s < cur: o['s'] = 0; return o
    o['ch'] = ch; o['s'] = s; return o
def mut(l, S, r, sc):
    l2 = g.mut(l, r, sc); S2 = list(S)
    if r.random() < .3:
        q = l2['planets'][3]; q['phase'] = round(float(r.uniform(0, 4)), 2) if r.random() < .6 else q['phase']; q['p'] = g.rd(np.array(q['p']) + r.normal(0, 14, 2)); q['cls'] = int(r.integers(0, 3)) if r.random() < .3 else q['cls']
    if r.random() < .1: l2['fuel'] = round(float(np.clip(l2['fuel'] + r.normal(0, .06), .7, 1.)), 2)
    if r.random() < .1: l2['refl'][0]['len'] = round(float(np.clip(l2['refl'][0]['len'] + r.normal(0, 12), 60, 130)), 1)
    return l2, S2
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); P = json.load(open(sys.argv[3])); ix = [int(x) for x in sys.argv[4:]] or range(len(P)); r = np.random.default_rng(seed)
    pool = [(score(P[i][1], P[i][2]), P[i][1], P[i][2]) for i in ix]; print([round(o[0]['s'], 3) for o in pool], flush=True); t0 = time.time(); it = 0
    while time.time() - t0 < secs:
        i = int(r.integers(len(pool))); o, l, S = pool[i]; l2, S2 = mut(l, S, r, r.choice([.3, 1, 2])); it += 1
        if not g.ok(l2): continue
        o2 = score(l2, S2, o['s'])
        if o2['s'] > o['s']: pool[i] = (o2, l2, S2)
    pool.sort(key=lambda o: -o[0]['s']); json.dump(pool, open(f't147e_o_{seed}.json', 'w')); print('it', it)
    for o in pool: print(o[0], o[2])
