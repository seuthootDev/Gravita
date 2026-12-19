# T142e 별 고르기 2: 후보마다 한 박자(L 28~72, 거성 180f 주기라 반복)에서 (4,2,1) 격자 별 승리 칸의 축별 여유 최대값 + 별/WIN
import sys, numpy as np, sim36, t142e_g as g, t142e_lay2 as t
from _t142e_axlib import margins
l = t.base(); l.pop('star', None); r = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
LS = np.arange(28, 76, 4); AS = np.arange(0, 150, 2); NS = np.arange(0, g.nmax(l) + 1)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
def lat(lc):
    W = np.zeros((len(LS), len(AS), len(NS)), bool); S = W.copy(); TR = {}
    for i, L in enumerate(LS):
        q = sim36.run(lc, L + a, L + a + n, L=int(L), maxf=int(L) + 2000)
        ok = (np.asarray(q['res']) == 1) & (n > 0) & (np.asarray(q['bounces']) >= 2) & ((L + a + n) < np.asarray(q['fin_f']))
        W[i] = ok.reshape(len(AS), len(NS)); S[i] = (ok & (np.asarray(q['got']) > 0)).reshape(len(AS), len(NS))
    return W, S
W, _ = lat(l); idx = np.argwhere(W); objs = [np.array(o['p']) for o in l['planets'] + l['sun'] + l['smbh'] + l['refl']]
P0 = None
def path(L, A, N):
    q = sim36.run(l, [L + A], [L + A + N], L=L, maxf=L + 2000, trace=True); T = np.array([[x[0][0], x[1][0]] for x in q['tr']]); return T[:max(q['board_f'][0] - L, 1)]
P0 = path(46, 125, 14); cands = []
for i, j, k in idx[r.choice(len(idx), 60, replace=False)]:
    T = path(int(LS[i]), int(AS[j]), int(NS[k]))
    for p in T[40::20]:
        d = np.min(np.hypot(*(P0 - p).T))
        if 35 < d < 90 and 150 < p[0] < 1050 and 60 < p[1] < 696 and min(np.hypot(*(o - p)) for o in objs) > 90: cands.append(p)
cands = np.array(cands); print('cands', len(cands), flush=True)
for c in cands[r.choice(len(cands), min(25, len(cands)), replace=False)]:
    lc = dict(l, star=(float(c[0]), float(c[1]))); _, S = lat(lc); m = margins(S, (4, 2, 1))
    print(round(float(S.sum()/max(W.sum(), 1)), 3), [round(float(c[0]), 1), round(float(c[1]), 1)], 'AN', m['an'], 'L', m['l'], 'at', m['at'], flush=True)
