# T147c 평가: 창(좋은 승리 있는 L 비율), 변형별 창·좋은 승리. python t147c_ev.py <lay.json> [Lstep] [variants=1]
import sys, os, json, time, numpy as np, sim40
os.environ.setdefault('AMAX', '160'); os.environ.setdefault('GMAX', '200')
import t147c_g as S
l = json.load(open(sys.argv[1])); Ls = np.arange(0, S.PER, int(sys.argv[2]) if len(sys.argv) > 2 else 8); t0 = time.time()
ST = (8, 4, 2, 5, 3)
def win(l):
    ax, o = S.lattice(l, ST, Ls=Ls); W = o['res'] == 1; g = S.goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]
    return W, g, o
W, g, o = win(l); Lw = g.any(axis=(1, 2, 3, 4)); print('base Lw', round(Lw.mean(), 3), 'L', Ls[Lw].tolist(), 'G', int(g.sum()), 'W', int(W.sum()), 'star/G', round(float((g & o['got']).sum()/max(g.sum(), 1)), 3), 'lock/G', round(float((g & (o['lock'] > 0)).sum()/max(g.sum(), 1)), 3), round(time.time() - t0), flush=True)
if len(sys.argv) <= 3 or sys.argv[3] != '0':
    for v in ('stgf_off', 'tgf_off', 'sm_plain', 'dep_off', 'sw_off', 'no_refl'):
        W2, g2, _ = win(S.variant(l, v))
        print(v, 'Lw', round(g2.any(axis=(1, 2, 3, 4)).mean(), 3), 'keep', round(float((W2 & g).sum()/g.sum()), 3), 'new', round(float((g2 & ~g).sum()/g.sum()), 3), 'idle', bool(W2[:, :, 0, :, 0].any()), round(time.time() - t0), flush=True)
