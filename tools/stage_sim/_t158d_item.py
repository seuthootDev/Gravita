# T158d 지름길(층 3): 아이템(ITEM, 기본 ability_off)을 KEY[IX]에 -> 이김 & 아이템 없이 짐, 띠 큰 것  python _t158d_item.py <키> <번호>
import json, copy, numpy as np, sim43, t158d_fast as F
J = json.load(open('t158d_D.json')); D = J['D']; m3 = sim43.main3(D, 0, 0)
import sys; KEY, IX = sys.argv[1], int(sys.argv[2]); li = copy.deepcopy(m3); import os; li[KEY][IX]['item'] = os.environ.get('ITEM', 'ability_off'); print(KEY, IX, li[KEY][IX].get('kind', li[KEY][IX].get('ab')))
t = int(D['fuel3']*60); Ls = np.arange(0, 360, 4); As = np.arange(0, 300, 6); Ns = np.arange(2, t + 1, 3)
LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
wi = (F.run(li, LL, AA, NN, maxf=1100)['res'] == 1); wo = (F.run(m3, LL, AA, NN, maxf=1100)['res'] == 1)
ok = (wi & ~wo).reshape(len(Ls), len(As), len(Ns)); print('item-only wins', int(ok.sum()), 'item wins', int(wi.sum()), 'base wins', int(wo.sum()))
idle = F.run(li, np.arange(0, 720), 0, 0, maxf=1400)['res']; print('idle with item wins', int((idle == 1).sum()))
from scipy.ndimage import distance_transform_cdt
d = distance_transform_cdt(np.pad(ok, 1), metric='chessboard')[1:-1, 1:-1, 1:-1]; i = np.unravel_index(np.argmax(d), d.shape); print('best', int(Ls[i[0]]), int(As[i[1]]), int(Ns[i[2]]), 'd', int(d[i]))
