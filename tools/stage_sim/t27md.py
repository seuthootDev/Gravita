import sys, numpy as np, t27g as T
lay = eval(sys.argv[1])
for g in eval(sys.argv[2]):
    Ls, lens, W, G, MD = T.wins(dict(lay, G=g))
    F=len(lens)-1
    print(g, 'win', W.sum(), 'md>35', (W&(MD>35)).sum(), 'md>50', (W&(MD>50)).sum(), 'md>35 & fuel>=70%', (W&(MD>35)&(lens>=0.7*F)[None,:]).sum())
    for i,L in enumerate(Ls):
        r=W[i]&(MD[i]>35)
        if r.any(): print('  L',L, ''.join('#' if r[j] else ('+' if W[i,j] else '.') for j in range(len(lens))))
