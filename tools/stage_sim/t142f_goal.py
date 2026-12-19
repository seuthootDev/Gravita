# T142f Goal 자리 국소 탐색: 좋은 해법 궤적 위 점들 중 길 건너뛰기 승리(NB) 0 · 액체질소 무효 방치 WIN 0 · 띠 깊은 자리.
# python t142f_goal.py <src.json> <secs> → t142f_goal.json (상위 10)
import sys, json, time, copy, numpy as np, sim37, t142f_g as g
l0 = json.load(open(sys.argv[1])); secs = float(sys.argv[2]); st = (3, 3, 1); r = np.random.default_rng(0)
ax, o, ex = g.lattice(l0, st); W = o['res'] == 1; Gd = W & (o['board'] >= 0)
pts = []
for i, j, k in np.argwhere(Gd)[::max(1, int(Gd.sum())//40)]:
    L = int(ax[0][i]); A = int(ex[i]) + int(ax[1][j]); N = int(ax[2][k])
    q, xy = g.tr(dict(l0, G=(-999, -999)), L, A, N, maxf=L + 1400)
    kf = int(np.argmin(np.hypot(*(xy - np.array(l0['G'])).T)))
    pts += [xy[x] for x in range(max(0, kf - 120), min(len(xy), kf + 120), 8) if g.inside(xy[x], 60)]
print('cand pts', len(pts), flush=True)
best = []; t0 = time.time()
while time.time() - t0 < secs:
    p = pts[r.integers(len(pts))] + r.normal(0, 10, 2); l = copy.deepcopy(l0); l['G'] = g.rd(p)
    if not g.far(l, p, 100): continue
    a2, o2, e2 = g.lattice(l, st); W2 = o2['res'] == 1; G2 = W2 & (o2['board'] >= 0) & (o2['frost'] > 0) & ~W2[:, :, :1]
    if W2[:, :, 0].any() or G2.sum() < 50: continue
    s = dict(G=int(G2.sum()), NB=int((W2 & (o2['board'] < 0)).sum()), Lw=round(float(W2.any(axis=(1, 2)).mean()), 3), d=round(g.depth(G2, st), 1))
    if s['NB'] or s['Lw'] > 0.4: print(s, flush=True); continue
    wi = g.wins(g.variant(l, 'ln2_off'), (3, 6, 2)); s['idle_i'] = bool(wi[:, :, 0].any())
    s['idle_items'] = 0
    for i_ in range(len(l['planets'])):
        for it in ('gravity_down', 'ability_off', 'gravity_up'):
            q_ = copy.deepcopy(l); q_['planets'][i_]['item'] = it; s['idle_items'] += int(g.idle_any(q_, 2))
    q_ = copy.deepcopy(l); q_['turret'][0]['item'] = 'ability_off'; s['idle_items'] += int(g.idle_any(q_, 2))
    wr = g.wins(g.variant(l, 'rep_off'), (3, 6, 2)); s['rep'] = round(float(wr.any(axis=(1, 2)).mean()), 3)
    s['score'] = s['d']**2*np.log1p(s['G'])*(0.2 if s['idle_i'] else 1.0)*(0.5**s['idle_items'])
    print(s, l['G'], flush=True)
    best.append((s, l)); best.sort(key=lambda o_: -o_[0]['score']); json.dump(best[:10], open('t142f_goal.json', 'w'), default=float)
