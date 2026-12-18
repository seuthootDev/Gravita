import sim33 as S, t132b_lay as T, _inb_s92 as M, sim9, numpy as np
A = M.stream()
for k, L, th in [('base', 104, [114,128,284,310]), ('star', 104, [131,141,281,310])]:
    q = S.run(T.lay(G=T.G, star=(1004.0,162.0)), [th[0]], [th[1]], A2=[th[2]], B2=[th[3]], L=L, maxf=L+1300, trace=True)
    tr = q['tr']
    for t in range(0, len(tr), 15):
        x, y = float(tr[t][0][0]), float(tr[t][1][0]); f = t + L
        dmin = min(np.hypot(*(np.array(sim9.ast_xy(a, f)) - (x, y))) for a in A)
        print(k, f, round(x), round(y), 'nearest ast', round(dmin))
