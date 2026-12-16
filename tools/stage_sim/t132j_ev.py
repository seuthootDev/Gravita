# T132j 마감 표: python t132j_ev.py <json> [star x,y]
import sys, json, copy, os, numpy as np, sim33, t132j_lay as T
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1]))[0][1]
if len(sys.argv) > 2: l['star'] = tuple(map(float, sys.argv[2].split(',')))
st = (2, 2, 1); LS, AS, NS, R, Q = T.grid(l, *st); W = R == 1; nA, nN = len(AS), len(NS)
G = np.array([q['got'] for q in Q]).reshape(W.shape) if 'star' in l else np.zeros_like(W)
FZ = np.array([q['frz_n'] for q in Q]).reshape(W.shape); LK = np.array([q['lock_f'] for q in Q]).reshape(W.shape); US = np.array([q['used'] for q in Q]).reshape(W.shape)
SW = W & G; hold = W[:, :, -2:].any(axis=2)
D = distance_transform_edt(W & ~SW, sampling=st); j = np.unravel_index(np.argmax(D), D.shape)
print('fuel', l['fuel'], 'W', int(W.sum()), 'star/WIN', round(SW.sum()/max(1, W.sum()), 3), 'Lw', round(W.any(axis=(1, 2)).mean(), 3), 'hold cells', round(hold.sum()/max(1, W.any(axis=2).sum()), 3), 'frz share', round((W & (FZ > 0)).sum()/W.sum(), 2), 'lock share', round((W & (LK > 0)).sum()/W.sum(), 2), 'fuel<=0.9', round((W & (US <= .9)).sum()/W.sum(), 2))
out = [('base', D, j)]
if SW.any(): Ds = distance_transform_edt(SW, sampling=st); k = np.unravel_index(np.argmax(Ds), Ds.shape); out.append(('star', Ds, k))
for nm, DD, jj in out:
    L, A, N = int(LS[jj[0]]), int(AS[jj[1]]), int(NS[jj[2]]); r = sim33.run(l, [L + A], [L + A + N], L=L, maxf=L + 1800)
    print(nm, 'L', L, 'A', A, 'N', N, 'thrust', [L + A, L + A + N], 'depth', round(float(DD[jj]), 2), 'res', r['res'][0], 'fr', r['fr'][0], 'got', r['got'][0], 'used', round(float(r['used'][0]), 3), 'frz', r['frz_n'][0], 'lock', r['lock_f'][0], 'jet_f', r['jet_f'][0])
    w = W[jj[0]]; nn = NS[w[jj[1]]]; aa = AS[w[:, jj[2]]]; ll = LS[W[:, jj[1], jj[2]]]
    print('   N band', nn.min(), nn.max(), '| A band', aa.min(), aa.max(), '| L list', [int(x) for x in ll])
print('idle win L', [L for L in range(480) if sim33.run(l, [L], [L], L=L, maxf=L + 1800)['res'][0] == 1][:20])
if os.environ.get('QUICK'): sys.exit()
def wo(fn):
    q = copy.deepcopy(l); fn(q); W2 = T.grid(q, 4, 4, 2)[3] == 1; W1 = W[::2, ::2, ::2][:W2.shape[0], :W2.shape[1], :W2.shape[2]]
    idle = sum(int(sim33.run(q, [L], [L], L=L, maxf=L + 1800)['res'][0] == 1) for L in range(0, 480, 4))
    return 'W x %.2f changed %.2f idle %d' % (W2.sum()/max(1, W1.sum()), (W2 != W1).sum()/max(1, W1.sum()), idle)
def ab(i): return lambda q: q['planets'][i].update(item='ability_off')
def tu(i): return lambda q: q['turret'][i].update(item='ability_off')
for nm, fn in [('laser off', tu(1)), ('deploy off', tu(0)), ('freeze off', tu(2)), ('giant ability off', ab(0)), ('tgf ability off', ab(1)),
               ('no rail', lambda q: q.update(rail=[])), ('BH weak', lambda q: q.update(bh_item=['gravity_down']))]:
    print(nm, wo(fn), flush=True)
