# T147j 아이템 하나 + 방치(추력 0): 어느 출발에서도 WIN이면 안 된다. python t147j_idle.py
import copy, numpy as np, t147j_lay as LY
L = LY.base(); Ls = np.arange(0, 3600, 5); bad = {}; n = 0
def idle(L2, k):
    c = int((LY.run(L2, (Ls, 0, 0, 0, 0), 1500)['res'] == 1).sum()); bad.update({k: c} if c else {})
for i in range(8):
    for it in ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'):
        L2 = copy.deepcopy(L); L2['planets'][i]['item'] = it; n += 1; idle(L2, (i, it))
for i in (2, 5): L2 = copy.deepcopy(L); L2['worm'][i]['item'] = 'ability_off'; n += 1; idle(L2, f'worm{i}')
print('idle with one item', n, 'wins', bad)
