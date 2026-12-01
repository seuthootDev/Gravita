# Stage4 탐색 6: "중력권 안에 들어온 뒤 추진" 창. 길이 60(=연료 상한) 고정, 시작은 중력권 진입 이후만. 가장 긴 연속 창.
import math,itertools
from sim3 import *
from explore4 import layout,hits
BX,BY=620,330
out=[]
for s,md,v,(sx,sy),rad in itertools.product((0.6e7,1.0e7,1.6e7),(40,80),(30,60),((300,120),(250,200),(340,60)),(260,320)):
    l=layout(ship=(sx,sy),v0=(v,0),fuel=1.0,planets=[dict(p=(BX,BY),r=24,s=s,rad=rad,md=md)])
    idle=run(l,[],trace=True,maxf=1500)
    if idle[0]!='PLANET' or idle[1]>420: continue
    tr=idle[3]; enter=next(i for i,(x,y) in enumerate(tr) if math.hypot(x-BX,y-BY)<rad)
    res={st:run(l,[st,st+60],trace=True,maxf=1200) for st in range(enter,idle[1])}
    off=[run(l,[st,st+d],off=(0,),trace=True,maxf=1200) for st in range(0,idle[1],10) for d in (20,60)]
    best=None
    for gx in range(60,1101,20):
        for gy in range(50,611,20):
            G=(gx,gy); dist=math.hypot(gx-BX,gy-BY); ang=math.degrees(math.atan2(gy-BY,gx-BX))%360
            if dist<110 or not(20<=ang<=200) or hits(idle,G) or any(hits(o,G) for o in off): continue
            w=sorted(st for st,r in res.items() if hits(r,G))
            if not w: continue
            run_len=1;bestrun=1
            for a,b in zip(w,w[1:]):
                run_len=run_len+1 if b==a+1 else 1; bestrun=max(bestrun,run_len)
            if best is None or bestrun>best[0]: best=(bestrun,G,round(ang),round(dist),w[0],w[-1])
    if best: out.append((best,s,md,v,(sx,sy),rad,enter,idle[1]))
out.sort(key=lambda o:-o[0][0])
for o in out[:12]: print(o,flush=True)
