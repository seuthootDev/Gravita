# T152a 넓은 조작 표본으로 창·빼기·끔 비교 + 연사 줄을 건너는 나이: python t152a_fine.py <in.json> <번호> [씨앗] [plot.png]
import sys, json, copy, numpy as np, t152a_g as g
def Xw(l, seed=11, m=4000, step=3):
    r = np.random.default_rng(seed); T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, m); return [np.arange(0, 240, step), I(0, 180), I(3, T + 1), I(0, 280), I(3, T + 1)]
def R(l, X, **kw): return np.concatenate([g.go(l, g.fl_([x] + list(X[1:])), **kw)['res'].reshape(len(x), -1) for x in np.array_split(X[0], 8)])
def W_(l, X, **kw): return R(l, X, **kw) == 1
def cross_age(l, V, k=1):  # 이긴 입력이 포대 k의 축을 건널 때 포대 나이
    t = l['turret'][k]; a = g.u(t['aim']); q = g.go(l, V.T, trace=True); x = np.array([z[0] for z in q['tr']]) - t['p'][0]; y = np.array([z[1] for z in q['tr']]) - t['p'][1]; s = -x*a[1] + y*a[0]; al = x*a[0] + y*a[1]
    f = np.arange(len(x))[:, None]; hit = (s[1:]*s[:-1] <= 0) & (al[1:] > 0) & (al[1:] < t['reach']) & (f[1:] < q['fr']); ok = hit.any(0); fr = hit.argmax(0); return ((fr + V[:, 0] + int(round(t['phase']*60))) % 240)[ok], float(ok.mean())
if __name__ == '__main__':
    o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; X = Xw(l, int(sys.argv[3]) if len(sys.argv) > 3 else 11)
    w = W_(l, X); A = w.any(1); n = w.sum(); print('win', round(float(A.mean()), 3), 'cells', n, 'dens', round(float(n/A.sum()/w.shape[1]), 4)); print(''.join('#' if a else '.' for a in A), w.sum(1).tolist())
    V = g.wins(X, w); age, fr = cross_age(l, V); print('rapid crossed by', round(fr, 2), 'age hist /20f from 0', np.histogram(age, np.arange(0, 241, 20))[0].tolist())
    for nm, v in (('no push1', W_(l, g.z(X, 2))), ('no push2', W_(l, g.z(X, 4))), ('no charger', W_(l, X, charger_on=False))): print(nm, v.sum(), round(float(v.any(1).mean()), 3))
    a = np.arange(0, 300, 2); T = int(l['fuel']*60); h = W_(l, [X[0], a, a*0 + 2*T, a*0, a*0]); print('hold', h.sum(), 'L', h.any(1).mean())
    for nm, k in g.VAR + g.REM: v = W_(g.rm(l, k) if nm[-1] == '-' else g.off(l, k), X); print(nm, 'win %.3f lost %.2f new %.2f' % (v.any(1).mean(), (w & ~v).sum()/n, (v & ~w).sum()/n))
    if len(sys.argv) > 4:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        from matplotlib.patches import Circle, Polygon
        F_ = plt.figure(figsize=(16, 7.6)); ax = F_.add_axes([.03, .04, .96, .95]); P = l['planets'][0]['p']; ax.add_patch(Circle(P, 50, color='tan')); ax.add_patch(Circle(P, 240, fill=False)); ax.add_patch(Circle(l['pulsar'][0]['p'], 24, color='m')); ax.add_patch(Circle(l['charger'][0], 20, color='g')); ax.add_patch(Circle(l['G'], 26, fill=False, color='lime', lw=4))
        for t in l['turret']: e = np.array(t['p']) + t['reach']*g.u(t['aim']); ax.plot(*zip(t['p'], e), 'r-', lw=5 if t.get('strong') else 2); ax.plot(*t['p'], 'rs', ms=14)
        w_ = l['wind'][0]; a = g.u(w_['ang']); b = np.array([-a[1], a[0]]); c = np.array(w_['p']); ax.add_patch(Polygon([c + i*a*w_['size'][0]/2 + j*b*w_['size'][1]/2 for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))], alpha=.3)); ax.arrow(*c, *(a*60), width=5)
        for c in g.full(l)['comet'][:1]: ax.plot([c['p'][0], c['p'][0] + 12*c['v'][0]], [c['p'][1], c['p'][1] + 12*c['v'][1]], 'c--')
        for v in V[np.random.default_rng(0).permutation(len(V))[:40]].tolist(): T_ = g.xy(l, v)[1]; ax.plot(T_[:, 0], T_[:, 1], 'k-', lw=.4)
        T_ = g.xy(l, S)[1]; ax.plot(T_[:, 0], T_[:, 1], 'b-', lw=2); ax.set_xlim(0, 1600); ax.set_ylim(756, 0); plt.savefig(sys.argv[4], dpi=60)
