# Stage 6 탐색용 시뮬 (T13c 값: 추진 130, 상한 410, DT 1/60). 행성 1개 + Goal + 별.
# run(L, thrust, grav=True) -> (결과, 프레임, 남은연료, trace)
import math
DT=1/60; TH=130.0
def gacc(src,p,s,r,md):
    dx=src[0]-p[0]; dy=src[1]-p[1]; raw=math.hypot(dx,dy)
    if raw>r or raw<=1e-4: return (0,0)
    d=max(raw,md); k=s/(d*d)/raw
    return (dx*k,dy*k)
class L:
    def __init__(s,**k): s.__dict__.update(k)
def run(L,thrust,grav=True,maxf=3600,trace=False,vmax=410.0):
    x,y=L.ship; vx,vy=L.v0; rot=math.atan2(vy,vx); fuel=L.fuel; f=0; tr=[]
    while f<maxf:
        th=any(a<=f<b for a,b in zip(thrust[::2],thrust[1::2]))
        ax,ay=(0,0)
        if grav:
            for P in L.planets:
                g=gacc(P['p'],(x,y),P['s'],P['r'],P['md']); ax+=g[0]; ay+=g[1]
        on=th and fuel>0
        if on:
            fuel=max(0,fuel-DT); ax+=math.cos(rot)*TH; ay+=math.sin(rot)*TH
        vx+=ax*DT; vy+=ay*DT
        sp=math.hypot(vx,vy)
        if sp>vmax: vx*=vmax/sp; vy*=vmax/sp
        if vx*vx+vy*vy>1: rot=math.atan2(vy,vx)
        x+=vx*DT; y+=vy*DT; f+=1
        if trace: tr.append((x,y))
        for P in L.planets:
            if math.hypot(x-P['p'][0],y-P['p'][1])<P['b']+18: return ('PLANET',f,fuel,tr)
        if L.G and math.hypot(x-L.G[0],y-L.G[1])<44: return ('WIN',f,fuel,tr)
        if not (-160<=x<=1152+160 and -160<=y<=648+160): return ('MAP_OUT',f,fuel,tr)
    return ('TIMEOUT',f,fuel,tr)
