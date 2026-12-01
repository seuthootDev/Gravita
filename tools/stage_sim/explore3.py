# Stage3 레이아웃 탐색: 1펄스 (시작,길이) 격자 궤적 → Goal 후보별 WIN 수 (전부/행성A끔/행성B끔).
import sys,math,json,collections
from sim3 import *
def layout(**kw):
    l=L(); l.ship=(40,560); l.v0=(25,0); l.fuel=1.5  # Stage3 최종값
    l.planets=[dict(p=(330,380),r=44,s=1.6e7,rad=200,md=60),
               dict(p=(800,280),r=48,s=2.0e7,rad=210,md=60)]
    l.asts=[dict(p=(714,416),v=(-24,34))]; l.G=(-9999,-9999)  # Goal 탐색 시 G는 화면 밖. 최종 G=(1000,110)
    for k,v in kw.items(): setattr(l,k,v)
    return l
def scan(l,S=range(0,120,4),D=range(4,100,4)):
    out={}
    for s in S:
        for d in D:
            if d>l.fuel*60+8: continue
            th=[s,s+d]
            out[(s,d)]=[run(l,th,off=o,trace=True) for o in ((),(0,),(1,))]
    return out
def hits(r,G,R=44):
    return any(math.hypot(x-G[0],y-G[1])<R for x,y in r[3])
if __name__=='__main__':
    kw=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
    l=layout(**kw)
    print('idle',run(l,[])[:2])
    res=scan(l)
    print(collections.Counter(v[0][0] for v in res.values()))
    best=[]
    for gx in range(700,1121,30):
        for gy in range(40,620,30):
            G=(gx,gy)
            if any(math.hypot(gx-P['p'][0],gy-P['p'][1])<P['rad']+30 for P in l.planets): continue
            w=[k for k,v in res.items() if hits(v[0],G)]
            wa=[k for k,v in res.items() if hits(v[1],G)]
            wb=[k for k,v in res.items() if hits(v[2],G)]
            if w: best.append((len(w),len(wa),len(wb),G,w[:6]))
    best.sort(key=lambda b:(-(b[1]==0 and b[2]==0),-b[0]))
    for b in best[:15]: print(b)
