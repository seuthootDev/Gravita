# T96 별 자리: WIN 표본(t96y 격자)의 길 덮기 → 일부 WIN만 지나는 칸(꾹 길은 안 지남). env T96.
import os, json, numpy as np
import t96y
from t96y import run, N1s, N2s, D2s, LAY, chf
C = 24; NX, NY = 67, 38; RS = 22.0; k = 1
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= RS]
Ls = np.arange(0, 300, 10)
c = chf(LAY, N1s)
LL, I1, DD, NN = (v.ravel() for v in np.meshgrid(Ls, np.arange(len(N1s)), D2s, N2s, indexing='ij'))
AA = c[I1] + 1 + DD
o = run(LAY, np.zeros(len(LL), int), N1s[I1], L=0, A2=AA, B2=AA + NN, maxf=1000, shift=LL, trace=True)
w = o['res'] == 1; print('WIN', int(w.sum()))
V = np.zeros((len(LL), NY, NX), bool)
for f, (x, y, *_) in enumerate(o['tr']):
    alive = w & ((f < o['fr'] - 2)) & (o['fin_f'] < 0)
    ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
    V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
D = np.zeros_like(V)
for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
D = D.reshape(len(LL), -1)
hold = w & (N1s[I1] == N1s[-1]) & (DD == 0) & (NN == N2s[-1])
frac = D[w].mean(0); holdc = D[hold].any(0)
out = []
for cc in np.where((frac > 0.06) & (frac < 0.45) & ~holdc)[0]:
    x, y = (cc % NX)*C + 12, (cc//NX)*C + 12
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 110 for p in LAY['planets']) or np.hypot(x - LAY['G'][0], y - LAY['G'][1]) < 110: continue
    if np.hypot(x - LAY['charger'][0][0], y - LAY['charger'][0][1]) < 60: continue
    sl = D[:, cc] & w; Lw = np.unique(LL[sl]); out.append((round(float(frac[cc]), 3), x, y, len(Lw)*10))
out.sort(key=lambda r: -r[3]); print(out[:25])
