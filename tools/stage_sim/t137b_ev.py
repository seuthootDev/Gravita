# T137b 마감 표: python t137b_ev.py <lay.json> [st=2,2,1] [A0,A1] — 이긴 칸 분류, 가장 깊은 해법·띠, 방치·꾹, 끔·무효 비교 (QUICK=1이면 끔 생략)
import sys, os, json, numpy as np, sim34, t137b_g as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); l = l[0][1] if isinstance(l, list) else l
ST = tuple(int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '2,2,1').split(','))
AR = tuple(int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0,300').split(','))
print(json.dumps(l))
ax, o = S.lattice(l, ST, A=AR); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]
SS = S.steam_start(l, ax, int(ax[1][-1])); good = G & (o['steam'] > 0) & (o['frost'] <= 12) & (o['geo'] > 0) & o['wp']
print('W', int(W.sum()), 'good', int(good.sum()), 'nosteamstart', int((G & ~SS[..., None]).sum()), 'frostW', int((W & (o['frost'] > 0)).sum()), 'nogeo', int((W & (o['geo'] == 0)).sum()), 'nowarp', int((W & ~o['wp']).sum()),
      'idleA', int(W[..., 0].sum()), 'hold', int(W[..., -1].sum()), 'Lw', round(float(good.any(axis=(1, 2)).mean()), 3), 'per', S.per(l), 'nmax', S.nmax(l))
res_c = {int(k): int(v) for k, v in zip(*np.unique(o['res'], return_counts=True))}; print('res counts', res_c)
M = np.pad(good, ((0, 0), (0, 0), (0, 1))); D = distance_transform_edt(M, sampling=ST)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
L, A, N = (int(ax[k][j[k]]) for k in range(3)); print('deepest L A N', (L, A, N), 'depth', round(float(D[j]), 1), 'thrust', [L + A, L + A + N],
      'used', round(float(o['used'][j]), 3), 'steam', int(o['steam'][j]), 'frost', int(o['frost'][j]), 'geo', int(o['geo'][j]), 'heat', round(float(o['heat'][j]), 2), 'fr', int(o['fr'][j]))
print('  bands: N', ax[2][good[j[0], j[1]]].tolist(), '| A', ax[1][good[j[0], :, j[2]]].tolist(), '| L', ax[0][good[:, j[1], j[2]]].tolist())
print('  L with any good', ax[0][good.any(axis=(1, 2))].tolist())
P = S.per(l); print('idle WIN L', [x for x in range(P) if sim34.run(l, [x], [x], L=x, maxf=x + 1500)['res'][0] == 1])
if os.environ.get('QUICK'): sys.exit()
for what in ('ln2_off', 'ln2_ice', 'no_ln2', 'no_fire', 'pulsar_off', 'geo_off', 'no_worm', 'no_L', 'L_down'):
    q = S.variant(l, what); W2 = S.lattice(q, ST, A=AR)[1]['res'] == 1
    print(what, 'W x', round(W2.sum()/W.sum(), 2), 'good kept', round((W2 & good).sum()/max(good.sum(), 1), 2), 'new', int((W2 & ~W).sum()), 'Lw', round(float(W2.any(axis=(1, 2)).mean()), 2),
          'idle', sum(int(sim34.run(q, [x], [x], L=x, maxf=x + 1500)['res'][0] == 1) for x in range(0, P, 2)), flush=True)
