# T96k 실험: 곧은 화염·얼음 쌍 길(가운데 선)을 진입 각 ±6°로 지나 보기 — 가운데 0°만 지나고 ±3°부터 행성 충돌(안장점 불안정).
import numpy as np, sim25 as S, sys
NM={0:'run',1:'WIN',2:'PLANET',4:'MAP_OUT',8:'HEAT'}
def lay(v, ang, n, sp, d, cf, ci, alt, s0=150):
    P=[]
    for i in range(n):
        x=200+s0+i*sp; side=(1 if i%2==0 else -1) if alt else 1
        P.append(dict(p=(x,324-side*d),cls=cf,ab='fire')); P.append(dict(p=(x,324+side*d),cls=ci,ab='ice'))
    a=np.radians(ang)
    return dict(ship=(200,324),v0=(v*np.cos(a),v*np.sin(a)),fuel=0.0,wb=(0,0,200+s0+n*sp+300,648),planets=P,G=(200+s0+(n-1)*sp+sp*0.5,324))
for v in (130,230,350):
  for cf,ci in ((1,1),(0,0),(2,2),(1,0)):
    for d in (85,100,115):
      for sp in (120,160,200):
        for alt in (True,False):
          res=[]
          for ang in (-6,-3,0,3,6):
            o=S.run(lay(v,ang,4,sp,d,cf,ci,alt),[0],[0],L=0,maxf=2000)
            res.append(NM[int(o['res'][0])][0]+str(int(o['steam_f'][0])))
          if sum(r[0]=='W' for r in res)>=3: print(v,cf,ci,d,sp,alt,res)
print('---')
for v in (130,230,350):
  for cf,ci in ((1,1),(0,0)):
    for d in (85,115):
      for sp in (120,200):
        r=[]
        for alt in (True,False):
          o=S.run(lay(v,0,4,sp,d,cf,ci,alt),[0],[0],L=0,maxf=2000)
          r.append((NM[int(o['res'][0])],int(o['fr'][0]),int(o['steam_f'][0]),round(float(o['peak_heat'][0]),2),int(o['frost_f'][0])))
        print(v,cf,ci,d,sp,r)
