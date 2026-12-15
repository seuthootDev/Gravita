# 화염 자리 훑기: 정거장을 지난 뒤 밀지 않으면 화염에 떨어지는(충돌·HEAT) 쌍 수와, 둘째 밀기로 살아 나가는 쌍 수
import numpy as np, t132e_s as Q, t132e_lay as T, os, json, sys
A1=range(90,220,3); N1=[22,26,30]; A2=range(5,200,6); N2=range(3,27,4)
P0=json.loads(os.environ.get('P','{}'))
for cls in (1,2):
 for fx in range(880,1120,30):
  for fy in range(200,520,30):
    P=dict(P0,FIRE=dict(p=(fx,fy),cls=cls,ab='fire'))
    lay=T.lay(P,fin=False,finale=False,refl=False,G=None)
    rc=Q.grid([60],A1,N1,[0],[0],lay=lay,two=False)[0]; R=rc[5]
    dead={(a,n) for a,n,x,c in zip(rc[1],rc[2],R['res'],R['charge_f']) if c>=0 and x==8}
    if len(dead)<10: continue
    r=Q.grid([60],A1,N1,A2,N2,lay=lay)[0]; R2=r[5]
    sv={(a,n) for a,n,x,c in zip(r[1],r[2],R2['res'],R2['charge_f']) if (a,n) in dead and x in (0,4,1)}
    print(cls,fx,fy,'dead',len(dead),'saved',len(sv),'heat-deaths',sum(1 for x,c in zip(R['res'],R['charge_f']) if c>=0 and x==8),flush=True)
