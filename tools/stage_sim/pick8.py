import numpy as np, sim8b as S
from an8 import LAY
lay=dict(LAY); F=105
# grid for l1 in 58..68, c 130..480 step 2, l2 4..F-l1
A1=[];B1=[];A2=[];B2=[]
for l1 in range(56,71):
    for c in range(130,480,2):
        for l2 in range(2,F-l1+1,2): A1.append(0);B1.append(l1);A2.append(c);B2.append(c+l2)
A1,B1,A2,B2=map(np.array,(A1,B1,A2,B2))
o=S.run(lay,A1,B1,A2=A2,B2=B2,maxf=900,trace=True); w=o['res']==1; u=o['used']*100
# for l1=63: map c -> l2 ranges
for c in range(130,480,10):
    m=w&(B1==63)&(A2==c); ls=sorted(B2[m]-c)
    print('c',c,'l2',(ls[0],ls[-1],len(ls)) if ls else '-', 'fr', o['fr'][m].min() if m.any() else '-')
np.savez('pick8.npz',A1=A1,B1=B1,A2=A2,B2=B2,res=o['res'],fr=o['fr'],u=u,X=np.array([t[0] for t in o['tr']]),Y=np.array([t[1] for t in o['tr']]))
