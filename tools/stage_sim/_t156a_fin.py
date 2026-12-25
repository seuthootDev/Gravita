import json, os, numpy as np; os.environ['NO2']='1'; import t156a_g as g, t156a_scene as sc
o,l,S=json.load(open('t156a_c.json'))[0]
X=g.samples(l,S,24000,11,120); w=g.res(l,X)==1; V=g.wins(X,w); q=g.go(dict(l,star=sc.SP),V.T); print('Lw',w.any(1).mean().round(3),'star/win',q['got'].mean().round(3))
for nm,k,it in (('ln2 weaken',('planets',1),'gravity_down'),('lava off',g.key(l,'lava'),'ability_off')): print(nm, (g.res(g.off(l,k,it),X)==1).any(1).mean().round(3))
for s in (sc.SOL,sc.STAR): sf,gf=g.steamfrac(l,np.array([s])); print('sol',s,'push1 in steam',sf,'push2 in carrington',gf)
sf,gf=g.steamfrac(l,V[np.random.default_rng(1).permutation(len(V))]); print('wins push1 in steam',round(sf,2),'push2 in car',round(gf,2))
print('no push2 frac', (g.res(l,g.z(X,4))==1).sum()/w.sum(), 'no push1', (g.res(l,g.z(X,2))==1).sum()/w.sum(), 'no sprite', (g.res(g.rm(l,g.key(l,'spr')),X)==1).sum()/w.sum())
