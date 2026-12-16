# T132g 마감 표: python t132g_ev.py <json> [star x,y]  — 깊은 기본·별 해법, 별/WIN, 방치·꾹, 끔 비교, 아이템
import sys, json, copy, numpy as np, sim33, t132g_s as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1]))[0][1]
if len(sys.argv) > 2: l['star'] = tuple(map(float, sys.argv[2].split(',')))
LS = np.arange(0, 480, 2); AS = np.arange(60, 480, 2); nmax = int(np.ceil(l['fuel']*60)); NS = np.arange(0, nmax + 2)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
def lat(q, **kw):
    W = np.zeros((len(LS), len(AS), len(NS)), bool); SW = np.zeros_like(W); U = np.zeros(W.shape)
    for i, L in enumerate(LS):
        r = sim33.run(q, L + a, L + a + n, L=int(L), maxf=int(L) + 1400, **kw)
        w = r['res'] == 1; W[i] = w.reshape(len(AS), len(NS)); SW[i] = (w & r['got']).reshape(len(AS), len(NS)); U[i] = r['used'].reshape(len(AS), len(NS))
    return W, SW, U
W, SW, U = lat(l)
hold = np.zeros((len(LS), len(AS)), bool)
for i, L in enumerate(LS): hold[i] = sim33.run(l, L + AS, L + AS + 400, L=int(L), maxf=int(L) + 1400)['res'] == 1
top = W[:, :, -4:].any(axis=2) | hold; Wb = W & ~top[:, :, None]
D = distance_transform_edt(Wb & ~SW, sampling=(2, 2, 1)); j = np.unravel_index(np.argmax(D), D.shape)
Ds = distance_transform_edt(SW & ~top[:, :, None], sampling=(2, 2, 1)); k = np.unravel_index(np.argmax(Ds), Ds.shape)
print('fuel', l['fuel'], 'nmax', nmax, 'W', W.sum(), 'star/WIN', round(SW.sum()/max(W.sum(), 1), 3), 'hold cells', int(hold.sum()), 'of', int(W.any(axis=2).sum()), 'hold-input share', round(hold.sum()*(len(NS))/W.size, 4), 'fuel<=0.9', round((W & (U <= 0.9)).sum()/W.sum(), 3))
print('Lw', round(W.any(axis=(1, 2)).mean(), 3), 'L win list', [int(x) for x in LS[W.any(axis=(1, 2))]][::4])
for (L, A, N, nm, DD, jj) in [(LS[j[0]], AS[j[1]], NS[j[2]], 'base', D, j), (LS[k[0]], AS[k[1]], NS[k[2]], 'star', Ds, k)]:
    r = sim33.run(l, [L + A], [L + A + N], L=int(L), maxf=int(L) + 1400)
    print(nm, 'L', L, 'A', A, 'N', N, 'abs thrust', [int(L + A), int(L + A + N)], 'depth', round(float(DD[jj]), 2), 'res', r['res'][0], 'fr', r['fr'][0], 'got', r['got'][0], 'used', round(float(r['used'][0]), 3), 'seal', r['seal_n'][0], 'lock', r['lock_f'][0], 'cloud_f', r['cloud_f'][0], 'board', r['board_f'][0], 'exit', r['exit_f'][0])
    i = jj[0]; w = W[i]; nn = NS[w[jj[1]]]; aa = AS[w[:, jj[2]]]
    if not W[jj[0]][jj[1]].any(): continue
    print('   at L: N band', nn.min(), nn.max(), len(nn), '| A band (at N)', aa.min(), aa.max(), len(aa), '| L band (A,N)', [int(x) for x in LS[W[:, jj[1], jj[2]]]][:3], '..', int(W[:, jj[1], jj[2]].sum()))
import os
if os.environ.get('QUICK'): sys.exit()
print('idle L', [L for L in range(480) if sim33.run(l, [L], [L], L=L, maxf=L + 1400)['res'][0] == 1][:20])
for nm, kind in [('no deploy', 'deploy'), ('no shell', 'shell'), ('no rail', 'rail'), ('no worm', 'worm'), ('BH gravity_down', 'bh_weak')]:
    q = S.without(l, kind); W2, _, _ = lat(q)
    print(nm, 'W', W2.sum(), 'x', round(W2.sum()/W.sum(), 2), 'keep', round((W2 & W).sum()/W.sum(), 2), 'idle', S.idle_n(q, 2), flush=True)
for nm, it in [('deploy ability_off', 0), ('shell ability_off', 1)]:
    q = copy.deepcopy(l); q['turret'][it]['item'] = 'ability_off'; W2, _, _ = lat(q)
    print(nm, 'W', W2.sum(), 'x', round(W2.sum()/W.sum(), 2), 'idle', S.idle_n(q, 2), flush=True)
