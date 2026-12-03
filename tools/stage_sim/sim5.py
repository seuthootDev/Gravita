# Stage5용 복제 시뮬: sim3(행성·블랙홀) + 웜홀. 같은 스텝 순서·상수.
# launch_frame: 이 프레임 전에는 우주선이 멈춰 있다(준비 단계, T10). max_speed: 속도 상한(StageBase export). 기본값이면 1차와 같은 결과.
# 웜홀 끝점: dict(p=(x,y), partner=i, off=(dx,dy)) — 들어간 끝점의 off를 짝 위치에 더해 도착(WormholeEndpoint.gd).
# 감지 반경 22+18. 짝은 78프레임(1.3초, T13c) 쿨다운. lag=1이면 겹침 감지 다음 스텝 뒤에 순간이동(엔진 Area 시그널 지연 모델).
import math
DT=1/60  # T13c: 시간 배율 제거. 아래 물리 상수는 1차 값(T13c 값 아님) — 엔진 헤드리스 탐색을 쓴다
def gacc(src,p,s,r,md):
    dx=src[0]-p[0]; dy=src[1]-p[1]; raw=math.hypot(dx,dy)
    if raw>r or raw<=1e-4: return (0,0)
    d=max(raw,md); k=s/(d*d)/raw
    return (dx*k,dy*k)
class L: pass
def run(L,thrust,maxf=4800,trace=False,lag=0,wh_on=True,goal_r=44,launch_frame=0,max_speed=820):
    x,y=L.ship; vx,vy=L.v0; rot=math.atan2(vy,vx) if vx*vx+vy*vy>1 else 0.0; fuel=L.fuel; f=0; tr=[]; warps=[]
    cd=[0]*len(L.whs); pend=None
    while f<maxf:
        if f<launch_frame:
            f+=1; continue
        th=any(a<=f<b for a,b in zip(thrust[::2],thrust[1::2]))
        ax=ay=0.0
        for P in L.planets:
            g=gacc(P['p'],(x,y),P['s'],P['rad'],P['md']); ax+=g[0]; ay+=g[1]
        if th and fuel>0:
            fuel=max(0,fuel-DT); ax+=math.cos(rot)*520; ay+=math.sin(rot)*520
        vx+=ax*DT; vy+=ay*DT
        sp=math.hypot(vx,vy)
        if sp>max_speed: vx*=max_speed/sp; vy*=max_speed/sp
        if vx*vx+vy*vy>1: rot=math.atan2(vy,vx)
        x+=vx*DT; y+=vy*DT
        f+=1
        cd=[max(0,c-1) for c in cd]
        if pend is not None:
            j=pend; pend=None
            x=L.whs[L.whs[j]['partner']]['p'][0]+L.whs[j]['off'][0]
            y=L.whs[L.whs[j]['partner']]['p'][1]+L.whs[j]['off'][1]
            warps.append((f,j,(vx,vy)))
        if trace: tr.append((x,y))
        for P in L.planets:
            if math.hypot(x-P['p'][0],y-P['p'][1])<P['r']+18: return ('PLANET',f,fuel,tr,warps)
        if math.hypot(x-L.G[0],y-L.G[1])<goal_r: return ('WIN',f,fuel,tr,warps)
        if wh_on:
            for j,W in enumerate(L.whs):
                if cd[j]==0 and math.hypot(x-W['p'][0],y-W['p'][1])<40:
                    cd[W['partner']]=78  # 1.3초 = 78프레임(T13c)
                    if lag: pend=j
                    else:
                        x=L.whs[W['partner']]['p'][0]+W['off'][0]; y=L.whs[W['partner']]['p'][1]+W['off'][1]
                        warps.append((f,j,(vx,vy)))
                    break
        if not (-160<=x<=1152+160 and -160<=y<=648+160): return ('MAP_OUT',f,fuel,tr,warps)
    return ('TIMEOUT',f,fuel,tr,warps)
