# T158a 지름길(층 3, main3(0,0)): 행성마다 아이템(약화·강화·제거·역중력·능력 무효) — 이긴 수 배율·방치 WIN. 설계 = 용암 무효 → 대안 행성 M 약화.
import json, copy, numpy as np, sim42, sim43, t158a_fast as F
J = json.load(open('t158a_D.json')); D = J['D']; lay = sim43.main3(D, 0, 0); T = int(round(D['fuel3']*60))
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(0, 240, 4), np.arange(0, 211, 6), np.arange(2, T + 1, 2), indexing='ij')]
def win(l_): return int((F.run(l_, LL, AA, NN, maxf=900)['res'] == 1).sum()), int((F.run(l_, np.arange(240), 0, 0, maxf=900)['res'] == 1).sum())
b = win(lay); print('base', b, 'items', [k for k in sim42.MULT])
for i, p in enumerate(lay['planets']):
    if p['p'][0] > 2000: continue
    for it in [k for k in sim42.MULT if k] + ['ability_off']:
        if it == 'ability_off' and not p.get('ab'): continue
        l2 = copy.deepcopy(lay); l2['planets'][i]['item'] = it; w = win(l2); print(i, p.get('ab'), p.get('cls'), p['p'], it, 'x%.2f' % (w[0]/max(1, b[0])), 'idle', w[1], flush=True)
