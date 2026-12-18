import numpy as np, sim33, t132b_lay as T, _inb_s92p as B, time
t = time.time()
l = T.lay(G=T.G, ast=B.shifted(39), star=(1004.0, 162.0))
idle = sum(int(sim33.run(l, [L], [L], L=L, maxf=L+1600)['res'][0] == 1) for L in range(0, 3600))
print('92 idle wins over L 0..3599:', idle, round(time.time()-t, 1), 's')
# 꾹(연료 바닥까지) 한 번 밀기
tot = 0
for L in range(0, 3600, 7):
    A = np.arange(L, L+260, 3); r = sim33.run(l, A, A+80, L=L, maxf=L+1000); tot += int((r['res'] == 1).sum())
print('92 hold-to-empty single wins:', tot)
