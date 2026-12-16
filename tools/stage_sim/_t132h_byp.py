import numpy as np, sim33, t132h_lay as Y
As = np.arange(0, 330, 6); Ns = np.arange(1, 42, 2)
AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
def win1(lay):
    s = ''
    for L in range(0, 300, 3):
        o = sim33.run(lay, np.r_[L, L+AA], np.r_[L, L+AA+NN], L=L, maxf=L+700)
        idle = o['res'][0] == 17; anyc = (o['res'] == 17).mean()
        s += '#' if idle else ('+' if anyc > 0.2 else ('-' if anyc > 0 else '.'))
    return s
print('base   ', win1(Y.main1(room=False)))
l = Y.main1(room=False); l['pulsar'] = []; print('no pu  ', win1(l))
l = Y.main1(room=False); l['turret'] = [t for t in l['turret'] if t['kind'] != 'gun']; print('no gun ', win1(l))
l = Y.main1(room=False); l['turret'] = [t for t in l['turret'] if t['kind'] != 'laser']; print('no las ', win1(l))
