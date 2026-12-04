import json, sys, glob, numpy as np, sim8b as S
from scan8s import two_grid
rows=[json.loads(l) for f in sorted(glob.glob('s8_*.txt')) for l in open(f)]
items=[(c[1],r['lay'],tuple(c[0])) for r in rows for c in r['cands'][:2]]
items.sort(key=lambda t:-t[0])
for cnt,lay,G in items[:int(sys.argv[1])]:
    lay=dict(lay); lay['G']=G; F=int(round(lay['fuel']*60))
    AA,LL=np.meshgrid(np.arange(0,600,2),np.arange(1,F+1)); sa=AA.ravel(); sb=sa+LL.ravel()
    o1=S.run(lay,sa,sb,maxf=900); s1=int((o1['res']==1).sum())
    if s1: print('X single',s1,cnt,G,json.dumps(lay)); continue
    a1,b1,a2,b2=two_grid(lay,F,step=3,cstep=5)
    o2=S.run(lay,a1,b1,A2=a2,B2=b2,maxf=900); w=o2['res']==1; u=o2['used']*100
    good=w&(u>=70)&(u<=95)
    idle=S.run(lay,[0],[0],maxf=1500)['res'][0]; ng=S.run(lay,[0],[F],grav=False,maxf=1500)['res'][0]
    rm=[]
    for i in range(2):
        l2=dict(lay); l2['planets']=[p for j,p in enumerate(lay['planets']) if j!=i]
        rm.append(int((S.run(l2,a1,b1,A2=a2,B2=b2,maxf=900)['res']==1).sum()))
    gi=np.nonzero(good)[0]
    gap=(a2[gi]-b1[gi]) if len(gi) else np.array([0])
    print('OK' if good.sum() and idle!=1 and ng!=1 and max(rm)==0 else 'x', 'good',int(good.sum()),'of',len(a1),'cheap',int((w&(u<70)).sum()),'idle',idle,'ng',ng,'rm',rm,
          'l1',sorted(set(b1[gi]))[:1],sorted(set(b1[gi]))[-1:] ,'c',(a2[gi].min(),a2[gi].max()) if len(gi) else None,'gapmin',gap.min(), json.dumps(lay),flush=True)
