# Stage4 레이아웃 탐색: 블랙홀 = 행성 항목(r=코어 24, 충돌 판정 r+18). 1펄스 (시작,길이) 격자 → Goal 후보별 WIN 수 (전부/블랙홀끔).
import sys,math,json,collections
from sim3 import *
def layout(**kw):
    l=L(); l.ship=(420,60); l.v0=(60,0); l.fuel=1.0  # Stage4 최종값 (G=(800,430))
    l.planets=[dict(p=(700,330),r=24,s=1.0e7,rad=320,md=80)]  # 0 = 블랙홀
    l.asts=[]; l.G=(-9999,-9999)
    for k,v in kw.items(): setattr(l,k,v)
    return l
def scan(l,S=range(0,150,5),D=range(5,130,5)):
    out={}
    for s in S:
        for d in D:
            if d>l.fuel*60+8: continue
            th=[s,s+d]
            out[(s,d)]=[run(l,th,off=o,trace=True) for o in ((),(0,))]
    return out
def hits(r,G,R=44):
    return any(math.hypot(x-G[0],y-G[1])<R for x,y in r[3])
if __name__=='__main__':
    kw=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
    kw={k:(tuple(v) if isinstance(v,list) and k!='planets' else v) for k,v in kw.items()}
    l=layout(**kw)
    print('idle',run(l,[])[:2])
    res=scan(l)
    print(collections.Counter(v[0][0] for v in res.values()))
    best=[]
    for gx in range(60,1121,40):
        for gy in range(40,620,40):
            G=(gx,gy)
            if any(math.hypot(gx-P['p'][0],gy-P['p'][1])<P['rad']+30 for P in l.planets): continue
            w=[k for k,v in res.items() if hits(v[0],G)]
            wb=[k for k,v in res.items() if hits(v[1],G)]
            if w and not wb: best.append((len(w),G,w[:5]))
    best.sort(key=lambda b:-b[0])
    for b in best[:20]: print(b)
