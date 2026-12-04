import numpy as np, sim8b as S
from an8 import LAY
d=np.load('pick8.npz'); A1,B1,A2,B2,res,fr,u,X,Y=[d[k] for k in 'A1 B1 A2 B2 res fr u X Y'.split()]
sol=(63,294,318)
i=np.nonzero((B1==63)&(A2==294)&(B2==318))[0][0]; print('sol res',res[i],fr[i],u[i])
# neighborhood
for l1 in (59,61,63,65,67):
    row=[]
    for c in (286,290,294,298,302):
        row.append(''.join('W' if ((B1==l1)&(A2==c)&(B2==c+l2)).any() and res[(B1==l1)&(A2==c)&(B2==c+l2)][0]==1 else '.' for l2 in range(12,38,2)))
    print(l1,' '.join(row))
# star candidates along solution exit leg
win=(res==1)
for f in range(200,int(fr[i])-10,8):
    sx,sy=X[f,i],Y[f,i]
    alive=np.arange(X.shape[0])[:,None]<np.where(fr>0,fr,X.shape[0])[None,:]
    hit=(np.hypot(X-sx,Y-sy)<34)&alive
    passed=hit.any(0)
    print(f,int(sx),int(sy),'wins with star',(passed&win).sum(),'/',win.sum(),'nonwins passing',(passed&~win).sum())
