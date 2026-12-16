# T137d Stage 104 확인(배치 = t137d_lay, sim34). 사용: python t137d_x.py m1|room|m2|sum
import sys, importlib, numpy as np, sim34
CODE = {0: 'run', 1: 'WIN', 2: 'PLANET', 3: 'MOON', 4: 'MAP_OUT', 5: 'BH', 6: 'HAZ', 8: 'HEAT', 11: 'JET', 15: 'LASER', 16: 'POINT', 17: 'CORE'}
PER = 240
def Y_():
    import t137d_lay; return importlib.reload(t137d_lay)
A1 = np.arange(0, 91, 3); N1 = np.arange(0, 61, 2); AA1, NN1 = [g.ravel() for g in np.meshgrid(A1, N1, indexing='ij')]

def m1(step=1, verbose=True):
    Y = Y_(); l = Y.main1(room=False); Ls = np.arange(0, PER, step); R = np.zeros((len(Ls), len(AA1)), np.int8); C = np.zeros_like(R, dtype=int)
    for i, L in enumerate(Ls):
        o = sim34.run(l, L+AA1, L+AA1+NN1, L=int(L), maxf=int(L)+900); R[i] = o['res']; C[i] = o['core_f']
    ok = (R == 17).any(1)
    if verbose:
        print('main1 window %d/%d = %.3f' % (ok.sum(), len(Ls), ok.mean())); print(' ', ''.join('#' if x else '.' for x in ok))
        print(' idle core', int((R[:, 0] == 17).sum()), 'idle codes', sorted(set(R[:, 0].tolist())))
        w = R == 17; a = AA1[w.any(0)]; n = NN1[w.any(0)]; print(' A', a.min(), a.max(), 'N', n.min(), n.max(), 'core_f', C[w].min(), C[w].max())
    return Ls, R, C

def room(Lsel=None):
    Y = Y_(); Ls, R, C = m1(step=2, verbose=False); l = Y.main1(); Ns = np.arange(0, 61)
    for i, L in enumerate(Ls):
        if Lsel is not None and L not in Lsel: continue
        ks = np.flatnonzero(R[i] == 17)
        for k in ks[::max(1, len(ks)//3)][:3]:
            a, n, c = int(AA1[k]), int(NN1[k]), int(C[i, k])
            st = 60 - n; NN = Ns[Ns <= st]
            o = sim34.run(l, np.r_[L+a, np.full(len(NN), c)], np.r_[L+a+n, c+NN], L=int(L), maxf=c+900, A2=np.r_[L+a, np.full(len(NN), c)]*0, B2=np.r_[0, 0*NN]) if False else \
                sim34.run(l, np.full(len(NN), L+a), np.full(len(NN), L+a+n), A2=np.full(len(NN), c), B2=c+NN, L=int(L), maxf=c+900)
            s = ''.join({-1: '.', 0: 'o', 1: '^', 2: 'D'}[int(p)] if r == 16 else CODE.get(int(r), '?')[0].lower() for r, p in zip(o['res'], o['pt']))
            print('L%3d A%2d N%2d core %d E%%240 %3d room N0..%d %s' % (L, a, n, c, c % 240, st, s))

A2_ = np.arange(0, 151, 3); N2_ = np.arange(0, 49, 2); AA2, NN2 = [g.ravel() for g in np.meshgrid(A2_, N2_, indexing='ij')]
def m2grid(k, Ls=range(0, PER, 2), **kw):
    Y = Y_(); l = Y.main2(k); out = []
    for L in Ls:
        o = sim34.run(l, L+AA2, L+AA2+NN2, L=int(L), maxf=int(L)+1300, **kw); out.append(o['res'])
    return np.array(out)

def m2():
    Y = Y_(); R = m2grid(Y.ANSWER); W = R == 1; ok = W.any(1)
    print('main2 WIN', W.sum(), '/', W.size, 'window %.3f' % ok.mean()); print(' ', ''.join('#' if x else '.' for x in ok))
    w3 = W.reshape(len(ok), len(A2_), len(N2_)); print(' hold', w3[:, :, -1].sum(), 'idle', w3[:, :, 0].sum(), 'N', N2_[w3.any((0, 1))].min(), N2_[w3.any((0, 1))].max())
    for i in range(0, len(ok), 6):
        if w3[i].any():
            a = A2_[w3[i].any(1)]; n = N2_[w3[i].any(0)]; print('  L%3d A %d-%d N %d-%d cnt %d' % (2*i, a.min(), a.max(), n.min(), n.max(), w3[i].sum()))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm1': m1()
    elif a[0] == 'room': room([int(x) for x in a[1:]] or None)
    elif a[0] == 'm2': m2()

def summ():
    Y = Y_(); L = Y.TESS_L; a1, b1 = L + Y.TESS_A, L + Y.TESS_A + Y.TESS_N
    o = sim34.run(Y.main1(room=False), [a1], [b1], L=L, maxf=L+900); c = int(o['core_f'][0]); print('tess L', L, 'push', [a1, b1], CODE[int(o['res'][0])], 'core_f', c, 'frz_n', int(o['frz_n'][0]), 'peak_heat %.2f' % o['peak_heat'][0])
    a2, b2 = c + Y.ROOM_A, c + Y.ROOM_A + Y.ROOM_N
    o = sim34.run(Y.main1(), [a1], [b1], A2=[a2], B2=[b2], L=L, maxf=c+900)
    print(' thrust', [a1, b1, a2, b2], '->', CODE[int(o['res'][0])], 'pt', int(o['pt'][0]), 'pt_f', int(o['pt_f'][0]), 'fuel_left %.3f' % o['fuel'][0])
    for nm, LL in (('idle L', L), ('idle L0', 0)):
        o = sim34.run(Y.main1(), [0], [0], L=LL, maxf=4000); print(' tess', nm, CODE[int(o['res'][0])], 'pt', int(o['pt'][0]), int(o['fr'][0]))
    lay2 = dict(Y.main2(Y.ANSWER), star=Y.STAR)
    for nm, (a, b) in (('base', Y.SOL), ('star', Y.STAR_SOL)):
        o = sim34.run(lay2, [a], [b], L=Y.LAUNCH, maxf=Y.LAUNCH+1500)
        print(nm, CODE[int(o['res'][0])], 'fr', int(o['fr'][0]), 'fuel_left %.3f' % o['fuel'][0], 'used %.0f%%' % (100*(b-a)/(Y.FUEL*60)), 'star', int(o['got'][0]), 'bounces', int(o['bounces'][0]))
    o = sim34.run(lay2, [0], [0], L=Y.LAUNCH, maxf=4000); print('main2 idle', CODE[int(o['res'][0])], int(o['fr'][0]))
    for k in (0, 1):
        for nm, (a, b) in (('base', Y.SOL), ('star', Y.STAR_SOL), ('idle', (0, 0))):
            o = sim34.run(Y.main2(k), [a], [b], L=Y.LAUNCH, maxf=Y.LAUNCH+1500); print(' WRONG%d' % k, nm, CODE[int(o['res'][0])], int(o['fr'][0]))
if __name__ == '__main__' and sys.argv[1] == 'sum': summ()
