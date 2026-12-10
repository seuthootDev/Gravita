# T96o 흘러가는 줄 새 WIN 진단(t96o_c2 배치): 처음 닿은 입구·Goal 직행·Goal에서 속도.
import sys, numpy as np, t96o as K, t96o_b as B, t96o_c2 as C2, t96o_rs as RS
from collections import Counter
args = [int(a) for a in sys.argv[1:3]] if len(sys.argv) > 2 else [0, 0]
c = (RS.cfg(*[int(a) for a in sys.argv[1:8]]) if len(sys.argv) > 7 else C2.cfg(*args)); l = B.lay(c); d = K.drift_rows(2400, 756); r = K.run(l, d, maxf=4000)
ix = np.where((r['res'] == 1) | (r['res'] == 0))[0]; print('bad', len(ix))
q = K.run(l, d[ix], trace=True, maxf=4000); tr = np.array([np.stack(t) for t in q['tr']])
gates = {'X1': c['X1'], 'R1': c['rails'][0][0], 'R2': c['rails'][1][0], 'R3': c['rails'][2][0], 'R4': c['rails'][3][0]}
cc = Counter(); sp = []
for k in range(len(ix)):
    x = tr[:, 0, k]; y = tr[:, 1, k]; first = 'direct'
    for f in range(len(x)):
        hit = [n for n, g in gates.items() if np.hypot(x[f]-g[0], y[f]-g[1]) < 39]
        if hit: first = hit[0]; break
    e = min(int(q['fr'][k]), len(x)-1); s = np.hypot(*tr[e, 2:4, k]); cc[first] += 1; sp.append(s)
print(cc, 'speed at end', np.percentile(sp, [0, 25, 50, 75, 100]).round())
