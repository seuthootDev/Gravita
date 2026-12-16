import sys, numpy as np, sim33, importlib
import t127d_lay as A, t132h_lay as B
def code(o): return [(int(r), int(f)) for r, f in zip(o['res'], o['fr'])]
la = A.main2(A.ANSWER); la['planets'] = [p for p in la['planets'] if p['p'][0] < 3000]
lb = B.main2(0)
for nm,(a,b) in [('base',(90,126)),('star',(150,170))]:
    print(nm, code(sim33.run(la,[a],[b],L=60,maxf=1500)), code(sim33.run(lb,[a],[b],L=60,maxf=1500)))
