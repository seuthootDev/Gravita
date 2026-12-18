# T137i 끔 비교 + 방치(모든 L 0..299). python t137i_ev.py <layout.json> [variants,...]
import sys, json, numpy as np, sim35, t137i_g as S
l = json.load(open(sys.argv[1])); st = (6, 4, 2)
ax, o = S.lattice(l, st); W = o['res'] == 1; good = S.goodmask(o, W & ~W[..., :1] & ~W[..., -1:])
print('W', int(W.sum()), 'good', int(good.sum()), 'hold', int(W[..., -1].sum()), 'Lw', round(float(good.any(axis=(1, 2)).mean()), 3))
print('idle any (L 0..299)', S.idle_any(l, 1))
for v in sys.argv[2].split(',') if len(sys.argv) > 2 else ('giant_off', 'giant_down', 'ln2_off', 'spr_off', 'mgr_off', 'pl_down'):
    Wv = S.lattice(S.variant(l, v), st)[1]['res'] == 1
    print(v, 'W', int(Wv.sum()), 'keep good', int((Wv & good).sum()), 'new', int((Wv & ~W).sum()), 'idleN0', bool(Wv[..., 0].any()), 'Lw', round(float(Wv.any(axis=(1, 2)).mean()), 3))
