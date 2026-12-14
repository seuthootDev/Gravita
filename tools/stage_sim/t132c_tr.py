import numpy as np, sim33, t132c_lay as T, t132c_ch as C
l = T.lay(fuel=5.0, sun=dict(T.SUN, period=0))
P, wf, _ = C.first(l, maxf=700)
k = np.where(wf >= 0)[0]
N2 = np.arange(0, 61, 2)
Q = np.array([(i, n2) for i in k for n2 in N2]); p = P[Q[:, 0]]; w0 = wf[Q[:, 0]]
r = sim33.run(l, 0*p[:, 0], p[:, 0], A2=p[:, 1], B2=p[:, 1]+p[:, 2], A3=w0+10, B3=w0+10+Q[:, 1], maxf=1500, trace=True)
W = (r['res'] == 1).reshape(len(k), len(N2))
tr = r['tr']
sel = []
for j, i in enumerate(k):
    if W[j].any():
        nn = N2[W[j]]; mid = int(nn[len(nn)//2]); q = j*len(N2) + list(N2).index(mid)
        sel.append((i, q, mid))
np.save('t132c_sel.npy', np.array(sel))
for i, q, mid in sel[::4]:
    w = wf[i]
    print(tuple(P[i]), mid, [(round(float(tr[f][0][q])), round(float(tr[f][1][q]))) for f in range(w, min(w+130, len(tr)), 10)])
