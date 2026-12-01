# Stage5: 행성 위치 격자 전체 탐색(explore5c 확장). 조건: 같은 입력에서 행성을 끄면 Goal을 놓친다, 방치 궤적은 Goal을 안 지난다.
import sys,math,json,collections
from explore5c import cells,layout,scan,run,BH,B,S,D
off={k:cells(v[3]) for k,v in scan(layout(**B),S,D).items()}
allout=[]
for px in range(560,1101,60):
    for py in range(150,601,60):
        if math.hypot(px-860,py-360)<160 or math.hypot(px-680,py-110)<110: continue
        pl=dict(p=(px,py),r=46,s=9.6e6,rad=260,md=60)
        l=layout(**dict(B,planets=[BH,pl]))
        r=run(l,[],maxf=900,trace=True); ic=cells(r[3])
        res={k:(v[0],cells(v[3])) for k,v in scan(l,S,D).items()}
        cnt=collections.defaultdict(list)
        for k,(o,c) in res.items():
            for g in c - off[k]: cnt[g].append(k)
        for G,w in cnt.items():
            if len(w)<4 or min(math.hypot(G[0]-x,G[1]-y) for x,y in r[3])<90: continue
            if math.hypot(G[0]-px,G[1]-py)<100 or math.hypot(G[0]-860,G[1]-360)<100 or not(340<G[0]<1120 and 90<G[1]<610): continue
            st=sorted(set(k[0] for k in w))
            allout.append((len(w),(px,py),G,r[0],st[0],st[-1],len(st)))
allout.sort(key=lambda b:-b[0])
seen=set()
for b in allout:
    if b[1] in seen: continue
    seen.add(b[1]); print(b)
    if len(seen)>20: break
