# T158a 다섯째: 층 3 아이템 해법(용암 능력 무효) — 아이템 있을 때 이기고 없을 때 지는 칸 중 이웃 많은 칸.
import json, copy, numpy as np, sim43, t158a_fast as F
J = json.load(open('t158a_D.json')); D = J['D']; lay = sim43.main3(D, 0, 0); T = int(round(D['fuel3']*60))
li = copy.deepcopy(lay); i = [k for k, p in enumerate(li['planets']) if p.get('ab') == 'fire'][0]; li['planets'][i]['item'] = 'ability_off'
Ls, As, Ns = np.arange(0, 240, 2), np.arange(0, 211, 3), np.arange(2, T + 1, 2)
LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
wi = (F.run(li, LL, AA, NN, maxf=900)['res'] == 1).reshape(len(Ls), len(As), len(Ns))
w0 = (F.run(lay, LL, AA, NN, maxf=900)['res'] == 1).reshape(len(Ls), len(As), len(Ns))
m = wi & ~w0; print('item wins', int(wi.sum()), 'base', int(w0.sum()), 'item-only', int(m.sum()))
from scipy.ndimage import uniform_filter
sc = uniform_filter(wi.astype(float), size=(5, 5, 3)) * m
k = np.unravel_index(np.argmax(sc), sc.shape); print('pick', int(Ls[k[0]]), int(As[k[1]]), int(Ns[k[2]]), 'score', round(float(sc[k]), 2))
