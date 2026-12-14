# INBOX 93: 꾹 우회 — 출발부터 끝까지 누름 / 떠나기부터 끝까지 누름(둘째 밀기 없음), L·n0·a 넓게
import numpy as np, sim33, t93fix2_win as Wn, t132c_lay as T, t132c_loc as Lc
Wn.setup(); l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); w1 = w2 = 0
for L in range(0, 600, 6):
    r = sim33.run(l, np.array([L]), np.array([L+3000]), L=L, maxf=L+1800); w1 += int((r['res'] == 1).sum())
    P = np.array([(n0, a) for n0 in range(10, 36) for a in range(150, 330)])
    r = sim33.run(l, L+0*P[:, 0], L+P[:, 0], A2=L+P[:, 1], B2=L+P[:, 1]+3000, L=L, maxf=L+1800); w2 += int((r['res'] == 1).sum())
print('hold from launch WIN', w1, 'hold from leave WIN', w2)
