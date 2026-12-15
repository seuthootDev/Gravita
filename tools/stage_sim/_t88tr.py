import numpy as np, sim33, t128c_lay as Y, time
t=time.time()
lay=Y.main2(0)
Ns=np.arange(18,46); L=150; A=150
o=sim33.run(lay,np.full(len(Ns),A),A+Ns,L=L,maxf=L+1500,trace=True)
print('res',dict(zip(Ns.tolist(),o['res'].tolist())))
print('got',dict(zip(Ns.tolist(),np.array(o['got']).astype(int).tolist())))
print('fr',o['fr'].tolist())
tr=o["tr"]; xs=np.array([t[0] for t in tr]); ys=np.array([t[1] for t in tr])
R=sim33.STAR_R
gx,gy=np.meshgrid(np.arange(0,1152,3.0),np.arange(0,648,3.0))
hit=np.zeros((len(Ns),)+gx.shape,bool)
for e in range(len(Ns)):
    n=min(o['fr'][e]-L,xs.shape[0])
    for k in range(0,n):
        hit[e]|=(gx-xs[k,e])**2+(gy-ys[k,e])**2<R*R
np.savez('_t88hit.npz',hit=hit,gx=gx,gy=gy,Ns=Ns,res=o['res'])
print('t',time.time()-t)
