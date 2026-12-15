# 본 맵 1 + 방 전체: L마다 코어 frame, 방 밀기(코어+A, N 1..90) → 포인트 띠
import sys, numpy as np, sim33 as S, t132d_lay as Y
As = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [0]
for L in range(0, 112, 7):
    l1 = Y.main1(); cf = int(S.run(Y.main1(room=False), [L], [L], L=L, maxf=700)['core_f'][0])
    if cf < 0: print('L%3d no core' % L); continue
    out = []
    for A in As:
        Ns = np.arange(1, 91)
        o = S.run(l1, np.r_[L, np.full(90, cf + A)], np.r_[L, cf + A + Ns], L=L, maxf=2000)
        s = ''.join(str(int(p)) if r == 16 else {4: 'o', 2: 'p', 3: 'm', 0: 't'}.get(int(r), '?') for r, p in zip(o['res'][1:], o['pt'][1:]))
        out.append('A%d %s' % (A, s))
        idle = (int(o['res'][0]), int(o['pt'][0]))
    print('L%3d cf %d idle %s' % (L, cf, idle), *out)
