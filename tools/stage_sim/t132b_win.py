import numpy as np, sim33, t132b_lay as T
l = T.lay(G=T.G)
P = np.array([(n1, d2, n2) for n1 in range(0, 32, 2) for d2 in (140, 180, 220) for n2 in range(0, 75, 1)])
ok = []; n1r = {}
for L in range(0, 520):
    r = sim33.run(l, L+10+0*P[:, 0], L+10+P[:, 0], A2=L+P[:, 1], B2=L+P[:, 1]+P[:, 2], L=L, maxf=L+1000)
    w = r['res'] == 1
    if w.any(): ok.append(L); n1r[L] = (P[w, 0].min(), P[w, 0].max(), int(w.sum()))
seg = []; s = ok[0]; p = ok[0]
for L in ok[1:]:
    if L != p + 1: seg.append((s, p)); s = L
    p = L
seg.append((s, p))
print('segments', seg, 'total', len(ok), '/ 520')
for a, b in seg: print(a, b, [(L, n1r[L]) for L in range(a, b+1, max(1, (b-a)//4))])
