import json, numpy as np, copy, _inb_s111 as M, t142a_g as S
st = (2, 8, 4, 16, 3)
for nm, l in [('old', json.load(open('t142a_final.json'))), ('new', M.lay())]:
    for v in ('-', 'item'):
        ll = copy.deepcopy(l)
        if v == 'item': ll['comet'][0]['item'] = 'ability_off'
        ax, o = S.lattice(ll, st); W = o['res'] == 1; g = S.goodmask(o, W)
        print(nm, v, 'goodL %', round(100*float(g.reshape(g.shape[0], -1).any(1).mean()), 1), flush=True)
print('idle_any new', S.idle_any(M.lay(), 1))
