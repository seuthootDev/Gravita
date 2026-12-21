# T147d 국소 탐색(밀기 둘, sim40 묶음): _t147d_c3.txt 후보 → 본 맵 1·2 안쪽 칸 + 밀기 1 여유 + 강화판 관여 + 창 벌점.
# python t147d_opt2.py <secs> <출력 json> top <개수> [seed]  |  <시작 json> [seed]
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, time, math, copy, numpy as np, t147d_opt as o, t147d_g as g, t147d_g3 as G, t147d_rob as rob
from t147d_opt import inner, valid
L2 = G.L2; a2 = np.arange(60, 421, 12); n2 = np.arange(0, 41, 5); A2, N2 = g.mk(a2, n2); SA, SN = g.mk(np.arange(0, 241, 12), np.arange(0, 49, 6))
def w2(l, a, n, Ls=L2):
    m = np.minimum(N2, 48 - n); return (G.go(l, a, n, A2, m, Ls, 650)['res'] == 1).reshape(len(Ls), len(a2), len(n2))
def fr(V, W, n): return (round(float((V & W).sum()/n), 2), round(float((V & ~W).sum()/n), 2), round(float(V.any((1, 2)).mean()), 2))
def score(c, cut=-1e9):
    a, n = c['t1']; l = g.lay(c, 2); W = w2(l, a, n); m = max(int(W.sum()), 1); w = float(W.any((1, 2)).mean()); d = dict(w2=round(w, 3), c2=int(W.sum()), t1=c['t1'])
    if W.sum() < 3: return -999.0, d
    id2 = int(W[:, :, 0].any(1).sum()); d.update(id2=id2)
    pen = 25*id2 + 400*(max(0, w-0.38) + max(0, 0.18-w)); BV = lambda b: 14*sum(min(x, 9) for x in b) + 25*min(min(b), 8)
    if BV([9]*8) + 400 - pen < cut: return -pen, d
    best = max(((BV(b := rob.bands2(l, S)), b, S) for S in [(int(L2[i]), a, n, int(a2[j]), int(min(n2[k], 48-n))) for i, j, k in rob.tops(W, 3)]), key=lambda t: t[0]); d['r2'] = best[1]; d['s2'] = best[2]
    s = 0.1*min(m, 100) - pen
    if s + best[0] + BV([9]*3) - 25*8 + 600 < cut: return s, d
    l1 = g.lay(c, 1); l1['fuel'] = 1.5; W1, R1 = o.grid(l1, 1, 17); w1 = float(W1.any((1, 2)).mean()); g1 = int((R1 == 1).sum()); id1 = int(W1[:, :, 0].any(1).sum()); d.update(w1=round(w1, 3), c1=int(W1.sum()), id1=id1, g1=g1)
    if not W1.any(): return -999.0, d
    b1, d['r1'], d['s1'] = max(((BV(b := rob.bands1(l1, S)), b, S) for S in [(int(i*10), int(o.a1[j]), int(o.n1[k])) for i, j, k in rob.tops(W1, 3)]), key=lambda t: t[0])
    s += best[0] + b1 - 25*id1 - 10*g1 - 400*(max(0, w1-0.38) + max(0, 0.18-w1))
    if s + 280 < cut: return s, d
    Lw = L2[W.any((1, 2))]; Lw = Lw[[0, len(Lw)//2, -1]]; import t147d_x as x; Wn, _ = x.glob2(g.lay(c, 2, refl=False), Ls=Lw)
    d['nrg'] = int(Wn.sum()); s -= 8*min(d['nrg'], 60) + 15*(d['nrg'] > 0)
    if s + 280 < cut: return s, d
    nr = int(w2(g.lay(c, 2, refl=False), a, n).sum()); sg = (G.go(l, SA, SN, SA*0+600, SA*0, L2, 650)['res'] == 1); s1 = int(sg.sum()); d.update(nr=nr, sg=s1, sg0=int(sg.reshape(24, -1)[:, SN == 0].sum()))
    s -= 3*nr + 1.0*min(s1, 60) + 25*d['sg0']
    for k, kw in (('tg', dict(tg='ability_off')), ('bl', dict(bl='ability_off')), ('pu', dict(pul=False)), ('sj', dict(sj='ability_off'))): d[k] = fr(w2(g.lay(c, 2, **kw), a, n), W, m)
    V1 = o.grid(g.lay(c, 1, bl='ability_off'), 1, 17)[0]; d['b1'] = round(float((V1 & W1).sum()/max(W1.sum(), 1)), 2)
    s += 450*min(d['tg'][1] + 0.5*(1 - d['tg'][0]), 0.3) + 30*min(1-d['bl'][0], 0.5) + 30*min(1-d['pu'][0]+d['pu'][1]/2, 0.3) + 30*min(1-d['b1'], 0.5) + 250*min(d['sj'][1], 0.2)
    return s, d
def mutate(c, r):
    q = o.mutate(c, r)
    if q is not None and r.random() < 0.25: q['t1'] = (int(np.clip(q['t1'][0] + r.integers(-10, 11), 0, 120)), int(np.clip(q['t1'][1] + r.integers(-3, 4), 7, 24)))
    return q
def climb(c, secs, r):
    s, d = score(c); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        q = mutate(c, r)
        if q is None: continue
        k += 1; s2, d2 = score(q, s)
        if s2 >= s: c, s, d = q, s2, d2
    print(round(s, 1), k, json.dumps(d), flush=True); return s, c, d
if __name__ == '__main__':
    secs, out, st = float(sys.argv[1]), sys.argv[2], sys.argv[3]
    if st == 'top':
        L = [json.loads(x)['c'] for x in open('_t147d_c3.txt')]; S = sorted([(score(c)[0], i) for i, c in enumerate(L) if valid(c)], reverse=True); print([(round(s), i) for s, i in S]); C = [L[i] for s, i in S[:int(sys.argv[4])]]; seed = 5
    else: C = [json.load(open(x)) for x in st.split(',')]; seed = int(sys.argv[4])
    r = np.random.default_rng(int(sys.argv[5]) if len(sys.argv) > 5 else seed); B = [climb(c, secs/len(C), r) for c in C]; B.sort(key=lambda b: -b[0]); json.dump(B[0][1], open(out, 'w'))
    for i, b in enumerate(B): json.dump(b[1], open(out.replace('.json', f'_{i}.json'), 'w'))
