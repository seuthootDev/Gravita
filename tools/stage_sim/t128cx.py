# T128c Stage 88 확인(sim33): python t128cx.py m1 [k] [step] | m2 | wrong | sol L A N
import sys, numpy as np, sim33, t128c_lay as Y
PER = Y.PER


def m1table(k=None, Ls=range(PER), A0=0):
    lay = Y.main1(k=k); F = int(round(Y.TESS_FUEL*60))
    Ns = np.arange(0, F+1); T = np.full((len(Ls), len(Ns)), -9); CF = []
    for i, L in enumerate(Ls):
        o = sim33.run(Y.main1(room=False, k=k), [0], [0], L=L, maxf=L+600); cf = int(o['fr'][0]) - 1; CF.append(cf)
        if o['res'][0] != 17: T[i] = -100 - int(o['res'][0]); continue   # 본 맵 1에서 죽음(폭풍 등)
        o = sim33.run(lay, cf + A0 + 0*Ns, cf + A0 + Ns, L=L, maxf=cf+900)
        assert (o['core_f'] == cf).all(), (L, cf, o['core_f'][:3])
        T[i] = np.where(o['res'] == 16, o['pt'], -o['res'])
    return T, np.array(CF)


def show(T, Ls, step=6):
    sym = {0: 'o', 1: '^', 2: 'D', -9: 'x'}
    for i in range(0, len(Ls), step):
        print('L%3d' % Ls[i], ('X %d' % T[i, 0]) if T[i, 1] == T[i, 0] and T[i, 0] < -1 and len(set(T[i].tolist())) == 1 else ''.join(sym.get(int(v), '.') for v in T[i]))


def tab(lay, Ls=range(0, PER, 10), As=range(0, 121, 3), maxf=1100, **kw):
    F = int(round(lay['fuel']*60)); Ns = np.arange(1, F+1); t = []; idle = set()
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]
    for L in Ls:
        o = sim33.run(lay, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+maxf, **kw)
        t.append((o['res'][1:] == 1).reshape(len(As), len(Ns))); idle.add(int(o['res'][0]))
    return np.stack(t), Ns, idle


def m2():
    lay = Y.main2(0)
    t, Ns, idle = tab(lay); print('ans win', int(t.sum()), 'idle', idle, 'L', ''.join('#' if x else '.' for x in t.any((1, 2))))
    Ls = list(range(0, PER, 10))
    for li in range(0, len(Ls), 3):
        for ai in (0, 10, 20):
            ns = Ns[t[li, ai]]
            if len(ns): print('  L', Ls[li], 'A', ai*3, 'N', ns.min(), '-', ns.max(), len(ns))
    def pl(it): return dict(lay, planets=[dict(p, item=it) for p in lay['planets']])
    for nm, l2, kw in (('up', pl('gravity_up'), {}), ('down', pl('gravity_down'), {}), ('off', pl('gravity_off'), {}),
                       ('mag_ab_off', pl('ability_off'), {}), ('dep_off', dict(lay, turret=[Y.dep(True)]), {}),
                       ('boost', lay, dict(ship_items=('fuel_boost',))), ('shield', lay, dict(ship_items=('shield',))),
                       ('noel+dep_off+boost', dict(Y.main2(-1), turret=[Y.dep(True)]), dict(ship_items=('fuel_boost',)))):
        t2, _, _ = tab(l2, **kw); print(nm, int(t2.sum()), 'xL', int(t2.any((1, 2)).sum()), flush=True)


def sol(L, A, N, star=None):
    lay = Y.main2(0)
    if star: lay['star'] = star
    o = sim33.run(lay, [L+A], [L+A+N], L=L, maxf=L+1500)
    print('res', o['res'][0], 'fr', o['fr'][0], 'fuel_left %.3f' % o['fuel'][0], 'star', o['got'][0])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm1':
        k = int(a[1]) if len(a) > 1 else None; st = int(a[2]) if len(a) > 2 else 4
        Ls = list(range(0, PER, st)); T, CF = m1table(k, Ls)
        print('core_f - L', sorted(set((CF - np.array(Ls)).tolist())))
        show(T, Ls, max(1, 8 // st))
        win = (T == 0).any(1); print('answer L', ''.join('#' if w else '.' for w in win), win.sum(), '/', len(Ls))
        print('idle', set(T[:, 0].tolist()))
    if a[0] == 'm2': m2()
    if a[0] == 'sol': sol(*map(int, a[1:4]))
