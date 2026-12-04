# T25 표: 추진 시작 A마다 WIN 길이 범위(기본) 출력. 사용: python t25tab.py "<lay>" [Astep]
import sys, numpy as np, t25g
lay = eval(sys.argv[1]); st = int(sys.argv[2]) if len(sys.argv) > 2 else 6
if len(sys.argv) > 3: t25g.AS = np.arange(*eval(sys.argv[3]))
lens, W, G, R, Bn = t25g.table(lay)
for i, A in enumerate(t25g.AS):
    if i % st: continue
    w = lens[W[i]]; g = lens[W[i] & G[i]]
    print('A%3d' % A, ''.join('S' if W[i, j] and G[i, j] else ('W' if W[i, j] else '.') for j in range(0, len(lens), 2)),
          (int(w.min()), int(w.max())) if len(w) else '', 'n', len(w))
