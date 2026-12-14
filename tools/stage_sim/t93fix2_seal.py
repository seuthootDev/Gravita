# INBOX 93: 봉인 포대 위상(초) 훑기 — 격자 WIN 수(봉인 끔 대비) · 기본·별 해법 WIN · 기본 L 띠
import sys, numpy as np, t93fix2_win as Wn, t132c_lay as T, time
Wn.setup(); t0 = time.time(); SL = dict(T.SEAL)
N0 = np.arange(16, 28, 2); A = np.arange(215, 280, 2); N1 = np.arange(6, 40, 2)
n0, a, n1 = (v.ravel() for v in np.meshgrid(N0, A, N1, indexing='ij'))
B = dict(L=258, n0=21, a=243, n1=25, c=0, n2=30); S = dict(L=258, n0=20, a=231, n1=18, c=0, n2=30)
for ph in [float(v) for v in sys.argv[1].split(',')]:
    T.SEAL = dict(SL, phase=ph); s = 0
    for L in range(200, 320, 20): o = Wn.play(L, n0, a, n1, 0, 30); s += int(((o['res'] == 1) & (o['warped'] == 1)).sum())
    b = Wn.play(**B)['res'][0]; st = Wn.play(**S, star=(995, 250)); print(ph, 'wins', s, 'base', b, 'star', st['res'][0], st['got'][0], 'L band', Wn.band(B, 'L'), 'starL', Wn.band(S, 'L', star=(995, 250)), round(time.time()-t0), flush=True)
