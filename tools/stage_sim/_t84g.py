# INBOX 14:40 Stage 84: 아이템 없는 본 맵 1 Goal 길 분포
import sys, time, numpy as np, sim35 as S, t127d_lay as Y
step=int(sys.argv[1]) if len(sys.argv)>1 else 3
l=Y.main1(room=False); l['G']=Y.G; l['tess']=dict(l['tess'],goal_on=True)
TF=60; As=np.arange(0,151,step); Ns=np.arange(0,TF+1,1)
AA,NN=[g.ravel() for g in np.meshgrid(As,Ns,indexing='ij')]
t=time.time(); tot=0; byL={}; ex=[]
for L in range(0,300,step):
    o=S.run(l,L+AA,L+AA+NN,L=L,maxf=L+1300); r=o['res']; w=np.flatnonzero(r==1)
    if len(w): byL[L]=(len(w),int(AA[w].min()),int(AA[w].max()),int(NN[w].min()),int(NN[w].max())); ex.append((L,int(AA[w[0]]),int(NN[w[0]])))
    tot+=len(w)
print('total',tot,'time %.0f'%(time.time()-t))
for k,v in byL.items(): print(k,v)
