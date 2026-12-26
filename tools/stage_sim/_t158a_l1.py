import json,sys,numpy as np,t158a_g as g
o,l,S=json.load(open(sys.argv[1]))[0]
for m in (1,2,3):
    w,q=g.grid(l,m,nA=g.NAm[m]); print('layer',m,'L win',''.join('#' if x else '.' for x in w.any((1,2))))
    print('   A win',''.join('#' if x else '.' for x in w.any((0,2))))
    res=q['res']; u,c=np.unique(res,return_counts=True); print('   codes',dict(zip(u.tolist(),c.tolist())))
w,q=g.grid(l,1,nA=20); 
for i,L in enumerate(range(0,240,4)):
    if i%3==0: print(L, ''.join(str(min(9,int(x))) for x in w[i].sum(1)))
