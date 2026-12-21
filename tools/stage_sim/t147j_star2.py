# T147j 별 자리 고운 탐색: 기본 해법 길에서 35px 이상, 별 먹는 이긴 입력의 띠가 가장 넓은 자리. python t147j_star2.py
import json, time, numpy as np, t147j_lay as LY, t147j_g as g
c = json.load(open('t147j_c.json')); l, S = c['l'], c['S']; L = LY.base(); t0 = time.time(); r = np.random.default_rng(4); T = int(l['fuel']*60)
n = 120000; Y = [r.choice([240, 480, 720, 1440], n), r.integers(45, 125, n), r.integers(5, T+1, n), r.integers(40, 180, n), r.integers(3, T+1, n)]
q = LY.run(L, Y, 1500); w = (q['res'] == 1) & (q['warped'] == 3); V = np.stack([y[w] for y in Y], 1); print('wins', len(V), round(time.time()-t0)); V = V[r.permutation(len(V))[:4000]]
def tr(V): q = LY.run(L, V.T, 1000, trace=True); x = np.array([t[0] for t in q['tr']], np.float32); y = np.array([t[1] for t in q['tr']], np.float32); f = np.arange(len(x))[:, None]; x[f >= q['fr'][None]] = np.nan; return x, y
x, y = tr(V); BS = [[240, 104, 14, 75, 7], [246, 95, 14, 125, 10]]; bx, by = tr(np.array(BS)); ob = np.array([p['p'] for p in L['planets']] + [z['p'] for z in L['worm']] + [z['p'] for z in L['storm']] + [L['G'], L['ship']]); fn = lambda L2: (lambda X: (lambda q: (q['res'] == 1) & q['got'])(LY.run(L2, X, 1500))); C = []
for px in np.arange(430, 1200, 10.):
    for py in np.r_[np.arange(140, 250, 3.), np.arange(560, 724, 3.)]:
        if np.hypot(*(ob - [px, py]).T).min() < 72: continue
        bd = np.nanmin(np.hypot(bx - px, by - py), 0); bi = int(np.argmax(bd))
        if bd[bi] < 34.8: continue
        d = np.nanmin(np.hypot(x - px, y - py), 0) < 32.5; s = float(d.mean())
        if not .13 <= s <= .5: continue
        VV = V[d]; Q = VV[r.permutation(len(VV))[:250]]; sc = np.array([(np.abs(VV[:, 1:] - v[1:]) <= (7, 4, 7, 4)).all(1).sum() for v in Q]); C.append((int(sc.max()), px, py, s, Q[np.argsort(-sc)[:8]], bi, round(float(bd[bi]), 1)))
C.sort(key=lambda a: -a[0]); print('spots', len(C), round(time.time()-t0)); out = []
for n_, px, py, s, Q, bi, bd in C[:90]:
    if time.time() - t0 > 150: break
    L2 = dict(L, star=(px, py)); f = fn(L2); b = max(((min(b), sum(min(z, 14) for z in b), b, v.tolist()) for v in Q for b in [g.bands(l, v.tolist(), f)]), key=lambda z: z[:2]); out.append((b[0], b[1], (float(px), float(py)), round(s, 2), b[2], b[3], 'base', BS[bi], bd))
out.sort(key=lambda a: (-min(a[0], 9), -a[1])); [print(a) for a in out[:10]]
