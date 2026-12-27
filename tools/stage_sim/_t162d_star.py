# T162d 별 자리: 층 3 정석 길 점 후보마다 별+WIN 띠(L·A·N 축, 1f·2f·1f)
import json, copy, numpy as np, sim44 as M
from t162d_g3s import *
S = json.load(open('t162d_L3.json')); FIN['FU'] = S['fin']['FU']; l = S['l3']; L, A, N = S['sol3']
def rl(v, i):
    a = b = i
    while a > 0 and v[a-1]: a -= 1
    while b < len(v) - 1 and v[b+1]: b += 1
    return b - a + 1
for sp in [(831, 548), (894, 542), (958, 545), (1020, 560), (1751, 345)]:
    lay = lay3(l); lay['star'] = sp; out = []
    for ax, rng in (('L', range(L - 40, L + 41)), ('A', range(max(0, A - 60), A + 61, 2)), ('N', range(3, 35))):
        X = [[x if ax == 'L' else L for x in rng], [x if ax == 'A' else A for x in rng], [x if ax == 'N' else N for x in rng]]
        Ls, As, Ns = [np.asarray(v) for v in X]; ok = []
        for i in range(len(Ls)):
            q = M.run(lay, [int(Ls[i] + As[i])], [int(Ls[i] + As[i] + Ns[i])], L=int(Ls[i]), maxf=int(Ls[i]) + 1600); ok.append(int(q['res'][0]) == 1 and bool(q['got'][0]))
        i0 = list(rng).index(L if ax == 'L' else A if ax == 'A' else N); out.append((ax, rl(ok, i0) * (2 if ax == 'A' else 1) if ok[i0] else 0))
    print(sp, out, flush=True)
