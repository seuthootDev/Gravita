import json, math, warnings, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sim44, t162b_g as G
warnings.simplefilter('ignore')
J=json.load(open('t162b_L1.json')); l=J['l1']; C=l['collapse']['p']
fig,ax=plt.subplots(figsize=(14,5)); ax.set_facecolor('#0b0e1a'); ax.set_xlim(0,2800); ax.set_ylim(1000,0); ax.set_aspect('equal')
ax.axvline(1700,color='#555',ls=':'); ax.text(1720,40,'layer 3 / finale reserve',color='#888')
for k,cl in ((0,'#ffa550'),(0.083,'#ff7a30'),(0.2,'#ff3010')):
    r=390+710*k; ax.add_patch(plt.Circle(C,r,fill=False,color=cl,ls='--'))
ax.add_patch(plt.Circle(C,24,color='k',ec='#ffa550'))
p=l['planets'][0]; ax.add_patch(plt.Circle(p['p'],sim44.PLANET[p['cls']][0],color='#5a7fd0'))
ax.add_patch(plt.Circle(l['HA'],30,color='k',ec='#ffa550',lw=2)); ax.text(l['HA'][0]+35,l['HA'][1],'door A',color='w')
ax.plot(*l['ship'],'w^',ms=10)
for c in l['comet']:
    pts=[sim44.comet_hyper(c,C,f)[:2] for f in range(0,int(c['period']*60))]; pts=np.array(pts); ax.plot(pts[:,0],pts[:,1],color='#c8c8ff',lw=.8,alpha=.6)
for L,cl,lab in ((179,'#40ff80','L=179 win'),(100,'#ffff40','L=100 comet'),(400,'#ff4040','L=400 late -> horizon')):
    q=G.one(G.lay_of(l),L,True); T=np.array([(a[0][0],a[1][0]) for a in q['tr']]); ax.plot(T[:,0],T[:,1],color=cl,lw=1.5,label=f"{lab} ({G.M and q['res'][0]})")
ax.legend(loc='upper right'); ax.set_title('Stage 150 layer 1 (T162b): collapse influence k=0/0.08/0.2, comets, door A')
plt.savefig('../../docs/screenshots/T162b-stage150-l1.png',dpi=70,bbox_inches='tight')
