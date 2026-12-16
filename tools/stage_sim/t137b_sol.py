# T137b(= t137a_sol 복사) 해법 뽑기: python t137a_sol.py <lay.json> x,y → 기본(별 없음)·별·아이템(용암 무효) 가장 깊은 입력, 엔진용 thrust
import sys, json, copy, numpy as np, sim34, t137b_g as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); l['star'] = tuple(map(float, sys.argv[2].split(','))); ST = (2, 2, 1)
ax, o = S.lattice(l, ST, A=(0, 120)); W = o['res'] == 1; got = W & o['got']
lo = S.variant(l, __import__('os').environ.get('ITEM', 'pulsar_off')); ox = S.lattice(lo, ST, A=(0, 120))[1]; WI = (ox['res'] == 1) & ~W
def deep(M):
    D = distance_transform_edt(np.pad(M, ((0, 0), (0, 0), (0, 1))), sampling=ST)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
    return round(float(D[j]), 1), tuple(int(ax[k][j[k]]) for k in range(3)), j
print('W', int(W.sum()), 'star/WIN', round(float(got.sum()/W.sum()), 3), 'item-only', int(WI.sum()))
for nm, M, lay in (('base', W & ~got, l), ('star', got, l), ('item', WI, lo)):
    d, (L, A, N), j = deep(M); q = sim34.run(lay, [L + A], [L + A + N], L=L, maxf=L + 1500)
    print(nm, 'depth', d, 'L A N', (L, A, N), 'launch', L, 'thrust', [L + A, L + A + N], 'res', q['res'][0], 'fr', q['fr'][0], 'got', q['got'][0], 'fuel_left', round(float(1 - q['used'][0]), 3), 'heat', round(float(q['peak_heat'][0]), 3),
          '| N band', ax[2][M[j[0], j[1]]].min(), ax[2][M[j[0], j[1]]].max(), '| A band', ax[1][M[j[0], :, j[2]]].min(), ax[1][M[j[0], :, j[2]]].max(), '| L n', int(M[:, j[1], j[2]].sum()))
