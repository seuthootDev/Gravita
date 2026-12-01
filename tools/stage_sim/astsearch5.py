# T9 소행성 탐색 5(numpy): "기다렸다 출발" — 일찍 출발하면 비행 중반(행성 A~B 사이)에 소행성과 만나고,
# S0 이후 출발은 소행성이 지나간 뒤라 산다. astsearch2와 달리 충돌이 출발 직후가 아니라 비행 중반이어야 한다.
import sys,random,math
import numpy as np
from explore3 import *
l=layout(); l.G=(1000,110)
cells=[(s,d) for s in range(0,62,2) for d in range(56,91,2)]
W=[c for c in cells if run(l,[c[0],c[0]+c[1]],ast_on=False)[0]=='WIN']
T={c:np.array(run(l,[c[0],c[0]+c[1]],trace=True,ast_on=False)[3]) for c in W}
random.seed(int(sys.argv[1])); best=[]
for it in range(int(sys.argv[2])):
    p=np.array((random.uniform(250,1100),random.uniform(60,600))); sp=random.uniform(12,60); a=random.uniform(0,2*math.pi)
    v=np.array((sp*math.cos(a),sp*math.sin(a)))
    if not all(30<p[0]+v[0]*t<1122 and 30<p[1]+v[1]*t<618 for t in (0,1,2)): continue
    dead={}
    for c,t in T.items():
        tt=np.arange(len(t))[:,None]*DT
        h=np.nonzero(np.hypot(*(t-p-v*tt).T)<29)[0]
        if len(h): dead[c]=int(h[0])
    if not dead: continue
    for S0 in range(16,40,2):
        e=[c for c in W if c[0]<S0]; lt=[c for c in W if S0<=c[0]<S0+18]
        if not e or not lt: continue
        ke=[dead[c] for c in e if c in dead]
        if len(ke)<0.9*len(e) or min(ke)<50: continue
        al=[c for c in lt if c not in dead and c[1]<=76]
        if len(al)<0.6*len([c for c in lt if c[1]<=76]): continue
        best.append((min(ke),S0,len(al),[round(q) for q in p],[round(q) for q in v]))
        break
best.sort(key=lambda b:(-b[0]))
for b in best[:15]: print(b)
