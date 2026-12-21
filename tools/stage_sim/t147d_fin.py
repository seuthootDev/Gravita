# T147d 마감 고르기(배치 t147d_c.json). python t147d_fin.py wr <secs> | sol | star <secs>
import sys, json, math, time, numpy as np, t147d_g as g, t147d_m as m, t147d_x as x, t147d_fast as fast, t147d_opt2 as O
from t147d_join import rl
c = json.load(open('t147d_c.json')); L0 = g.lay(c, 2); base = g.lay(c, 2, refl=False); OB = [c[k]['p'] for k in O.o.KEYS] + [c['S'], c['G'], c['oh'], c['st']['p']] + [s['p'] for s in c['st2']]
def wrong(k, e):
    l = dict(base)
    if k == 0: l['wind'] = [e]
    else: l['worm'] = e
    return l
def wr(secs):
    r = np.random.default_rng(1); t0 = time.time(); got = {0: [], 1: []}; R = c['rf']['p']; clr = lambda p, d: all(math.dist(p, o) > d for o in OB if o is not R)
    while time.time() - t0 < secs:
        k = 0 if len(got[0]) < 6 and r.random() < .5 or len(got[1]) >= 6 else 1; a, d = r.uniform(0, 6.283), r.uniform(75, 230); p = (round(R[0] + d*math.cos(a), 1), round(R[1] + d*math.sin(a), 1))
        if not (60 < p[0] < 1500 and 60 < p[1] < 700) or not clr(p, 92): continue
        if k == 0: e = dict(p=p, size=(round(r.uniform(130, 170), 1), round(r.uniform(60, 80), 1)), ang=round(r.uniform(-180, 180), 1))
        else:
            q = (round(r.uniform(650, 1530), 1), round(r.uniform(70, 690), 1))
            if not clr(q, 100): continue
            e = [dict(p=p, partner=1, off=(0, 0)), dict(p=q, partner=0, off=(0, 0))]
        l = wrong(k, e)
        if m.grid(l, 1, np.arange(0, 181, 6), np.arange(0, 49, 4), 8).any() or x.glob2(l)[0].any(): continue
        got[k].append((round(d), e)); print(k, round(d), json.dumps(e), flush=True)
        if min(len(got[0]), len(got[1])) >= 5: break
    json.dump(got, open('_t147d_wr.json', 'w'))
def fine(l, A, N, Ls, key=None):
    a, n = g.mk(A, N); o = [fast.run(l, a, n, q, 900) for q in np.array_split(Ls, max(1, len(Ls)//30))]; f = lambda k: np.concatenate([q[k] for q in o]).reshape(len(Ls), len(A), len(N)); return f('res') == 1, f('got').astype(bool), f('fuel'), f('fr')
def pick(W, FU, Ls, A, N, k=6):
    b = [rl(W, 0, len(Ls) == 240), rl(W, 1), rl(W, 2)]; S = np.minimum(np.minimum(b[0], b[1]), b[2]); out = []
    for f in np.argsort(-(S.ravel() + 0.02*sum(np.minimum(v, 30) for v in b).ravel()))[:4000:max(1, 4000//k//8)]:
        i = np.unravel_index(f, S.shape)
        if S[i] and len(out) < k: out.append((int(Ls[i[0]]), int(A[i[1]]), int(N[i[2]]), [int(v[i]) for v in b], round(float(FU[i]), 3)))
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'wr': wr(float(sys.argv[2]))
    A = np.arange(0, 181); N = np.arange(0, 49); Ls = np.arange(240)
    if sys.argv[1] == 'sol':
        W, _, FU, FR = fine(L0, A, N, Ls); w = W.any((1, 2)); print('main2 fine w %.3f cells %d A %s N %s' % (w.mean(), W.sum(), (A[W.any((0, 2))].min(), A[W.any((0, 2))].max()), (N[W.any((0, 1))].min(), N[W.any((0, 1))].max())), 'L', Ls[w].min(), Ls[w].max(), 'hold L', int(W[:, :, 48].any(1).sum())); [print(p) for p in pick(W, FU, Ls, A, N, 8)]
    if sys.argv[1] == 'star':
        sol = json.loads(sys.argv[3]); r = np.random.default_rng(2); A = A[::3]; N = N[::3]; Ls = Ls[::6]; W, _, FU, FR = fine(L0, A, N, Ls); a, n = g.mk(A, N); idx = np.argwhere(W); P = []
        for i, j, k in idx[r.permutation(len(idx))[:60]]:
            o = fast.run(L0, np.array([A[j]]), np.array([N[k]]), np.array([Ls[i]]), 900, trace=True); e = int(o['fr'][0]); P += [(float(o['tr'][t][0][0]), float(o['tr'][t][1][0])) for t in range(150, e-25, 15)]
        w = json.load(open('_t147d_wrsel.json')); OB2 = OB + [w['wind']['p']] + [q['p'] for q in w['worm']]; P = [(p[0]+r.normal(0, 30), p[1]+r.normal(0, 30)) for p in P]; P = [p for p in P if 60 < p[0] < 1540 and 60 < p[1] < 700 and all(math.dist(p, o) > 92 for o in OB2)]; t0 = time.time(); print(len(P))
        for p in P:
            if time.time() - t0 > float(sys.argv[2]): break
            l = dict(L0, star=(round(p[0], 1), round(p[1], 1))); W, Gt, FU, _ = fine(l, A, N, Ls); q = (W & Gt).sum()/W.sum()
            if not 0.15 <= q <= 0.35 or fast.run(l, np.array([sol[1]]), np.array([sol[2]]), np.array([sol[0]]), 900)['got'][0]: continue
            b = pick(W & Gt, FU, Ls, A, N, 1); print(round(float(q), 2), l['star'], b, flush=True)
