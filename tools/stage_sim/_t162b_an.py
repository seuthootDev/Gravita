import json, sys, numpy as np, copy, t162b_g as G
Ls=json.load(open('t162b_l1_6.json'))
for i,l in enumerate(Ls):
    print(i, {k:l[k] for k in ('ship','v0','vmax','collapse','planets','HA')})
    print('  comets', l['comet'])
    res,fr,_=G.sweep(l,Ls=G.L1); wf=res==17
    print('  codes', {int(k):int((res==k).sum()) for k in np.unique(res)}, 'w', wf.mean().round(3), 'bands', G.bands(wf))
    runs=[]; prev=False
    for L,v in enumerate(wf):
        if v and not prev: s=L
        if prev and not v: runs.append((s,L-1))
        prev=v
    print('  runs', runs)
    l2=copy.deepcopy(l); l2['collapse']=dict(l2['collapse'], limit=1e5)
    r2,_,_=G.sweep(l2,Ls=G.L1); w2=r2==17
    print('  no-growth w', w2.mean().round(3), 'late', w2[360:].mean().round(3), 'codes', {int(k):int((r2==k).sum()) for k in np.unique(r2)})
    r3,_,_=G.sweep(l,Ls=G.L1,comets=[]); print('  no-comet w', (r3==17).mean().round(3), {int(k):int((r3==k).sum()) for k in np.unique(r3)})
