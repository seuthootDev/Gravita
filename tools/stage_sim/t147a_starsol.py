# T147a 별 해법: L 고정 격자에서 별 먹는 좋은 승리 칸을 이웃 밀도 순으로 띠(t147a_band 식) 재서 최솟값이 가장 큰 것.
# python t147a_starsol.py <lay.json> L x,y
import sys, os, json, itertools, subprocess, numpy as np, sim40, t147a_g as S
from scipy.ndimage import uniform_filter
l = json.load(open(sys.argv[1])); L = int(sys.argv[2]); l['star'] = tuple(map(float, sys.argv[3].split(',')))
tk = int(np.ceil(l['fuel']*60)); ax = (np.arange(0, 121, 4), np.arange(4, tk + 1, 2), np.arange(0, 320, 6), np.arange(0, 40, 2))
g = np.array(np.meshgrid(*ax, indexing='ij')); sh = g.shape[1:]; g = g.reshape(4, -1)
A = L + g[0]; B = A + g[1]; A2 = B + g[2]; B2 = A2 + g[3]
q = sim40.run(l, A, B, A2=A2, B2=B2, L=L, maxf=L + S.MAXF)
m = ((q['res'] == 1) & (q['jet_f'] > 0) & (q['charge_f'] >= 0) & (q['frost_f'] > 0) & q['got']).reshape(sh)
m[:, -1] = False
den = uniform_filter(m.astype(float), size=3); idx = np.argwhere(m); order = np.argsort(-den[tuple(idx.T)])[:int(os.environ.get('K', 40))]
best = None
for i in order:
    c = [L] + [int(ax[k][idx[i][k]]) for k in range(4)]
    out = subprocess.run([sys.executable, 't147a_band.py', sys.argv[1], ','.join(map(str, c)), sys.argv[3]], capture_output=True, text=True).stdout
    w = eval(out.split('N2 ')[1].split(' thrust')[0])
    if best is None or (min(w), sum(w)) > (min(best[1]), sum(best[1])): best = (c, w, out.strip()); print(out.strip(), c, flush=True)
