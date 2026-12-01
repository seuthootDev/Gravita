# Stage5 최종값(씬과 같아야 한다). python final5.py → 해법·방치·민감도·필수 요소 검사.
import math
from explore5b import *
def final():
    return layout(ship=(200,150),v0=(0,100),fuel=1.2,
      planets=[dict(p=(860,360),r=24,s=1.0e7,rad=280,md=80),      # 0 = 블랙홀
               dict(p=(620,390),r=46,s=9.6e6,rad=260,md=60)],     # 1 = 행성
      whs=[dict(p=(200,420),partner=1,off=(0,48)),dict(p=(680,110),partner=0,off=(0,48))],G=(600,540))
SOL=[156,196]
if __name__=='__main__':
    l=final()
    for lag in (0,1): r=run(l,SOL,lag=lag); print('sol lag',lag,r[0],r[1],'fuel_left %.2f'%(r[2]/l.fuel),'warp',r[4])
    print('idle',run(l,[])[:2])
    for name,mod in (('no BH',lambda l:l.planets.pop(0)),('no planet',lambda l:l.planets.pop(1))):
        m=final(); mod(m); print(name, run(m,SOL)[:2])
    print('no wormhole',run(l,SOL,wh_on=False)[:2])
    ok=[(s,d) for s in range(100,240) for d in range(1,73) if run(l,[s,s+d],lag=1)[0]=='WIN' and run(l,[s,s+d])[0]=='WIN']
    st=sorted(set(s for s,d in ok)); print('robust wins',len(ok),'starts',st[0],'-',st[-1],'n',len(st))
    print('len range at 156:',[d for s,d in ok if s==156][:3],'..',[d for s,d in ok if s==156][-1])
    print('hold-from-0',run(l,[0,9999])[:2],' hold-after-warp(140)',run(l,[140,9999])[:3])
