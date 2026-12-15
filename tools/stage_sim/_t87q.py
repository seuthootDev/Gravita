import numpy as np
d=np.load('_t87hit.npz'); hit=d['hit']; gx=d['gx']; gy=d['gy']; Ns=list(d['Ns'])
def m(band):
    M=~hit[Ns.index(27)]
    for n in band: M&=hit[Ns.index(n)]
    return M
def pat(i): return ''.join('S' if hit[e].flat[i] else '.' for e in range(len(Ns)))
print('Ns',Ns); print('orig',pat(np.argmin((gx-420)**2+(gy-252)**2)))
for band in [range(28,34),range(29,35),range(28,35)]:
    M=m(band); ii=np.where(M.ravel())[0]
    dd=np.hypot(gx.flat[ii]-420,gy.flat[ii]-252)
    o=np.argsort(dd)
    print(list(band),len(ii))
    for i in ii[o[:15]]: print('   ',gx.flat[i],gy.flat[i],pat(i))
