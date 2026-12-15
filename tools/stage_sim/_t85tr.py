import numpy as np, sim32, t127e_lay as Y, sys
lay=Y.main2(1)
sums=list(range(42,54)); n1=24
P=np.array([(30+s-n1,82,82+n1) for s in sums])
o=sim32.run(lay,np.full(len(P),30),P[:,0],A2=P[:,1],B2=P[:,2],L=30,maxf=30+1500,trace=True)
print('res',o['res'].tolist(),'fr',o['fr'].tolist())
tr=o['tr']; xs=np.array([t[0] for t in tr]); ys=np.array([t[1] for t in tr])
R=sim32.STAR_R
lim=[min(o['fr'][e]-30, len(tr)) for e in range(len(P))]
gx,gy=np.meshgrid(np.arange(300,1150,2.0),np.arange(10,740,2.0))
hit=np.zeros((len(P),)+gx.shape,bool)
for e in range(len(P)):
    px=xs[:lim[e],e]; py=ys[:lim[e],e]
    for k in range(0,len(px)):
        hit[e]|=(gx-px[k])**2+(gy-py[k])**2<R*R
np.savez('_t85hit.npz',hit=hit,gx=gx,gy=gy,sums=sums)
def pat(i): return ''.join('S' if hit[e].flat[i] else '.' for e in range(len(P)))
for want in ['....SSSSSS..','...SSSSSSS..']:
    m=np.ones(gx.shape,bool)
    for e,c in enumerate(want): m&= hit[e] if c=='S' else ~hit[e]
    ii=np.where(m.ravel())[0]
    print(want, len(ii))
    for i in ii[::max(1,len(ii)//25)]: print('  ',gx.flat[i],gy.flat[i])
print('orig',pat(np.argmin((gx-680)**2+(gy-60)**2)))
