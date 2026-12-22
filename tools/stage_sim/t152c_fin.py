# T152b 마감 수치: python t152c_fin.py base|star|item <secs> — t152c_c.json(배치 하나) 기준. 넓은 조작 표본 L 4f 걸음 × 3,000.
import sys, json, time, math, numpy as np, t152c_g as g, t152c_g4 as G4
g.VAR = [('cryo1', ('turret', 0)), ('cryo2', ('turret', 1)), ('frz', ('turret', 2)), ('sprite', ('planets', 1)), ('lava', ('planets', 3)), ('tgf', ('planets', 0))]
g.REM = [('S-', ('planets', 2)), ('refl-', ('refl', 0)), ('frz-', ('turret', 2))]
import os; o, l, S = json.load(open(os.environ.get('F', 't152c_c.json')))[0]; md = sys.argv[1]; secs = float(sys.argv[2]); t0 = time.time()
def Xw(l, seed=11, m=3000, step=4):
    r = np.random.default_rng(seed); T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, m); return [np.arange(0, g.PER, step), I(0, 180), I(3, T + 1), I(0, 340), I(3, T + 1)]
def W_(l, X, **kw): return np.concatenate([g.go(l, g.fl_([x] + list(X[1:])), **kw)['res'].reshape(len(x), -1) for x in np.array_split(X[0], 6)]) == 1
def nf_(l, X):
    o_ = g.F.M.SPRITE_FUEL; g.F.M.SPRITE_FUEL = 0.0
    try: return W_(l, X)
    finally: g.F.M.SPRITE_FUEL = o_
def top(l, V, k=60, **kw): return sorted([(min(min(b), 12), sum(min(x, 15) for x in b), b, v) for _, b, v in g.pick(l, V, k, 500, **kw)], key=lambda x: (-x[0], -x[1]))
X = Xw(l); w = W_(l, X); V = g.wins(X, w); A = w.any(1); n = w.sum()
if md == 'base':
    print('win', round(float(A.mean()), 3), 'cells', n, 'dens', round(float(n/A.sum()/w.shape[1]), 4)); print(''.join('#' if a else '.' for a in A))
    for nm, v in (('no push1', W_(l, g.z(X, 2))), ('no push2', W_(l, g.z(X, 4))), ('no refuel', nf_(l, X))): print(nm, v.sum(), round(float(v.sum()/n), 3), round(float(v.any(1).mean()), 3))
    a = np.arange(0, 300, 2); T = int(round(l['fuel']*60)); h = W_(l, [X[0], a, a*0 + 2*T, a*0, a*0]); print('hold', h.sum(), 'L', h.any(1).mean(), 'idle', g.idle(l))
    for nm, k in g.VAR + g.REM + [('cryo-both', None), ('cryo-orig', None)]: v = W_(G4.off2(l) if nm == 'cryo-both' else G4.orig(l) if nm == 'cryo-orig' else g.rm(l, k) if nm[-1] == '-' else g.off(l, k), X); print(nm, 'win %.3f lost %.2f new %.2f' % (v.any(1).mean(), (w & ~v).sum()/n, (v & ~w).sum()/n))
    q = g.go(l, V.T); print('used hist', np.histogram(q['used'], [0, .5, .7, .8, .9, 1.01])[0], 'N1', np.histogram(V[:, 2], 8)[0], 'N2', np.histogram(V[:, 4], 8)[0])
    keep = q['used'] <= .9; B = top(l, V[keep])[:6]; [print('base', x, g.go(l, [[y] for y in x[3]])['used'].round(2)) for x in B]
elif md == 'item':  # 아이템 하나가 창을 1.2배 넘게 넓히고 방치 WIN이 없는지
    its = [(('planets', i), it) for i in range(4) for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert')] + [(k, 'ability_off') for _, k in g.VAR]
    for k, it in its:
        l2 = g.off(l, k, it); v = W_(l2, X); print(k, it, 'win %.3f x%.2f idle %d' % (v.any(1).mean(), v.any(1).mean()/A.mean(), g.idle(l2, 2)))
else:  # 별 자리 + 별 해법
    SOL = json.loads(sys.argv[3]); _, T = g.xy(l, SOL); ob = [p['p'] for p in l['planets']] + [l['G'], l['refl'][0]['p']] + [t['p'] for t in l['turret']]
    V = V[V[:, 2] < int(round(l['fuel']*60))] if os.environ.get('NH') else V  # NH=1: 꾹 무리(N1 = 탱크 전부) 빼고 별 자리
    V2 = V[np.random.default_rng(1).permutation(len(V))[:3000]]; q = g.go(l, V2.T, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan; C = []
    for px in np.arange(300, 1500, 10.):
        for py in np.arange(50, 700, 10.):
            if min(math.dist((px, py), p) for p in ob) < float(os.environ.get('OD', 72)) or np.hypot(T[:, 0]-px, T[:, 1]-py).min() < float(os.environ.get('BD', 40)): continue
            s = float((np.nanmin(np.hypot(x - px, y - py), 0) < g.F.M.STAR_R).mean())
            if .15 <= s <= .35: C.append((px, py, s))
    print('spots', len(C)); out = []; r = np.random.default_rng(0)
    for i in r.permutation(len(C)):
        if time.time() - t0 > secs: break
        px, py, s = C[i]; l2 = dict(l, star=(px, py)); Wv = V2[g.go(l2, V2.T)['got']]
        if len(Wv) < 5: continue
        b = top(l2, Wv, 30, got=True)[0]; out.append((b[0], b[1], (px, py), round(s, 2), b[2], b[3]))
    out.sort(key=lambda x: (-x[0], -x[1])); [print('star', x) for x in out[:6]]
