# INBOX 14:40: Goal 자리 후보 — 아이템 없는 본 맵 1 Goal 0 + 본 맵 2 답 WIN 수 + 저장 해법(기본·별) 결과
import sys, numpy as np, sim35 as S, tess_items as T
n=int(sys.argv[1]); st=int(sys.argv[2]); pts=eval(sys.argv[3])
Y=T.mod(n); ans=T.answer(n,Y)
As=np.arange(0,151,st); N1=np.arange(0,61,1); N2=np.arange(0,int(Y.FUEL*60)+1,2)
A1,B1=[g.ravel() for g in np.meshgrid(As,N1,indexing='ij')]
A2,B2=[g.ravel() for g in np.meshgrid(As,N2,indexing='ij')]
def lay2(G):
    l=T.m2(n,Y,ans); l=dict(l); l['G']=G; return l
for G in pts:
    l1=T.m1(n,Y); l1['G']=G; g=0
    for L in range(0,300,st): g+=int((S.run(l1,L+A1,L+A1+B1,L=L,maxf=L+1300)['res']==1).sum())
    l2=lay2(G); w=0
    for L in range(0,300,st): w+=int((S.run(l2,L+A2,L+A2+B2,L=L,maxf=L+1600)['res']==1).sum())
    s=S.run(l2,np.array([Y.SOL[0]]),np.array([Y.SOL[1]]),L=Y.LAUNCH,maxf=2000)
    ss=S.run(l2,np.array([Y.STAR_SOL[0]]),np.array([Y.STAR_SOL[1]]),L=Y.LAUNCH,maxf=2000)
    print(G,'m1goal',g,'m2win',w,'sol',int(s['res'][0]),'star',int(ss['res'][0]),bool(ss['got'][0]),flush=True)
