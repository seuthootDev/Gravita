# Stage4 파라미터 탐색: 블랙홀 세기·우주선 출발점·초속 → 가장 넓은 WIN 창의 Goal.
import math,collections,itertools
from sim3 import *
from explore4 import layout,hits
def evaluate(l,S=range(0,120,6),D=range(6,126,6)):
    res={}
    for s in S:
        for d in D:
            if d>l.fuel*60: continue
            res[(s,d)]=(run(l,[s,s+d],trace=True,maxf=900),run(l,[s,s+d],off=(0,),trace=True,maxf=900))
    best=None
    for gx in range(60,1101,40):
        for gy in range(50,611,40):
            G=(gx,gy); P=l.planets[0]
            if math.hypot(gx-P['p'][0],gy-P['p'][1])<P['rad']+20: continue
            if math.hypot(gx-l.ship[0],gy-l.ship[1])<250: continue
            w=[k for k,v in res.items() if hits(v[0],G)]
            if any(hits(v[1],G) for v in res.values()): continue
            if best is None or len(w)>best[0]: best=(len(w),G,w)
    return best
out=[]
for s,sy,vx,bx in itertools.product((1.2e7,1.8e7,2.6e7),(150,230,300),(40,70),(560,700)):
    l=layout(ship=(80,sy),v0=(vx,0),planets=[dict(p=(bx,340),r=24,s=s,rad=220,md=40)])
    idle=run(l,[],maxf=900)
    if idle[0]=='TIMEOUT' or idle[0]=='MAP_OUT' and False: pass
    b=evaluate(l)
    if b: out.append((b[0],s,sy,vx,bx,idle[:2],b[1],b[2][:8]))
out.sort(key=lambda o:-o[0])
for o in out[:15]: print(o)
