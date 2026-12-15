import numpy as np, sim33, t128c_lay as Y, sys
def s(o): return ''.join('S' if r==1 and g else ('w' if r==1 else '.') for r,g in zip(o['res'],o['got']))
for st in [(534.0,360.0),(537.0,361.0),(540.0,363.0)]:
    lay=Y.main2(0,star=st); print('star',st)
    print(' N18..45 L150:',s(sim33.run(lay,np.full(28,150),150+np.arange(18,46),L=150,maxf=1700)))
    for L in (60,100,150,200,260):
        print(' L',L,'N18..45:',s(sim33.run(lay,np.full(28,L),L+np.arange(18,46),L=L,maxf=L+1500)))
    print(' A150..170 N38:',s(sim33.run(lay,np.arange(150,171),np.arange(150,171)+38,L=150,maxf=1700)))
