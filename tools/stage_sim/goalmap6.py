# Goal 후보 격자별 WIN 수 (trace 1회로 모든 Goal 확인). python goalmap6.py '<layout>' '[st0,st1,step]' '[l0,l1,step]' [xmax]
import sys,json,math
from sim6 import run,L
d=json.loads(sys.argv[1]); starts=range(*json.loads(sys.argv[2])); lens=range(*json.loads(sys.argv[3]))
xmax=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
P=d['planets'][0]
goals=[(x,y) for x in range(60,1100,20) for y in range(60,600,20)
       if x<=xmax and all(math.hypot(x-Q['p'][0],y-Q['p'][1])>Q['b']+50 for Q in d['planets'])]
cnt={g:[] for g in goals}
l=L(ship=d['ship'],v0=d['v0'],fuel=99,G=None,planets=d['planets'])
for st in starts:
    for ln in lens:
        r=run(l,[st,st+ln],maxf=2400,trace=True,vmax=d.get('vmax',410)); tr=r[3]
        for g in goals:
            gx,gy=g
            for (x,y) in tr:
                if (x-gx)**2+(y-gy)**2<44*44: cnt[g].append((st,ln)); break
# 무추진·일직선(중력 끔) 경로가 지나는 Goal 제외
idle=run(l,[],maxf=2400,trace=True)[3]
best=sorted(cnt.items(),key=lambda kv:-len(kv[1]))
out=[]
for g,w in best:
    if any((x-g[0])**2+(y-g[1])**2<60*60 for x,y in idle): continue
    lns=[ln for _,ln in w]
    out.append((g,len(w),min(lns) if lns else 0,max(lns) if lns else 0))
    if len(out)>=15: break
for o in out: print(o)
