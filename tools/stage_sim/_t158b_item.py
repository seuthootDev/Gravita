# T158b 지름길(층 3): 반복 FRB 무효(ability_off) · 행성 L 약화(weak) · 강화(strong_item) — 창 배율·방치 WIN
import json, copy, numpy as np, t158b_g as g
o, l, _ = json.load(open('t158b_lead3.json'))[0]; T = g.tk(l, 3)
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(0, 720, 4), np.arange(0, 175, 6), np.arange(2, T + 1, 2), indexing='ij')]
def win(l_): return (g.go(l_, [LL, AA, NN], 3)['res'] == 1).sum(), int((g.go(l_, [np.arange(720), 0, 0], 3)['res'] == 1).sum())
b = win(l); print('base', b)
import sim42; print([k for k in sim42.MULT])
for i, p in enumerate(l['planets']):
    if not p: continue
    for it in [k for k in sim42.MULT if k] + ['ability_off']:
        l2 = copy.deepcopy(l); l2['planets'][i]['item'] = it; w = win(l2); print(i, p.get('ab'), p.get('cls'), it, 'x%.2f' % (w[0]/b[0]), 'idle', w[1])
