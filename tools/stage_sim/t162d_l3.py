# T162d Stage 150 층 3 확정: t162d_l3b_4.json[0](판 b) + 정석 해법 (L, A, N) -> 띠·피날레 진입 나이·출구별 결과 -> save: t162d_L3.json(씬 입력 = L2 전부 + l3 + sol3)
# python t162d_l3.py [save]
import sys, json, math, numpy as np
from t162d_g3s import *
FIN['FU'] = 25.5  # 씬 finale_u_seconds = 해법 진입 나이 25.5초(28이면 진입 때 블랙홀이 튐, 피날레 묶음 11/11 그대로 — _t162d_fu.py)
l = json.load(open('t162d_l3b_4.json'))[0]; L, A, N = 51, 58, 31; G = np.load('_t162d_solG.npy'); Ls = np.arange(2, 83); As = np.arange(0, 240, 2); Ns = np.arange(3, 35)
def rl(v, i):
    a = b = i
    while a > 0 and v[a-1]: a -= 1
    while b < len(v) - 1 and v[b+1]: b += 1
    return b - a + 1
i, j, k = list(Ls).index(L), list(As).index(A), list(Ns).index(N); print('win', bool(G[i, j, k]), 'bands L', rl(G[:, j, k], i), 'A', rl(G[i, :, k], j)*2, 'N', rl(G[i, j, :], k))
q = runX(lay3(l), [[L], [A], [N]], 1600, trace=True); xs, ys = q['X'][:, 0], q['Y'][:, 0]; e = int(np.sum(np.isfinite(xs)))
jm = int(np.nonzero(np.hypot(np.diff(xs), np.diff(ys)) > 30)[0][0]); fe = next(f for f in range(jm, e) if math.hypot(xs[f] - ENT[0][0], ys[f] - ENT[0][1]) < 30)
print('res', int(q['res'][0]), 'goal frame', int(q['fr'][0]), 'warp f(from launch)', jm, 'fin entry f', fe, 'age at entry', round(l['A3'] + (L + fe)/60, 2), 'FU', FIN['FU'], 'fuel used', round(N/round(l['fu3']*60), 2))
for nm, kw in (('noTri', dict(tri=False)), ('noWorm', dict(worm=False)), ('noGiant(off)', dict(off=(('sun', 0),)))):
    print(nm, int(runX(lay3(l, **kw), [[L], [A], [N]], 1600)['res'][0]))
if 'save' in sys.argv:
    S = json.load(open('t162c_L2.json')); S.update(l3=l, sol3=[L, A, N], fin=FIN, band3=[rl(G[:, j, k], i), rl(G[i, :, k], j)*2, rl(G[i, j, :], k)])
    json.dump(S, open('t162d_L3.json', 'w'), indent=1); print('saved t162d_L3.json')
