import sys, time, numpy as np, sim35 as S, t127d_lay as Y
st=int(sys.argv[1]); pts=eval(sys.argv[2])
def m1(oh):
    l=Y.main1(room=False,oh=oh); l['G']=Y.G; l['tess']=dict(l['tess'],goal_on=True); return l
As=np.arange(0,151,st); N1=np.arange(0,61,1)
A1,B1=[g.ravel() for g in np.meshgrid(As,N1,indexing='ij')]
for oh in pts:
    g=0; core=[]; l=m1(oh)
    for L in range(0,300,st):
        r=S.run(l,L+A1,L+A1+B1,L=L,maxf=L+1300)['res']
        g+=int((r==1).sum());
        if r[0]==17: core.append(L)
    s=S.run(l,np.array([0]),np.array([0]),L=60,maxf=1400)
    print(oh,'goal',g,'idlecoreL',len(core),'/',300//st, 'min/max',min(core),max(core),'L60',int(s['res'][0]),int(s['fr'][0]),flush=True)
