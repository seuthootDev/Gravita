# INBOX 93: 기믹 끔 표 — 같은 조작 격자에서 WIN(웜홀 지남) 수: 기본·급유선·봉인 포대·플레어·요정 능력·행성 M·반사판
import numpy as np, t93fix2_win as Wn, t93fix2_lay as Y, t132c_lay as T, time
Wn.setup(); t0 = time.time()
N0 = np.arange(16, 28, 2); A = np.arange(215, 280, 2); N1 = np.arange(6, 40, 2)
n0, a, n1 = (v.ravel() for v in np.meshgrid(N0, A, N1, indexing='ij'))
def cnt():
    s = 0
    for L in range(200, 320, 20): o = Wn.play(L, n0, a, n1, 0, 30); s += int(((o['res'] == 1) & (o['warped'] == 1)).sum())
    return s
print('base', cnt(), flush=True)
sv = (T.TANKER, T.SEAL, T.SUN, T.SPR, T.PM)
T.TANKER = None; print('tanker off', cnt(), flush=True); T.TANKER = sv[0]
T.SEAL = None; print('seal off', cnt(), flush=True); T.SEAL = sv[1]
T.SUN = dict(T.SUN, period=0); print('flare off', cnt(), flush=True); T.SUN = sv[2]
T.SPR = dict(T.SPR, item='ability_off'); print('sprite ability off', cnt(), flush=True); T.SPR = sv[3]
_pl = T.lay
def nopm(**kw): kw['pm'] = False; return _pl(**kw)
T.lay = nopm; print('planet M off', cnt(), flush=True); T.lay = _pl
Y.setup(None, {}); print('reflector off', cnt(), round(time.time()-t0), flush=True)
