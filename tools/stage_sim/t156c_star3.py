# T156c 별 3: 띠 넓은 승리(별 없이 min 띠 >= 8)를 먼저 고르고 → 그 길 위, 기본 길에서 STAR_R + 12 넘게 떨어진 자리 → 별/WIN · 별 띠(got).
# python t156c_star3.py <secs> [nwin]
import sys, os, json, math, time, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; SOL = [200, 20, 33, 178, 7]; t0 = time.time(); R = G.F.M.STAR_R
X = G.X_(l, m=3000); w, _ = G.Wn(l, X); V = g.wins(X, w); V = V[np.random.default_rng(2).permutation(len(V))]
V2 = V[:3000]; qq = G.go(l, list(V2.T), trace=True); x = G.V_([t[0] for t in qq['tr']]); y = G.V_([t[1] for t in qq['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= qq['fr'][None]] = np.nan
q, TB = G.xy(l, SOL); TB = TB[:int(q['fr'][0])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G'], l['ship']]
RB = []
for v in V[:int(sys.argv[2]) if len(sys.argv) > 2 else 400]:
    b = g.bands(l, v.tolist())
    if min(b) >= int(os.environ.get("RBM", 8)): RB.append(v.tolist())
print('robust wins', len(RB), round(time.time() - t0), flush=True); out = []; seen = set()
for sv in RB:
    if time.time() - t0 > float(sys.argv[1]): break
    qv, T = G.xy(l, sv); T = T[:int(qv['fr'][0])]
    for k in range(sv[1], len(T), 6):
        px, py = round(float(T[k, 0]) / 8) * 8.0, round(float(T[k, 1]) / 8) * 8.0
        if (px, py) in seen: continue
        seen.add((px, py))
        if np.hypot(TB[:, 0] - px, TB[:, 1] - py).min() < R + 12 or not g.inb((px, py), 50) or min(math.dist((px, py), p) for p in ob) < 72 or math.dist((px, py), l['smbh'][0]['p']) < 200: continue
        s = float((np.nanmin(np.hypot(x - px, y - py), 0) < R).mean())
        if not float(os.environ.get('SLO', .1)) <= s <= .35: continue
        b = g.bands(dict(l, star=(px, py)), sv, got=True)
        out.append((min(b), (px, py), round(s, 2), b, sv))
        if min(b) >= 6: print(out[-1], flush=True)
out.sort(key=lambda z: (-z[0], -z[2])); [print('best', z) for z in out[:8]]; print('evaluated', len(out), round(time.time() - t0))
