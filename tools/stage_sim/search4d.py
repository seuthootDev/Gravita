# Stage4 탐색 4: 세밀 격자(시작 2프레임, 길이 3프레임)로 Goal 후보별 WIN 칸 수. 블랙홀 끄면 못 깨는 Goal만.
import sys,json,math,collections
from sim3 import *
from explore4 import layout,hits
MIND=150
def fine(l,S,D):
    return {(s,d):run(l,[s,s+d],trace=True,maxf=1200) for s in S for d in D}
def goals(l,res,off,lo=40,hi=170):
    idle=run(l,[],trace=True,maxf=1200)
    P=l.planets[0]['p']; out=[]
    for gx in range(60,1101,20):
        for gy in range(50,611,20):
            G=(gx,gy); dist=math.hypot(gx-P[0],gy-P[1])
            if dist<MIND: continue
            if any(hits(v,G) for v in off): continue
            ang=math.degrees(math.atan2(gy-P[1],gx-P[0]))%360
            if not (lo<=ang<=hi) or hits(idle,G): continue
            w=[]
            for k,v in res.items():
                # Goal에 닿기 전에 코어에 빠지지 않았는지 = trace 안에서 G 접촉 (run은 코어 충돌로 끝나니 trace에 있으면 그 전에 닿은 것)
                if hits(v,G): w.append(k)
            if w: out.append((len(w),G,round(math.degrees(math.atan2(gy-P[1],gx-P[0]))%360),round(dist),w))
    out.sort(key=lambda o:-o[0]); return out
if __name__=='__main__':
    kw=json.loads(sys.argv[1])
    for k in ('ship','v0'): kw[k]=tuple(kw[k])
    for P in kw['planets']: P['p']=tuple(P['p'])
    l=layout(**kw); F=int(l.fuel*60)
    res=fine(l,range(0,200,3),range(3,F+1,3))
    off=[run(l,[s,s+d],off=(0,),trace=True,maxf=1200) for s in range(0,120,10) for d in range(3,F+1,6)]
    print('idle',run(l,[])[:2])
    for n,G,ang,dist,w in goals(l,res,off)[:12]:
        S=sorted(set(s for s,d in w)); D=sorted(set(d for s,d in w))
        print(n,G,'ang',ang,'dist',dist,'s',S[0],'-',S[-1],len(S),'d',D[0],'-',D[-1])
