# T156e Stage 145 별 자리 · 별 해법 · 지름길(연사 무효 / 대안 거성 약화) 해법 · 아이템 하나 방치. python t156e_star.py [secs]  (전체 배치 = t156e_lay.full)
import sys, json, copy, time, numpy as np, t156e_lay as Y, t156e_g as g
import os; t0 = time.time(); l0, S, R = Y.load(); S0 = S; S = json.loads(os.environ.get('BASE', '[9, 89, 18, 177, 9]')); L = Y.full(l0, R); MF = 1500; PER = g.PER
IT = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'); t = L['fuel']*60
def off(l, k, it='ability_off'): l = copy.deepcopy(l); (l['cs'] if k == 'cs' else l[k[0]][k[1]])['item'] = it; return l
def win(lx, got=False): return lambda X: (lambda q: (q['res'] == 1) & (q['got'] if got else True))(Y.go(lx, X, MF))
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(lx, v, got=False):  # g.bands와 같은 흔들기(a1·N1을 흔들면 g를 반대로), 속력 거름 없음
    k, i = KI; P = np.tile(np.array(v, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]
    bad = (P[:, 1:] < 0).any(1) | (P[:, 2] < 1) | (P[:, 4] < 1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    h = (win(lx, got)(list(P.T)) & ~bad).reshape(5, 19); out = []
    for r in h:
        a = b = 9
        while r[9] and a > 0 and r[a-1]: a -= 1
        while r[9] and b < 18 and r[b+1]: b += 1
        out.append(int(b-a+1) if r[9] else 0)
    return out
if __name__ == '__main__':
    X = g.samples(l0, S0, 14400, 11, 80); F = g.fl_(X); w = win(L)(F); V = np.unique(np.stack(F, 1)[w], axis=0); q0 = Y.go(L, [[v] for v in S]); print('base', S, 'res', int(q0['res'][0]), 'used', round(float(q0['used'][0]), 3), 'wins', len(V), 'window', round(float(w.reshape(len(X[0]), -1).any(1).mean()), 3), 'base bands', bands(L, S), round(time.time() - t0), flush=True)
    def tr(V, n=330): q = g.F.run(g.full(L), *V.T, maxf=n, trace=True); return np.array([a[0] for a in q['tr']]), np.array([a[1] for a in q['tr']])
    x, y = tr(V); bx, by = tr(np.array([S])); ob = np.array([p['p'] for p in L['planets']] + [z['p'] for z in L['turret']] + [s['p'] for s in L['sun']] + [L['ship'], L['refl'][0]['p']]); C = []
    for px in np.arange(150, 1350, 10.):
        for py in np.arange(50, 706, 8.):
            if np.hypot(*(ob - [px, py]).T).min() < 90 or np.hypot(px - L['sun'][0]['p'][0], py - L['sun'][0]['p'][1]) < 200: continue
            if np.nanmin(np.hypot(bx - px, by - py)) < 40: continue
            d = np.nanmin(np.hypot(x - px, y - py), 0) < 33; s = d.mean()
            if .15 <= s <= .35: VV = V[d]; sc = np.array([(np.abs(VV - v) <= (8, 8, 5, 8, 5)).all(1).sum() for v in VV]); C.append((int(sc.max()), px, py, float(s), VV[np.argsort(-sc)[:6]]))
    C.sort(key=lambda a: -a[0]); print('spots', len(C), flush=True); out = []
    for n, px, py, s, VV in C[:30]:
        if time.time() - t0 > float(sys.argv[1] if len(sys.argv) > 1 else 150): break
        L2 = dict(L, star=(px, py)); b = max(((min(b), sum(min(z, 14) for z in b), b, v.tolist()) for v in VV for b in [bands(L2, v.tolist(), True)]), key=lambda z: z[:2]); out.append((b[0], b[1], (float(px), float(py)), round(s, 2), b[2], b[3]))
    out.sort(key=lambda a: (-min(a[0], 9), -a[1])); [print('star', a) for a in out[:6]]
    for k, nm in ((('turret', 0), 'laser off'), (('sun', 0), 'giant down')):
        Li = off(L, k, 'ability_off' if nm == 'laser off' else 'gravity_down'); wi = win(Li)(F); N = np.unique(np.stack(F, 1)[wi & ~w], axis=0); N = N[np.random.default_rng(0).permutation(len(N))[:30]]
        print(nm, 'window', round(float(wi.reshape(len(X[0]), -1).any(1).mean()), 3), 'base', round(float(w.reshape(len(X[0]), -1).any(1).mean()), 3), 'new', len(N))
        B = sorted(((min(b), sum(min(z, 14) for z in b), b, v.tolist(), round((v[2] + v[4])/t, 2)) for v in N for b in [bands(Li, v.tolist())]), key=lambda z: (-min(z[0], 9), -z[1])); [print(' item', a) for a in B[:3]]
    bad = {}; Ls = np.arange(0, PER, 2)
    for k in [('planets', i) for i in range(len(L['planets']))] + [('turret', i) for i in range(3)] + [('sun', 0), 'cs']:
        for it in IT:
            n_ = int((Y.go(off(L, k, it), (Ls, 0, 0, 600, 0), MF)['res'] == 1).sum())
            if n_: bad[f'{k}:{it}'] = n_
    print('idle with one item', bad, round(time.time() - t0))
