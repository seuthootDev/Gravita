# 빠른 거르기: 본 맵 1 Goal(걸음 3, 첫 WIN에서 멈춤) + 틀린 ● 자이언트2 강화 WIN(격자 = chk와 같음)
import sys, time, numpy as np, sim35
import t137d_lay as Y, tess_items as T
As=np.arange(0,151,3); Ns=np.arange(0,61); AA,NN=[g.ravel() for g in np.meshgrid(As,Ns,indexing='ij')]
def w0(p3item='gravity_up'):
    l=Y.main2(0); ps=[dict(q) for q in l['planets']]; ps[3]['item']=p3item; l=dict(l,planets=ps)
    Nmax=int(round(l['fuel']*90)); A2,N2=[g.ravel() for g in np.meshgrid(np.arange(0,201,6),np.arange(1,Nmax+1),indexing='ij')]; c=0
    for L in range(0,240,12): c+=int((sim35.run(l,np.r_[0,L+A2],np.r_[0,L+A2+N2],L=L,maxf=L+1300)['res']==1).sum())
    return c
xs=eval(sys.argv[1]); ys=eval(sys.argv[2]); t0=time.time()
for x in xs:
  for y in ys:
    Y.BLOCK=dict(p=(x,y),cls=0); l=T.m1(104,Y); g=0
    for L in range(0,300,3):
        g+=int((sim35.run(l,L+AA,L+AA+NN,L=L,maxf=L+1300)['res']==1).sum())
        if g: break
    if g: continue
    c=w0(); print((x,y),'goal0 w0_p3up',c,'%.0fs'%(time.time()-t0),flush=True)
