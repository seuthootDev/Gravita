# T147e 후보 분석: 창·요소 끔 비교(남는 승리 비율 / 새 승리 비율)·조작 띠·도착 때. python t147e_an.py <top> <json...>
import json, sys, copy, numpy as np, t147e_g as g
def variants(l):
    names = [('frb', 'planets', 0), ('jet', 'planets', 1), ('blue', 'planets', 2), ('tgf', 'planets', 3), ('refl', 'refl', 0), ('car', 'geo', 0), ('hu', 'storm', 0)]
    return [(n, g.off(l, k, i)) for n, k, i in names if i < len(l[k])]
def best(l, X, w, k=24, seed=0):
    i, j = np.where(w); r = np.random.default_rng(seed); out = []
    # 이웃 이긴 수가 많은 것부터
    V = np.stack([X[0][i], X[1][j], X[2][j], X[3][j], X[4][j]], 1)
    if len(V) == 0: return []
    sc = np.array([(np.abs(V - v) <= (20, 9, 5, 9, 6)).all(1).sum() for v in V[r.permutation(len(V))[:800]]]); P = V[r.permutation(len(V))[:800]] if False else None
    r = np.random.default_rng(seed); ix = r.permutation(len(V))[:800]
    for q in ix[np.argsort(-sc)][:k]: b = g.bands(l, V[q].tolist()); out.append((min(b), b, V[q].tolist()))
    return sorted(out, key=lambda o: -o[0])
if __name__ == '__main__':
    P = [x for f in sys.argv[2:] for x in json.load(open(f))]; P.sort(key=lambda o: -o[0]['s'])
    for n, (o, l, S) in enumerate(P[:int(sys.argv[1])]):
        X = g.samples(S, 60000, seed=11); w = g.res(l, X) == 1; fr = g.res(l, X, 'fr'); i, j = np.where(w); t = (X[0][i] + fr[i, j]) % 240; h = np.bincount(t, minlength=240); c = [np.convolve(np.r_[h, h], np.ones(k), 'valid').max()/max(h.sum(), 1) for k in (60, 90, 120)]
        print(n, 'Lw', round(float(w.any(1).mean()), 3), 'dens', round(float(w.sum()/max(w.any(1).sum(), 1)/w.shape[1]), 4), 'one', o['one'], 'idle', int(g.idle(l, 1).sum()), 'arr60/90/120', np.round(c, 2).tolist(), 'v', l['vmax'])
        d = []
        for nm, l2 in variants(l):
            w2 = g.res(l2, X) == 1; d.append((nm, round(float((w & w2).sum()/max(w.sum(), 1)), 2), round(float((w2 & ~w).sum()/max(w.sum(), 1)), 2), round(float(w2.any(1).mean()), 2)))
        print('   off(keep,new,Lw)', d); print('   bands', best(l, X, w)[:2], flush=True)
