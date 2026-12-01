# Stage4 탐색 5: "기다렸다가 가장자리에서 추진" 창(길이 45 고정, 시작 1프레임 단위)이 가장 넓은 Goal·설정.
import math,itertools
from sim3 import *
from explore4 import layout,hits
out=[]
for s,v,md,sx in itertools.product((0.8e7,1.2e7),(40,60),(40,60),(250,330)):
    l=layout(ship=(sx,140),v0=(v,0),fuel=2.0,planets=[dict(p=(620,330),r=24,s=s,rad=300,md=md)])
    idle=run(l,[],trace=True,maxf=1500)
    if idle[0]!='PLANET': continue
    F=idle[1]
    res={st:run(l,[st,st+45],trace=True,maxf=1200) for st in range(0,F)}
    off=[run(l,[st,st+d],off=(0,),trace=True,maxf=1200) for st in range(0,F,10) for d in (20,45,80)]
    P=(620,330); best=None
    for gx in range(60,1101,20):
        for gy in range(50,611,20):
            G=(gx,gy); dist=math.hypot(gx-P[0],gy-P[1]); ang=math.degrees(math.atan2(gy-P[1],gx-P[0]))%360
            if dist<120 or not(0<=ang<=180) or hits(idle,G) or any(hits(o,G) for o in off): continue
            w=[st for st,r in res.items() if hits(r,G)]
            if w and (best is None or len(w)>best[0]): best=(len(w),G,round(ang),round(dist),w[0],w[-1])
    out.append((best,s,v,md,sx,F))
out.sort(key=lambda o:-(o[0][0] if o[0] else 0))
for o in out[:10]: print(o)
