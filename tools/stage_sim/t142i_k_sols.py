# T142i 해법 고르기: 별 해법(별 잡고 WIN, 연료 안) · 아이템 해법(블루 제트 능력 무효) — 이긴 칸 깊이 최대 + 1f 띠
import os, json, numpy as np
os.environ['AMAX'] = '200'
import t142i_g as g, t142i_k as K, t142i_k_lay as LY, sim37
from scipy.ndimage import distance_transform_edt
STAR = tuple(float(x) for x in os.environ.get('STAR', '1722,228').split(',')); st = (12, 10, 2, 20, 3)
pz = LY.base(); pz['star'] = STAR; os.environ['GMIN0'] = '0'; os.environ['GMAX'] = str(pz['g0'] + 80)
tk = int(pz['fuel']*60)
def pick(l, need_star):
    ax0 = g.axes(l, st); ax = (np.concatenate([np.arange(69, 109, 3), np.arange(228, 241, 3)]),) + tuple(ax0[1:]); ax, o = g.lattice(l, ax=ax); M = (o['res'] == 1) & ((o['got'] > 0) if need_star else True)
    n1 = ax[2][None, None, :, None, None]; n2 = ax[4][None, None, None, None, :]; M &= (n1 + n2 <= tk - 2) & (n2 > 0) & (n1 > 0)
    D = distance_transform_edt(np.pad(M, ((0, 0),)*4 + ((0, 1),)), sampling=(3,) + st[1:])[..., :-1]
    for j in np.argsort(-D, axis=None)[:int(os.environ.get('TOPN', 12))]:
        j = np.unravel_index(j, D.shape); L, a, n, gg, m = (int(ax[k][j[k]]) for k in range(5)); ref = [L, a, n, L + a + n + gg, m]
        b = K.band1(l, ref, star=need_star)
        if min(b) >= 6: return ref, b, round(float(D[j]), 1)
    return None
print('star', pick(pz, True), flush=True)
import sys
if os.environ.get('ONLYSTAR'): sys.exit()
pi = LY.base(); pi['planets'][0]['item'] = 'ability_off'; print('item jet off', pick(pi, False), flush=True)
r = LY.REF; print('base band', K.band1(LY.base(), r))
