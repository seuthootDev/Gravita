# 모든 승리(0..360)에서 좋은 승리(허리케인 끔 실패 · 밀기 2 빼면 실패 · 밀기 1 빼면 실패) 거르기 → _inb_t120_good.npy
import numpy as np, sim37, _inb_t120 as T, t142j_ev as E
W = np.concatenate([np.load(f'_inb_t120_{a}.npz')['W'] for a in (0, 30, 200)]); lh = E.var('hu_off'); keep = []
def rr(l, L, a1, n1, gg, n2):
    A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2; return np.asarray(sim37.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + 2700)['res'])
for L in sorted(set(W[:, 0].astype(int).tolist())):
    X = W[W[:, 0] == L]; a1, n1, gg, n2 = [X[:, k].astype(int) for k in (1, 2, 3, 4)]
    ok = (rr(T.l, L, a1, n1, gg, n2 * 0) != 1) & (rr(T.l, L, a1, n1 * 0, gg + n1, n2) != 1) & (rr(lh, L, a1, n1, gg, n2) != 1)
    keep.append(X[ok])
G = np.concatenate(keep); np.save('_inb_t120_good.npy', G)
Ls = sorted(set(G[:, 0].astype(int).tolist())); print('good', len(G), 'L', len(Ls), Ls[:40])
for L in Ls[:12]: print(L, int((G[:, 0] == L).sum()), 'fuel 70-90', int(((G[:, 0] == L) & (G[:, 5] >= .7) & (G[:, 5] <= .9)).sum()))
