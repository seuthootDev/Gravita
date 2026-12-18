# T137g: npz에서 robust 식 띠 폭(lo+hi+1)으로 A0 = 시작·끝 같이(길이 고정, robust 식)·끝만·L만 최솟값이 가장 큰 칸. python t137g_band.py <npz> [star|base|all]
import sys, numpy as np
d = np.load(sys.argv[1]); LS, AS, NS = d['LS'], d['AS'], d['NS']; W = d['R'] == 1; m = sys.argv[2] if len(sys.argv) > 2 else 'all'
if m == 'star': W = W & d['GOT']
elif m == 'base': W = W & ~d['GOT']
S = set((int(LS[i]), int(LS[i] + AS[a]), int(LS[i] + AS[a] + NS[n])) for i, a, n in np.argwhere(W))
def band(c, dv):
    w = 1
    for sg in (1, -1):
        k = 1
        while tuple(c[j] + sg*k*dv[j] for j in range(3)) in S: k += 1
        w += k - 1
    return w
out = sorted(((min(band(c, (0, 1, 1)), band(c, (0, 0, 1)), band(c, (1, 1, 1))), band(c, (0, 1, 1)), band(c, (0, 0, 1)), band(c, (1, 1, 1)), c) for c in S
              if c[2] > c[1]), reverse=True)
for o in out[:6]: print('min', o[0], 'A0', o[1], 'N0', o[2], 'L', o[3], 'L s e', o[4], 'A N', o[4][1] - o[4][0], o[4][2] - o[4][1])
