# T147j 마무리 국소 탐색: 웜홀 박자는 평가마다 가장 좋은 값을 고르고, 밀기 하나 빼기·꾹·원본 웜홀 건너뛰기를 0에 가깝게. python t147j_opt2.py <in.json> <번호> <seed> <secs> → t147j_q_<seed>.json
import sys, json, copy, time, numpy as np, t147j_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; r = np.random.default_rng(int(sys.argv[3])); t0 = time.time(); c = g.clip
def ev(l, S, seed=7, m=330, nL=72, cur=0):
    X = g.samples(l, S, nL*m, seed, nL); T = int(l['fuel']*60); h = [X[0], np.arange(0, 330, 3), np.full(110, T + 40), np.zeros(110, int), np.zeros(110, int)]
    def R(Y, **kw): q = g.go(l, g.fl_(Y), maxf=640, **kw); w0 = q['w0'].reshape(nL, -1); return w0, (q['fr'].reshape(w0.shape) + X[0][:, None] - 1) % 240
    a = R(X)
    if a[0].sum() < 60: return 0, {}
    ub = 0
    for p in range(0, 240, 20):
        w = a[0] & ((a[1] + p) % 240 < 120); A = w.any(1); k = max(1, A.sum()); L = float(A.mean()); ub = max(ub, c(L/.17)*max(.05, 1 - 6*max(0, L - .28))*(.2 + .8*c(float((A & (a[0] & ~w).any(1)).sum()/k)/.5))*min(1, w.sum()/k/m/.03)**.5)
    if ub*1.1 < cur: return 0, {}
    b = R(g.z(X, 4)); d = R(g.z(X, 2)); H = R(h); w_ = R(X, worm=False); best = (0, {})
    for p in range(0, 240, 10):
        f = lambda z: z[0] & ((z[1] + p) % 240 < 120)
        w = f(a); n = int(w.sum()); A = w.any(1); k = A.sum()
        if n < 20: continue
        L = float(A.mean()); bo = float((A & (a[0] & ~w).any(1)).sum()/k); de = n/k/m; v2 = f(b); v1 = f(d); vh = f(H); n1, n2 = v1.sum()/n, v2.sum()/n; l2 = float((v2.any(1) & A).sum()/k); lh = float((vh.any(1) & A).sum()/k); nw = f(w_).sum()/n
        s = c(L/.17)*max(.05, 1 - 6*max(0, L - .28))*(.2 + .8*c(bo/.5))*min(1, de/.03)**.5*(1 - .9*c(4*n1))*(1 - .8*c(2.5*n2))*(1 - .5*l2)*(1 - .5*lh)*(1 - .9*c(4*nw))
        if s > best[0]: best = (s, dict(ph=p, L=round(L, 3), n=n, both=round(bo, 2), dens=round(de, 4), n1=round(float(n1), 3), n2=round(float(n2), 3), l2=round(l2, 2), hold=round(lh, 2), nw=round(float(nw), 3)))
    return best
def eff(l, S):   # 끔 비교
    X = g.samples(l, S, 14400); w = g.res(l, X); n = max(1, w.sum()); s = 1; ch = {}
    for nm, k, t in (('tg', 0, .2), ('gs', 2, .2), ('mt', 3, .3), ('fl', 4, .08), ('sj', 1, .06), ('gs0', 2, .3), ('mt0', 3, .3), ('fl0', 4, .3), ('tg0', 0, .3), ('sj0', 1, .3)):
        v = g.res(g.bare(l, k) if nm[-1] == '0' else g.off(l, k), X); x = float((w & ~v).sum()/n + .6*(v & ~w).sum()/n); ch[nm] = round(x, 2); s *= .4 + .6*c(x/t)
    return s*(.2 if g.idle(l) else 1), ch
def tot(l, S, cur=0):
    a = ev(l, S, cur=cur)
    if a[0] <= cur: return a[0], a[1], {}
    b = ev(l, S, 21, cur=cur); x = min(a[0], b[0])
    if x <= cur: return x, a[1], {}
    l['ph'] = a[1]['ph']; e = eff(l, S); return x*e[0], a[1], e[1]
import os; FM = float(os.environ.get('FMIN', 0)); l['fuel'] = max(l['fuel'], FM); S = o.get('sol', S); cur = tot(l, S); print('start', cur, flush=True); it = 0
while time.time() - t0 < float(sys.argv[4]):
    l2 = g.mut(l, r, r.choice([.3, .8, 1.6])); it += 1
    if l2['fuel'] < FM: l2['fuel'] = FM
    if not g.ok(l2): continue
    x = tot(l2, S, cur[0])
    if x[0] > cur[0]: cur, l = x, l2; print(it, round(time.time()-t0), round(x[0], 3), x[1], flush=True) if it % 1 == 0 else 0
print('it', it, cur); json.dump([(dict(s=cur[0], **cur[1]), l, S)], open(f't147j_q_{sys.argv[3]}.json', 'w'))
