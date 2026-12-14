# INBOX 93: 캡슐 필요 + 남은 연료 5~30% 기준 해법 — 후보 칸마다 n2 = 하한+2, 띠 5개, 급유선 끔이면 지는지
import sys, time, numpy as np, t93fix2_win as Wn, t132c_lay as T
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
Wn.setup(); N0 = np.arange(10, 36); A = np.arange(170, 330); N1 = np.arange(4, 64); t0 = time.time(); out = []
on = np.load('_t93g_258_0_30.npy'); R = [runs(on, ax) for ax in range(3)]; m = np.minimum(R[1], R[2])
cand = np.argwhere(m >= 6); np.random.default_rng(1).shuffle(cand)
for i, j, k in cand:
    if time.time()-t0 > 250: break
    b = dict(L=258, n0=int(N0[i]), a=int(A[j]), n1=int(N1[k]), c=0, n2=30)
    w, lo, hi = Wn.band(b, 'n2', R=29)
    if not w: continue
    b['n2'] = lo+2; o = Wn.play(**b); left = o['left'][0]
    if not (0.05 <= left <= 0.30): continue
    tk = T.TANKER; T.TANKER = None; r = Wn.play(**b); T.TANKER = tk
    if (r['res'][0] == 1) and r['warped'][0]: continue
    bd = {v: Wn.band(b, v)[0] for v in ('L', 'a', 'n1', 'c', 'n2')}; out.append((min(bd.values()), round(float(left), 3), b, bd)); print(out[-1], flush=True)
print(len(cand), round(time.time()-t0))
