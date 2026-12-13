# T127d Stage 84 확인(배치 = t127d_lay). 사용: python t127dx.py ev|oh|room|sum|wrong
import sys, time, numpy as np, importlib
import sim32
from t127cx import CODE2
CODE2 = {**CODE2, 14: 'SGR', 8: 'HEAT'}
PER = 300


def Y_():
    import t127d_lay; return importlib.reload(t127d_lay)


def ev(Ls=range(0, PER, 5), As=range(0, 151, 3)):
    Y = Y_(); lay = Y.main2(Y.ANSWER); F = int(round(Y.FUEL*60))
    Ls = np.array(list(Ls)); As = np.array(list(As)); Ns = np.arange(1, F+1)
    LL, AA, NN = [g.ravel() for g in np.meshgrid(Ls, As, Ns, indexing='ij')]
    o = sim32.run(lay, AA, AA+NN, L=0, maxf=1500, shift=LL)
    w = (o['res'] == 1).reshape(len(Ls), len(As), len(Ns)); res = o['res'].reshape(w.shape)
    used = np.broadcast_to(Ns/F, w.shape)
    print('WIN', w.sum(), '/', w.size, 'Lwin', w.any((1, 2)).sum()*(Ls[1]-Ls[0] if len(Ls) > 1 else 1), 'hold', w[:, :, -1].sum(), 'tap', w[:, :, :F//3].sum(),
          'fuel70-95', w[(used >= .7) & (used <= .95)].sum())
    print('L', ''.join('#' if x else '.' for x in w.any((1, 2))))
    o0 = sim32.run(lay, [0], [0], L=0, maxf=2400); print('idle', CODE2[int(o0['res'][0])], int(o0['fr'][0]))
    return w, Ls, As, Ns, res


def rows(L):
    w, Ls, As, Ns, res = ev(Ls=[L])
    for i, a in enumerate(As):
        ns = Ns[w[0, i]]
        print('  A%3d' % a, ('N %d-%d (%d)' % (ns.min(), ns.max(), len(ns))) if len(ns) else '-', ''.join(CODE2.get(int(r), '?')[0] for r in res[0, i]))


def ohscan():
    Y = Y_(); out = []
    Ls = np.arange(0, PER, 10)
    for x in range(300, 1101, 25):
        for y in range(60, 600, 25):
            p = (float(x), float(y))
            dd = [(Y.G, 110), (Y.MGR['p'], 200), (Y.SHIP, 180), (Y.MAGO['p'], 190), (Y.PMO, 120), (Y.WIND['p'], 170)]
            if min(np.hypot(p[0]-q[0], p[1]-q[1]) - r for q, r in dd) < 0: continue
            o = sim32.run(Y.main1(room=False, oh=p), np.zeros(len(Ls), int), np.zeros(len(Ls), int), L=0, maxf=900, shift=Ls)
            ok = o['res'] == 17
            if ok.sum() >= len(Ls)//2: out.append((int(ok.sum()), int(np.median(o['core_f'][ok])), p))
    out.sort(key=lambda t: (-t[0], t[1])); print(len(out)); print(out[:25])


def room():
    Y = Y_(); TF = int(round(Y.TESS_FUEL*60))
    lay = dict(ship=(-3000.0, 300.0), v0=(1.0, 0.0), wb=Y.WB, fuel=TF/60, planets=[dict(p=Y.gl(p), cls=c) for p, c in Y.ROOM_PL],
               tess=dict(hole=[(-3000.0, 300.0)], room=dict(p=Y.ROOM_P, size=(1152, 648), entry=Y.ENTRY, vel=Y.EVEL), points=[Y.gl(p) for p in Y.PTS_L]))
    c = int(sim32.run(lay, [0], [0], L=0, maxf=50)['core_f'][0]); print('core_f', c)
    o = sim32.run(lay, [0], [0], L=0, maxf=1500); print('room idle', CODE2[int(o['res'][0])], int(o['pt'][0]), int(o['fr'][0]))
    for A in list(range(0, 41, 5)) + [60]:
        Ns = np.arange(1, TF+1)
        o = sim32.run(lay, np.full(len(Ns), c+A), c+A+Ns, L=0, maxf=1500)
        print('A%3d' % A, ''.join(str(int(p)) if r == 16 else {4: 'o', 2: 'p', 0: 't'}.get(int(r), '?') for r, p in zip(o['res'], o['pt'])))


def items84(lay):
    import t127dps; return t127dps.items(lay)


def summ():
    Y = Y_()
    L = Y.TESS_L; m1 = Y.main1()
    c = int(sim32.run(Y.main1(room=False), [L], [L], L=L, maxf=900)['core_f'][0])
    A, N = Y.ROOM_A, Y.ROOM_N
    o = sim32.run(m1, [L, c+A], [L, c+A+N], L=L, maxf=2400)
    print('tess L', L, 'core_f', c, 'room push', [c+A, c+A+N], '->', CODE2[int(o['res'][1])], 'pt', int(o['pt'][1]), 'pt_f', int(o['pt_f'][1]))
    o = sim32.run(m1, [L], [L], L=L, maxf=7200); print('tess idle', CODE2[int(o['res'][0])], 'pt', int(o['pt'][0]), int(o['fr'][0]))
    Ls = np.arange(0, PER, 10)
    o = sim32.run(Y.main1(room=False), np.zeros(len(Ls), int), np.zeros(len(Ls), int), L=0, maxf=900, shift=Ls)
    print('main1 core L 0..290/10', ''.join('#' if r == 17 else CODE2.get(int(r), '?')[0] for r in o['res']))
    lay2 = dict(Y.main2(Y.ANSWER), star=Y.STAR) if Y.STAR else Y.main2(Y.ANSWER)
    for nm, (a, b) in [('base', Y.SOL), ('star', Y.STAR_SOL)]:
        o = sim32.run(lay2, [a], [b], L=Y.LAUNCH, maxf=1500)
        print(nm, CODE2[int(o['res'][0])], 'fr', int(o['fr'][0]), 'fuel_left %.3f' % o['fuel'][0], 'used %.0f%%' % (100*(b-a)/(Y.FUEL*60)), 'star', int(o['got'][0]))
    o = sim32.run(lay2, [0], [0], L=Y.LAUNCH, maxf=7200); print('main2 idle', CODE2[int(o['res'][0])], int(o['fr'][0]))
    for k in range(3):
        if k == Y.ANSWER: continue
        l = Y.main2(k)
        for nm, (a, b) in [('base', Y.SOL), ('star', Y.STAR_SOL), ('idle', (0, 0))]:
            o = sim32.run(l, [a], [b], L=Y.LAUNCH, maxf=1500); print('WRONG%d' % k, nm, CODE2[int(o['res'][0])], int(o['fr'][0]))


def wrong():
    import t127dps
    Y = Y_()
    for k in range(3):
        lay2 = Y.main2(k); t0 = time.time()
        r = t127dps.wins(lay2, Ls=range(0, PER, 10), As=range(0, 301, 3), Nst=1, maxf=1600, stop=False)
        print('P%d' % k, 'answer' if k == Y.ANSWER else 'wrong', r, 'sum', sum(r.values()), '%.0fs' % (time.time()-t0), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'rows': rows(int(a[1]))
    else: dict(ev=ev, oh=ohscan, room=room, sum=summ, wrong=wrong)[a[0]]()
