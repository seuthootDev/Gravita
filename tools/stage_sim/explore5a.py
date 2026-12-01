# Stage5 1단계(왼쪽 절반) 탐색: 출발·행성 고정, 1펄스 (시작,길이) → 웜홀 A 후보 위치별 히트 수와 진입 속도.
import sys,math,json,collections
from sim5 import *
def left(ship,v0,planet):
    l=L(); l.ship=ship; l.v0=v0; l.fuel=2.0
    l.planets=[dict(p=planet,r=46,s=9.6e6,rad=260,md=60)]
    l.whs=[]; l.G=(-9999,-9999); return l
if __name__=='__main__':
    ship=tuple(json.loads(sys.argv[1])); v0=tuple(json.loads(sys.argv[2])); pl=tuple(json.loads(sys.argv[3]))
    l=left(ship,v0,pl)
    r=run(l,[],maxf=900,trace=True); print('idle',r[0],r[1])
    res={}
    for s in range(0,180,6):
        for d in range(4,70,4):
            res[(s,d)]=run(l,[s,s+d],maxf=600,trace=True)
    print(collections.Counter(v[0] for v in res.values()))
    idle_tr=r[3]
    best=[]
    for ax in range(60,560,30):
        for ay in range(100,600,30):
            if math.hypot(ax-pl[0],ay-pl[1])<46+60: continue
            if any(math.hypot(x-ax,y-ay)<40 for x,y in idle_tr): continue
            w=[k for k,v in res.items() if any(math.hypot(x-ax,y-ay)<40 for x,y in v[3])]
            if w: best.append((len(w),(ax,ay),sorted(set(k[0] for k in w))[:12]))
    best.sort(key=lambda b:-b[0])
    for b in best[:15]: print(b)
