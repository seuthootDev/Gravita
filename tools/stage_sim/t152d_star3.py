# T152d 별(밀기 둘): 튼튼한 출발 무리(L) 안에서 밀기 둘 표본의 이긴 길로 별 자리를 고르고, 별 해법 5축 띠(L·A1·N1·G·N2, 1f)를 잰다. 기본 해법은 별을 안 먹어야.
# python t152d_star3.py <in.json> <secs> → t152d_sol3.json
import sys, json, math, time, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; t0 = time.time(); r = np.random.default_rng(3); T = int(round(l['fuel']*60)); BD = np.arange(-9, 10)
sol = json.load(open('t152d_sol.json'))['base'][0][3]; SOL = sol + [0, 0]
Lc = np.r_[np.arange(704, 720), np.arange(0, 16), np.arange(344, 376)]; m = 300000
X = [r.choice(Lc, m), r.integers(0, 100, m), r.integers(4, T, m), r.integers(0, 320, m), r.integers(2, 24, m)]; X[4] = np.minimum(X[4], np.maximum(T - X[2], 0))
q = g.go(l, X); w = (q['res'] == 1) & (X[4] > 0); V = np.stack([x[w] for x in X], 1); print('two-push wins', len(V), round(time.time() - t0))
def bands(l_, s, star):
    out = []
    for k in range(5):
        P = np.tile(np.array(s), (19, 1)); P[:, k] = (P[:, k] + BD) % g.PER if k == 0 else np.maximum(P[:, k] + BD, 0)
        z = g.go(l_, P.T); h = (z['res'] == 1) & (z['got'] if star else ~z['got']); i = j = 9
        while h[9] and i > 0 and h[i-1]: i -= 1
        while h[9] and j < 18 and h[j+1]: j += 1
        out.append(int(j-i+1) if h[9] else 0)
    return out
VV = V[r.permutation(len(V))[:2500]]; z = g.go(l, VV.T, trace=True); x = np.array([t[0] for t in z['tr']])[::2]; y = np.array([t[1] for t in z['tr']])[::2]; f = np.arange(len(x))[:, None]*2; x[f >= z['fr'][None]] = np.nan
_, Bp = g.xy(l, SOL); ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G']]; out = []; sp = []
for px in np.arange(200, 1550, 15.):
    for py in np.arange(60, 700, 15.):
        if min(math.dist((px, py), o_) for o_ in ob) < 75 or np.hypot(Bp[:, 0]-px, Bp[:, 1]-py).min() < 45: continue
        hc = np.nanmin(np.hypot(x - px, y - py), 0) < 30
        if 25 <= hc.sum() <= 900: sp.append((px, py, hc))
print('spots', len(sp)); r.shuffle(sp)
for px, py, hc in sp:
    if time.time() - t0 > float(sys.argv[2]): break
    l2 = dict(l, star=(float(px), float(py)))
    if min(bands(l2, SOL, False)[:3]) < 6: continue
    best = max(((min(b), sum(b), b, v.tolist()) for v in VV[hc][r.permutation(int(hc.sum()))[:10]] for b in [bands(l2, v, True)]), key=lambda t: t[:2])
    if best[0] >= 4: out.append((best[0], best[1], (float(px), float(py)), best[2], best[3])); print(out[-1], flush=True)
out.sort(key=lambda t: (-t[0], -t[1])); json.dump(out[:10], open('t152d_sol3.json', 'w'), default=int); print('best', out[:3])
