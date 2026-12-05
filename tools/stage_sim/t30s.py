import numpy as np, itertools
from sim12 import run
C={0:'TO',1:'WIN',2:'PL',4:'OUT',8:'HEAT'}
def one(lay,A,B,**kw):
    o=run(lay,[A],[B],maxf=1800,trace=True,**kw); tr=o['tr']
    return C[int(o['res'][0])], int(o['fr'][0]), tr, float(o['peak_heat'][0]), int(o['frost_f'][0])
P=(576,380)
for cls in [0,1]:
  for y in range(150,300,15):
    for v in range(150,330,20):
      for ab in ['ice','fire']:
        lay=dict(ship=(110,y),v0=(v,0),fuel=2.0,planets=[dict(p=P,cls=cls,ab=ab)])
        a=one(lay,0,0); b=one(lay,0,0,ability_on=False)
        if ab=='ice' and a[0]=='PL' and b[0] in('OUT','TO') and a[4]>20:
            print('ICE',cls,y,v,a[:2],a[4],b[:2])
        if ab=='fire' and a[0]=='HEAT' and b[0]!='HEAT':
            t=one(lay,0,90)
            print('FIRE',cls,y,v,a[:2],b[:2],'thr',t[:2],round(t[3],2))
