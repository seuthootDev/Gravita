# T156b (t152d_join 틀) 본 맵 1 × 방 잇기(t147i_join 틀, sim42): 달 위상 s를 훑어 창·조작 띠를 고른다. python t156b_join.py <in.json> <room json> <i> → _t156b_join.txt에 덧붙임 · python t156b_join.py <in.json> pick → t156b_room.json
import sys, json, numpy as np, sim42, t137h_join as J
from t147d_join import rl
RA = 12; o_, l, S_ = json.load(open(sys.argv[1]))[0]; TF = int(round(l['tf']*60)); Z = np.load('_t156b_m1.npz'); W, C, F, AS, NS = Z['W'], Z['C'], Z['F'], Z['AS'], Z['NS']; Ns = np.arange(0, TF + 1); PER = W.shape[0]
def ptab(d, ra=RA):
    lay = J.pt_lay(d, 0); lay['fuel'] = (TF + 1)/60; lay['vmax'] = l['vmax']; T = np.full((240, len(Ns)), -1)
    for E in range(240): q = sim42.run(lay, E + ra + 0*Ns, E + ra + Ns, L=E, maxf=E + 900); T[E] = np.where(q['res'] == 16, q['pt'], -1)
    return T
if __name__ == '__main__':
    print('core L %.3f cells %d' % (W.any((1, 2)).mean(), W.sum())); R = []
    if sys.argv[2] == 'pick':
        R = [json.loads(x) for x in open('_t156b_join.txt')]; R.sort(key=lambda x: (-min(x[0], 9) - 8*min(x[1], .2), -x[2])); [print(x[:6]) for x in R[:10]]; json.dump([dict(x[6], S=x[3], b=x[4]) for x in R[:10]], open('t156b_room.json', 'w')); sys.exit()
    for f in [sys.argv[2]]:
        for d in [json.load(open(f))[int(sys.argv[3])]]:
            T = ptab(d); E0 = C[W] % 240; rem = F[W]; Li, Ai, Ni = np.nonzero(W); wr = [int((T == p).sum()) for p in (0, 1)]
            for s in range(0, 240, 20):
                E = (E0 + s) % 240; D = (T[E] == 2) & (Ns[None] <= rem[:, None]); hit = D[:, 1:].any(1); idle = int(D[:, 0].sum()); ok = np.zeros(PER, bool); ok[Li[hit]] = True; b = (0,)
                if idle: continue
                for r0 in range(5, 35, 3):
                    O = np.zeros(W.shape, bool); O[Li, Ai, Ni] = D[:, r0]
                    if not O.any(): continue
                    Sx = np.minimum(np.minimum(rl(O, 0, True), 2*rl(O, 1)), rl(O, 2)); i = np.unravel_index(int(np.argmax(Sx)), Sx.shape); row = (T[(C[i] + s) % 240] == 2) & (Ns <= F[i]); k = k2 = r0
                    while k and row[k-1]: k -= 1
                    while k2 < TF and row[k2+1]: k2 += 1
                    v = min(int(Sx[i]), k2-k+1 if k2 < F[i] else 9)
                    if v > b[0]: b = (v, int(i[0]), int(AS[i[1]]), int(NS[i[2]]), int(C[i]), int(F[i]), r0, (int(rl(O, 0, True)[i]), int(2*rl(O, 1)[i]), int(rl(O, 2)[i]), k2-k+1))
                R.append((b[0], round(float(ok.mean()), 3), round(float(hit.mean()), 2), s, b, wr, d))
    R.sort(key=lambda x: (-min(x[0], 9) - 8*min(x[1], .2), -x[2])); [print(x[:6]) for x in R[:3]]
    with open('_t156b_join.txt', 'a') as fo: [fo.write(json.dumps(x) + '\n') for x in R[:3]]
