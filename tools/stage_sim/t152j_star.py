# T152j Stage 140 별 자리 · 별 해법 · 지름길(연사 무효) 해법 · 아이템 하나 방치. python t152j_star.py [secs]  (전체 배치 = t152j_lay.full)
import sys, json, copy, time, numpy as np, t152j_lay as Y, t152j_g as g
t0 = time.time(); l0, S, R = Y.load(); L = Y.full(l0, R); MF = 1500; G = g.g; PER = 480
IT = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'); t = L['fuel']*60
def win(lx, got=False): return lambda X: (lambda q: (q['res'] == 1) & (q['got'] if got else True))(Y.go(lx, X, MF))
def bands(lx, v, got=False):
    k, i = G.KI; P = np.tile(np.array(v, int), (len(k), 1)); d = G.BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    h = (win(lx, got)(P.T) & ~bad).reshape(5, 19); out = []
    for r in h[:3]:
        a = b = 9
        while r[9] and a > 0 and r[a-1]: a -= 1
        while r[9] and b < 18 and r[b+1]: b += 1
        out.append(int(b-a+1) if r[9] else 0)
    return out
X = g.X_(l0, 2000, 5); F = G.fl_(X); w = win(L)(F); V = np.stack(F, 1)[w]; V = np.unique(V, axis=0); print('wins', len(V), 'base bands', bands(L, S), round(time.time() - t0), flush=True)
def tr(V, n=420): q = Y.go(L, V.T, n) if False else g.F.run(L, *V.T, maxf=n, trace=True); x = np.array([a[0] for a in q['tr']]); y = np.array([a[1] for a in q['tr']]); return x, y
x, y = tr(V); bx, by = tr(np.array([S])); ob = np.array([p['p'] for p in L['planets']] + [z['p'] for z in L['turret']] + [z['p'] for z in L['worm']] + [L['ship']]); C = []
for px in np.arange(150, 1290, 10.):
    for py in np.arange(50, 706, 8.):
        if np.hypot(*(ob - [px, py]).T).min() < 80: continue
        if np.nanmin(np.hypot(bx - px, by - py)) < 40: continue
        d = np.nanmin(np.hypot(x - px, y - py), 0) < 33; s = d.mean()
        if .12 <= s <= .36: VV = V[d]; sc = np.array([(np.abs(VV[:, :3] - v[:3]) <= (8, 5, 8)).all(1).sum() for v in VV]); C.append((int(sc.max()), px, py, float(s), VV[np.argsort(-sc)[:8]]))
C.sort(key=lambda a: -a[0]); print('spots', len(C), flush=True); out = []
for n, px, py, s, VV in C[:40]:
    if time.time() - t0 > float(sys.argv[1] if len(sys.argv) > 1 else 120): break
    L2 = dict(L, star=(px, py)); b = max(((min(b), sum(min(z, 14) for z in b), b, v.tolist()) for v in VV for b in [bands(L2, v.tolist(), True)]), key=lambda z: z[:2]); out.append((b[0], b[1], (float(px), float(py)), round(s, 2), b[2], b[3]))
out.sort(key=lambda a: (-min(a[0], 9), -a[1])); [print('star', a) for a in out[:5]]
Li = G.off(L, ('turret', 0)); wi = win(Li)(F); N = np.stack(F, 1)[wi & ~w]; N = np.unique(N, axis=0); N = N[np.random.default_rng(0).permutation(len(N))[:40]]
print('item-off window', round(float(wi.reshape(len(X[0]), -1).any(1).mean()), 3), 'base', round(float(w.reshape(len(X[0]), -1).any(1).mean()), 3))
B = sorted(((min(b), sum(min(z, 14) for z in b), b, v.tolist(), round(v[2]/t, 2)) for v in N for b in [bands(Li, v.tolist())]), key=lambda z: (-min(z[0], 9), -z[1])); [print('item', a) for a in B[:4]]
bad = {}; Ls = np.arange(0, PER, 3)
for k in [('planets', i) for i in range(len(L['planets']))] + [('turret', i) for i in range(len(L['turret']))]:
    for it in IT:
        L2 = G.off(L, k, it); n_ = int((Y.go(L2, (Ls, 0, 0, 600, 0), MF)['res'] == 1).sum())
        if n_: bad[f'{k}:{it}'] = n_
print('idle with one item', bad, round(time.time() - t0))
