# Stage5: 블랙홀 뒤 행성 위치 탐색(빠른 판). 궤적마다 Goal 격자 칸 집합을 미리 계산.
import sys,math,json,collections
from explore5b import *
B=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
PL=json.loads(sys.argv[2]) if len(sys.argv)>2 else [[1000,520],[1040,300],[700,520],[960,560]]
BH=dict(p=(860,360),r=24,s=1.0e7,rad=320,md=80)
B.setdefault('whs',[dict(p=(200,420),partner=1,off=(0,48)),dict(p=(680,110),partner=0,off=(0,48))])
B.setdefault('planets',[BH])
S=range(120,300,6); D=range(4,92,6); GS=30
def cells(tr):
    c=set()
    for x,y in tr:
        for gx in range(int((x-44)//GS)+1,int((x+44)//GS)+1):
            for gy in range(int((y-44)//GS)+1,int((y+44)//GS)+1):
                if math.hypot(gx*GS-x,gy*GS-y)<40: c.add((gx*GS,gy*GS))
    return c
if __name__=="__main__": base=layout(**B); off={k:cells(v[3]) for k,v in scan(base,S,D).items()}
if __name__=="__main__": offall=set().union(*off.values())
for px,py in (PL if __name__=="__main__" else []):
    pl=dict(p=(px,py),r=46,s=9.6e6,rad=260,md=60)
    l=layout(**dict(B,planets=[BH,pl]))
    r=run(l,[],maxf=900,trace=True); ic=cells(r[3])
    res={k:(v[0],cells(v[3])) for k,v in scan(l,S,D).items()}
    cnt=collections.defaultdict(list)
    for k,(o,c) in res.items():
        for g in c - off[k]: cnt[g].append(k)
    out=[]
    for G,w in cnt.items():
        if G in ic or G in offall or len(w)<4: continue
        if math.hypot(G[0]-px,G[1]-py)<100 or math.hypot(G[0]-860,G[1]-360)<100 or not(330<G[0]<1130 and 60<G[1]<620): continue
        st=sorted(set(k[0] for k in w))
        out.append((len(w),G,st[0],st[-1],len(st)))
    out.sort(key=lambda b:-b[0])
    print('planet',(px,py),'idle',r[0],r[1],collections.Counter(v[0] for v in res.values()))
    for b in out[:6]: print('  ',b)
