# T162d 셋째 바퀴: 붕괴 마그네타를 t162d_L3.json에 넣고(t162d_mag2.py seed 1 자리) 층 1·2·3을 다시 잰다.
# python t162d_l3m.py sol | fine 0|1 | sum | noel | rc1 | rc2 | save
#  fine = 고운 L 반씩(층 3, A 6·N 3 걸음), noel = ▲ 없이·웜홀 없이·마그네타 무효(L 4f), save = t162d_L3.json의 l3에 마그네타를 넣음
import sys, json, copy, numpy as np
from t162d_g3s import *
S = json.load(open('t162d_L3.json')); FIN['FU'] = S['fin']['FU']; L, A, N = S['sol3']
MG = dict(p=(1250.1, 839.1), cls=0, ab='magnetar', spin=-1.0, phase=3.1, strong=True, hyper=True)
l = copy.deepcopy(S['l3'])
if not any(p.get('ab') == 'magnetar' for p in l['L3']['planets']): l['L3']['planets'].append(MG)
IM = [i for i, p in enumerate(l['L3']['planets']) if p.get('ab') == 'magnetar'][0]
fn = lambda k: f'_t162d_l3m_{k}.npy'
c = sys.argv[1]
if c == 'sol':
    q = runX(lay3(l), [[L], [A], [N]], 1600); print('sol res', int(q['res'][0]), 'goal f', int(q['fr'][0]))
if c == 'fine':
    pt = int(sys.argv[2]); Gw, AN = grid3(l, np.arange(pt*360, pt*360 + 360), 6, 40, 3); np.save(fn(pt), Gw); print('saved', pt, Gw.shape, int(Gw.sum()))
if c == 'sum':
    G = np.vstack([np.load(fn(0)), np.load(fn(1))]); wf = G[:, 1:].any(1)
    print('w3', round(window(wf), 3), 'bands', bands(wf)[:4], 'idle', int(G[:, 0].sum()), 'winL', [(int(a), int(b) - 1) for a, b in np.nonzero(np.diff(np.r_[0, wf.astype(int), 0]))[0].reshape(-1, 2)][:8])
if c == 'noel':
    Lc = np.arange(0, PER, 4); g0 = grid3(l, Lc)[0]; a = grid3(l, Lc, tri=False)[0]; b = grid3(l, Lc, worm=False)[0]; m = grid3(l, Lc, off=(('planets', IM),))[0]
    print('base', int(g0.sum()), 'noTri', int(a.sum()), 'noWorm', int(b.sum()), 'magOff', int(m.sum()), 'magOff xor', int((g0 ^ m).sum()))
if c == 'rc1':
    w1 = rc1(l); lo = copy.deepcopy(l); lo['L3']['planets'][IM]['item'] = 'ability_off'; w1o = rc1(lo)
    print('L1 w', round(window(w1), 3), 'bands', bands(w1)[:4], 'sol1 L', S['sol1'][0], bool(w1[S['sol1'][0]]), '| magOff w', round(window(w1o), 3), 'changed', int((w1 ^ w1o).sum()), '/', int(w1o.sum()))
if c == 'rc2':
    g2 = rc2(l, np.arange(0, PER, 2)); w2 = g2.any(1); print('L2 w', round(window(w2), 3), 'bands(2f)', bands(w2)[:4])
    lay = lay3(l, 2); Ls2, A2, N2 = S['sol2'][:3]; q = runX(lay, [[Ls2], [A2], [N2]], 900); print('sol2 res', int(q['res'][0]))
if c == 'save':
    S['l3'] = l; json.dump(S, open('t162d_L3.json', 'w'), indent=1); print('saved magnetar into t162d_L3.json l3')
