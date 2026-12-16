# 펄서 on/off·phase 훑기: 고운 L 창(좋은 승리 L 비율)·깊이
import json, copy, sys, numpy as np, t137b_g as S
l0 = json.load(open(sys.argv[1]))
for on in (1.02, 1.2, 1.4):
    for off in (0.8, 0.9, 1.0, 1.1):
        l = copy.deepcopy(l0); l['pulsar'][0].update(on=on, off=off)
        if S.idle_any(l, 1): print(on, off, 'IDLE'); continue
        ax, o = S.lattice(l, (1, 4, 2)); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]
        good = G & (o['steam'] > 0) & (o['frost'] <= 12) & (o['geo'] > 0) & o['wp']
        print(on, off, 'per', S.per(l), 'Lw', round(float(good.any(axis=(1, 2)).mean()), 3), 'd', round(S.depth(good, (1, 4, 2)), 1), 'G', int(good.sum()), 'byp', int((G & ~o['wp']).sum()), flush=True)
