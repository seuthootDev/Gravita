# Stage 6 WIN 지도: Goal 후보별 (시작,길이) WIN 수와 길이 범위. 첫 사건이 Goal이어야 WIN.
import sys,json,math
from sim6 import run,L
d=json.loads(sys.argv[1]); goals=json.loads(sys.argv[2])
starts=range(*json.loads(sys.argv[3])); lens=range(*json.loads(sys.argv[4]))
for g in goals:
    l=L(ship=d['ship'],v0=d['v0'],fuel=99,G=g,planets=d['planets'])
    w=[]
    for st in starts:
        for ln in lens:
            r=run(l,[st,st+ln],maxf=2400,vmax=d.get('vmax',410))
            if r[0]=='WIN': w.append((st,ln,r[1]))
    byst={}
    for st,ln,f in w: byst.setdefault(st,[]).append(ln)
    print(g,len(w),'lens',min((x[1] for x in w),default=None),max((x[1] for x in w),default=None))
    for st in sorted(byst)[::max(1,len(byst)//8)]: print('   st',st,'lens',min(byst[st]),'-',max(byst[st]),len(byst[st]))
