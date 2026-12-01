# 궤적 PNG: python plot3.py '<layout json>' out.png '[[s,e,...],...]'
import sys,json,math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from explore3 import *
l=layout(**json.loads(sys.argv[1])); sols=json.loads(sys.argv[3])
fig,ax=plt.subplots(figsize=(11.52,6.48)); ax.set_xlim(0,1152); ax.set_ylim(648,0); ax.set_aspect('equal')
for P in l.planets:
    ax.add_patch(plt.Circle(P['p'],P['r'],color='tan')); ax.add_patch(plt.Circle(P['p'],P['rad'],fill=False,ls='--'))
ax.add_patch(plt.Circle(l.G,26,color='g'))
for A in l.asts:
    ax.plot([A['p'][0],A['p'][0]+A['v'][0]*20],[A['p'][1],A['p'][1]+A['v'][1]*20],'r:'); ax.plot(*A['p'],'ro')
ax.plot(*l.ship,'bo')
for th in sols:
    r=run(l,th,trace=True); xs,ys=zip(*r[3]); ax.plot(xs,ys,label=f"{th} {r[0]} f={r[1]} fuel={r[2]/l.fuel:.2f}")
    for a,b in zip(th[::2],th[1::2]):
        ax.plot(xs[a:b],ys[a:b],'r',lw=3)
ax.legend(fontsize=7); fig.savefig(sys.argv[2],dpi=60)
