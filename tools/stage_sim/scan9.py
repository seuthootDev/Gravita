# T17 Stage 9: 근점이 맞는 출발·블랙홀 쌍(peri9.py)에서 출구 행성·Goal 탐색(goalmap8b). cheap·early 0만.
import numpy as np, goalmap8b as G, sys, time
def rect_d(x,y): return np.hypot(max(690-x,0,x-1128), max(570-y,0,y-632))
fams=[((1010,320),(-200,0),[(460,180),(520,160),(560,180)]),((1010,120),(-200,0),[(460,280),(520,260),(560,280)])]
best=[]; t0=time.time()
for ship,v0,bhs in fams:
 for bh in bhs:
  for cls in [1,2]:
   for px in range(100,1100,80):
    for py in range(100,600,70):
      if np.hypot(px-bh[0],py-bh[1])<200 or np.hypot(px-ship[0],py-ship[1])<150 or rect_d(px,py)<100: continue
      lay=dict(ship=ship,v0=v0,fuel=0.5,vmax=1200,bh=[bh],planets=[dict(p=(px,py),cls=cls)])
      out,pf=G.goalmap(lay,step=3)
      for g in out:
        if rect_d(*g['G'])<40: continue
        if g['ok']>=12 and g['cheap']==0 and g['early']==0:
          best.append((g['ok'],ship,bh,cls,(px,py),g['G'],pf))
best.sort(key=lambda b:-b[0])
print('t',time.time()-t0)
for b in best[:40]: print(b)
