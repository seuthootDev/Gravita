# T137j 해법 고르기(t137i_sol 틀, 좋은 승리 = 반사판 튕김 + 용암 열 + 바람): 고운 격자 → npz(t137g_band.py로 robust 식 띠). python t137j_sol.py [json] [variant]
import sys, os, json, numpy as np, sim35, t137j_g as S
l = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 't137j_final.json'))
if len(sys.argv) > 2 and sys.argv[2] != '-': l = S.variant(l, sys.argv[2])
if os.environ.get('STAR'): l['star'] = tuple(map(float, os.environ['STAR'].split(',')))
MX = int(os.environ.get('MAXF', 2600))
ax, o = S.lattice(l, (6, 4, 2), maxf=MX); W = o['res'] == 1; good = S.goodmask(o, W & ~W[..., :1] & ~W[..., -1:])
idx = np.argwhere(good); L0, L1 = ax[0][idx[:, 0]].min() - 5, ax[0][idx[:, 0]].max() + 5; A0, A1 = ax[1][idx[:, 1]].min() - 4, ax[1][idx[:, 1]].max() + 8
N1 = ax[2][idx[:, 2]].max() + 6; print('range L', L0, L1, 'A', A0, A1, 'N', 0, N1, 'good coarse', int(good.sum()), 'W', int(W.sum()))
LS = np.arange(max(0, L0), L1 + 1); AS = np.arange(max(0, A0), A1 + 1); NS = np.arange(0, N1 + 1)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
R = np.zeros(sh, np.int8); BO = np.zeros(sh, np.int16); FR = np.zeros(sh, np.int32); US = np.zeros(sh); GOT = np.zeros(sh, bool)
for i, L in enumerate(LS):
    q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + MX)
    R[i] = np.asarray(q['res']).reshape(sh[1:]); FR[i] = np.asarray(q['fr']).reshape(sh[1:]); US[i] = np.asarray(q['used']).reshape(sh[1:]); GOT[i] = np.asarray(q['got']).reshape(sh[1:])
    BO[i] = ((np.asarray(q['bounces']) > 0) & (np.asarray(q['peak_heat']) > 0) & (np.asarray(q['wind_f']) > 0)).reshape(sh[1:])
Wf = R == 1
print('W', int(Wf.sum()), 'good', int((Wf & (BO > 0)).sum()), 'L window', round(float(Wf.any(axis=(1, 2)).sum())/300, 3), 'byp', int((Wf & (BO == 0)).sum()))
np.savez(os.environ.get('NPZ', '_t137j_fine.npz'), LS=LS, AS=AS, NS=NS, R=R, BO=BO, FR=FR, US=US, GOT=GOT)
