# Stage4 탐색 2: 블랙홀을 크게 돌아(≥120°) 왼쪽 아래 Goal로 돌아오는 경로만 센다.
import math,itertools,sys
from sim3 import *
from explore4 import layout,hits
def evaluate(l,gfilter,S=range(0,120,6),D=range(6,126,6)):
    res={}
    for s in S:
        for d in D:
            if d>l.fuel*60: continue
            res[(s,d)]=run(l,[s,s+d],trace=True,maxf=900)
    best=None
    for gx in range(60,1101,40):
        for gy in range(50,611,40):
            G=(gx,gy)
            if not gfilter(G): continue
            w=[k for k,v in res.items() if hits(v,G)]
            if best is None or len(w)>best[0]: best=(len(w),G,w)
    return best
out=[]
BX,BY=620,300
for s,sy,vx,rad in itertools.product((0.8e7,1.2e7,1.8e7),(110,180),(40,80),(220,260)):
    l=layout(ship=(80,sy),v0=(vx,0),planets=[dict(p=(BX,BY),r=24,s=s,rad=rad,md=40)])
    idle=run(l,[],maxf=900)
    b=evaluate(l,lambda G:G[0]<=BX-180 and G[1]>=BY+120)
    if b and b[0]: out.append((b[0],s,sy,vx,rad,idle[:2],b[1],b[2][:10]))
out.sort(key=lambda o:-o[0])
for o in out[:15]: print(o)
