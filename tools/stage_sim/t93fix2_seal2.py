# INBOX 93: 봉인 위상마다 기본·별 해법 띠 전부 + 격자 WIN 수
import sys, numpy as np, t93fix2_win as Wn, t93fix2_lay as Y, t132c_lay as T, time
t0 = time.time(); N0 = np.arange(16, 28, 2); A = np.arange(215, 280, 2); N1 = np.arange(6, 40, 2)
n0, a, n1 = (v.ravel() for v in np.meshgrid(N0, A, N1, indexing='ij'))
B = dict(L=258, n0=21, a=243, n1=25, c=0, n2=30); S = dict(L=258, n0=20, a=231, n1=18, c=0, n2=30); V = ('L', 'a', 'n1', 'c', 'n2')
for ph in [float(v) for v in sys.argv[1].split(',')]:
    Y.SEAL_PH = ph; Wn.setup(); s = 0
    for L in range(200, 320, 20): o = Wn.play(L, n0, a, n1, 0, 30); s += int(((o['res'] == 1) & (o['warped'] == 1)).sum())
    print(ph, s, 'base', [Wn.band(B, v)[0] for v in V], 'star', [Wn.band(S, v, star=(995, 250))[0] for v in V], round(time.time()-t0), flush=True)
