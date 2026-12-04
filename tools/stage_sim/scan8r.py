import numpy as np, time, goalmap8b as G
best=[]
for bh in [(660,260),(700,260),(680,270),(720,270),(640,270)]:
 for (sy,vx) in [(120,200),(120,180),(130,170),(120,220)]:
  for fuel in [0.5]:
    for cls in [1,2]:
      for px in range(200,440,40):
        for py in range(440,600,40):
          lay=dict(ship=(140,sy),v0=(vx,0),fuel=fuel,vmax=1200,bh=[bh],planets=[dict(p=(px,py),cls=cls)])
          if np.hypot(690-bh[0],570-bh[1])<300 or np.hypot(px-bh[0],py-bh[1])<200: continue
          out,pf=G.goalmap(lay,step=3)
          for g in out:
            if g['ok']>=20 and g['cheap']==0 and g['early']==0:
              best.append((g['ok'],bh,sy,vx,cls,(px,py),g['G']))
best.sort(key=lambda b:-b[0])
for b in best[:25]: print(b)
