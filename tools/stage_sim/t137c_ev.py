# T137c 마감 표: python t137c_ev.py <lay.json> [st=2,2,1] — 이긴 칸 분류, 가장 깊은 해법·띠, 방치, 끔·무효 비교 (QUICK=1이면 끔 생략)
import sys, os, json, numpy as np, sim34, t137c_g as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); l = l[0][1] if isinstance(l, list) else l
ST = tuple(int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '2,2,1').split(','))
print(json.dumps(l))
ax, o = S.lattice(l, ST); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]; good = S.goodmask(o, G)
print('W', int(W.sum()), 'good', int(good.sum()), 'bo<2', int((W & (o['bo'] < 2)).sum()), 'norail', int((W & (o['board'] < 0)).sum()), 'nofrb', int((W & (o['frb'] == 0)).sum()),
      'seal', int((W & (o['seal'] > 0)).sum()), 'spr', int((W & (o['spr'] > 0)).sum()), 'idleA', int(W[..., 0].sum()), 'hold', int(W[..., -1].sum()),
      'Lw', round(float(good.any(axis=(1, 2)).mean()), 3), 'nmax', S.nmax(l))
print('res counts', {int(k): int(v) for k, v in zip(*np.unique(o['res'], return_counts=True))})
M = np.pad(good, ((0, 0), (0, 0), (0, 1))); D = distance_transform_edt(M, sampling=ST)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
L, A, N = (int(ax[k][j[k]]) for k in range(3)); print('deepest L A N', (L, A, N), 'depth', round(float(D[j]), 1), 'thrust', [L + A, L + A + N],
      'used', round(float(o['used'][j]), 3), 'fr', int(o['fr'][j]), 'spr', int(o['spr'][j]), 'heat', round(float(o['heat'][j]), 2))
print('  bands: N', ax[2][good[j[0], j[1]]].tolist(), '| A', ax[1][good[j[0], :, j[2]]].tolist(), '| L', ax[0][good[:, j[1], j[2]]].tolist())
print('  L with any good', ax[0][good.any(axis=(1, 2))].tolist())
print('idle WIN L', [x for x in range(S.per(l)) if sim34.run(l, [x], [x], L=x, maxf=x + 1500)['res'][0] == 1])
if os.environ.get('QUICK'): sys.exit()
for what in ('refl_plain', 'seal_off', 'no_seal', 'frb_off', 'no_frb', 'spr_off', 'no_spr', 'no_rail', 'no_M', 'M_down'):
    q = S.variant(l, what); W2 = S.lattice(q, ST)[1]['res'] == 1
    print(what, 'W x', round(W2.sum()/W.sum(), 2), 'good kept', round((W2 & good).sum()/max(good.sum(), 1), 2), 'new', int((W2 & ~W).sum()), 'Lw', round(float(W2.any(axis=(1, 2)).mean()), 2),
          'idle', sum(int(sim34.run(q, [x], [x], L=x, maxf=x + 1500)['res'][0] == 1) for x in range(0, S.per(l), 2)), flush=True)
