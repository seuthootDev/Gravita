# INBOX 14:40: 주황 블랙홀 자리 후보 — 아이템 없는 본 맵 1 Goal 0 · 코어 닿는 칸 수 · 저장 해법 코어 frame
import sys, numpy as np, sim35 as S, tess_items as T
n=int(sys.argv[1]); st=int(sys.argv[2]); pts=eval(sys.argv[3])
Y=T.mod(n)
As=np.arange(0,151,st); Ns=np.arange(0,61,1)
AA,NN=[g.ravel() for g in np.meshgrid(As,Ns,indexing='ij')]
tl=Y.TESS_L; ta=getattr(Y,'TESS_A',0); tn=getattr(Y,'TESS_N',0)
for oh in pts:
    l=Y.main1(oh=oh,room=False); l['G']=Y.G
    g=0; core=0; ic=0
    for L in range(0,300,st):
        r=S.run(l,L+AA,L+AA+NN,L=L,maxf=L+1300)['res']; g+=int((r==1).sum()); core+=int((r==17).sum()); ic+=int(r[0]==17)
    s=S.run(l,np.array([tl+ta]),np.array([tl+ta+tn]),L=tl,maxf=tl+1300)
    if len(sys.argv)>4 and not (g==0 and ic==0): continue
    print(oh,'goal',g,'core',core,'idlecore',ic,'sol',int(s['res'][0]),int(s['fr'][0]),flush=True)
