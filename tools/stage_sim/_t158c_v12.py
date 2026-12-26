# T158c 층 1·2 통과본 확인(고운 격자): 층 2 허리케인 없이 이긴 칸 · 방치(층 1·2) · 연료 · 창 · 이긴 칸 수
import sys, json, numpy as np, t158c_g as g
for i, l in enumerate(json.load(open(sys.argv[1]))):
    G2n = g.grid1(l, 2, elA=None); id1 = g.idle(l, 1); id2 = int((g.go(l, [np.arange(0, 3600, 2), 0, 0], 2, 1400)['res'] == 17).sum())
    G1 = g.grid1(l, 1); G2 = g.grid1(l, 2)
    print(i, 'noHU wins', int(G2n.sum()), 'idle1', id1, 'idle2', id2, 'w1', round(g.window(G1), 3), 'w2', round(g.window(G2), 3), 'n1', int(G1.sum()), 'n2', int(G2.sum()), 'fu', l['fu'], 'HA', l['HA'], 'HB', l['HB'], 'HU', l['HU']['orbit'], 'r', l['HU']['r'])
