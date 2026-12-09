# T77 Stage 43 별 자리(t75star 복사, sim18): WIN 계획(A 2프레임 × N 1프레임)의 궤적이 지나는 점 중 일부 계획만 지나는 점.
#  좋은 별 = 별/WIN ≤ 0.35, 별 A 창(별 N ≥ 2개인 A 연속) ≥ 20프레임, 꾹·저장 기본 후보(연료 70~95%) 중 별 안 먹는 계획이 남음.
#  사용: python t75star.py   (배치 = env T77, G 포함)
import os, json, numpy as np
from sim18 import run
lay = json.loads(os.environ['T77']); F = int(round(lay['fuel']*60)); R = 16 + 18
As = np.arange(0, 361, 2); Ns = np.arange(0, F + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = run(lay, A, A + N, L=0, maxf=1500, trace=True)
win = o['res'] == 1; idx = np.nonzero(win)[0]
X = np.array([t[0] for t in o['tr']])[:, idx]; Y = np.array([t[1] for t in o['tr']])[:, idx]
alive = np.arange(len(X))[:, None] < (o['fr'][idx] - 1)[None, :]
X = np.where(alive, X, 1e9); Y = np.where(alive, Y, 1e9)
Aw = A[idx]; Nw = N[idx]; base_ok = (Nw >= 0.7*F) & (Nw <= 0.95*F)
G = lay['G']; P = lay['planets'][0]['p']; W = lay['wind'][0]['p']
out = []
for gx in range(120, 1100, 8):
    for gy in range(70, 470, 8):
        if np.hypot(gx - G[0], gy - G[1]) < 90 or np.hypot(gx - P[0], gy - P[1]) < 110: continue
        hit = (np.hypot(X - gx, Y - gy) < R).any(0)
        if hit.sum() < 10: continue
        frac = hit.sum()/len(idx)
        if frac > 0.35: continue
        if not (base_ok & ~hit).any(): continue
        # 별 A 창
        cnt = np.bincount((Aw[hit]//2), minlength=len(As))
        r = m = 0
        for c in cnt: r = r + 1 if c >= 2 else 0; m = max(m, r)
        if m*2 < 20: continue
        hold = hit[Nw == F].mean() if (Nw == F).any() else 0
        out.append((m*2, round(frac, 3), gx, gy, int(hit.sum()), round(float(hold), 2),
                    f'N {Nw[hit].min()}~{Nw[hit].max()} A {Aw[hit].min()}~{Aw[hit].max()}'))
out.sort(key=lambda t: (-t[0], t[1]))
print('WIN', len(idx))
for t in out[:40]: print(t)
