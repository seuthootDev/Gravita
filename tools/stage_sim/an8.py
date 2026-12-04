import numpy as np, sim8b as S, collections
from scan8s import two_grid
LAY=dict(ship=(78,187),v0=(99.4,31.2),fuel=1.75,planets=[dict(p=(476,476),cls=0),dict(p=(672,195),cls=2)],G=(820,340))
def analyze(lay):
    F=int(round(lay['fuel']*60))
    a1,b1,a2,b2=two_grid(lay,F,step=1,cstep=3)
    o=S.run(lay,a1,b1,A2=a2,B2=b2,maxf=900); w=o['res']==1; u=o['used']*100
    g=w&(u>=70)&(u<=95)
    print('wins',w.sum(),'good',g.sum())
    d=collections.defaultdict(list)
    for i in np.nonzero(w)[0]: d[b1[i]].append((a2[i],b2[i]-a2[i],round(u[i])))
    for l1 in sorted(d):
        cs=sorted(set(x[0] for x in d[l1]))
        print('l1',l1,'n',len(d[l1]),'c',cs[0],'..',cs[-1],'ncs',len(cs),'l2',min(x[1] for x in d[l1]),'..',max(x[1] for x in d[l1]))
    return o,a1,b1,a2,b2
if __name__=='__main__':
    o,a1,b1,a2,b2=analyze(LAY)
    # idle path & frames near planets
    t=S.run(LAY,[0],[60],A2=[200],B2=[230],trace=True,maxf=900)
    print('sample res',t['res'],t['fr'],t['used'])
    for f in range(0,len(t['tr']),30): print(f,int(t['tr'][f][0][0]),int(t['tr'][f][1][0]),int(np.hypot(t['tr'][f][2][0],t['tr'][f][3][0])))
