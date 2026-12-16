import time, numpy as np, sim33, t132i_lay as T
l = T.BASE; n1, a2, n2 = np.meshgrid(np.arange(0, 49, 4), np.arange(60, 700, 12), np.arange(0, 49, 4), indexing='ij'); n1 = n1.ravel(); a2 = a2.ravel(); n2 = n2.ravel()
t = time.time(); L = 30
q = sim33.run(l, L + 0*n1, L + n1, L=L, A2=L + a2, B2=L + a2 + n2, maxf=L + 1500)
print(len(n1), time.time() - t, np.bincount(q['res']))
t = time.time(); q = sim33.run(l, L + 0*n1, L + n1, L=L, A2=L + a2, B2=L + a2 + n2, maxf=L + 1500); print(time.time() - t)
