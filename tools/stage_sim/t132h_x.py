# T132h Stage 98 확인(배치 = t132h_lay). 사용: python t132h_x.py m1|m2|sum|wrong|rows L
import sys, time, numpy as np, importlib, sim33
CODE = {0: 'run', 1: 'WIN', 2: 'PLANET', 3: 'MOON', 4: 'MAP_OUT', 5: 'BH', 6: 'HAZ', 7: 'PULSAR', 8: 'HEAT', 14: 'SGR', 15: 'LASER', 16: 'POINT', 17: 'CORE'}
def Y_():
    import t132h_lay; return importlib.reload(t132h_lay)

def m1():
    Y = Y_(); TF = int(round(Y.TESS_FUEL*60)); Ns = np.arange(0, TF+1); s = ''; rows = []
    for L in range(300):
        o = sim33.run(Y.main1(room=False), [L], [L], L=L, maxf=L+700)
        if o['res'][0] != 17: s += CODE.get(int(o['res'][0]), '?')[0].lower(); continue
        s += '#'; c = int(o['core_f'][0])
        o = sim33.run(Y.main1(), np.r_[L, np.full(len(Ns), c)], np.r_[L, c+Ns], L=L, maxf=c+900)
        pt = np.where(o['res'] == 16, o['pt'], -1)[1:]
        rows.append((L, c, ''.join({-1: '.', 0: 'o', 1: '^', 2: 'D'}[int(v)] for v in pt)))
    print('main1 L 0..299:'); [print(' ', s[i:i+100]) for i in range(0, 300, 100)]
    print('window', s.count('#'), '/300')
    for L, c, r in rows[::3]: print('L%3d core %4d E%%300 %3d' % (L, c, c % 300), r)

def m2grid(k, Ls=range(0, 300, 5), As=range(0, 151, 3), Nmax=None, **kw):
    Y = Y_(); lay = Y.main2(k); F = int(round(Y.FUEL*60)); Ns = np.arange(1, (Nmax or F)+1)
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]; W = []
    for L in Ls:
        o = sim33.run(lay, L+AA, L+AA+NN, L=L, maxf=L+1300, **kw); W.append((o['res'] == 1).reshape(len(As), len(Ns)))
    return np.array(W), np.array(list(Ls)), np.array(list(As)), Ns

def m2():
    Y = Y_(); W, Ls, As, Ns = m2grid(Y.ANSWER); F = len(Ns); used = Ns/F
    print('WIN', W.sum(), '/', W.size, 'Lwin', W.any((1, 2)).sum()*5, '/300', 'hold', W[:, :, -1].sum(), 'fuel70-95', W[:, :, (used >= .7) & (used <= .95)].sum())
    print('L', ''.join('#' if x else '.' for x in W.any((1, 2))))
    for i, L in enumerate(Ls):
        if W[i].any():
            a = As[W[i].any(1)]; n = Ns[W[i].any(0)]
            print(' L%3d A %d-%d N %d-%d cnt %d' % (L, a.min(), a.max(), n.min(), n.max(), W[i].sum()))

def rows(L):
    Y = Y_(); W, Ls, As, Ns = m2grid(Y.ANSWER, Ls=[L], As=range(0, 151, 3))
    lay = Y.main2(Y.ANSWER)
    for j, a in enumerate(As):
        o = sim33.run(lay, L+a+0*Ns, L+a+Ns, L=L, maxf=L+1300)
        print(' A%3d' % a, ''.join(CODE.get(int(r), '?')[0] for r in o['res']))

def summ():
    Y = Y_(); L = Y.TESS_L
    c = int(sim33.run(Y.main1(room=False), [L], [L], L=L, maxf=L+700)['core_f'][0])
    A, N = Y.ROOM_A, Y.ROOM_N
    o = sim33.run(Y.main1(), [L, c+A], [L, c+A+N], L=L, maxf=c+900)
    print('tess L', L, 'core_f', c, 'room push', [c+A, c+A+N], '->', CODE[int(o['res'][1])], 'pt', int(o['pt'][1]), 'pt_f', int(o['pt_f'][1]))
    o = sim33.run(Y.main1(), [L], [L], L=L, maxf=4000); print('tess idle', CODE[int(o['res'][0])], 'pt', int(o['pt'][0]), int(o['fr'][0]))
    o = sim33.run(Y.main1(), [0], [0], L=0, maxf=4000); print('tess idle L0', CODE[int(o['res'][0])], 'pt', int(o['pt'][0]), int(o['fr'][0]))
    lay2 = dict(Y.main2(Y.ANSWER), star=Y.STAR) if Y.STAR else Y.main2(Y.ANSWER)
    sols = [('base', Y.LAUNCH, Y.SOL)] + ([('star', Y.LAUNCH, Y.STAR_SOL)] if Y.STAR_SOL else [])
    for nm, L2, (a, b) in sols:
        o = sim33.run(lay2, [a], [b], L=L2, maxf=L2+1500)
        print(nm, CODE[int(o['res'][0])], 'fr', int(o['fr'][0]), 'fuel_left %.3f' % o['fuel'][0], 'used %.0f%%' % (100*(b-a)/(Y.FUEL*60)), 'star', int(o['got'][0]))
    o = sim33.run(lay2, [0], [0], L=Y.LAUNCH, maxf=4000); print('main2 idle', CODE[int(o['res'][0])], int(o['fr'][0]))
    for k in range(3):
        if k == Y.ANSWER: continue
        for nm, L2, (a, b) in sols + [('idle', Y.LAUNCH, (0, 0))]:
            o = sim33.run(Y.main2(k), [a], [b], L=L2, maxf=L2+1500); print('WRONG%d' % k, nm, CODE[int(o['res'][0])], int(o['fr'][0]))

def wrong(ks=(0, 1)):
    import t132h_ps as P
    Y = Y_()
    for k in ks:
        t0 = time.time(); r = P.wins(Y.main2(k), Ls=range(0, 300, 10), As=range(0, 301, 4), Nst=1, maxf=1600, stop=False)
        print('P%d' % k, 'answer' if k == Y.ANSWER else 'wrong', r, 'sum', sum(r.values()), '%.0fs' % (time.time()-t0), flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'rows': rows(int(a[1]))
    elif a[0] == 'wrong': wrong([int(x) for x in a[1:]] or (0, 1))
    else: dict(m1=m1, m2=m2, sum=summ)[a[0]]()
