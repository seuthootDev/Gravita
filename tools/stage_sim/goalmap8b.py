# T16: Goal 후보 지도(래스터, 빠름). 창(추진 [A,B))마다 살아 있는 동안 지난 20px 칸(반경 2칸)을 표시한다.
# 후보 칸마다 WIN 창 수: ok(연료 lo~hi%), cheap(<lo%), early(근점 15프레임 전에 추진이 끝남).
# 근사이므로 고른 후보는 sim8b.run(goal=...)로 다시 잰다.
import numpy as np, sim8b as S
GS=20; NX=1152//GS+1; NY=648//GS+1
OFF=[(i,j) for i in range(-2,3) for j in range(-2,3) if i*i+j*j<=5]
def raster(o, n):
    X=np.array([t[0] for t in o['tr']]); Y=np.array([t[1] for t in o['tr']]); F=len(X)
    fr=o['fr']; alive=np.arange(F)[:,None] < np.where(fr>0,fr-1,F)[None,:]
    cx=np.round(X/GS).astype(int); cy=np.round(Y/GS).astype(int)
    hits=np.zeros((n,NX*NY),bool); ii=np.broadcast_to(np.arange(n),X.shape)
    for dx,dy in OFF:
        gx=cx+dx; gy=cy+dy; m=alive&(gx>=0)&(gx<NX)&(gy>=0)&(gy<NY)
        hits[ii[m], (gy*NX+gx)[m]]=True
    return hits
def peri_frame(lay):
    o=S.run(lay,[0],[0],trace=True,maxf=700); bh=lay['bh'][0]
    d=[np.hypot(t[0][0]-bh[0],t[1][0]-bh[1]) for t in o['tr']]; return int(np.argmin(d)), o
def goalmap(lay, step=2, maxf=700, lo=70, hi=95):
    pf, idle = peri_frame(lay)
    o=S.grid(lay, amax=pf+40, step=step, maxf=maxf, trace=True); n=len(o['A'])
    H=raster(o,n); Hi=raster(idle,1)[0]
    u=o['used']*100; ok=(u>=lo)&(u<=hi); cheap=u<lo; early=o['B']<pf-15
    cnt=lambda m:(H&m[:,None]).sum(0)
    tot=H.sum(0); nok=cnt(ok); nch=cnt(cheap); nea=cnt(early)
    sx,sy=lay['ship']; v=np.array(lay['v0'],float); v/=np.linalg.norm(v)
    out=[]
    for c in np.nonzero(tot)[0]:
        gx=(c%NX)*GS; gy=(c//NX)*GS
        if not(50<=gx<=1100 and 50<=gy<=600) or (gx<400 and gy<120) or Hi[c]: continue
        bh=lay['bh'][0]
        if np.hypot(gx-bh[0],gy-bh[1])<110: continue
        rel=np.array([gx-sx,gy-sy])
        if abs(rel[0]*v[1]-rel[1]*v[0])<70 and rel@v>0: continue
        out.append(dict(G=(gx,gy),n=int(tot[c]),ok=int(nok[c]),cheap=int(nch[c]),early=int(nea[c])))
    return out, pf
