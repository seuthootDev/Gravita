import sys, numpy as np, _inb_t120 as T
from _inb_t120pick_lib import band
G = np.load('_inb_t120_good.npy'); C = G[(G[:, 0] <= 300) & (G[:, 5] >= .70) & (G[:, 5] <= .95)]
print('cands', len(C), 'L', sorted(set(C[:, 0].astype(int).tolist())))
res = []
for v in C:
    b = band(v[:5].astype(int)); res.append((min(b), sum(b), v[:5].astype(int).tolist(), b, round(float(v[5]), 3)))
res.sort(reverse=True)
for x in res[:20]: print(x)
