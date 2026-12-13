# T128b Stage 87 확인(sim33): python t128bx.py wrong | ans | sol L A N
import sys, time, numpy as np, sim33, t128b_lay as Y, t128bps as P
def wrong():
    for k in (1, 2):
        lay = Y.main2(k); t0 = time.time()
        print('WRONG', k, P.wins(lay, Ls=range(0, 300, 10), As=range(0, 151, 3), Nst=1, stop=False), '%.0fs' % (time.time()-t0), flush=True)
def tab(lay, Ls=range(0, 300, 5), As=range(0, 121, 3), maxf=1100, **kw):
    F = int(round(lay['fuel']*60)); Ns = np.arange(1, F+1); t = []
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]
    for L in Ls:
        o = sim33.run(lay, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+maxf, **kw)
        t.append((o['res'][1:] == 1).reshape(len(As), len(Ns)))
    return np.stack(t), Ns
def ans():
    lay = Y.main2(0)
    t, Ns = tab(lay); print('ans win', int(t.sum()), 'L', ''.join('#' if x else '.' for x in t.any((1, 2))))
    def pl(it): return dict(lay, planets=[dict(p, item=it) for p in lay['planets']])
    for nm, l2, kw in (('up', pl('gravity_up'), {}), ('down', pl('gravity_down'), {}), ('off', pl('gravity_off'), {}),
                       ('gun_off', dict(lay, turret=[Y.gun(True)]), {}), ('boost', lay, dict(ship_items=('fuel_boost',))),
                       ('gun_off+boost', dict(lay, turret=[Y.gun(True)]), dict(ship_items=('fuel_boost',)))):
        t2, _ = tab(l2, **kw); print(nm, int(t2.sum()), 'xL', int(t2.any((1, 2)).sum()), flush=True)
def sol(L, A, N, star=None):
    lay = Y.main2(0)
    if star: lay['star'] = star
    o = sim33.run(lay, [L+A], [L+A+N], L=L, maxf=L+1500)
    print('res', o['res'][0], 'fr', o['fr'][0], 'fuel_left', o.get('fuel', [None])[0] if 'fuel' in o else '', 'star', o['got'][0] if 'got' in o else '', 'gun_f', o['gun_f'][0])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'wrong': wrong()
    if a[0] == 'ans': ans()
    if a[0] == 'sol': sol(*map(int, a[1:4]))
