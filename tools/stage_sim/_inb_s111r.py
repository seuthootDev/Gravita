import json, numpy as np, time, _inb_s111 as M, t142a_g as S
t = time.time()
for nm, l in [('old', json.load(open('t142a_final.json'))), ('new', M.lay())]:
    ax, o = S.lattice(l, (8, 8, 4, 16, 3)); W = o['res'] == 1
    Lok = W.reshape(W.shape[0], -1).any(1)
    print(nm, 'WIN', int(W.sum()), 'okL', int(Lok.sum()), '/', len(Lok), 'star/WIN', round(float((W & o['got']).sum()/max(W.sum(),1)), 3), round(time.time()-t), 's', flush=True)
