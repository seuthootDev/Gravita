# T152g 4th: star spots whose pickup splits the launch window by L (same pushes). python _t152g4_lsp.py
import sys, json, math, numpy as np, t152g_g as f
g = f.g; o, l, S = json.load(open('t152g_c.json'))[0]; P = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [126, 8, 40, 25]
Ls = np.arange(196, 330); X = [Ls] + [np.full(len(Ls), p) for p in P]
q = f.go(l, X, trace=True); win = q['res'] == 1; print('win L', Ls[win].min(), Ls[win].max(), win.sum())
x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets']] + [l['G'], l['sun'][0]['p']] + [t['p'] for t in l['turret']] + [f.dep_c(t) for t in l['turret'][:2]]
R = g.F.M.STAR_R; out = []
for px in np.arange(60, 1540, 10.):
    for py in np.arange(50, 700, 10.):
        if min(math.dist((px, py), p) for p in ob) < 72 or math.dist((px, py), l['sun'][0]['p']) < 170: continue
        d = np.nanmin(np.hypot(x - px, y - py), 0); h = (d < R) & win
        if h.sum() == 0: continue
        fr_ = h.sum()/win.sum(); nh = win & ~h
        # longest contiguous non-hit and hit runs inside window
        def run(b):
            best = c = 0
            for v in b: c = c + 1 if v else 0; best = max(best, c)
            return best
        out.append((round(fr_, 2), run(h), run(nh), (px, py), round(float(np.nanmin(d[nh])) if nh.any() else -1, 1)))
print(len(out)); print(sorted([z for z in out if z[0] < .98], key=lambda z: -min(z[1], z[2]))[:15])
