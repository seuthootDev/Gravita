# Stage3용 일반화 복제 시뮬: 행성 N개 + 표류 소행성 N개 (sim.py와 같은 스텝 순서·상수).
# launch_frame: 이 프레임 전에는 우주선이 멈춰 있다(준비 단계, T10). max_speed: 속도 상한(StageBase export). 기본값이면 1차와 같은 결과.
# 행성: dict(p=(x,y), r=몸체, s=strength, rad=중력반경, md=min_dist, on=True)
# 소행성: dict(p=(x,y), v=(vx,vy), r=충돌반경(11), per=주기초(0=없음), ph=위상초) — 위치 = p + v*fmod(t+ph, per) (t = 스텝 전 sim_time, T13d: 출발 전에도 움직임)
import math
DT=1/60  # T13c: 시간 배율 제거. 아래 물리 상수는 1차 값(T13c 값 아님) — 엔진 헤드리스 탐색을 쓴다
def gacc(src,p,s,r,md):
    dx=src[0]-p[0]; dy=src[1]-p[1]; raw=math.hypot(dx,dy)
    if raw>r or raw<=1e-4: return (0,0)
    d=max(raw,md); k=s/(d*d)/raw
    return (dx*k,dy*k)
class L: pass
def run(L,thrust,off=(),maxf=4800,trace=False,ast_on=True,launch_frame=0,max_speed=820):
    x,y=L.ship; vx,vy=L.v0; rot=math.atan2(vy,vx) if vx*vx+vy*vy>1 else 0.0; fuel=L.fuel; f=0; tr=[]
    while f<maxf:
        if f<launch_frame:
            f+=1; continue
        t=f*DT  # T13d: 소행성은 frame 0부터 움직인다(절대 sim_time)
        th=any(a<=f<b for a,b in zip(thrust[::2],thrust[1::2]))
        ax=ay=0.0
        for i,P in enumerate(L.planets):
            if i in off: continue
            g=gacc(P['p'],(x,y),P['s'],P['rad'],P['md']); ax+=g[0]; ay+=g[1]
        if th and fuel>0:
            fuel=max(0,fuel-DT); ax+=math.cos(rot)*520; ay+=math.sin(rot)*520
        vx+=ax*DT; vy+=ay*DT
        sp=math.hypot(vx,vy)
        if sp>max_speed: vx*=max_speed/sp; vy*=max_speed/sp
        if vx*vx+vy*vy>1: rot=math.atan2(vy,vx)
        x+=vx*DT; y+=vy*DT
        f+=1
        if trace: tr.append((x,y))
        for P in L.planets:
            if math.hypot(x-P['p'][0],y-P['p'][1])<P['r']+18: return ('PLANET',f,fuel,tr)
        if ast_on:
            for A in L.asts:
                ta=t+A.get('ph',0.0)
                if A.get('per',0)>0: ta%=A['per']
                axp=A['p'][0]+A['v'][0]*ta; ayp=A['p'][1]+A['v'][1]*ta
                if math.hypot(x-axp,y-ayp)<A.get('r',11)+18: return ('HAZARD',f,fuel,tr)
        if math.hypot(x-L.G[0],y-L.G[1])<44: return ('WIN',f,fuel,tr)
        if not (-160<=x<=1152+160 and -160<=y<=648+160): return ('MAP_OUT',f,fuel,tr)
    return ('TIMEOUT',f,fuel,tr)
