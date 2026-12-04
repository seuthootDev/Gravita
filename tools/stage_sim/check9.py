# T17 Stage 9 확정 배치 검사: 해법·방치·필수성(이른 점화, 바로 출발, 중력 끔, 천체 제거)·별 후보.
import sim9 as S, numpy as np
AST=[dict(orbit=(480,460,82,0.7,1.41)),dict(orbit=(480,460,82,0.7,1.41+np.pi))]
LAY=dict(ship=(1010,120),v0=(-200,0),fuel=0.5,vmax=1100,bh=[(320,260)],planets=[dict(p=(480,460),cls=1)],G=(980,420),star=(730,478),ast=AST)
L=100; SOL=(266,293)
def r(lay,L,A,B,**k):
    o=S.run(lay,[A],[B],L=L,maxf=1500,**k); return int(o['res'][0]),int(o['fr'][0]),round(float(o['used'][0])*100),round(float(o['peak'][0])),bool(o['got'][0])
if __name__=='__main__':
    print('solution',r(LAY,L,*SOL))
    print('idle',r(LAY,L,0,0))
    print('launch0 same rel burn',r(LAY,0,SOL[0]-L,SOL[1]-L))
    for d in [0,40,80,120,140]: print('early rel',d,r(LAY,L,L+d,L+d+27))
    print('nograv full fuel at launch',r(LAY,L,L,L+30,grav=False),'at sol',r(LAY,L,SOL[0],SOL[0]+30,grav=False))
    print('no BH',r(dict(LAY,bh=[]),L,*SOL)); print('no planet',r(dict(LAY,planets=[]),L,*SOL))
    print('no ast launch0',r(dict(LAY,ast=[]),0,SOL[0]-L,SOL[1]-L))
    o=S.run(LAY,[SOL[0]],[SOL[1]],L=L,maxf=1000,trace=True)
    for i in range(0,len(o["tr"]),8): print(i+L,round(float(o["tr"][i][0][0])),round(float(o["tr"][i][1][0])))
