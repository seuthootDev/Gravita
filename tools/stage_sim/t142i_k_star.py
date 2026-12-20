# T142i 별 자리: 이긴 칸 궤적 위 점, 기본 해법 길에서 35~90, 몸체와 ≥ 90. 별/WIN 0.15~0.35. python t142i_k_star.py <seed>
import sys, os, numpy as np
os.environ['AMAX'] = '200'
import t142i_g as g, t142i_k, t142i_k_lay as LY, sim37
pz = LY.base(); R = LY.REF; st = (12, 10, 2, 20, 3)
os.environ['GMIN0'] = str(pz['g0'] - 80); os.environ['GMAX'] = str(pz['g0'] + 80)
ax, o = g.lattice(pz, st); W = o['res'] == 1; r = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
def path(L, a, n, A2, n2): return g.tr(pz, L, L + a, n, A2, n2)[1]
P0 = path(*R); objs = [np.array(x['p']) for x in pz['planets'] + pz['geo'] + pz['smbh'] + pz['storm']] + [np.array(pz['G'])]
idx = np.argwhere(W); cands = []
for i in idx[r.choice(len(idx), 60, replace=False)]:
    L, a, n, gg, n2 = (int(ax[k][i[k]]) for k in range(5)); T = path(L, a, n, L + a + n + gg, n2)
    for p in T[30::12]:
        d = np.min(np.hypot(*(P0 - p).T))
        if float(os.environ.get('D0', 35)) < d < 90 and 150 < p[0] < 1850 and 60 < p[1] < 696 and min(np.hypot(*(x - p)) for x in objs) > float(os.environ.get('OB', 100)): cands.append(p)
cands = np.array(cands); print('cands', len(cands), flush=True)
for c in cands[r.choice(len(cands), min(int(os.environ.get('NC', 14)), len(cands)), replace=False)]:
    lc = dict(pz, star=(float(c[0]), float(c[1]))); _, o2 = g.lattice(lc, st); S = W & (o2['got'] > 0)
    print(round(float(S.sum()/W.sum()), 3), [round(float(c[0]), 1), round(float(c[1]), 1)], 'Lwin', round(float(S.any(axis=(1, 2, 3, 4)).mean()), 3), 'depth', round(g.depth(S, st), 1), flush=True)
