# T142d 본 맵 1 × 방 잇기(t137h_join 틀): 방 밀기 = 코어 + RA부터 N. 달 위상 shift s를 훑어 창을 고른다.
# python t142d_join.py <c.json> → 표 + 상위 s
import sys, json, numpy as np, sim35, sim36, t142d_g2 as g
import t137h_join as J
RA = 20; TF = 60
def pt_table(d, s=0, NF=TF):
    lay = J.pt_lay(d, s); Ns = np.arange(0, NF + 1); T = np.full((240, len(Ns)), -1)
    for E in range(240):
        o = sim35.run(lay, E + RA + 0*Ns, E + RA + Ns, L=E, maxf=E + 900); T[E] = np.where(o['res'] == 16, o['pt'], -1)
    return T
A1 = np.arange(0, 61, 2); N1 = np.arange(0, 37, 1); AA, NN = [x.ravel() for x in np.meshgrid(A1, N1, indexing='ij')]
def lattice(c, step=2):
    l = g.lay1(c, fuel=TF/60); Ls = np.arange(0, 240, step); R = np.zeros((len(Ls), len(AA)), np.int8); CF = np.zeros((len(Ls), len(AA)), int)
    for i, L in enumerate(Ls):
        o = sim36.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+900); R[i] = o['res']; CF[i] = o['core_f']
    return Ls, R, CF
if __name__ == '__main__':
    c = json.load(open(sys.argv[1])); d = json.load(open('t142d_room.json'))[0]
    Ls, R, CF = lattice(c); W = R == 17; print('main1 window', W.any(1).mean(), 'N1 used', NN[W.any(0)].min(), NN[W.any(0)].max())
    T0 = pt_table(d, 0); sym = {-1: '.', 0: 'o', 1: '^', 2: 'D'}
    for E in range(0, 240, 8): print('E%3d' % E, ''.join(sym[int(v)] for v in T0[E]))
    best = []
    for s in range(0, 240, 2):
        ok = np.zeros(len(Ls), bool)
        for i in range(len(Ls)):
            for j in np.nonzero(W[i])[0]:
                E = (int(CF[i, j]) + s) % 240; rem = TF - int(NN[j])
                if rem >= 1 and (T0[E, 1:rem + 1] == 2).any(): ok[i] = True; break
        best.append((round(float(ok.mean()), 3), s))
    best.sort(reverse=True); print(best[:12])
    np.savez('_t142d_join.npz', T0=T0, Ls=Ls, R=R, CF=CF)
