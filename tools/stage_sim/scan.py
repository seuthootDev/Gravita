# Stage2 레이아웃 기본값 + (시작,길이) 격자 스캔 + Goal 후보 평가. 다음 스테이지는 layout()과 run()을 확장해 쓴다.
import sys,math,collections
from sim import *
def layout(**kw):
    l=L(); l.ship=(80,140); l.v0=(50,0); l.fuel=2.0
    l.P=(600,360); l.P_r=50; l.p_str=3e7; l.p_rad=230
    l.m_orb=180; l.m_speed=0.5; l.m_phase=math.pi; l.m_str=6e6; l.m_rad=120; l.m_md=40
    l.s_on=True; l.s_orb=100; l.s_speed=-1.1; l.s_phase=0
    l.G=(880,380)  # 스캔(goal_eval)할 때는 (-9999,-9999)로 둔다
    for k,v in kw.items(): setattr(l,k,v)
    return l
def scan(l):
    res={}
    for s in range(0,150,5):
        for d in range(5,190,5):
            th=[s,s+d]
            a=run(l,th,True,trace=True); b=run(l,th,False,trace=True)
            res[(s,d)]=(a,b)
    return res
def goal_eval(res,G,R=44):
    def hit(r):
        return any(math.hypot(x-G[0],y-G[1])<R for x,y in r[4])
    wm=[k for k,(a,b) in res.items() if hit(a)]
    wn=[k for k,(a,b) in res.items() if hit(b)]
    return wm,wn
if __name__=='__main__':
    l=layout()
    print('idle',run(l,[],True)[:3])
    res=scan(l)
    print(collections.Counter(a[0] for a,b in res.values()))
    best=[]
    for gx in range(60,1110,40):
        for gy in range(50,610,40):
            G=(gx,gy)
            if math.hypot(gx-l.P[0],gy-l.P[1])<l.m_orb+60: continue
            wm,wn=goal_eval(res,G)
            only=[k for k in wm if k not in wn]
            best.append((len(only),len(wm),len(wn),G))
    best.sort(reverse=True)
    for b in best[:15]: print(b)
