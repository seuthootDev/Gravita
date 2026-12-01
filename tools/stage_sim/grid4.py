# Stage4 WIN 지도: 행=시작 프레임, 열=길이. W=WIN, B=블랙홀, M=맵 밖, .=그 외(타임아웃)
import sys,json
from sim3 import *
from explore4 import layout
def gridmap(l,S=range(0,232,6),D=range(3,64,3)):
    print('     '+''.join(str(d//10%10) if d%10<3 else ' ' for d in D))
    for s in S:
        row=''
        for d in D:
            if d>l.fuel*60+1: row+=' '; continue
            r=run(l,[s,s+d],maxf=1200)[0]
            row+={'WIN':'W','PLANET':'B','MAP_OUT':'M','HAZARD':'x'}.get(r,'.')
        print(f'{s:4d} '+row)
if __name__=='__main__':
    kw=json.loads(sys.argv[1])
    for k in ('ship','v0','G'):
        if k in kw: kw[k]=tuple(kw[k])
    for P in kw.get('planets',[]): P['p']=tuple(P['p'])
    l=layout(**kw); print('idle',run(l,[])[:2]); gridmap(l)
