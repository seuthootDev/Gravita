# T156d 별(t156b_star 사본)(t152i_star 틀, 밀기 하나, 기본·별 해법 모두 L ≤ 300 · 기본 연료 ≤ 90%): 이긴 입력(L 걸음 2 · A 걸음 3 · N 걸음 2)의 15~35%가 지나는 별 자리 중, 기본 해법(별 안 먹음)과 별 해법의 3축 띠(L·A·N, 1f)가 모두 넓은 곳.
# python t156b_star.py <in.json> <secs> → t156d_star.json
import sys, json, math, time, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; t0 = time.time(); r = np.random.default_rng(3); T = g.tk(l); BD = np.arange(-9, 10)
Ls = np.arange(0, g.PER, 2); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, T + 1, 2), indexing='ij')]
q = g.go(l, g.fl_((Ls, a, n, a*0, a*0))); w = q['res'] == 1; X = g.fl_((Ls, a, n, a*0, a*0)); V = np.stack([x[w] for x in X], 1); VA = V.copy(); V = V[(V[:, 0] <= 290) & (V[:, 0] >= 8)]; print('wins L<=290', len(V), 'all', len(VA))
def bands(l_, s, star):
    out = []
    for k in range(3):
        P = np.tile(np.array(s), (19, 1)); P[:, k] = (P[:, k] + BD) % g.PER if k == 0 else np.maximum(P[:, k] + BD, 0 if k == 1 else 1)
        z = g.go(l_, list(P.T)); h = (z['res'] == 1) & (z['got'] if star else ~z['got']); i = j = 9
        while h[9] and i > 0 and h[i-1]: i -= 1
        while h[9] and j < 18 and h[j+1]: j += 1
        out.append(int(j-i+1) if h[9] else 0)
    return out
VV = VA[r.permutation(len(VA))[:4000]]; z = g.go(l, list(VV.T), trace=True); x = np.array([t[0] for t in z['tr']])[::2]; y = np.array([t[1] for t in z['tr']])[::2]; f = np.arange(len(x))[:, None]*2; x[f >= z['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G'], l['ship'], l['pulsar'][0]['p'], tuple(g.dep_c(l['turret'][0]))]; out = []; sp = []
for px in np.arange(150, 1550, 15.):
    for py in np.arange(60, 700, 15.):
        if min(math.dist((px, py), o_) for o_ in ob) < 80 or math.dist((px, py), l['GE_']['p']) < l['GE_']['r'] + 30 or abs(math.dist((px, py), l['ring']['p']) - l['ring']['r']) < 30: continue
        hc = np.nanmin(np.hypot(x - px, y - py), 0) < g.M.STAR_R
        if .12 <= hc.mean() <= .38: sp.append((px, py, hc))
print('spots', len(sp)); r.shuffle(sp)
for px, py, hc in sp:
    if time.time() - t0 > float(sys.argv[2]): break
    l2 = dict(l, star=(float(px), float(py))); nb = [v.tolist() for v in VV[~hc] if v[2] <= 0.9*T and 8 <= v[0] <= 290]; nb = [nb[i] for i in r.permutation(len(nb))[:6]]
    base = max(((min(b), sum(b), b, v) for v in nb for b in [bands(l2, v, False)]), key=lambda t: t[:2])
    if base[0] < 6: continue
    best = max(((min(b), sum(b), b, v.tolist()) for v in VV[hc][r.permutation(int(hc.sum()))[:int(__import__('os').environ.get('NST', 30))]] for b in [bands(l2, v, True)]), key=lambda t: t[:2])
    if best[0] >= 5: out.append((best[0], best[1], (float(px), float(py)), round(float(hc.mean()), 3), best[2], best[3], base[2], base[3])); print(out[-1], flush=True)
out.sort(key=lambda t: (-t[0], -t[1])); json.dump(out[:10], open('t156d_star.json', 'w'), default=int); print('best', out[:3])
