# 소행성 탐색 2: 시작이 너무 이른(s<S0) WIN만 막고 늦은 시작 WIN은 지킨다 → 반응 시간 확보 + 타이밍 의미.
import sys,random,math
from explore3 import *
import json
base=json.loads(sys.argv[2])
l=layout(**base); fm=int(round(l.fuel*60))
cells=[(s,d) for s in range(0,72,2) for d in range(56,fm+1,2)]
W=[c for c in cells if run(l,[c[0],c[0]+c[1]])[0]=='WIN']
tr={c:run(l,[c[0],c[0]+c[1]],trace=True)[3] for c in W}
S0=int(sys.argv[1])
random.seed(2); best=[]
for it in range(15000):
    p=(random.uniform(150,1100),random.uniform(40,620)); sp=random.uniform(10,45); a=random.uniform(0,2*math.pi)
    v=(sp*math.cos(a),sp*math.sin(a))
    dead=set()
    for c,t in tr.items():
        for f,(x,y) in enumerate(t):
            tt=f*DT
            if math.hypot(x-p[0]-v[0]*tt,y-p[1]-v[1]*tt)<29: dead.add(c); break
    e=[c for c in W if c[0]<S0]; lt=[c for c in W if c[0]>=S0]
    ke=sum(c in dead for c in e); kl=sum(c in dead for c in lt)
    if ke>=0.8*len(e) and kl<=0.15*len(lt):
        best.append((ke-3*kl,ke,kl,len(e),len(lt),[round(q) for q in p],[round(q) for q in v]))
best.sort(reverse=True)
for b in best[:10]: print(b)
