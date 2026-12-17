# T137f 끔 비교 + 방치(모든 L). python t137f_ev.py <layout.json>
import sys, json, numpy as np, sim35, t137f_g as S
l = json.load(open(sys.argv[1])); st = (3, 4, 2)
ax, o = S.lattice(l, st); W = o['res'] == 1; good = S.goodmask(o, W & ~W[..., :1] & ~W[..., -1:])
print('W', int(W.sum()), 'good', int(good.sum()), 'hold', int(W[..., -1].sum()))
print('idle any (L 0..239)', S.idle_any(l, 1))
for v in ('ms_off', 'no_ms', 'no_pul', 'jet_off', 'gun_off', 'wind_off', 'no_wind', 'pm_down', 'pm_off'):
    Wv = S.lattice(S.variant(l, v), st)[1]['res'] == 1
    print(v, 'W', int(Wv.sum()), 'keep good', int((Wv & good).sum()), 'new', int((Wv & ~W).sum()), 'idleN0', bool(Wv[..., 0].any()))
