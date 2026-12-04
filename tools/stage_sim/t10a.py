import sim10 as S, numpy as np
LAY=dict(ship=(1010,120),v0=(-200,0),fuel=0.5,vmax=1100,bh=[(320,260)])
for A in [0,166,140,180]:
    o=S.run(LAY,[A+100 if A else 0],[A+127 if A else 0],L=100,maxf=900,trace=True)
    print('burn',A,o['res'],o['fr'],'peak',o['peak'].round())
    tr=o['tr']
    for i in range(0,len(tr),15): print(' ',i,round(float(tr[i][0][0])),round(float(tr[i][1][0])),round(float(np.hypot(tr[i][2][0],tr[i][3][0]))))
