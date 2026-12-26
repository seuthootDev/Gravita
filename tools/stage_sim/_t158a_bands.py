# T158a: 층 m의 이긴 칸 모두에서 L·A·N 띠(1f 단위 ±12)를 재 min 띠가 큰 해법 순. python _t158a_bands.py <json> <i> <m> [top]
import json,sys,numpy as np,t158a_g as g
o,l,S=json.load(open(sys.argv[1]))[int(sys.argv[2])]; m=int(sys.argv[3]); top=int(sys.argv[4]) if len(sys.argv)>4 else 8
w,_=g.grid(l,m,nA=g.NAm[m]); t=g.tk(l,m); idx=np.argwhere(w); res=[]
for i,j,k in idx:
    L,A,N=int(i*4),int(j*6),int(3+k*4); X=[[],[],[]]; vals=np.arange(-12,13)
    for ax in range(3):
        Y=[np.full(25,L),np.full(25,A),np.full(25,N)]; Y[ax]=Y[ax]+vals
        if ax==0: Y[0]=Y[0]%240
        if ax==1: Y[1]=np.maximum(0,Y[1])
        if ax==2: Y[2]=np.clip(Y[2],1,t)
        for a in range(3): X[a]+=list(Y[a])
    win=(g.go(l,[np.array(x) for x in X],m)['res']==g.TGT[m]).reshape(3,25); b=[]
    for ax in range(3):
        c=12
        if not win[ax,c]: b.append(0); continue
        lo=hi=c
        while lo>0 and win[ax,lo-1]: lo-=1
        while hi<24 and win[ax,hi+1]: hi+=1
        b.append(hi-lo+1)
    res.append((min(b),b,(L,A,N),round(N/t,2)))
res.sort(key=lambda x:-x[0]); print('layer',m,'wins',len(idx),'tank',t)
for x in res[:top]: print(x)
