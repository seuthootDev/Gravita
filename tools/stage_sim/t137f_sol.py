# T137f 해법 고르기(t137e_sol 틀, 좋은 승리 = 건 효과 + 태양풍): 고운 격자(1,1,1)에서 좋은 승리 칸마다 L·A·N 축 띠 폭(연속 WIN 길이) → 최솟값이 가장 큰 칸.
# python t137e_sol.py [layout json] [variant]
import sys, os, json, numpy as np, sim35, t137f_g as S
sim35.MS_DIV = float(os.environ.get("MSDIV", sim35.MS_DIV))
J = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 't137f_final.json')); l = J[int(os.environ.get('IDX', 0))][1] if isinstance(J, list) else J
if len(sys.argv) > 2 and sys.argv[2] != '-': l = S.variant(l, sys.argv[2])
import os
if os.environ.get('STAR'): l['star'] = tuple(map(float, os.environ['STAR'].split(',')))
ax, o = S.lattice(l, (3, 4, 2)); W = o['res'] == 1; good = S.goodmask(o, W & ~W[..., :1] & ~W[..., -1:])
idx = np.argwhere(good); L0, L1 = ax[0][idx[:, 0]].min() - 3, ax[0][idx[:, 0]].max() + 3; A0, A1 = ax[1][idx[:, 1]].min() - 4, ax[1][idx[:, 1]].max() + 8
N1 = ax[2][idx[:, 2]].max() + 10; print('range L', L0, L1, 'A', A0, A1, 'N', 0, N1)
LS = np.arange(0, 240) if os.environ.get('FULLL') else np.arange(max(0, L0), L1 + 1); AS = np.arange(max(0, A0), A1 + 1); NS = np.arange(0, N1 + 1)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); R = np.zeros((len(LS), len(AS), len(NS)), np.int8); BO = np.zeros(R.shape, np.int16); ST = np.zeros(R.shape, np.int16); FR = np.zeros(R.shape, np.int32); US = np.zeros(R.shape); GOT = np.zeros(R.shape, bool)
for i, L in enumerate(LS):
    q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1800)
    R[i] = np.asarray(q['res']).reshape(R.shape[1:]); BO[i] = np.asarray(q['gun_f']).reshape(R.shape[1:]); ST[i] = np.asarray(q['wind_f']).reshape(R.shape[1:]); FR[i] = np.asarray(q['fr']).reshape(R.shape[1:]); US[i] = np.asarray(q['used']).reshape(R.shape[1:]); GOT[i] = np.asarray(q['got']).reshape(R.shape[1:])
Wf = R == 1; Gd = Wf & (BO > 0) & (ST > 0)
if os.environ.get('STAR'): Wf = Wf & GOT; Gd = Gd & GOT; print('star wins', int(Wf.sum()), 'of', int((R == 1).sum()))
def run(m, axis):
    m = np.moveaxis(m, axis, -1); out = np.zeros(m.shape, int)
    for idx in np.ndindex(m.shape[:-1]):
        row = m[idx]; j = 0
        while j < len(row):
            if row[j]:
                k = j
                while k < len(row) and row[k]: k += 1
                out[idx][j:k] = k - j; j = k
            else: j += 1
    return np.moveaxis(out, -1, axis)
wL, wA, wN = run(Wf, 0), run(Wf, 1), run(Wf, 2); mn = np.minimum(np.minimum(wL, wA), wN)*Gd
j = np.unravel_index(np.argmax(mn), mn.shape); L, A, N = int(LS[j[0]]), int(AS[j[1]]), int(NS[j[2]])
print('best L A N', L, A, N, 'widths L', wL[j], 'A', wA[j], 'N', wN[j], 'fr', FR[j], 'used', round(US[j], 3), 'thrust', [L + A, L + A + N])
print('L window good', round(float(Gd.any(axis=(1, 2)).sum())/240, 3), 'W', int(Wf.sum()), 'good', int(Gd.sum()))
np.savez(os.environ.get('NPZ', '_t137f_fine.npz'), LS=LS, AS=AS, NS=NS, R=R, BO=BO, ST=ST, FR=FR, US=US, GOT=GOT)
def edge(m, axis):
    m = np.moveaxis(m, axis, -1); lo = np.zeros(m.shape, int); hi = np.zeros(m.shape, int)
    for idx in np.ndindex(m.shape[:-1]):
        row = m[idx]; c = 0
        for jj in range(len(row)): c = c + 1 if row[jj] else 0; lo[idx][jj] = c
        c = 0
        for jj in range(len(row) - 1, -1, -1): c = c + 1 if row[jj] else 0; hi[idx][jj] = c
    return np.moveaxis(np.minimum(lo, hi), -1, axis)
eL, eA, eN = edge(Wf, 0), edge(Wf, 1), edge(Wf, 2); s = np.minimum(np.minimum(np.minimum(eL, 30), eA), eN)*Gd
for o_ in np.argsort(-s.ravel())[:5]:
    j = np.unravel_index(o_, s.shape); print('centered L', LS[j[0]], 'A', AS[j[1]], 'N', NS[j[2]], 'edge L', eL[j], 'A', eA[j], 'N', eN[j], 'fr', FR[j], 'used', round(US[j], 3))
