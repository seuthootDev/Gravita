import time, numpy as np, t132h_s as S
rng = np.random.default_rng(1)
c = S.rnd(rng); t=time.time(); w,cf = S.m1(c); print('m1 %.2fs'%(time.time()-t), w.mean())
t=time.time(); W = S.m2(c); print('m2 %.2fs'%(time.time()-t), W.sum())
