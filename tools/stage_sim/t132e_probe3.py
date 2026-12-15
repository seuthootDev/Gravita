import numpy as np, t132e_s as Q, t132e_lay as T, os, json, sys
A1=range(90,260,6); N1=range(4,34,3); A2=range(10,300,10); N2=range(3,27,3)
P=json.loads(os.environ.get('P','{}')); out=[]
for fx in range(1200,1701,50):
  for fy in range(60,701,40):
    lay=T.lay(P,fin=False,finale=False,refl=False,G=(fx,fy),GR=50.0)
    R=Q.grid([60],A1,N1,A2,N2,lay=lay)[0][5]; w=R['res']==1; g=(w&(R['charge_f']>=0)).sum(); s=(w&(R['charge_f']<0)).sum()
    k=np.where(w&(R['charge_f']>=0))[0]
    if g>100 and s<0.05*g: print(fx,fy,'good',g,'skip',s,'heat>0.3',(R['peak_heat'][k]>0.3).mean().round(2),flush=True)
