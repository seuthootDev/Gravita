# T132i 마감 표: python t132i_ev.py <lay.json> [x,y 별] — 깊은 기본·별 해법, 별/WIN, 갈래별 출발 창, 방치·꾹, 끔 비교
import sys, os, json, copy, numpy as np, sim33, t132i_s as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1]))
if len(sys.argv) > 2: l['star'] = tuple(map(float, sys.argv[2].split(',')))
ST = tuple(int(x) for x in os.environ.get('ST', '3,2,4,2').split(','))
A2W = tuple(int(x) for x in os.environ.get('A2W', '40,900').split(','))
ax, res, used, br = S.lattice(l, ST, A2=A2W); W = res == 1; nm = int(np.ceil(l['fuel']*60)); P = S.per(l)
def gotlat(l):
    LS, N1S, A2S, N2S = ax; G = np.zeros(W.shape, bool)
    n1, a2, n2 = np.meshgrid(N1S, A2S, N2S, indexing='ij'); n1 = n1.ravel(); a2 = a2.ravel(); n2 = n2.ravel()
    for i, L in enumerate(LS):
        q = sim33.run(l, L + 0*n1, L + n1, L=int(L), A2=L + a2, B2=L + a2 + n2, maxf=int(L) + 1500); G[i] = (q['got'] & (q['res'] == 1)).reshape(G.shape[1:])
    return G
SW = gotlat(l) if l.get('star') else np.zeros_like(W)
up = (br & 1) == 1; dn = (br & 3) == 2
print('fuel', l['fuel'], 'nm', nm, 'P', P, 'W', int(W.sum()), 'star/WIN', round(SW.sum()/max(W.sum(), 1), 3), 'up', int((W & up).sum()), 'upcap', int((W & ((br & 5) == 5)).sum()), 'dn', int((W & dn).sum()), 'none', int((W & ~up & ~dn).sum()))
print('Lw', round(W.any(axis=(1, 2, 3)).mean(), 3), 'Lw up', round((W & up).any(axis=(1, 2, 3)).mean(), 3), 'Lw dn', round((W & dn).any(axis=(1, 2, 3)).mean(), 3), 'fuel<=0.9', round((W & (used <= 0.9)).sum()/W.sum(), 3))
top = W[..., -3:].any(axis=3); print('top share (N2 tank end wins)', round(float(top.sum()/max(W.any(axis=3).sum(), 1)), 3))
Wb = W & ~top[..., None]
for nm_, M in (('base-up', Wb & ~SW & up), ('base-dn', Wb & ~SW & dn), ('star', SW & ~top[..., None])):
    if not M.any(): print(nm_, 'none'); continue
    D = distance_transform_edt(M, sampling=ST); j = np.unravel_index(np.argmax(D), D.shape); v = [int(ax[k][j[k]]) for k in range(4)]
    L, N1, A2, N2 = v; q = sim33.run(l, [L], [L + N1], L=L, A2=[L + A2], B2=[L + A2 + N2], maxf=L + 1500)
    w = W[j[0], j[1], j[2]]; nn = ax[3][w]; a = ax[2][W[j[0], j[1], :, j[3]]]; n1 = ax[1][W[j[0], :, j[2], j[3]]]; ll = ax[0][W[:, j[1], j[2], j[3]]]
    print(nm_, 'L N1 A2 N2', v, 'thrust', [L, L + N1], [L + A2, L + A2 + N2], 'depth', round(float(D[j]), 1), 'res', q['res'][0], 'fr', q['fr'][0], 'got', q['got'][0], 'used', round(float(q['used'][0]), 3),
          'cap', q['cap_n'][0], 'frost', q['frost_f'][0], 'spr', q['sprite_f'][0], 'heat', round(float(q['peak_heat'][0]), 2), 'frb', q['frb_n'][0])
    print('    bands: N2', nn.min(), nn.max(), '| A2', a.min(), a.max(), len(a), '| N1', n1.min(), n1.max(), '| L', list(ll))
if os.environ.get('QUICK'): sys.exit()
print('idle L', [L for L in range(P) if sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1])
for nm_, what in (('no geo', 'geo'), ('no ice', 'ice'), ('no fire', 'fire'), ('no sprite', 'sprite'), ('no frb', 'frb'), ('no tanker', 'tanker')):
    W2 = S.lattice(S.without(l, what), ST, A2=A2W)[1] == 1
    print(nm_, 'W x', round(W2.sum()/W.sum(), 2), 'changed', round((W2 ^ W).sum()/W.sum(), 2), 'idle', sum(int(sim33.run(S.without(l, what), [L], [L], L=L, maxf=L + 1500)['res'][0] == 1) for L in range(0, P, 2)), flush=True)
