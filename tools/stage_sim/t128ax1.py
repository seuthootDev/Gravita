# T128a 본 맵 1 + 방 표(sim33): 출발 L 0..239 × 방 밀기 N 0..TESS(코어 frame부터). python t128ax1.py [k]
import sys, numpy as np, sim33, t128a_lay as Y
def table(k=None, Ls=range(240), Nmax=None, A0=0):
    lay = Y.main1(k=k); F = int(round(Y.TESS_FUEL*60)); Nmax = Nmax or F
    Ns = np.arange(0, Nmax+1); T = np.full((len(Ls), len(Ns)), -9); CF = []
    for i, L in enumerate(Ls):
        o = sim33.run(Y.main1(room=False, k=k), [0], [0], L=L, maxf=L+600); cf = int(o['fr'][0]) - 1; CF.append(cf)
        o = sim33.run(lay, cf + A0 + 0*Ns, cf + A0 + Ns, L=L, maxf=cf+900)
        assert (o['core_f'] == cf).all(), (L, cf, o['core_f'][:3])
        T[i] = np.where(o['res'] == 16, o['pt'], -o['res'])
    return T, np.array(CF)
def show(T, Ls, step=3):
    sym = {0: 'o', 1: '^', 2: 'D'}
    for i in range(0, len(Ls), step):
        print('L%3d' % Ls[i], ''.join(sym.get(int(v), '.') for v in T[i]))
if __name__ == '__main__':
    k = int(sys.argv[1]) if len(sys.argv) > 1 else None
    Ls = list(range(240)); T, CF = table(k, Ls)
    show(T, Ls)
    win = (T == 0).any(1); print('answer L', ''.join('#' if w else '.' for w in win), win.sum())
    print('idle', set(T[:, 0].tolist()))
    np.save('../../_tmp/t1.npy', T)
