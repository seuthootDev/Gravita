# Gravita 스테이지 해법 탐색용 Python 복제 시뮬 (StageBase/Ship_Player/Gravity와 프레임 단위 일치, T5 검증).
# 사용: scan.py의 layout()에 스테이지 수치를 넣고 run(l, [start,end,...]) → (결과, 프레임, 남은연료, 달최근접, trace).
import math
DT=1/60  # T13c: 시간 배율 제거. 아래 물리 상수는 1차 값(T13c 값 아님) — 엔진 헤드리스 탐색을 쓴다
def gacc(src,p,s,r,md):
    dx=src[0]-p[0]; dy=src[1]-p[1]; raw=math.hypot(dx,dy)
    if raw>r or raw<=1e-4: return (0,0)
    d=max(raw,md); k=s/(d*d)/raw
    return (dx*k,dy*k)
class L: pass
def run(L,thrust,moon_on=True,maxf=1800,trace=False):
    x,y=L.ship; vx,vy=L.v0; rot=0.0; fuel=L.fuel; f=0; tr=[]
    near=1e9
    while f<maxf:
        t=f*DT
        th=any(a<=f<b for a,b in zip(thrust[::2],thrust[1::2]))
        ma=L.m_phase+L.m_speed*t; mx=L.P[0]+math.cos(ma)*L.m_orb; my=L.P[1]+math.sin(ma)*L.m_orb
        sa=L.s_phase+L.s_speed*t; sx=L.P[0]+math.cos(sa)*L.s_orb; sy=L.P[1]+math.sin(sa)*L.s_orb
        ax,ay=gacc(L.P,(x,y),L.p_str,L.p_rad,60)
        if moon_on:
            a2=gacc((mx,my),(x,y),L.m_str,L.m_rad,L.m_md); ax+=a2[0]; ay+=a2[1]
        on=th and fuel>0
        if on:
            fuel=max(0,fuel-DT); ax+=math.cos(rot)*520; ay+=math.sin(rot)*520
        vx+=ax*DT; vy+=ay*DT
        sp=math.hypot(vx,vy)
        if sp>820: vx*=820/sp; vy*=820/sp
        if vx*vx+vy*vy>1: rot=math.atan2(vy,vx)
        x+=vx*DT; y+=vy*DT
        f+=1
        if trace: tr.append((x,y))
        # collisions at new pos; movers at time t (sim_tick before step)
        dm=math.hypot(x-mx,y-my); near=min(near,dm)
        if math.hypot(x-L.P[0],y-L.P[1])<L.P_r+18: return ('PLANET',f,fuel,near,tr)
        if dm<32: return ('MOON',f,fuel,near,tr)
        if L.s_on and math.hypot(x-sx,y-sy)<30: return ('HAZARD',f,fuel,near,tr)
        if math.hypot(x-L.G[0],y-L.G[1])<44: return ('WIN',f,fuel,near,tr)
        if not (-160<=x<=1152+160 and -160<=y<=648+160): return ('MAP_OUT',f,fuel,near,tr)
    return ('TIMEOUT',f,fuel,near,tr)
