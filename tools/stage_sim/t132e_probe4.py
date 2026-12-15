# 진입 원 자리마다: 둘째 밀기가 꼭 필요한 (a1,n1) 쌍 수 · 밀기 없이(코스트) 이기는 쌍 수 · 그 2밀기 WIN 수
import numpy as np, t132e_s as Q, t132e_lay as T, os, json
A1=range(90,200,4); N1=range(10,34,2); A2=range(10,240,6); N2=range(2,27,3)
P=json.loads(os.environ.get('P','{}'))
for fx in range(1250,1701,50):
  for fy in range(60,701,40):
    lay=T.lay(P,fin=False,finale=False,refl=False,G=(fx,fy),GR=50.0)
    rc=Q.grid([60],A1,N1,[0],[0],lay=lay,two=False)[0]; cw={(a,n) for a,n,x in zip(rc[1],rc[2],rc[5]['res']) if x==1}
    r=Q.grid([60],A1,N1,A2,N2,lay=lay)[0]; R=r[5]; w=R['res']==1
    ess=np.array([x and (a,n) not in cw for a,n,x in zip(r[1],r[2],w)])
    pairs={(a,n) for a,n,e in zip(r[1],r[2],ess) if e}
    if len(pairs)>=8 and len(cw)<=2:
        k=np.where(ess)[0]
        print(fx,fy,'ess pairs',len(pairs),'coast pairs',len(cw),'ess wins',ess.sum(),'charged',(R['charge_f'][k]>=0).mean().round(2),'heat',np.median(R['peak_heat'][k]).round(2),'a2',np.percentile(r[3][k],[5,50,95]),'n2',np.percentile(r[4][k],[5,50,95]),flush=True)
