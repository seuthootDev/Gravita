# T142g Goal 자리 국소 탐색: 좋은 승리 궤적 위 마그네타 곁(< 190) 점 → 방치 WIN(기본·마그네타 무효·요정 약화·각 행성 약화) 0인 것 중 점수 최고
# python t142g_goal.py <layout.json> <out.json> <secs>
import sys, os, json, copy, time, numpy as np, t142g_g as g
l = json.load(open(sys.argv[1])); out = sys.argv[2]; secs = float(sys.argv[3]); t0 = time.time(); st = (12, 10, 2, 20, 3)
ax, o = g.lattice(l, st); W = o['res'] == 1; Ws = g.wins(g.variant(l, 'spr_off'), st); G = g.goodmask(o, W, Ws)
idx = np.argwhere(G); r = np.random.default_rng(int(os.environ.get('SEED', 0))); pm = np.array(g.P(l, 'magnetar')[0]['p'])
pts = []
for j in r.choice(len(idx), min(30, len(idx)), replace=False):
    i, a, n1, gg, n2 = idx[j]; L = int(ax[0][i]); A = L + int(ax[1][a]); B = A + int(ax[2][n1]); A2 = B + int(ax[3][gg]); N2 = int(ax[4][n2])
    q, xy = g.tr(l, L, A, B - A, A2, N2)
    pts += [p for p in xy[::6] if np.hypot(*(p - pm)) < 190 and g.inside(p, 70) and g.far(l, p, 100)]
pts = np.array(pts); print('pts', len(pts))
def idle_bad(q):
    vs = [q, g.variant(q, 'mgr_off')]
    for i, p in enumerate(q['planets']):
        for it in ('gravity_down', 'gravity_off'):
            v = copy.deepcopy(q); v['planets'][i]['item'] = it; vs.append(v)
    return any(g.idle_any(v, 1) for v in vs)
best = []
for j in r.permutation(len(pts)):
    if time.time() - t0 > secs: break
    q = copy.deepcopy(l); q['G'] = g.rd(pts[j])
    if idle_bad(q): print('idle', q['G'], flush=True); continue
    _, o2 = g.lattice(q, st); W2 = o2['res'] == 1; Ws2 = g.wins(g.variant(q, 'spr_off'), st); G2 = g.goodmask(o2, W2, Ws2)
    if not G2.any(): continue
    Wm = g.wins(g.variant(q, 'mgr_off'), st)
    s = dict(G=q['G'], good=int(G2.sum()), Lw=round(float(G2.any(axis=(1, 2, 3, 4)).mean()), 3), LwA=round(float(W2.any(axis=(1, 2, 3, 4)).mean()), 3),
             sbyp=round(float((W2 & Ws2).sum()/max(W2.sum(), 1)), 3), d=g.depth(G2, st), mgr=round(float(Wm.any(axis=(1, 2, 3, 4)).mean()), 3))
    s['score'] = s['d']**2*np.log1p(s['good'])*min(1, s['Lw']/0.15)*max(0.05, 1 - 5*max(0, s['Lw'] - 0.38))*(1.1 - s['sbyp'])*max(0.1, min(1.0, (s['mgr'] - s['Lw'])/0.1))
    print(s, flush=True); best.append(s); best.sort(key=lambda x: -x['score']); json.dump(best[:10], open(out, 'w'), default=float)
