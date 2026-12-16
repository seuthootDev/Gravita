# 한 L에서 A×N 승리 지도: python _t132i_at.py <lay.json> L [star]
import sys, json, numpy as np, sim33
l = json.load(open(sys.argv[1])); L = int(sys.argv[2]); star = len(sys.argv) > 3
AS = np.arange(150, 300, 2); NS = np.arange(0, 70)
a, n = np.meshgrid(AS, NS, indexing='ij'); q = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500)
W = (q['res'] == 1).reshape(a.shape); g = q['got'].reshape(a.shape)
for i, A in enumerate(AS):
    if i % 2: continue
    print(A, ''.join(('*' if g[i, j] else '#') if W[i, j] else '.' for j in range(len(NS))))
