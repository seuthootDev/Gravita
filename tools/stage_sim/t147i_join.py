# T147i 본 맵 1 × 방 잇기: 달 위상 s를 훑어 창·조작 띠를 고른다. python t147i_join.py <room json ...> → t147i_room.json
import sys, json, numpy as np, sim40, t147i_g as g, t137h_join as J, t147i_room as Rm
from t147d_join import rl
RA = Rm.RA; c = json.load(open('t147i_c.json')); l = c['l']; TF = int(round(l['tf']*60)); AS = np.arange(0, 110, 2); NS = np.arange(8, TF + 1); Ns = np.arange(0, TF + 1)
def main1(l):
    a, n = [x.ravel() for x in np.meshgrid(AS, NS, indexing='ij')]; o = [g.go(l, g.fl_((Ls, a, n, a*0, a*0)), 1) for Ls in np.array_split(np.arange(240), 6)]; sh = (240, len(AS), len(NS)); cat = lambda k: np.concatenate([q[k] for q in o]).reshape(sh)
    return cat('res') == 17, cat('core_f') + np.arange(240)[:, None, None], np.floor(cat('fuel')*60 + 1e-6).astype(int)
def ptab(d, ra=RA):
    lay = J.pt_lay(d, 0); lay['fuel'] = (TF + 1)/60; lay['vmax'] = l['vmax']; T = np.full((240, len(Ns)), -1)
    for E in range(240): q = sim40.run(lay, E + ra + 0*Ns, E + ra + Ns, L=E, maxf=E + 900); T[E] = np.where(q['res'] == 16, q['pt'], -1)
    return T
if __name__ == '__main__':
    W, C, F = main1(l); g0 = json.loads(json.dumps(l)); g0['planets'][1]['ab'] = None; W0, C0, F0 = main1(g0); print('core L %.3f cells %d left %s | no sprite left max %d' % (W.any((1, 2)).mean(), W.sum(), np.percentile(F[W], [0, 50, 100]), F0[W0].max())); R = []
    for f in sys.argv[1:]:
        for d in json.load(open(f)):
            T = ptab(d); E0 = C[W] % 240; rem = F[W]; Li, Ai, Ni = np.nonzero(W)
            for s in range(0, 240, 10):
                E = (E0 + s) % 240; D = (T[E] == 2) & (Ns[None] <= rem[:, None]); hit = D[:, 1:].any(1); idle = int(D[:, 0].sum()); D0 = (T[(C0[W0] + s) % 240] == 2) & (Ns[None] <= F0[W0][:, None]); n0 = float(D0.any(1).mean()); ok = np.zeros(240, bool); ok[Li[hit]] = True; b = (0,)
                if idle: continue
                for r0 in range(13, TF + 1, 2):
                    O = np.zeros(W.shape, bool); O[Li, Ai, Ni] = D[:, r0]
                    if not O.any(): continue
                    S = np.minimum(np.minimum(rl(O, 0, True), 2*rl(O, 1)), rl(O, 2)); i = np.unravel_index(int(np.argmax(S)), S.shape); row = (T[(C[i] + s) % 240] == 2) & (Ns <= F[i] + 0); k = k2 = r0
                    while k and row[k-1]: k -= 1
                    while k2 < TF and row[k2+1]: k2 += 1
                    v = min(int(S[i]), k2-k+1 if k2 < F[i] else 9)
                    if v > b[0]: b = (v, int(i[0]), int(AS[i[1]]), int(NS[i[2]]), int(C[i]), int(F[i]), r0, (int(rl(O, 0, True)[i]), int(2*rl(O, 1)[i]), int(rl(O, 2)[i]), k2-k+1))
                R.append((b[0], round(float(ok.mean()), 3), round(float(hit.mean()), 2), round(n0, 3), s, b, d))
    R.sort(key=lambda x: (-min(x[0], 9) - 8*min(x[1], .2) + 20*x[3], -x[2])); [print(x[:6]) for x in R[:8]]; json.dump([dict(x[6], S=x[4], b=x[5]) for x in R[:8]], open('t147i_room.json', 'w'))
