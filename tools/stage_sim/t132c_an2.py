import numpy as np, sim33, t132c_lay as T, t132c_ch as C, sys
F = float(sys.argv[1])
l = T.lay(fuel=F, sun=dict(T.SUN, period=0))
P, wf, r1 = C.first(l, maxf=700)
k = np.where(wf >= 0)[0]
# 출구 도착 연료
tr = r1['tr']
fw = np.array([float(tr[wf[i]][4][i]) if wf[i] < len(tr) else -1 for i in k])
N2 = np.arange(0, 61, 2); CS = (0, 10, 20, 30)
Q = np.array([(i, c, n2) for i in k for c in CS for n2 in N2]); p = P[Q[:, 0]]; w0 = wf[Q[:, 0]]
lb = T.lay(fuel=5.0, sun=dict(T.SUN, period=0))   # 연료 무한: 물리 띠
r = sim33.run(lb, 0*p[:, 0], p[:, 0], A2=p[:, 1], B2=p[:, 1]+p[:, 2], A3=w0+Q[:, 1], B3=w0+Q[:, 1]+Q[:, 2], maxf=1500)
W = ((r['res'] == 1) & (r['warped'] == 1)).reshape(len(k), len(CS), len(N2))
out = []
for j, i in enumerate(k):
    if not W[j].any(): continue
    rows = [(int(N2[W[j, ci]].min()), int(N2[W[j, ci]].max())) if W[j, ci].any() else None for ci in range(len(CS))]
    out.append((tuple(int(x) for x in P[i]), int(wf[i]), round(fw[j]*60), rows))
print(len(out))
for o in out: print(o)
