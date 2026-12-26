import json,time,t158a_g as g
C=json.load(open('t158a_p_45.json')); 
for o,l,S in C: print(o['L1'],o['L2'],o['L3'],o['s'],S)
l=C[0][1] if C[0][0]['L1']>.6 else C[1][1]
t=time.time(); g.score(l); print('t1',time.time()-t); t=time.time(); print(g.score(l)); print('t2',time.time()-t)
print({k:l[k] for k in ('pulsar','geo','cs','fu','v0','vmax','ship')})
