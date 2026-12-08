# T70 별 칸: _t70/c.npz WIN 계획만 궤적을 다시 뽑아 12px 칸마다 별 WIN(그 칸 34px 안을 지남). 점수 = 별 A 창.
import sys, numpy as np
from sim16 import run
from t70c import LAY, EX, L0, AS, longest
d = np.load('_t70/c.npz'); W = d['W']
W[AS < int(__import__('os').environ.get('T70AMIN', -999))] = False
ia, n_ = np.where(W); A = EX + AS[ia]; N = n_
o = run(dict(LAY, G=None), A, A+N, L=L0, maxf=L0+1500, trace=True)
fr = o['fr'] if False else None
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
# Goal 도착 프레임까지만(Goal 끈 궤적이므로 Goal 근처 첫 도착을 잘라냄)
g = LAY['G']; D = np.hypot(X-g[0], Y-g[1]) < 44
first = np.where(D.any(0), D.argmax(0), X.shape[0])
C = 12; ny = 756//C; nx = 1400//C; H = np.zeros((len(A), ny, nx), bool)
cxs = (np.arange(nx)+0.5)*C; cys = (np.arange(ny)+0.5)*C
for j in range(len(A)):
    px = X[:first[j]:2, j]; py = Y[:first[j]:2, j]
    ix = np.floor(px/C).astype(int); iy = np.floor(py/C).astype(int)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            jx = ix+dx; jy = iy+dy; ok = (jx >= 0) & (jx < nx) & (jy >= 0) & (jy < ny)
            jx = jx[ok]; jy = jy[ok]; dd = np.hypot(px[ok]-cxs[jx], py[ok]-cys[jy]) < 34
            H[j, jy[dd], jx[dd]] = True
best = []
for iy, ix in zip(*np.where(H.any(0))):
    cx = ix*C+6; cy = iy*C+6
    if np.hypot(cx-g[0], cy-g[1]) < 70 or cx < 50 or cy < 50 or cx > 1350 or cy > 706: continue
    if any(np.hypot(cx-p['p'][0], cy-p['p'][1]) < 90 for p in LAY['planets']): continue
    if (cx > 690 and cy > 570) or (cx < 560 and cy < 130): continue
    hit = H[:, iy, ix]
    S = np.zeros_like(W); S[ia[hit], n_[hit]] = True
    sg, ss = longest(S.any(1)); frac = hit.mean(); hold = S[:, -1].sum() / max(1, S.any(1).sum())
    best.append((sg, cx, cy, int(hit.sum()), round(float(frac), 3), round(float(hold), 2), None if ss is None else (int(AS[ss[0]]), int(AS[ss[1]]))))
best = [b for b in best if b[4] <= float(__import__("os").environ.get("T70FR", 0.45))]
best.sort(reverse=True) if not __import__("os").environ.get("T70SORT") else best.sort(key=lambda b: (b[0] < 20, b[4]))
for b in (best if __import__("os").environ.get("T70ALL") else best[:30]): print(b)
