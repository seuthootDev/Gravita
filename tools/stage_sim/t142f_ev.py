# T142f 평가: python t142f_ev.py <json> <idx> [st=3,3,2] → 창·좋은 승리·끔 비교(반복 FRB 무효 = 지름길, 액체질소 → 얼음, 포대 끔, 원본 FRB 없음, M 없음)·방치(L 1f씩)
import sys, os, json, numpy as np, t142f_g as g
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 6: 'HAZARD'}
def load(path, idx):
    d = json.load(open(path)); return d[idx][1] if isinstance(d, list) else d
if __name__ == '__main__':
    l = load(sys.argv[1], int(sys.argv[2])); st = tuple(int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '3,3,2').split(','))
    ax, o, ex = g.lattice(l, st); W = o['res'] == 1; G = W & (o['board'] >= 0) & (o['frost'] > 0) & ~W[:, :, :1]
    print('W', int(W.sum()), 'G', int(G.sum()), 'Lw', round(float(G.any(axis=(1, 2)).mean()), 3), 'Lwin(W)', round(float(W.any(axis=(1, 2)).mean()), 3), 'd', g.depth(G, st))
    print('win L:', [int(L) for L, w in zip(ax[0], G.any(axis=(1, 2))) if w])
    print('seal on wins', round(float((o['seal'][W] > 0).mean()), 3), 'frb_n wins', np.bincount(o['frb'][W].astype(int)).tolist())
    for v in ('rep_off', 'ln2_off', 'tu_off', 'frb0_off', 'm_off'):
        a2, o2, _ = g.lattice(g.variant(l, v), st); W2 = o2['res'] == 1
        print(v, 'W', int(W2.sum()), 'Lw', round(float(W2.any(axis=(1, 2)).mean()), 3), 'kept good', round(float((W2 & G).sum()/max(G.sum(), 1)), 3),
              'new', round(float((W2 & ~W).sum()/max(G.sum(), 1)), 3), 'idle', bool(W2[:, :, 0].any()))
    print('idle any (L 1f)', g.idle_any(l), ' rep_off idle', g.idle_any(g.variant(l, 'rep_off')))
