import sys, numpy as np, time, t156e_star as T, t156e_g as g
t0=time.time(); L=T.L; X=g.samples(T.l0,T.S,14400,11,80); F=g.fl_(X); w=T.win(L)(F); V=np.unique(np.stack(F,1)[w],axis=0)
sc=np.array([(np.abs(V-v)<=(8,8,5,8,5)).all(1).sum() for v in V]); o=np.argsort(-sc); R=[]
for i in o[:60]:
    b=T.bands(L,V[i].tolist()); R.append((min(b),sum(b),b,V[i].tolist()))
R.sort(key=lambda a:(-a[0],-a[1]))
for r in R[:12]: print(r)
print(round(time.time()-t0))
