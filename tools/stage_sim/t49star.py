# T49 별 자리: WIN 계획(구간 1 A 끝까지 꾹 × 둘째 충전 + d, N2) 궤적 중 일부만 지나는 점. 기본 해법(A_b, d_b, N2_b)은 안 지나야 한다.
#  출력: (지나는 A 수, 별 WIN 수, 별/전체, x, y, d 범위). 사용: python t49star.py "<lay>" A_b d_b N2_b [frac]
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); Ab, db, nb = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); frac = float(sys.argv[5]) if len(sys.argv) > 5 else 0.3
F = int(round(lay['fuel']*60)); As = np.array(sorted(set(range(0, 200, 10)) | {Ab})); o = S.run(lay, As, As+F, maxf=900); cf = o['charge_f']
rows = [(a, c+d, n, d) for a, c in zip(As, cf) if c >= 0 for d in range(0, 70) for n in (15, 17, 19, 22)]
R =R = np.array(rows); C = 12; wb = lay['wb']
from scipy.ndimage import binary_dilation
W = np.zeros(len(R), bool); H = np.zeros((wb[3]//C+1, wb[2]//C+1, len(R)), bool)
for s0 in range(0, len(R), 3000):
    sl = slice(s0, s0+3000); r = R[sl]
    w = S.run(lay, r[:, 0], r[:, 0]+F, A2=r[:, 1], B2=r[:, 1]+r[:, 2], maxf=1800, trace=True); W[sl] = w['res'] == 1
    X = np.array([t[0] for t in w['tr']]); Y = np.array([t[1] for t in w['tr']]); al = np.arange(len(X))[:, None] < (w['fr']-1)[None, :]
    gx = np.round(X/C).astype(int); gy = np.round(Y/C).astype(int)
    m = al & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0]); fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], s0+si] = True
H = binary_dilation(H, structure=np.ones((3, 3, 1), bool), iterations=3)[:, :, W]; idx = np.nonzero(W)[0]
base = np.nonzero((R[idx, 0] == Ab) & (R[idx, 3] == db) & (R[idx, 2] == nb))[0]
print('wins', len(idx), 'base in wins', len(base))
P = [p['p'] for p in lay['planets']] + list(lay.get('charger', [])); G = lay['G']; out = []
for gy, gx in zip(*np.nonzero(H.any(2))):
    x, y = gx*C, gy*C
    if not (700 <= x <= 1700 and 40 <= y <= 720) or min(np.hypot(x-p[0], y-p[1]) for p in P) < 80 or np.hypot(x-G[0], y-G[1]) < 70: continue
    hit = H[gy, gx]
    if hit.sum() > frac*len(idx) or (len(base) and hit[base].any()): continue
    h = idx[hit]; nA = len(set(R[h, 0].tolist()))
    out.append((nA, int(hit.sum()), round(hit.sum()/len(idx), 2), x, y, int(R[h, 3].min()), int(R[h, 3].max())))
out.sort(key=lambda c: (-c[0], -c[1]))
for c in out[:20]: print(c)
