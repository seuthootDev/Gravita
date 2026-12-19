# T142g 별 자리: 좋은 승리 궤적 위 점(밀기 1 뒤, 물체에서 떨어짐) → 별/WIN 0.15~0.35 중 별 좋은 승리 깊이 최대
# python t142g_star.py <layout.json> <out.json> <secs>
import sys, os, json, copy, time, numpy as np, t142g_g as g
l = json.load(open(sys.argv[1])); out = sys.argv[2]; secs = float(sys.argv[3]); t0 = time.time(); st = (12, 10, 2, 20, 3)
ax, o = g.lattice(l, st); W = o['res'] == 1; Ws = g.wins(g.variant(l, 'spr_off'), st); G = g.goodmask(o, W, Ws)
idx = np.argwhere(G); r = np.random.default_rng(int(os.environ.get('SEED', 0))); pts = []
for j in r.choice(len(idx), min(40, len(idx)), replace=False):
    i, a, n1, gg, n2 = idx[j]; L = int(ax[0][i]); A = L + int(ax[1][a]); B = A + int(ax[2][n1]); A2 = B + int(ax[3][gg]); N2 = int(ax[4][n2])
    q, xy = g.tr(l, L, A, B - A, A2, N2)
    pts += [p for p in xy[B - L::8] if g.inside(p, 60) and g.far(l, p, 90) and np.hypot(*(p - np.array(l['G']))) > 90]
pts = np.array(pts); print('pts', len(pts)); best = []
for j in r.permutation(len(pts)):
    if time.time() - t0 > secs: break
    q = copy.deepcopy(l); q['star'] = g.rd(pts[j])
    _, o2 = g.lattice(q, st); W2 = o2['res'] == 1; S = W2 & o2['got']; sw = float(S.sum()/max(W2.sum(), 1))
    if not (0.15 <= sw <= 0.35): print('sw', round(sw, 3), flush=True); continue
    GS = g.goodmask(o2, W2, Ws) & o2['got']; GB = g.goodmask(o2, W2, Ws) & ~o2['got']
    s = dict(star=q['star'], sw=round(sw, 3), dS=g.depth(GS, st), dB=g.depth(GB, st), nS=int(GS.sum()), LwB=round(float(GB.any(axis=(1, 2, 3, 4)).mean()), 3))
    s['score'] = min(s['dS'], s['dB']) + 0.1*s['dS']; print(s, flush=True); best.append(s); best.sort(key=lambda x: -x['score']); json.dump(best[:10], open(out, 'w'), default=float)
