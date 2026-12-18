# T142c 해법 고르기: 좋은 칸 중 (밀기 2가 태양풍 띠 밖) & A1 >= AMIN 인 칸의 뗀 자리·시작 자리 분포 + 띠 최솟값 상위.
# python t142c_pick.py <json> → _t142c_pick.npz (P, 시작 자리, 뗀 자리, 밀기2 띠 겹침)
import sys, os, json, math, numpy as np, sim36, t142c_g as S
from scipy.ndimage import uniform_filter
l = json.load(open(sys.argv[1])); l.pop('amax', None); os.environ['AMAX'] = os.environ.get('AMAX', '150')
st = tuple(int(x) for x in os.environ.get('ST', '8,6,3,12,3').split(','))
ax, o = S.lattice(l, st); W = o['res'] == 1; good = S.need2(W); print('good', int(good.sum()), 'Lw', round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3), flush=True)
idx = np.argwhere(good); P = np.array([[ax[k][i[k]] for k in range(5)] for i in idx])
w = l['wind'][0]; a = math.radians(w['ang']); ca, sa = math.cos(a), math.sin(a); hx, hy = w['size'][0]/2, w['size'][1]/2
def inbelt(x, y):
    dx, dy = x - w['p'][0], y - w['p'][1]; u = dx*ca + dy*sa; v = -dx*sa + dy*ca; return (abs(u) < hx) & (abs(v) < hy)
SA = np.zeros((len(P), 2)); SB = np.zeros((len(P), 2)); PB = np.zeros(len(P), bool)
for L in np.unique(P[:, 0]):
    m = np.where(P[:, 0] == L)[0]; Q = P[m]; A = L + Q[:, 1]; B = A + Q[:, 2]; A2 = B + Q[:, 3]; B2 = A2 + Q[:, 4]
    q = sim36.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(B2.max()) + 2, trace=True); tr = q['tr']; n = len(tr)
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])  # (frames, elems)
    e = np.arange(len(m)); SA[m] = np.c_[X[np.minimum(A - L, n - 1), e], Y[np.minimum(A - L, n - 1), e]]
    SB[m] = np.c_[X[np.minimum(B - L, n - 1), e], Y[np.minimum(B - L, n - 1), e]]
    for j in range(len(m)):
        f0, f1 = min(A2[j] - L, n - 1), min(B2[j] - L, n - 1); PB[m[j]] = bool(inbelt(X[f0:f1, j], Y[f0:f1, j]).any())
np.savez('_t142c_pick.npz', P=P, SA=SA, SB=SB, PB=PB)
ok = ~PB & (P[:, 1] >= int(os.environ.get('AMIN', 20)))
print('push2 in belt', round(float(PB.mean()), 3), 'ok', int(ok.sum()))
G2 = np.zeros_like(good); G2[tuple(idx[ok].T)] = True; dens = uniform_filter(G2.astype(float), size=3)
cand = idx[ok][np.argsort(-dens[tuple(idx[ok].T)])][:int(os.environ.get('K', 60))]; best = []
for i in cand:
    c = np.array([ax[k][i[k]] for k in range(5)]); bw = S.band(l, c); j = int(np.where((P == c).all(1))[0][0])
    best.append((min(bw), sum(bw), c.tolist(), bw, SA[j].round(0).tolist(), SB[j].round(0).tolist()))
best.sort(key=lambda t: (-t[0], -t[1]))
for b in best[:12]: print(b)
