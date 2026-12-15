import os, sys, numpy as np
import t132s73 as T
for L0 in range(int(sys.argv[1]), int(sys.argv[2])+1):
    T.L0 = L0; T.AR = np.arange(L0, L0+81)
    o = T.table(T.LAY['G'], T.LAY['star']); W=(o['res']==1).reshape(T.sh); Sg = W & o['got'].reshape(T.sh)
    U=(1-o['fuel']/T.LAY['fuel']).reshape(T.sh)
    b=T.best(Sg)[:1]
    if b:
        r=b[0]; i=np.where(T.AR==r[2])[0][0]
        print(L0, r, round(float(U[i,r[3]]),2), 'stars', int(Sg.sum()))
    else: print(L0, '-')
