# T94 Stage 53 별 자리 고르기(t93star 복사, env T94)(sim20, 링 켬): 기본 WIN 원소들의 궤적에서 후보 별 칸(12px)마다 지나는 WIN 원소를 모아
#  별 출발 창(L 원형 연속, 그 L에서 별 WIN ≥ 3)·별/WIN 비율·기본 해법(env SOL "A:N") 별 안 먹음을 본다. 사용: T94='<json>' python t94star.py
import os, json, numpy as np
from sim20 import run, REACH
from t92g import with_phase
LAY = json.loads(os.environ['T94']); NF = int(round(LAY['fuel']*60))
LST = 6; Ls = np.arange(0, 300, LST); As = np.arange(0, int(os.environ.get('AMAX', 140)) + 1, 2); Ns = np.arange(0, NF + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
C = 12; NX, NY = 96, 54; RR = 16 + REACH; k = int(np.ceil(RR/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= RR - C/2]
H = np.zeros((len(Ls), NY*NX), int); WN = np.zeros(len(Ls), int)
for i, L in enumerate(Ls):
    o = run(with_phase(dict(LAY, star=None), L), AA, AA + NN, L=0, maxf=900, trace=True)
    win = o['res'] == 1; WN[i] = win.sum(); idx = np.where(win)[0]
    if not len(idx): continue
    V = np.zeros((len(idx), NY, NX), bool); fr = o['fr'][idx]
    for f, (x, y, *_) in enumerate(o['tr']):
        al = f < fr; xx = x[idx]; yy = y[idx]; ins = al & (xx >= 0) & (xx < NX*C) & (yy >= 0) & (yy < NY*C); j = np.where(ins)[0]
        V[j, (yy[j]//C).astype(int), (xx[j]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    H[i] = D.reshape(len(idx), -1).sum(0)
ok = H >= 3; g2 = np.concatenate([ok, ok]); best = np.zeros(H.shape[1], int); r = best.copy()
for i in range(len(g2)): r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
best = np.minimum(best, len(Ls))*LST; frac = H.sum(0)/max(1, WN.sum())
rows = [(best[c], round(float(frac[c]), 3), (c % NX)*C + 6, (c//NX)*C + 6) for c in range(H.shape[1]) if best[c] >= 20 and 0.05 <= frac[c] <= 0.6]
rows.sort(key=lambda t: (t[1], -t[0]))
for t in rows[:40]: print('별 창', t[0], '별/WIN', t[1], '별', (t[2], t[3]))
print(len(rows), '칸, WIN 합', WN.sum())
