# 행성 L 약화(gravity_down) 해법: 아이템으로만 이긴 칸 중 3축 띠 가장 넓은 (L, A, N), L <= 358 -> t158b_item.json
import json, copy, numpy as np, t158b_g as g
o, l, _ = json.load(open('t158b_lead3.json'))[0]; T = g.tk(l, 3); l2 = copy.deepcopy(l); l2['planets'][1]['item'] = 'gravity_down'
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(0, 359, 2), np.arange(0, 175, 3), np.arange(2, T + 1, 2), indexing='ij')]
w = g.go(l2, [LL, AA, NN], 3)['res'] == 1; w0 = g.go(l, [LL, AA, NN], 3)['res'] == 1; V = np.stack([LL[w & ~w0], AA[w & ~w0], NN[w & ~w0]], 1); print('item-only wins', len(V))
BD = np.arange(-9, 10); best = None; r = np.random.default_rng(1)
for s in V[r.permutation(len(V))[:120]]:
    bb = []
    for k in range(3):
        P = np.tile(s, (19, 1)); P[:, k] = np.maximum(P[:, k] + BD, 0 if k < 2 else 1); h = g.go(l2, list(P.T), 3)['res'] == 1; i = j = 9
        while i > 0 and h[i-1]: i -= 1
        while j < 18 and h[j+1]: j += 1
        bb.append(int(j - i + 1))
    if best is None or min(bb) > min(best[1]): best = ([int(x) for x in s], bb)
print(best); json.dump(dict(sol=best[0], band=best[1]), open('t158b_item.json', 'w'))
