# T119c Stage 73: 캡슐 자리 탐색. 배치 t119c_c.json[KEY]의 WIN 길 하나(L,A,N)의 j 프레임 자리 옆 OFF px을 그 절대 프레임에 지나 화염 행성 표면으로 표류.
#  자리마다 (L 20 · A 2 · N 1 격자) WIN·구조 WIN·구조 L/A 띠·구조 N 평균 vs 안 구조 N 평균.
#  사용: python t119cr.py KEY seed K
import sys, json, numpy as np
import sim30 as S
from t111g import circ, bands
key, seed, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
D = json.load(open('t119c_c.json', encoding='utf-8')); lay = dict(D[key], rescue=[])
nf = int(round(lay['fuel']*60)); Ls = np.arange(0, 360, 20); As = np.arange(0, 71, 2); Ns = np.arange(0, nf + 1)
AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
fp = np.array(lay['planets'][0]['p'], float); bf = S.PLANET[lay['planets'][0]['cls']][0]


def table(l):
    W = np.zeros((len(Ls), len(AA)), bool); R = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + 1500); W[i] = o['res'] == 1; R[i] = o['resc']
    return W, R
W0, _ = table(lay); wi = np.argwhere(W0); rng = np.random.default_rng(seed)
print('base WIN', int(W0.sum()))
for k in range(K):
    i, j = wi[rng.integers(len(wi))]; L = int(Ls[i]); A = int(AA[j]); N = int(NN[j])
    o = S.run(lay, [L + A], [L + A + N], L=L, maxf=L + 1500, trace=True); P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - L
    f = int(rng.integers(A, max(A + 2, min(end - 2, A + N + 60))))
    if f + 2 >= len(P): continue
    q = P[f]; tv = P[f + 1] - P[f - 1]; tv /= np.hypot(*tv) + 1e-9; nv = np.array([-tv[1], tv[0]])
    qc = q + nv*rng.choice([-1, 1])*rng.uniform(8, 40); dv = fp - qc; dist = float(np.hypot(*dv))
    if dist < bf + 40: continue
    dv /= dist; dt = S.RESCUE_SPEED*(L + f)/60.0; cp0 = qc - dv*dt
    if not (50 < cp0[0] < 1100 and 50 < cp0[1] < 600): continue
    cap = dict(p=[round(float(cp0[0]), 1), round(float(cp0[1]), 1)], ang=round(float(np.degrees(np.arctan2(dv[1], dv[0]))), 1), len=round(dist + dt - bf, 1))
    W, R = table(dict(lay, rescue=[cap]))
    if R.sum() == 0: continue
    NNg = np.tile(NN, (len(Ls), 1)); AAg = np.tile(AA, (len(Ls), 1))
    print('cap', json.dumps(cap), 'WIN', int(W.sum()), 'resc', int(R.sum()), 'rL', [int(x) for x in Ls[R.any(1)]], 'rA', bands(AAg[R], 2),
          'rN', round(float(NNg[R].mean()), 1), 'nN', round(float(NNg[W & ~R].mean()), 1), 'from', L, A, N, f, flush=True)
