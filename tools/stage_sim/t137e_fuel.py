# T137e: 후보마다 연료(탱크)를 바꿔 "캡슐이 있어야만 이기는 칸"(W & ~W_no_tanker)을 잰다.
# python t137e_fuel.py <json> [k개] → 표
import sys, json, time, numpy as np, t137e_g as S
B = json.load(open(sys.argv[1])); K = int(sys.argv[2]) if len(sys.argv) > 2 else 6; st = (3, 4, 2)
for i, (s, l) in enumerate(B[:K]):
    t0 = time.time(); f0 = l['fuel']; rows = []
    for fm in (0.55, 0.7, 0.85, 1.0):
        l['fuel'] = round(f0*fm, 2)
        ax, o = S.lattice(l, st); W = o['res'] == 1; Wn = S.lattice(S.variant(l, 'no_tanker'), st)[1]['res'] == 1
        good = W & ~Wn & (o['bo'] >= 1) & (o['steam'] > 0)
        rows.append((l['fuel'], int(W.sum()), int(good.sum()), round(float(good.any(axis=(1, 2)).mean()), 2), S.depth(good, st), int(W[..., -1].sum())))
    l['fuel'] = f0; print(i, 'score', round(s['score'], 4), [r for r in rows], 'sec', round(time.time() - t0), flush=True)
