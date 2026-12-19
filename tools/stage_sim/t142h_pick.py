# T142h 해법 고르기(sim37). python t142h_pick.py goal | main2 [star] | tess
#  goal  = 본 맵 1 Goal 길(아이템 없이, tess goal_on): L 0..299 × A 0..150/2 × N 0..60 → WIN 수(0이어야)
#  main2 = 고운 격자(L 1 · A 1 · N 1)에서 각 축 띠의 최솟값이 가장 큰 칸(star = 별까지 먹은 칸)
#  tess  = 본 맵 1 칸(L 1 · A 2 · N 1) × 방 밀기 r0(코어 + 20부터, 방 표 _t142h_join.npz T0 + 달 shift 134) → 각 축 띠 최솟값
import sys, numpy as np, sim37, t142h_lay as Y
def runlen(W, ax):
    M = np.moveaxis(W, ax, 0).astype(int); F = np.zeros_like(M); B = np.zeros_like(M)
    for k in range(M.shape[0]): F[k] = M[k]*((F[k-1] if k else 0) + 1)
    for k in range(M.shape[0]-1, -1, -1): B[k] = M[k]*((B[k+1] if k < M.shape[0]-1 else 0) + 1)
    return np.moveaxis(np.where(M > 0, F + B - 1, 0), 0, ax)
def goal():
    l = Y.main1(room=False); l['G'] = Y.G; l['tess'] = dict(l['tess'], goal_on=True)
    A = np.arange(0, 151, 2); N = np.arange(0, 61); AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]; w = 0; rep = None
    for L in range(0, 300):
        r = sim37.run(l, L+AA, L+AA+NN, L=L, maxf=L+1300)['res']; k = np.flatnonzero(r == 1); w += len(k)
        if rep is None and len(k): rep = (L, int(AA[k[0]]), int(NN[k[0]]))
    print('main1_goal', w, rep)
def main2(star=False):
    A = np.arange(0, 91); N = np.arange(0, 49); AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]
    l = Y.main2()
    if star: l['star'] = tuple(Y.STAR)
    W = np.zeros((360, len(A), len(N)), bool); FU = np.zeros(W.shape); GOT = np.zeros(W.shape, bool)
    for L in range(360):
        o = sim37.run(l, L+AA, L+AA+NN, L=L, maxf=L+1200); ok = o['res'] == 1; GOT[L] = (ok & o['got'].astype(bool)).reshape(len(A), len(N))
        W[L] = ok.reshape(len(A), len(N)); FU[L] = o['fuel'].reshape(len(A), len(N))
    if star: print('star/WIN %.3f' % (GOT.sum()/max(W.sum(), 1))); W = GOT
    RL, RA, RN = runlen(W, 0), runlen(W, 1), runlen(W, 2); S = np.minimum(np.minimum(RL, RA), RN)
    print('cells', W.sum(), 'window %.3f' % W.any((1, 2)).mean())
    for f in np.argsort(-S.ravel())[:6]:
        i, a, n = np.unravel_index(f, S.shape); print('L', i, 'A', A[a], 'N', N[n], 'bands L/A/N', RL[i, a, n], RA[i, a, n], RN[i, a, n], 'fuel_left', round(FU[i, a, n], 3))
    np.save('_t142h_m2%s.npy' % ('s' if star else ''), W)
def tess():
    m = np.load('_t142h_m1.npz'); W, C = m['W'], m['C']; T0 = np.load('_t142h_join.npz')['T0']; A1 = np.arange(0, 61, 2); best = []
    for r0 in range(1, 40):
        rem_ok = (60 - np.arange(61)) >= r0
        OK = W & rem_ok[None, None, :] & (T0[(C + Y._S) % 240, r0] == 2)
        if not OK.any(): continue
        RL, RA, RN = runlen(OK, 0), runlen(OK, 1), runlen(OK, 2)
        # 방 밀기 띠: 같은 칸에서 r0 근처 ◆ 연속 길이
        S = np.minimum(np.minimum(RL, RA*2), RN)
        f = np.argmax(S); i, a, n = np.unravel_index(f, S.shape); cf = int(C[i, a, n]); E = (cf + Y._S) % 240
        row = T0[E] == 2; rb = runlen(row[None, :], 1)[0, r0]
        best.append((int(min(S[i, a, n], rb)), r0, int(i), int(A1[a]), int(n), cf, int(RL[i, a, n]), int(RA[i, a, n])*2, int(RN[i, a, n]), int(rb)))
    best.sort(reverse=True)
    for b in best[:6]: print('score %d r0 %d L %d A %d N %d core %d bands L/A/N/room %d %d %d %d' % b)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'goal': goal()
    elif a[0] == 'main2': main2(len(a) > 1 and a[1] == 'star')
    elif a[0] == 'tess': tess()
