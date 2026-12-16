import numpy as np, sim33, t132h_lay as B
lb = B.main2(0)
o = sim33.run(lb,[90],[126],L=60,maxf=1500,trace=True)
tr=o['tr']
for i in range(0,len(tr),10): print(60+i, ' '.join('%.0f'%float(t[0]) for t in tr[i][:2]))
o = sim33.run(B.main1(),[60],[60],L=60,maxf=900,trace=True); print('main1', o['res'], o['fr'], o['core_f'])
tr=o['tr']
for i in range(0,len(tr),10): print(60+i, ' '.join('%.0f'%float(t[0]) for t in tr[i][:2]))
