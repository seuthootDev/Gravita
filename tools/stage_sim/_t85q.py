import numpy as np
d=np.load('_t85hit.npz'); hit=d['hit']; gx=d['gx']; gy=d['gy']
def q(spec):
    m=np.ones(gx.shape,bool)
    for e,c in enumerate(spec):
        if c=='S': m&=hit[e]
        if c=='.': m&=~hit[e]
    ii=np.where(m.ravel())[0]; print(spec,len(ii))
    if len(ii):
        xs=gx.flat[ii]; ys=gy.flat[ii]; dd=np.hypot(xs-680,ys-60); o=np.argsort(dd)
        for k in o[:15]: print('  ',xs[k],ys[k],'d %.0f'%dd[k])
q('???.SSSSSS??')
q('??..SSSSSS??')
q('?...SSSSSS??')
