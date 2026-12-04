import numpy as np, sim8b as S, sys
def check(lay, amax=200):
    o=S.grid(lay,amax=amax,step=1,lens=range(2,int(round(lay['fuel']*60))+1),maxf=900)
    w=o['res']==1; A=o['A'][w]; B=o['B'][w]; u=o['used'][w]*100
    print('wins',w.sum(),'used range',(round(u.min()) if w.any() else None, round(u.max()) if w.any() else None),'cheap<70',(u<70).sum())
    for a in sorted(set(A)): 
        ls=sorted(B[A==a]-a); print(' A',a,'len',ls[0],'..',ls[-1],len(ls))
    idle=S.run(lay,[0],[0],maxf=1500); print('idle',idle['res'][0],idle['fr'][0])
    ng=S.run(lay,[0],[int(lay['fuel']*60)],grav=False,maxf=1500); print('nograv full',ng['res'][0])
    return o
if __name__=='__main__':
    lay=dict(ship=(140,120),v0=(200,0),fuel=0.5,vmax=1200,bh=[(640,330)],planets=[dict(p=(320,500),cls=1)],G=(120,560))
    check(lay)
