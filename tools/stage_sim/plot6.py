# 궤적 PNG: python plot6.py '<layout json>' out.png '[[s,e,...],...]' [grav=1]
import sys,json,math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim6 import run,L
d=json.loads(sys.argv[1]); sols=json.loads(sys.argv[3]); grav=len(sys.argv)<5 or sys.argv[4]=='1'
l=L(ship=d['ship'],v0=d['v0'],fuel=d.get('fuel',99),G=d.get('G'),planets=d['planets'])
fig,ax=plt.subplots(figsize=(11.52,6.48)); ax.set_xlim(0,1152); ax.set_ylim(648,0); ax.set_aspect('equal')
for P in l.planets:
    ax.add_patch(plt.Circle(P['p'],P['b'],color='tan')); ax.add_patch(plt.Circle(P['p'],P['r'],fill=False,ls='--'))
if l.G: ax.add_patch(plt.Circle(l.G,26,color='g'))
if d.get('star'): ax.plot(*d['star'],'y*',ms=14)
ax.plot(*l.ship,'bo')
for th in sols:
    r=run(l,th,grav=grav,maxf=2400,trace=True,vmax=d.get('vmax',410)); tr=r[3]
    xs,ys=zip(*tr); ax.plot(xs,ys,label=f"{th} {r[0]} f={r[1]} fuel_used={(l.fuel-r[2])/l.fuel:.2f}")
ax.legend(fontsize=7); fig.savefig(sys.argv[2],dpi=60)
