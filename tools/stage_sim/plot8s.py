import numpy as np, sim8b as S, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys, json
from an8 import LAY
lay=dict(LAY); lay.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
F=int(round(lay['fuel']*60))
cases=[('two 62+[250,270)',[0],[62],[250],[270]),('two 62+[160,180)',[0],[62],[160],[180]),('single 62',[0],[62],[0],[0]),('single 82',[0],[82],[0],[0]),('single full',[0],[F],[0],[0]),('idle',[0],[0],[0],[0])]
fig,ax=plt.subplots(figsize=(11.52,6.48)); ax.set_xlim(0,1152); ax.set_ylim(648,0); ax.set_aspect('equal')
for p in lay['planets']:
    b,r,s,md=S.PLANET[p['cls']]; ax.add_patch(plt.Circle(p['p'],b,color='gray')); ax.add_patch(plt.Circle(p['p'],r,fill=False,ls='--'))
ax.add_patch(plt.Circle(lay['G'],26,color='g'))
for name,A,B,A2,B2 in cases:
    o=S.run(lay,np.array(A),np.array(B),A2=np.array(A2),B2=np.array(B2),trace=True,maxf=900)
    X=[t[0][0] for t in o['tr']]; Y=[t[1][0] for t in o['tr']]
    ax.plot(X,Y,label=f"{name} res{o['res'][0]} f{o['fr'][0]} u{o['used'][0]*100:.0f}")
    for f in range(0,len(X),60): ax.text(X[f],Y[f],str(f//60),fontsize=7)
ax.add_patch(plt.Rectangle((690,570),438,62,fill=False,color='r'))
ax.legend(fontsize=7); plt.savefig('plot8s.png',dpi=60)
