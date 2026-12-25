# T156c 별 4 (138 INBOX 2026-12-24 00:00 (D) 방식): 띠 넓은 승리 길(모두 기본 길에서 25px 안) 곁 — 기본 길에서 STAR_R + 3 넘게, 그 승리 길에서 STAR_R - 10 안 → 별/WIN · 별 띠(got).
# python t156c_star4.py <secs>
import sys, os, json, math, time, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; SOL = [200, 20, 33, 178, 7]; t0 = time.time(); R = G.F.M.STAR_R
X = G.X_(l, m=3000); w, _ = G.Wn(l, X); V = g.wins(X, w); V = V[np.random.default_rng(2).permutation(len(V))]
qq = G.go(l, list(V.T), trace=True); x = G.V_([t[0] for t in qq['tr']]); y = G.V_([t[1] for t in qq['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= qq['fr'][None]] = np.nan
q, TB = G.xy(l, SOL); TB = TB[:int(q['fr'][0])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['ship']]
RB = [v.tolist() for v in V if v[0] < 720 and min(g.bands(l, v.tolist())) >= 6]; print('robust', len(RB), round(time.time() - t0), flush=True); out = []
for sv in RB:
    qv, T = G.xy(l, sv); T = T[:int(qv['fr'][0])]
    for k in range(sv[1], len(T) - 2, 3):
        d = T[k + 1, :2] - T[k, :2]; nrm = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9)
        for off in (-32, -28, -24, -20, -16, 16, 20, 24, 28, 32):
            px, py = T[k, 0] + off*nrm[0], T[k, 1] + off*nrm[1]
            if np.hypot(TB[:, 0] - px, TB[:, 1] - py).min() < R + 2 or np.hypot(T[:, 0] - px, T[:, 1] - py).min() > R - 6: continue
            if not g.inb((px, py), 42) or min(math.dist((px, py), p) for p in ob) < float(os.environ.get('OBD', 72)) or math.dist((px, py), l['G']) < float(os.environ.get('GD', 60)) or math.dist((px, py), l['smbh'][0]['p']) < 200: continue
            s = float((np.nanmin(np.hypot(x - px, y - py), 0) < R).mean())
            if s > float(os.environ.get('SHI', .5)): continue
            b = g.bands(dict(l, star=(px, py)), sv, got=True); out.append((min(b), (round(px, 1), round(py, 1)), round(s, 2), b, sv))
            if min(b) >= 6: print(out[-1], flush=True)
    if time.time() - t0 > float(sys.argv[1]): break
out.sort(key=lambda z: (-min(z[0], 8), abs(z[2] - .25))); [print('best', z) for z in out[:8]]; print('evaluated', len(out), round(time.time() - t0))
