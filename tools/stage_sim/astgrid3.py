# T9: 소행성 배치 하나의 WIN 지도(행=시작, 열=길이). W=WIN, x=소행성, .=그 외
import sys,json
from explore3 import *
p=tuple(json.loads(sys.argv[1])); v=tuple(json.loads(sys.argv[2]))
l=layout(fuel=float(sys.argv[3]) if len(sys.argv)>3 else 1.5); l.G=(1000,110); l.asts=[dict(p=p,v=v)]; fm=int(round(l.fuel*60))
print('    '+''.join(str(d//10%10) if d%10==0 else ' ' for d in range(40,fm+1,2)))
for s in range(0,72,2):
    row=''
    for d in range(40,fm+1,2):
        r=run(l,[s,s+d])[0]; row+={'WIN':'W','HAZARD':'x'}.get(r,'.')
    print(f'{s:3d} '+row)
print('idle',run(l,[])[:2])
