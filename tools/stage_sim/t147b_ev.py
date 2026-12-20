# T147b 평가: 창(좋은 승리 있는 L 비율), 변형별 창·좋은 승리, 방치(L 1f, 아이템 하나씩). python t147b_ev.py <lay.json> [Lstep]
import sys, os, json, time, numpy as np, sim40, t147b_g as S, t147b_opt as O
l = json.load(open(sys.argv[1])); O.lane(l); Ls = np.arange(0, 240, int(sys.argv[2]) if len(sys.argv) > 2 else 4); t0 = time.time()
ST = (12, 3, 2, 4, 3); os.environ['AMAX'] = '36'; os.environ['GMAX'] = '120'
def win(l):
    ax, o = S.lattice(l, ST, Ls=Ls); W = o['res'] == 1; g = S.goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]
    return W, g, o
W, g, o = win(l); Lw = g.any(axis=(1, 2, 3, 4)); print('base Lw', round(Lw.mean(), 3), 'L', Ls[Lw].tolist(), 'G', int(g.sum()), 'star/G', round(float((g & o['got']).sum()/max(g.sum(), 1)), 3), round(time.time() - t0), flush=True)
for v in ('sg_off', 'g_off', 'gun_off', 'geo_off', 'ms_off', 'no_comet'):
    W2, g2, _ = win(S.variant(l, v))
    print(v, 'Lw', round(g2.any(axis=(1, 2, 3, 4)).mean(), 3), 'keep', round(float((W2 & g).sum()/g.sum()), 3), 'new', round(float((g2 & ~g).sum()/g.sum()), 3), 'idle', bool(W2[:, :, 0, :, 0].any()), flush=True)
