# 궤적 PNG: python plot5.py '<layout json>' out.png '[[s,e,...],...]'  (lag=0, 웜홀 순간이동 구간은 끊어 그림)
import sys,json,math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from explore5b import *
l=layout(**json.loads(sys.argv[1])); sols=json.loads(sys.argv[3])
fig,ax=plt.subplots(figsize=(11.52,6.48)); ax.set_xlim(0,1152); ax.set_ylim(648,0); ax.set_aspect('equal')
for P in l.planets:
    ax.add_patch(plt.Circle(P['p'],P['r'],color='tan')); ax.add_patch(plt.Circle(P['p'],P['rad'],fill=False,ls='--'))
for W in l.whs: ax.add_patch(plt.Circle(W['p'],22,color='c'))
ax.add_patch(plt.Circle(l.G,26,color='g')); ax.plot(*l.ship,'bo')
for th in sols:
    r=run(l,th,maxf=900,trace=True); tr=r[3]
    segs=[[]]; prev=None
    for p in tr:
        if prev and math.hypot(p[0]-prev[0],p[1]-prev[1])>30: segs.append([])
        segs[-1].append(p); prev=p
    c=None
    for sg in segs:
        xs,ys=zip(*sg); ln=ax.plot(xs,ys,color=c,label=None if c else f"{th} {r[0]} f={r[1]} fuel={r[2]/l.fuel:.2f}"); c=ln[0].get_color()
ax.legend(fontsize=7); fig.savefig(sys.argv[2],dpi=60)
