import numpy as np, t132e_s as Q, os, sys, json
A1=range(100,260,6); N1=range(4,32,3); A2=range(10,300,10); N2=range(2,24,3)
base=json.loads(os.environ.get('P','{}'))
for fx in range(1420,1680,40):
  for fy in range(260,660,50):
    lay=Q.play(); lay['G']=(fx,fy); lay['GR']=50.0
    r1=Q.grid([60],A1,N1,[0],[0],lay=lay,two=False)[0]; w1=(r1[5]['res']==1).sum()
    pass
    r=Q.grid([60],A1,N1,A2,N2,lay=lay)[0]; w=r[5]['res']==1
    if w.sum()<50: continue
    lc=dict(lay); lc.pop('charger'); rc=Q.grid([60],A1,N1,A2,N2,lay=lc)[0][5]
    k=np.where(w)[0]
    print(fx,fy,'W1',w1,'W2',w.sum(),'noCH',(w&(rc['res']==1)).sum(),'n2min',r[4][k].min(),'a2',r[3][k].min(),r[3][k].max(),'a1',np.unique(r[1][k]),'heat',r[5]['peak_heat'][k].max().round(2),flush=True)
