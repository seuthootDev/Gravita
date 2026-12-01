# Stage4 탐색 3: Goal을 블랙홀 가까이(중력권 안·뒤편)에 두고 (시작,길이) 창 넓이를 잰다. 블랙홀을 끄면 못 깨야 한다.
import math,itertools
from sim3 import *
from explore4 import layout,hits
BX,BY=620,330
def ev(l):
    res={}
    for s in range(0,150,10):
        for d in range(4,int(l.fuel*60)+1,4):
            res[(s,d)]=(run(l,[s,s+d],trace=True,maxf=900),run(l,[s,s+d],off=(0,),trace=True,maxf=900))
    best=[]
    for dist in (90,120,150,180):
        for ang in range(0,360,20):
            a=math.radians(ang); G=(BX+dist*math.cos(a),BY+dist*math.sin(a))
            if not(40<G[0]<1110 and 40<G[1]<610): continue
            if any(hits(v[1],G) for v in res.values()): continue
            w=[k for k,v in res.items() if hits(v[0],G) and v[0][0]=='MAP_OUT' or (hits(v[0],G) and v[0][0]=='WIN')]
            # 궤적이 Goal에 닿기 전에 코어에 안 빠졌는지: hits는 trace 전체 기준이라 PLANET 결과도 지나가며 닿을 수 있다 → 허용(실게임은 Goal에서 끝)
            w=[k for k,v in res.items() if hits(v[0],G)]
            best.append((len(w),dist,ang,(round(G[0]),round(G[1])),sorted(set(d for s,d in w))[:12],sorted(set(s for s,d in w))))
    best.sort(key=lambda b:-b[0]); return best[:3]
for s,sy,vx,rad in itertools.product((1.2e7,2.0e7),(120,200),(30,60),(280,340)):
    l=layout(ship=(80,sy),v0=(vx,0),fuel=2.0,planets=[dict(p=(BX,BY),r=24,s=s,rad=rad,md=40)])
    idle=run(l,[],maxf=1200)
    for b in ev(l)[:1]: print(s,sy,vx,rad,idle[:2],b)
