# T17: 출발·블랙홀 쌍마다 방치 궤적의 근점 거리·속도·결과(행성 없이).
import numpy as np, sim8b as S
def rect_d(x,y): return np.hypot(max(690-x,0,x-1128), max(570-y,0,y-632))
cfgs=[((1010,120),(-200,0)),((560,80),(0,200)),((480,80),(0,200)),((140,330),(200,0)),((1010,320),(-200,0))]
for ship,v0 in cfgs:
  for bx in range(200,1000,20):
    for by in range(140,460,20):
      if rect_d(bx,by)<300 or np.hypot(bx-ship[0],by-ship[1])<320: continue
      lay=dict(ship=ship,v0=v0,fuel=0.5,vmax=1200,bh=[(bx,by)])
      o=S.run(lay,[0],[0],trace=True,maxf=600)
      d=[np.hypot(t[0][0]-bx,t[1][0]-by) for t in o['tr']]; i=int(np.argmin(d))
      if 26<=d[i]<=40 and o['res'][0]!=5:
        print(ship,v0,(bx,by),'peri',round(d[i]),'f',i,'sp',round(np.hypot(o['tr'][i][2][0],o['tr'][i][3][0])),'res',o['res'][0],o['fr'][0])
