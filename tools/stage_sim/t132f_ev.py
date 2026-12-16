# T132f 마감 표: 깊은 기본·별 해법, 별/WIN, 방치·꾹, 끔 비교, 아이템(지름길 후보)
import sys, json, copy, numpy as np, sim33
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1]))[0][1]; l['star'] = tuple(map(float, sys.argv[2].split(','))) if len(sys.argv) > 2 else (1200.0, 580.0)
LS = np.arange(0, 240, 2); AS = np.arange(120, 360, 2); nmax = int(np.ceil(l['fuel']*60)); NS = np.arange(0, nmax+2)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
def lat(q, **kw):
    W = np.zeros((len(LS), len(AS), len(NS)), bool); SW = np.zeros_like(W); U = np.zeros(W.shape)
    for i, L in enumerate(LS):
        r = sim33.run(q, L+a, L+a+n, L=int(L), maxf=int(L)+1000, **kw)
        w = r['res'] == 1; W[i] = w.reshape(len(AS), len(NS)); SW[i] = (w & r['got']).reshape(len(AS), len(NS)); U[i] = r['used'].reshape(len(AS), len(NS))
    return W, SW, U
def idleL(q, **kw): return [int(L) for L in range(240) if sim33.run(q, [L], [L], L=L, maxf=L+1000, **kw)['res'][0] == 1]
W, SW, U = lat(l)
top = W[:, :, -3:].any(axis=2); Wb = W & ~top[:, :, None]
D = distance_transform_edt(Wb & ~SW, sampling=(2, 2, 1)); j = np.unravel_index(np.argmax(D), D.shape)
Ds = distance_transform_edt(SW & ~top[:, :, None], sampling=(2, 2, 1)); k = np.unravel_index(np.argmax(Ds), Ds.shape)
print('fuel', l['fuel'], 'nmax', nmax, 'W', W.sum(), 'star/WIN', round(SW.sum()/W.sum(), 3), 'hold(L,A)', top.sum(), 'hold WIN', W[:, :, -1].sum(), 'fuel<=0.9', round((W & (U <= 0.9)).sum()/W.sum(), 3))
print('Lw any', round(W.any(axis=(1, 2)).mean(), 3), 'Lw bounded-thick', round((D >= 3).any(axis=(1, 2)).mean(), 3), 'idle L', idleL(l))
for (L, A, N, nm) in [(LS[j[0]], AS[j[1]], NS[j[2]], 'base'), (LS[k[0]], AS[k[1]], NS[k[2]], 'star')]:
    r = sim33.run(l, [L+A], [L+A+N], L=int(L), maxf=int(L)+1000)
    print(nm, 'L', L, 'A', A, 'N', N, 'depth', round(float((D if nm == 'base' else Ds)[(j if nm == 'base' else k)]), 2), 'res', r['res'][0], 'fr', r['fr'][0], 'got', r['got'][0], 'used', round(float(r['used'][0]), 3), 'frz', r['frz_n'][0], 'lock', r['lock_f'][0], 'gun_f', r['gun_f'][0], 'mag_f', r['mag_f'][0])
def wo(kind=None, ab=None, item=None, pitem=None):
    q = copy.deepcopy(l)
    if kind: q['turret'] = [t for t in q['turret'] if t['kind'] != kind]
    if ab is not None: q['planets'][ab].pop('ab')
    if item: [t for t in q['turret'] if t['kind'] == item[0]][0]['item'] = item[1]
    if pitem: q['planets'][pitem[0]]['item'] = pitem[1]
    return q
for nm, q in [('no freeze', wo('freeze')), ('no laser', wo('laser')), ('no gun', wo('gun')), ('mag ab off', wo(ab=1)), ('tgf ab off', wo(ab=2)),
              ('ITEM freeze ability_off', wo(item=('freeze', 'ability_off'))), ('ITEM laser ability_off', wo(item=('laser', 'ability_off'))),
              ('ITEM mag ability_off', wo(pitem=(1, 'ability_off'))), ('ITEM tgf ability_off', wo(pitem=(2, 'ability_off'))),
              ('ITEM M gravity_down', wo(pitem=(0, 'gravity_down'))), ('ITEM mag gravity_down', wo(pitem=(1, 'gravity_down')))]:
    W2, _, _ = lat(q)
    print(nm, 'W', W2.sum(), 'x', round(W2.sum()/W.sum(), 2), 'keep', round((W2 & W).sum()/W.sum(), 2), 'idle L', len(idleL(q)), 'Lw', round(W2.any(axis=(1, 2)).mean(), 2), flush=True)
