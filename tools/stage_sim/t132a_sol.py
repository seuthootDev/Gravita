import sys, numpy as np, sim33, t132a_lay as T
from t132a_final import two
L = 115
l = T.lay(G=T.G)
P, res, fr, used, got = two(l, [L], [30], range(0, 20), range(0, 73))
W = res == 1
for n1 in range(20):
    ws = P[W & (P[:, 2] == n1), 3]
    if len(ws): print('N1', n1, 'N2 %d-%d' % (ws.min(), ws.max()), 'used %.2f-%.2f' % (used[W & (P[:, 2] == n1)].min(), used[W & (P[:, 2] == n1)].max()))
# 아이템: 펄서 중력 제거 → 모든 L
for it in ('gravity_off', 'gravity_down'):
    li = T.lay(G=T.G, pul_item=it)
    Ls = list(range(0, 144, 2))
    P2, r2, *_ = two(li, Ls, [30], [4, 6, 8, 10], range(25, 60, 2))
    P3, r3, *_ = two(l, Ls, [30], [4, 6, 8, 10], range(25, 60, 2))
    print('pulsar', it, 'WIN', int((r2 == 1).sum()), 'vs base', int((r3 == 1).sum()), 'L ok', len(set(P2[r2 == 1, 0])), '/', len(Ls))
    # 방치 with item
    for Lx in range(0, 144, 6):
        if sim33.run(li, [Lx], [Lx], L=Lx, maxf=1700)['res'][0] == 1: print('  IDLE WIN with item at L', Lx)
