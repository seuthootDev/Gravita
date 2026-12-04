import numpy as np, time, goalmap8b as G
t0=time.time(); best=[]
for bh in [(640,330),(680,300),(600,300)]:
 for (sy,vx) in [(120,200),(110,220),(130,190),(140,180)]:
  for fuel in [0.5,0.6]:
    for cls in [0,1,2]:
      for px in range(200,520,60):
        for py in range(440,620,40):
          lay=dict(ship=(140,sy),v0=(vx,0),fuel=fuel,vmax=1200,bh=[bh],planets=[dict(p=(px,py),cls=cls)])
          if np.hypot(px-bh[0],py-bh[1])<200: continue
          out,pf=G.goalmap(lay,step=3)
          for g in out:
            if g['ok']>=14 and g['cheap']==0 and g['early']<=g['ok']*0.1:
              best.append((g['ok'],g['early'],bh,sy,vx,fuel,cls,(px,py),g['G']))
 print('t',round(time.time()-t0),len(best),flush=True)
best.sort(key=lambda b:-b[0])
for b in best[:40]: print(b)
