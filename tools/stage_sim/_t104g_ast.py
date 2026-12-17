# 정지 소행성(중력 없음, 닿으면 HAZARD)으로 본 맵 1 Goal 우회 호 막기: goal 수(걸음 ST) · 코어 L 수 · 해법
import sys, os, time, numpy as np, sim35
import t137d_lay as Y, tess_items as T
st=int(os.environ.get('ST',3)); As=np.arange(0,151,st); Ns=np.arange(0,61); AA,NN=[g.ravel() for g in np.meshgrid(As,Ns,indexing='ij')]

for ps in eval(sys.argv[1]):
    t0=time.time(); l=T.m1(104,Y)
    l['ast']=[dict(p=p,v=(0.0,0.0),phase=0.0) for p in ps]; g=0; core=0
    for L in range(0,300,st):
        r=sim35.run(l,L+AA,L+AA+NN,L=L,maxf=L+1300)['res']; g+=int((r==1).sum()); core+=int((r==17).any())
    s=sim35.run(l,np.array([60]),np.array([66]),L=60,maxf=1300)
    print(ps,'goal',g,'coreL',core,'sol',int(s['res'][0]),int(s['fr'][0]),'%.0fs'%(time.time()-t0),flush=True)
