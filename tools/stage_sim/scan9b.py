# T17: 엄격한 탐색. 블랙홀 근점(방치, 행성 포함) <=45px, 승리 창이 모두 근점 프레임 근처(B >= pf-5),
# 행성 영향권이 패널을 덮지 않음(rect_d >= 영향권-20), 블랙홀 영향권 rect_d>=300.
import numpy as np, goalmap8b as G, sim8b as S, time
def rect_d(x,y): return np.hypot(max(690-x,0,x-1128), max(570-y,0,y-632))
RAD={1:240,2:280}
fams=[((1010,120),(-200,0)),((1010,320),(-200,0)),((560,80),(0,200)),((820,80),(0,200)),((1010,220),(-200,0))]
best=[]; t0=time.time()
for ship,v0 in fams:
 for bx in range(240,900,40):
  for by in range(140,460,40):
   if rect_d(bx,by)<300 or np.hypot(bx-ship[0],by-ship[1])<320: continue
   lay0=dict(ship=ship,v0=v0,fuel=0.5,vmax=1200,bh=[(bx,by)])
   o=S.run(lay0,[0],[0],trace=True,maxf=500); d=[np.hypot(t[0][0]-bx,t[1][0]-by) for t in o['tr']]
   if not(26<=min(d)<=45) or o['res'][0]==5: continue
   for cls in [1,2]:
    for px in range(120,1060,60):
     for py in range(100,560,60):
      if np.hypot(px-bx,py-by)<200 or np.hypot(px-ship[0],py-ship[1])<RAD[cls]+20 or rect_d(px,py)<RAD[cls]-20: continue
      lay=dict(lay0,planets=[dict(p=(px,py),cls=cls)])
      out,pf=G.goalmap(lay,step=3)
      o2=S.run(lay,[0],[0],trace=True,maxf=pf+2); dp=np.hypot(o2['tr'][pf][0][0]-bx,o2['tr'][pf][1][0]-by)
      if dp>45: continue
      for g in out:
        if rect_d(*g['G'])<50: continue
        if g['ok']>=12 and g['cheap']==0 and g['early']==0:
          best.append((g['ok'],ship,(bx,by),cls,(px,py),g['G'],pf,round(dp)))
best.sort(key=lambda b:-b[0])
print('t',time.time()-t0,len(best))
seen=set()
for b in best:
  k=(b[1],b[2],b[3],b[4])
  if k in seen: continue
  seen.add(k); print(b)
  if len(seen)>=30: break
