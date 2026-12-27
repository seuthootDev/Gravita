# T162d 셋째 바퀴: 층 3 요소(조석 거성 물방울)가 옛 층 2 해법(45,16,20)을 CORONA로 죽임 -> 새 층 2 해법 = 문 B 도착 칸 중 L·A·N 띠가 가장 넓은 칸
import json, numpy as np
from t162d_g3s import *
S = json.load(open('t162d_L3.json')); FIN['FU'] = S['fin']['FU']; l = S['l3']
Ls = np.arange(0, 131); As = np.arange(0, 62, 2); Ns = np.arange(3, 35)
LL, AA, NN = np.meshgrid(Ls, As, Ns, indexing='ij'); q = runX(lay3(l, 2), [LL.ravel(), AA.ravel(), NN.ravel()], 900)
G = (q['res'] == 17).reshape(LL.shape); np.save('_t162d_sol2G.npy', G); print('cells', int(G.sum()), 'L any', np.nonzero(G.any((1, 2)))[0][[0, -1]] if G.any() else None)
def rl(v, i):
    a = b = i
    while a > 0 and v[a-1]: a -= 1
    while b < len(v) - 1 and v[b+1]: b += 1
    return b - a + 1
best = []
for i, j, k in zip(*np.nonzero(G)):
    bl, ba, bn = rl(G[:, j, k], i), rl(G[i, :, k], j)*2, rl(G[i, j, :], k); best.append((min(bl, ba, bn), bl, ba, bn, int(Ls[i]), int(As[j]), int(Ns[k])))
best.sort(reverse=True); print(best[:10])
