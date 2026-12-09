import numpy as np, sys
import sim20
from sim20 import run
sim20.MGR_MARGIN=float(sys.argv[1]); sim20.MGR_TURN=float(sys.argv[2])
W=sim20.MGR_TURN/60*57.2958
def table(cls, v, spin):
    rows={}
    for o in range(-160,0,2):
        lay=dict(ship=(176,324+o), v0=(v,0), fuel=0.0, wb=(-2000,-2000,6000,6000), vmax=410.0,
                 planets=[dict(p=(576,324), cls=cls, ab='magnetar', spin=spin, phase=50/60)])
        r=run(lay,[0],[0],maxf=500)
        if int(r['res'][0])==0 and r['mgr_f'][0]>0: rows[o]=r['mgr_f'][0]*W
    return rows
for cls in (0,1):
  for v in (200,300,400):
    ok=table(cls,v,-1); mx=max(ok.values()); worst=0; n80=0
    for o in ok:
        if ok[o]<0.6*mx: continue
        nb=[ok[o+d] for d in range(-20,21,2) if o+d in ok]
        worst=max(worst, ok[o]-min(nb), max(nb)-ok[o])
    big=[o for o in ok if 80<=ok[o]<=100]
    print('cls',cls,'v',v,'max',round(mx),'worst±20 (nominal>=60%max)',round(worst),'offsets 80-100deg:',len(big)*2,'px')
