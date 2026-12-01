# Stage5 전체 레이아웃 탐색: 출발→웜홀 A→B→블랙홀(+행성). 1펄스 (시작,길이) 격자 → Goal 후보별 WIN 수.
# 조건: 웜홀 끄면 0, 행성 끄면 0(행성이 있을 때), 방치는 실패.
import sys,math,json,collections
from sim5 import *
BASE=dict(ship=(200,150),v0=(0,100),fuel=1.5,
  planets=[dict(p=(820,380),r=24,s=1.0e7,rad=300,md=80)],   # 0 = 블랙홀
  whs=[dict(p=(200,420),partner=1,off=(0,48)),dict(p=(880,110),partner=0,off=(0,48))],G=(-9999,-9999))
def layout(**kw):
    l=L(); d=dict(BASE); d.update(kw)
    for k,v in d.items(): setattr(l,k,v)
    return l
def scan(l,S=range(0,300,6),D=range(4,92,4),lag=0):
    out={}
    for s in S:
        for d in D:
            if d>l.fuel*60+8: continue
            out[(s,d)]=run(l,[s,s+d],maxf=900,trace=True,lag=lag)
    return out
def hits(r,G,R=44): return any(math.hypot(x-G[0],y-G[1])<R for x,y in r[3])
if __name__=='__main__':
    kw=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
    l=layout(**kw)
    r=run(l,[],maxf=900,trace=True); print('idle',r[0],r[1],r[4][:2])
    res=scan(l); print(collections.Counter(v[0] for v in res.values()))
    noWH={k:run(l,[k[0],k[0]+k[1]],maxf=900,trace=True,wh_on=False) for k in res}
    np=len(l.planets)
    best=[]
    for gx in range(340,1121,30):
        for gy in range(100,620,30):
            G=(gx,gy)
            if any(math.hypot(gx-P['p'][0],gy-P['p'][1])<P['r']+70 for P in l.planets): continue
            if any(math.hypot(gx-W['p'][0],gy-W['p'][1])<90 for W in l.whs): continue
            if hits(r,G): continue
            w=[k for k,v in res.items() if hits(v,G)]
            if not w or any(hits(v,G) for v in noWH.values()): continue
            best.append((len(w),G,sorted(set(k[0] for k in w))[:10],sorted(set(k[1] for k in w))[:8]))
    best.sort(key=lambda b:-b[0])
    for b in best[:15]: print(b)
