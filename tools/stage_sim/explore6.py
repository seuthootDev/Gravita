# Stage 6 레이아웃 탐색: 행성을 크게 돌아 왼쪽 아래 Goal로 돌아오는 경로의 (시작,길이) 창 크기.
import math,sys
from sim6 import run,L
def lay(S,R,ship,v0,P=(620,330),b=60,md=70):
    return L(ship=ship,v0=v0,fuel=99,G=None,planets=[dict(p=P,s=S,r=R,md=md,b=b)])
def scan(l,goals,starts,lens):
    res={g:[] for g in goals}
    for st in starts:
        for ln in lens:
            r,f,fu,tr=run(l,[st,st+ln],trace=True,maxf=2400)
            for g in goals:
                for i,(x,y) in enumerate(tr):
                    if math.hypot(x-g[0],y-g[1])<44:
                        res[g].append((st,ln,i)); break
    return res
if __name__=='__main__':
    goals=[(x,y) for x in range(160,560,40) for y in range(440,620,40)]
    for S in [1.0e7,1.4e7,1.8e7]:
      for R in [260,300]:
        for v0 in [(30,0),(50,0)]:
            l=lay(S,R,(90,120),v0)
            idle=run(l,[])[0]
            res=scan(l,goals,range(0,241,12),range(20,421,20))
            best=sorted(res.items(),key=lambda kv:-len(kv[1]))[:3]
            print(S,R,v0,'idle',idle,[(g,len(w),min((w[i][1] for i in range(len(w))),default=0),max((w[i][1] for i in range(len(w))),default=0)) for g,w in best])
