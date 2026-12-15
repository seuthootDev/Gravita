import numpy as np
d=np.load('_t88hit.npz'); hit=d['hit']; gx=d['gx']; gy=d['gy']; Ns=list(d['Ns'])
def pat(i): return ''.join('S' if hit[e].flat[i] else '.' for e in range(len(Ns)))
print('Ns',Ns[0],Ns[-1]); print('orig',pat(np.argmin((gx-544)**2+(gy-364)**2)))
for lo,hi in [(34,41),(35,41),(35,40),(36,41)]:
    M=np.ones(gx.shape,bool)
    for n in range(19,lo): M&=~hit[Ns.index(n)]
    for n in range(lo,hi+1): M&=hit[Ns.index(n)]
    ii=np.where(M.ravel())[0]
    dd=np.hypot(gx.flat[ii]-544,gy.flat[ii]-364); o=np.argsort(dd)
    print(lo,hi,len(ii))
    for i in ii[o[:12]]: print('   ',gx.flat[i],gy.flat[i],pat(i))
