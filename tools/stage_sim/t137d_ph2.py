# T137d 제트 둘 위상 격자: python t137d_ph2.py <c.json> → Lw 표(j3 × j4, 0.4초 단위)
import sys, json, copy, numpy as np, t137d_g2 as G
c = json.load(open(sys.argv[1])); PH = np.arange(0, 4, 0.4); out = []
for p3 in PH:
    row = []
    for p4 in PH:
        q = copy.deepcopy(c); q['j3']['phase'] = float(p3); q['j4']['phase'] = float(p4)
        W, _ = G.grid(G.lay2(q), Ls=G.LS[::2]); win = W == 1
        row.append('%3d/%4d' % (round(100*win.any(1).mean()) if win.any() else 0, win.sum()))
    print('j3 %.1f' % p3, ' '.join(row), flush=True)
