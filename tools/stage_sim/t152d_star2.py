# T152d 별 자리(튼튼한 무리 안에서): 본 맵 2 이긴 칸 중 L 띠 ≥ 6인 칸들의 길에서 별 자리를 고르고, 별 해법·기본 해법 띠(L·A·N 1f)를 잰다. python t152d_star2.py <in.json> → t152d_sol.json
import sys, json, math, numpy as np, t152d_g as g
from t147d_join import rl
o, l, S = json.load(open(sys.argv[1]))[0]; w = np.load('_t152d_w2.npy'); T = int(round(l['fuel']*60)); A = np.arange(0, 151, 3); N = np.arange(2, T + 1, 2); BD = np.arange(-9, 10)
R0 = rl(w, 0, True); cl = np.argwhere(R0 >= 6); V = np.stack([cl[:, 0], A[cl[:, 1]], N[cl[:, 2]]], 1); print('cluster', len(V))
def bands(l_, s, star=None):
    out = []
    for k in range(3):
        P = np.tile(np.array(list(s) + [0, 0]), (19, 1)); P[:, k] = np.maximum(P[:, k] + BD, 0) if k else (P[:, k] + BD) % g.PER
        z = g.go(l_, P.T); h = z['res'] == 1
        if star is not None: h &= z['got'] if star else ~z['got']
        i = j = 9
        while h[9] and i > 0 and h[i-1]: i -= 1
        while h[9] and j < 18 and h[j+1]: j += 1
        out.append(int(j-i+1) if h[9] else 0)
    return out
B = sorted([(min(b), sum(b), b, v.tolist()) for v in V for b in [bands(l, v)]], reverse=True); print('base top', B[:4]); SOL = B[0][3]
wi = np.argwhere(w); WV = np.stack([wi[:, 0], A[wi[:, 1]], N[wi[:, 2]]], 1)
z = g.go(l, (WV[:, 0], WV[:, 1], WV[:, 2], WV[:, 0]*0, WV[:, 0]*0), trace=True); x = np.array([t[0] for t in z['tr']])[::2]; y = np.array([t[1] for t in z['tr']])[::2]; f = np.arange(len(x))[:, None]*2; x[f >= z['fr'][None]] = np.nan
zc = g.go(l, (V[:, 0], V[:, 1], V[:, 2], V[:, 0]*0, V[:, 0]*0), trace=True); xc = np.array([t[0] for t in zc['tr']])[::2]; yc = np.array([t[1] for t in zc['tr']])[::2]; fc = np.arange(len(xc))[:, None]*2; xc[fc >= zc['fr'][None]] = np.nan
_, Bp = g.xy(l, SOL + [0, 0]); ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G']]; out = []
for px in np.arange(200, 1550, 12.):
    for py in np.arange(60, 700, 12.):
        if min(math.dist((px, py), o_) for o_ in ob) < 75 or np.hypot(Bp[:, 0]-px, Bp[:, 1]-py).min() < 42: continue
        hc = np.nanmin(np.hypot(xc - px, yc - py), 0) < 30
        if not hc.any(): continue
        s = float((np.nanmin(np.hypot(x - px, y - py), 0) < 30).mean())
        if not .12 <= s <= .38: continue
        l2 = dict(l, star=(px, py)); bb = bands(l2, SOL, False)
        if min(bb) < 6: continue
        best = max(((min(b), sum(b), b, v.tolist()) for v in V[hc][np.random.default_rng(0).permutation(int(hc.sum()))[:16]] for b in [bands(l2, v, True)]), key=lambda t: t[:2])
        if best[0] >= 4: out.append((best[0], best[1], (float(px), float(py)), round(s, 3), best[2], best[3], bb)); print(out[-1], flush=True)
out.sort(key=lambda t: (-t[0], -t[1])); json.dump(dict(base=B[:5], star=out[:10]), open('t152d_sol.json', 'w'), default=int); print('best', out[:3])
