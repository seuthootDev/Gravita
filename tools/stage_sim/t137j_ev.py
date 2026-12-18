# T137j 끔 비교 + 방치(모든 L 0..299). python t137j_ev.py <layout.json> [variants,...]   (MAXF 2600)
import sys, os, json, numpy as np, sim35, t137j_g as S
l = json.load(open(sys.argv[1])); st = (6, 4, 2); MX = int(os.environ.get('MAXF', 2600))
ax, o = S.lattice(l, st, maxf=MX); W = o['res'] == 1; good = S.goodmask(o, W & ~W[..., :1] & ~W[..., -1:])
print('W', int(W.sum()), 'good', int(good.sum()), 'hold', int(W[..., -1].sum()), 'Lw', round(float(good.any(axis=(1, 2)).mean()), 3), 'fuel>0.9', int((W & (o['used'] > 0.9)).sum()))
print('idle any (L 0..299)', S.idle_any(l, 1, MX))
for v in sys.argv[2].split(',') if len(sys.argv) > 2 else ('las_off', 'ms_off', 'ref_off', 'lava_off', 'giant_off', 'sw_off'):
    Wv = S.lattice(S.variant(l, v), st, maxf=MX)[1]['res'] == 1
    print(v, 'W', int(Wv.sum()), 'keep good', int((Wv & good).sum()), 'new', int((Wv & ~W).sum()), 'idleN0', bool(Wv[..., 0].any()), 'Lw', round(float(Wv.any(axis=(1, 2)).mean()), 3), flush=True)
