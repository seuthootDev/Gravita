# T158b 별(층 3, 밀기 하나): 이긴 입력(L 0..358 걸음 2 · A 0..174 걸음 3 · N 2..T 걸음 2)의 15~35%가 지나는 자리 중 기본 해법(별 안 먹음)·별 해법 3축 띠가 넓은 곳.
# python t158b_star.py -> t158b_star.json
import json, math, time, numpy as np, t158b_g as g
from sim42 import STAR_R
o, l, _ = json.load(open('t158b_lead3.json'))[0]; T = g.tk(l, 3); BASE = (172, 60, 24); BD = np.arange(-9, 10); r = np.random.default_rng(3); t0 = time.time()
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(0, 359, 2), np.arange(0, 175, 3), np.arange(2, T + 1, 2), indexing='ij')]
w = g.go(l, [LL, AA, NN], 3)['res'] == 1; V = np.stack([LL[w], AA[w], NN[w]], 1); print('wins', len(V), round(time.time()-t0), flush=True)
def bands(l_, s, star):
    out = []
    for k in range(3):
        P = np.tile(np.array(s), (19, 1)); P[:, k] = np.maximum(P[:, k] + BD, 0 if k < 2 else 1)
        z = g.go(l_, list(P.T), 3); h = (z['res'] == 1) & (z['got'] if star else ~z['got']); i = j = 9
        while h[9] and i > 0 and h[i-1]: i -= 1
        while h[9] and j < 18 and h[j+1]: j += 1
        out.append(int(j-i+1) if h[9] else 0)
    return out
VV = V[r.permutation(len(V))[:3000]]; z = g.go(l, list(VV.T), 3, trace=True)
x = np.array([t[0] for t in z['tr']])[::2]; y = np.array([t[1] for t in z['tr']])[::2]; f = np.arange(len(x))[:, None]*2; x[f >= z['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets'] if p] + [t['p'] for t in l['turret'] if t] + [l['G'], l['HA'], l['HB']] + [q_['p'] for q_ in l['EB']['worm']] + [l['EA']['planets'][0]['p']]
cand = []
for px in np.arange(100, 1500, 20.):
    for py in np.arange(80, 820, 20.):
        if min(math.dist((px, py), o_) for o_ in ob) < 90: continue
        fr = np.nanmin(np.hypot(x - px, y - py), 0) < STAR_R; fr = fr.mean()
        if .15 <= fr <= .35: cand.append((abs(fr - .25), px, py, fr))
cand.sort(); print('cand', len(cand), round(time.time()-t0), flush=True); out = []
for _, px, py, fr in cand[::max(1, len(cand)//120)]:
    ls = dict(l, star=(px, py)); bb = bands(ls, BASE, False)
    if min(bb) < 6: continue
    zz = g.go(ls, [LL, AA, NN], 3); gw = (zz['res'] == 1) & zz['got']; ratio = gw.sum()/max(1, (zz['res'] == 1).sum())
    if not .15 <= ratio <= .35: continue
    best = None
    for s in np.stack([LL[gw], AA[gw], NN[gw]], 1)[r.permutation(int(gw.sum()))[:25]]:
        sb = bands(ls, tuple(int(v) for v in s), True)
        if best is None or min(sb) > min(best[1]): best = (tuple(int(v) for v in s), sb)
    if best and min(best[1]) >= 6: out.append(dict(p=(float(px), float(py)), ratio=float(ratio), base=bb, star=best[0], sband=best[1])); print(out[-1], round(time.time()-t0), flush=True)
    if time.time() - t0 > 250: break
out.sort(key=lambda d: -min(min(d['base']), min(d['sband']))); json.dump(out, open('t158b_star.json', 'w')); print('n', len(out))
