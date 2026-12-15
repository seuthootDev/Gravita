import numpy as np, sim33, t128b_lay as Y
lay=dict(Y.main2(0),star=(421.0,300.0))
def row(L,As,N):
    As=np.array(As); o=sim33.run(lay,As,As+N,L=L,maxf=L+1500)
    return ''.join('S' if r==1 and g else ('w' if r==1 else '.') for r,g in zip(o['res'],o['got']))
print('N 20..40 at A32:'); o=sim33.run(lay,np.full(21,32),32+np.arange(20,41),L=20,maxf=1600)
print(''.join('S' if r==1 and g else ('w' if r==1 else '.') for r,g in zip(o['res'],o['got'])))
print('A 20..44 N31 :',row(20,range(20,45),31))
print('A 20..44 N27 :',row(20,range(20,45),27))
for dL in range(-10,11,2):
    print('L',20+dL,'A+dL N31', row(20+dL,[32+dL],31), 'adaptA', row(20+dL,range(24+dL,41+dL),31))
