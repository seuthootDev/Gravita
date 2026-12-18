# T142a 끔 비교: 좋은 승리(정거장 필요)·전체 승리가 변형에서 얼마나 남나 + 새 승리 + 창. PER=240 python t142a_ev.py
import json, numpy as np, t142a_g as S
l = json.load(open('t142a_final.json')); l.pop('star', None); st = (8, 8, 4, 16, 3)
ax, o = S.lattice(l, st); W = o['res'] == 1; W2 = S.lattice(S.variant(l, 'no_ch'), st)[1]['res'] == 1
good = S.goodmask(o, W) & ~W2 & ~W[:, :, :, :, :1] & ~W[:, :, :1]
print('W', int(W.sum()), 'good', int(good.sum()), 'Lw good', round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3), 'Lw any', round(float(W.any(axis=(1, 2, 3, 4)).mean()), 3),
      'charger bypass', round(float((W & W2).sum()/W.sum()), 3), 'hold N2 end', round(float(W[..., -1].sum()/W.sum()), 3))
for v in ('comet_off', 'lava_off', 'jet_off', 'pl_down', 'no_ch'):
    q = S.variant(l, v); o2 = S.lattice(q, st)[1]; V = o2['res'] == 1
    print(v, 'good kept', round(float((V & good).sum()/good.sum()), 3), 'W kept', round(float((V & W).sum()/W.sum()), 3), 'new', int((V & ~W).sum()),
          'Lw', round(float(V.any(axis=(1, 2, 3, 4)).mean()), 3), 'idle', bool(V[:, :, 0, :, 0].any()))
