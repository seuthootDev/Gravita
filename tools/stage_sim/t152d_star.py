# T152d 기본 해법 + 별 자리(t147i_star 틀, 본 맵 2 밀기 하나). python t152d_star.py <in.json> <secs> → t152d_sol.json
import sys, json, time, math, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(5); t0 = time.time(); T = int(round(l['fuel']*60)); BD = np.arange(-9, 10)
a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, T + 1, 2))]; Ls = np.arange(0, g.PER, 2); F_ = g.fl_((Ls, a, n, a*0, a*0)); q = g.go(l, F_); w = q['res'] == 1
V = np.stack([x[w] for x in F_[:3]], 1); print('wins', len(V), 'win L %.3f' % (len(set(V[:, 0].tolist()))/len(Ls)), 'fuel used', np.percentile(q['used'][w], [0, 50, 100]).round(2))
def bands(l_, s, star=False):  # L·A·N 1f 띠
    out = []
    for k in range(3):
        P = np.tile(np.array(list(s) + [0, 0]), (19, 1)); P[:, k] += BD
        if k == 1: P[:, 2] -= BD   # 밀기 시작만 옮김(끝 고정)이 아니라 A만 옮김 → N 그대로
        P[:, 2] = np.maximum(P[:, 2], 0) if k != 1 else np.array(list(s) + [0, 0])[2]; P[:, 1] = np.maximum(P[:, 1], 0); P[:, 0] %= g.PER
        z = g.go(l_, P.T); h = (z['res'] == 1) & (z['got'] if star else ~z['got'] if 'star' in l_ else True); i = j = 9
        while h[9] and i > 0 and h[i-1]: i -= 1
        while h[9] and j < 18 and h[j+1]: j += 1
        out.append(int(j-i+1) if h[9] else 0)
    return out
P = sorted([(min(b), sum(b), b, V[i].tolist()) for i in r.permutation(len(V))[:120] for b in [bands(l, V[i])]], reverse=True); print('base', *P[:5], sep='\n  '); SOL = P[0][3]
z = g.go(l, (V[:, 0], V[:, 1], V[:, 2], V[:, 0]*0, V[:, 0]*0), trace=True); x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); f = np.arange(len(x))[:, None]; x[f >= z['fr'][None]] = np.nan; x = x[::2]; y = y[::2]
_, B = g.xy(l, SOL + [0, 0]); ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G']]; C = []
for px in np.arange(300, 1550, 18.):
    for py in np.arange(60, 700, 18.):
        if min(math.dist((px, py), o_) for o_ in ob) < 80 or np.hypot(B[:, 0]-px, B[:, 1]-py).min() < 45: continue
        zz = np.nanmin(np.hypot(x - px, y - py), 0) < 33; s = zz.mean()
        if .15 <= s <= .35: C.append((float(px), float(py), float(s), zz))
print('spots', len(C)); out = []
for px, py, s, zz in [C[i] for i in r.permutation(len(C))]:
    if time.time() - t0 > float(sys.argv[2]): break
    l2 = dict(l, star=(px, py)); VV = V[zz]
    if bands(l2, SOL) != bands(l, SOL): continue   # 기본 해법이 별을 먹으면 안 됨
    b = max(((min(b), sum(b), b, VV[i].tolist()) for i in r.permutation(len(VV))[:int(__import__("os").environ.get("NSS", 14))] for b in [bands(l2, VV[i], True)]), key=lambda t: t[:2]); out.append((b[0], b[1], (px, py), round(s, 3), b[2], b[3]))
out.sort(key=lambda t: (-t[0], -t[1])); [print(o_) for o_ in out[:8]]; json.dump(dict(base=P[:5], star=out[:10]), open('t152d_sol.json', 'w'), default=int)
