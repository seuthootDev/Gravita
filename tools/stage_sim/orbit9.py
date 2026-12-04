# T17: 출구 행성을 도는 소행성(DriftObstacle use_orbit) 탐색. 정지 배치의 WIN 궤적(출발 기준 상대 프레임)을 한 번 구하고,
# 출발 프레임 L마다 소행성(절대 프레임 L+f)과 선체 캡슐 충돌을 잰다. 좋은 설정 = L=0은 모든 WIN이 막히고, 한 주기 중 30~60%의 L에 WIN이 남는다.
import numpy as np, sim9 as S
LAY=dict(ship=(1010,120),v0=(-200,0),fuel=0.5,vmax=1200,bh=[(320,260)],planets=[dict(p=(480,460),cls=1)],G=(980,420))
def win_traces(lay=LAY):
    o=S.grid(lay,amax=260,step=1,lens=range(2,31),maxf=900,trace=True); w=np.nonzero(o['res']==1)[0]
    X=np.array([t[0] for t in o['tr']])[:,w]; Y=np.array([t[1] for t in o['tr']])[:,w]
    VX=np.array([t[2] for t in o['tr']])[:,w]; VY=np.array([t[3] for t in o['tr']])[:,w]
    R=np.arctan2(VY,VX); fr=o['fr'][w]; F=X.shape[0]
    alive=np.arange(F)[:,None] < fr[None,:]
    return dict(X=X,Y=Y,R=R,alive=alive,A=o['A'][w],B=o['B'][w],used=o['used'][w])
def blocked(T, asts, L):
    F=T['X'].shape[0]; f=np.arange(F)+L+1  # 엔진: 우주선 위치 갱신 뒤 판정, 소행성은 그 프레임 sim_time
    hit=np.zeros(T['X'].shape[1],bool)
    for a in asts:
        ax,ay=S.ast_xy(a,f-1)
        d=S._seg_dist(T['X'],T['Y'],T['R'],ax[:,None],ay[:,None])
        hit|=((d<S.AST_R+S.HULL_R)&T['alive']).any(0)
    return hit
if __name__=='__main__':
    T=win_traces(); print('wins',T['X'].shape[1])
    res=[]
    for Rr in [70,80,90,100,115]:
      for w in [-1.2,-0.9,-0.7,-0.5,0.5,0.7,0.9,1.2]:
        for n in [1,2]:
          per=int(round(2*np.pi/abs(w)*60/n))
          for ph in np.linspace(0,2*np.pi/n,12,endpoint=False):
            asts=[dict(orbit=(480,460,Rr,w,ph+k*2*np.pi/n)) for k in range(n)]
            ok=[(~blocked(T,asts,L)).sum() for L in range(0,per,3)]
            frac=np.mean(np.array(ok)>0)
            if ok[0]==0 and 0.3<=frac<=0.65: res.append((round(frac,2),Rr,w,n,round(ph,2),per,min(ok),max(ok)))
    res.sort(key=lambda r:(abs(r[0]-0.5)))
    for r in res[:30]: print(r)
