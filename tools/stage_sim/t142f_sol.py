# T142f 해법 고르기(1f 격자): 기본 = 셋째 겹 덩이(L 50~75)에서 좋은 승리·별 없음 띠 중심, 별 = 별 띠 중심, 아이템 = 포대 무효로만 이기는 칸 중심.
# python t142f_sol.py <layout.json> → 해법·띠 출력, t142f_sol.npz 저장
import sys, json, copy, numpy as np, t142f_g as g
from scipy.ndimage import distance_transform_edt as edt
l = json.load(open(sys.argv[1])); st = (1, 1, 1)
ax, o, ex = g.lattice(l, st, amax=160); W = o['res'] == 1; G = W & (o['board'] >= 0) & (o['frost'] > 0) & ~W[:, :, :1]
S = G & o['got']
print('W', int(W.sum()), 'G', int(G.sum()), 'S', int(S.sum()), 'star/WIN', round(float(S.sum()/W.sum()), 3), 'Lw', round(float(G.any(axis=(1, 2)).mean()), 3))
def runlen(M, axis):
    M_ = np.moveaxis(M, axis, -1); out = np.zeros(M_.shape, int)
    for idx in np.ndindex(M_.shape[:-1]):
        row = M_[idx]; n = len(row); x = 0
        while x < n:
            if row[x]:
                y = x
                while y < n and row[y]: y += 1
                out[idx + (slice(x, y),)] = y - x; x = y
            else: x += 1
    return np.moveaxis(out, -1, axis)
def pick(M, name, Lr=None):
    M = M.copy()
    if Lr is not None: M[[i for i in range(M.shape[0]) if not (Lr[0] <= ax[0][i] <= Lr[1]) or ex[i] < 0]] = False
    D = edt(np.pad(M, 1))[1:-1, 1:-1, 1:-1]
    R = np.minimum(np.minimum(runlen(M, 0), runlen(M, 1)), runlen(M, 2)) + 0.01*D
    i, j, k = np.unravel_index(np.argmax(R), R.shape)
    L = int(ax[0][i]); A = int(ex[i]) + int(ax[1][j]); N = int(ax[2][k])
    # 축별 띠(이 칸에서 한 축만 움직여 이기는 연속 폭)
    def band(arr, idx):
        lo = idx
        while lo - 1 >= 0 and arr[lo - 1]: lo -= 1
        hi = idx
        while hi + 1 < len(arr) and arr[hi + 1]: hi += 1
        return hi - lo + 1
    print(name, 'L', L, 'sol', [A, A + N], 'exit', int(ex[i]), 'a', int(ax[1][j]), 'N', N, 'depth', round(float(D.max()), 1),
          'bands L/a/N', band(M[:, j, k], i), band(M[i, :, k], j), band(M[i, j, :], k), 'used', round(float(o['used'][i, j, k]), 3), 'got', bool(o['got'][i, j, k]))
    return L, A, N
b = pick(G & ~o['got'], 'base', (50, 75)); s_ = pick(S, 'star')
lt = copy.deepcopy(l); lt['turret'][0]['item'] = 'ability_off'
ax2, o2, ex2 = g.lattice(lt, st, amax=160); W2 = o2['res'] == 1
IT = W2 & ~W & (o2['board'] >= 0); print('item-only wins', int(IT.sum()))
D = edt(np.pad(IT, 1))[1:-1, 1:-1, 1:-1]; i, j, k = np.unravel_index(np.argmax(D), D.shape)
print('item L', int(ax2[0][i]), 'sol', [int(ex2[i]) + int(ax2[1][j]), int(ex2[i]) + int(ax2[1][j]) + int(ax2[2][k])], 'depth', round(float(D.max()), 1))
np.savez_compressed('_t142f_sol.npz', W=W, G=G, S=S, ex=ex)
