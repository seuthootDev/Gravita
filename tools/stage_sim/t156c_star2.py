# T156c 별 2: 기본 해법의 밀기 2만 길게 한 변형(급유선 연료를 더 씀) 길 위, 기본 길에서 STAR_R + 12 넘게 떨어진 자리 → 별/WIN · 그 변형의 별 띠(got).
# python t156c_star2.py <secs>
import sys, json, math, time, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; SOL = [200, 20, 33, 178, 7]; t0 = time.time(); R = G.F.M.STAR_R
X = G.X_(l, m=3000); w, _ = G.Wn(l, X); V = g.wins(X, w); V2 = V[np.random.default_rng(1).permutation(len(V))[:3000]]
qq = G.go(l, list(V2.T), trace=True); x = G.V_([t[0] for t in qq['tr']]); y = G.V_([t[1] for t in qq['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= qq['fr'][None]] = np.nan
q, TB = G.xy(l, SOL); TB = TB[:int(q['fr'][0])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G'], l['ship']]; out = []
for a1d in (0, -4, 4):
    for n2 in (12, 16, 20, 25, 30, 35):
        sv = [SOL[0], SOL[1] + a1d, SOL[2], SOL[3] - a1d, n2]; qv, T = G.xy(l, sv)
        if qv['res'][0] != 1: continue
        T = T[:int(qv['fr'][0])]; k2 = sum(sv[1:4])
        for k in range(k2, len(T), 4):
            px, py = float(T[k, 0]), float(T[k, 1])
            if np.hypot(TB[:, 0] - px, TB[:, 1] - py).min() < R + 12 or not g.inb((px, py), 50) or min(math.dist((px, py), p) for p in ob) < 72 or math.dist((px, py), l['smbh'][0]['p']) < 200: continue
            s = float((np.nanmin(np.hypot(x - px, y - py), 0) < R).mean())
            if not .15 <= s <= .35: continue
            l2 = dict(l, star=(px, py)); b = g.bands(l2, sv, got=True); out.append((min(b), (round(px), round(py)), round(s, 2), b, sv)); print(out[-1], flush=True)
            if time.time() - t0 > float(sys.argv[1]): break
out.sort(key=lambda z: -z[0]); [print('best', z) for z in out[:6]]
