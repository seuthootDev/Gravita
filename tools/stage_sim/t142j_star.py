# T142j 별 자리: 퍼즐 구간(웜홀 전) 이긴 칸 궤적 위 점, 기본 해법 길에서 35~90, 몸체와 ≥ 90. 별/WIN(전체 배치 격자 t142j_ev.npz의 W 기준) 0.15~0.35.
import sys, os, copy, numpy as np, sim37, t142i_g as g, t142j_lay as LY
g.W_ = 2160; g.PER = 720; st = (12, 10, 3, 20, 3)
z = np.load('t142j_ev.npz'); W = z['R'] == 1; ax = [z[f'ax{i}'] for i in range(5)]
pz = LY.base(); pz.pop('rail'); pz.pop('fin'); pz['G'] = tuple(LY._l['G']); pz['GR'] = LY._l['GR']; pz['worm'] = []; pz['ast'] = []
pz['planets'] = pz['planets'][:len(LY._l['planets'])]; pz['geo'] = pz['geo'][:len(LY._l['geo'])]; pz['storm'] = []
SOL = (432, 80, 33, 74, 21); r = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
def path(v):
    L, a, n, gg, n2 = v; q, xy = g.tr(pz, L, L + a, n, L + a + n + gg, n2, maxf=L + 1500); return xy
P0 = path(SOL); objs = [np.array(o['p']) for o in pz['planets'] + pz['geo'] + pz['smbh']]
idx = np.argwhere(W); cands = []
for i in idx[r.choice(len(idx), 50, replace=False)]:
    T = path(tuple(int(ax[k][i[k]]) for k in range(5)))
    for p in T[30::15]:
        d = np.min(np.hypot(*(P0 - p).T))
        if 35 < d < 90 and 150 < p[0] < 1300 and 60 < p[1] < 696 and min(np.hypot(*(o - p)) for o in objs) > 90: cands.append(p)
cands = np.array(cands); print('cands', len(cands), flush=True)
os.environ['GMIN0'] = str(max(0, LY.REF[3] - 60)); os.environ['GMAX'] = str(LY.REF[3] + 60)
for c in cands[r.choice(len(cands), min(int(os.environ.get('NC', 12)), len(cands)), replace=False)]:
    lc = dict(pz, star=(float(c[0]), float(c[1]))); _, o = g.lattice(lc, st, ax=tuple(ax)); S = W & (o['got'] > 0)
    print(round(float(S.sum()/W.sum()), 3), [round(float(c[0]), 1), round(float(c[1]), 1)], 'Lwin', round(float(S.any(axis=(1, 2, 3, 4)).mean()), 3), 'depth', round(g.depth(S, st), 1), flush=True)
