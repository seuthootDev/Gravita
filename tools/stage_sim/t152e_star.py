# T152e Stage 135 별 자리 · 별 해법 · 지름길(연사 무효) 해법 · 아이템 하나 방치. python t152e_star.py [secs]  (ORD=B)
import sys, json, copy, time, numpy as np, t152e_g as g, t152e_lay as Y
t0 = time.time(); l0, S, R = Y.load(); c = json.load(open('t152e_c.json')); L = Y.full(l0, R, tuple(c['sun'])); MF = 2000
IT = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'); t = L['fuel']*60
def win(lx, got=False): return lambda X: (lambda q: (q['res'] == 1) & (q['got'] if got else True))(g.go(lx, X, MF))
def bands(lx, v, got=False):
    k, i = g.KI; P = np.tile(np.array(v, int), (len(k), 1)); d = g.BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= g.PER
    h = (win(lx, got)(P.T) & ~bad).reshape(5, 19); out = []
    for r in h:
        a = b = 9
        while r[9] and a > 0 and r[a-1]: a -= 1
        while r[9] and b < 18 and r[b+1]: b += 1
        out.append(int(b-a+1) if r[9] else 0)
    return out
X = Y.wideX(l0, 2000, 5); F = g.fl_(X); w = win(L)(F); V = np.stack(F, 1)[w]; V[:, 0] %= 240; V = np.unique(V, axis=0); print('wins', len(V), round(time.time() - t0), flush=True)
def tr(V, n=420): q = g.go(L, V.T, n, trace=True); x = np.array([a[0] for a in q['tr']]); y = np.array([a[1] for a in q['tr']]); return x, y
x, y = tr(V); bx, by = tr(np.array([S])); ob = np.array([p['p'] for p in L['planets']] + [z['p'] for z in L['turret']] + [z['p'] for z in L['smbh']] + [z['p'] for z in L['worm']] + [L['ship']]); C = []
for px in np.arange(150, 1330, 10.):
    for py in np.arange(50, 706, 8.):
        if np.hypot(*(ob - [px, py]).T).min() < 80 or np.hypot(*(np.array(L['smbh'][0]['p']) - [px, py])) < 230: continue
        if np.nanmin(np.hypot(bx - px, by - py)) < 40: continue
        d = np.nanmin(np.hypot(x - px, y - py), 0) < 33; s = d.mean()
        if .12 <= s <= .36: VV = V[d]; sc = np.array([(np.abs(VV[:, 1:] - v[1:]) <= (8, 5, 8, 5)).all(1).sum() for v in VV]); C.append((int(sc.max()), px, py, float(s), VV[np.argsort(-sc)[:8]]))
C.sort(key=lambda a: -a[0]); print('spots', len(C), flush=True); out = []
for n, px, py, s, VV in C[:40]:
    if time.time() - t0 > float(sys.argv[1] if len(sys.argv) > 1 else 120): break
    L2 = dict(L, star=(px, py)); b = max(((min(b), sum(min(z, 14) for z in b), b, v.tolist()) for v in VV for b in [bands(L2, v.tolist(), True)]), key=lambda z: z[:2]); out.append((b[0], b[1], (float(px), float(py)), round(s, 2), b[2], b[3]))
out.sort(key=lambda a: (-min(a[0], 9), -a[1])); [print('star', a) for a in out[:5]]
# 지름길 = 연사 무효: 연사를 끄면만 이기는 입력 중 띠 넓은 것
Li = g.off(L, ('turret', 0)); wi = win(Li)(F); N = np.stack(F, 1)[wi & ~w]; N[:, 0] %= 240; N = np.unique(N, axis=0); N = N[np.random.default_rng(0).permutation(len(N))[:40]]
B = sorted(((min(b), sum(min(z, 14) for z in b), b, v.tolist(), round((v[2] + v[4])/t, 2)) for v in N for b in [bands(Li, v.tolist())]), key=lambda z: (-min(z[0], 9), -z[1])); [print('item', a) for a in B[:4]]
bad = {}; Ls = np.arange(0, 720, 3)
for k in [('planets', 0), ('planets', 1), ('turret', 0), ('turret', 1), ('turret', 2), ('smbh', 0), ('sun', 0)]:
    for it in IT:
        L2 = g.off(L, k, it); n_ = int((g.go(L2, (Ls, 0, 0, 0, 0), MF)['res'] == 1).sum())
        if n_: bad[f'{k}:{it}'] = n_
print('idle with one item', bad, round(time.time() - t0))
