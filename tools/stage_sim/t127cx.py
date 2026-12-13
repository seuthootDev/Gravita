# T127c Stage 83 확인(배치 = t127c_lay). 사용: python t127cx.py ev|oh|room|sum|wrong
import sys, time, numpy as np, importlib
import sim32
CODE2 = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 6: 'HAZARD', 7: 'PULSAR', 15: 'LASER', 16: 'POINT', 17: 'CORE'}


def Y_():
    import t127c_lay; return importlib.reload(t127c_lay)


def tab2(lay, L=0, Amax=300, Ast=2, maxf=1500, fuelF=None, **kw):
    fuelF = fuelF or int(round(lay['fuel']*60*(1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1)))
    As = np.arange(0, Amax+1, Ast); Ns = np.arange(1, fuelF+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    o = sim32.run(lay, L+AA, L+AA+NN, L=L, maxf=maxf, **kw)
    return (o['res'] == 1).reshape(len(As), len(Ns)), As, Ns, o


def ev():
    Y = Y_(); lay = Y.main2(Y.ANSWER); F = int(round(Y.FUEL*60))
    w, As, Ns, o = tab2(lay)
    used = np.broadcast_to(Ns/F, w.shape)
    print('WIN', w.sum(), '/', w.size, 'hold', w[:, -1].sum(), 'tap(N<=%d)' % (F//3), w[:, :F//3].sum(), 'fuel70-95', w[(used >= .7) & (used <= .95)].sum())
    o0 = sim32.run(lay, [0], [0], L=0, maxf=2400); print('idle', CODE2[int(o0['res'][0])], int(o0['fr'][0]))
    res = o['res'].reshape(w.shape)
    for i in range(0, len(As), 5):
        ns = Ns[w[i]]
        print('  A%3d' % As[i], ('N %d-%d (%d)' % (ns.min(), ns.max(), len(ns))) if len(ns) else '-', ''.join(CODE2[int(r)][0] for r in res[i]))


def ohscan():
    Y = Y_(); out = []
    for x in range(420, 1101, 20):
        for y in range(60, 600, 20):
            p = (float(x), float(y))
            if min(np.hypot(p[0]-q[0], p[1]-q[1]) - r for q, r in [(Y.G, 120), (Y.PM, 120), (Y.SHIP, 200)]) < 0: continue
            o = sim32.run(Y.main1(room=False, oh=p), [0], [0], L=0, maxf=900)
            if o['res'][0] == 17: out.append((int(o['core_f'][0]), p))
    out.sort(); print(len(out)); print(out)


def room():
    Y = Y_(); TF = int(round(Y.TESS_FUEL*60))
    lay = dict(ship=(-3000.0, 300.0), v0=(1.0, 0.0), wb=Y.WB, fuel=TF/60, planets=[dict(p=Y.gl(Y.ROOM_PM), cls=Y.ROOM_CLS)],
               tess=dict(hole=[(-3000.0, 300.0)], room=dict(p=Y.ROOM_P, size=(1152, 648), entry=Y.ENTRY, vel=Y.EVEL), points=[Y.gl(p) for p in Y.PTS_L]))
    c = int(sim32.run(lay, [0], [0], L=0, maxf=50)['core_f'][0]); print('core_f', c)
    o = sim32.run(lay, [0], [0], L=0, maxf=1500); print('room idle', CODE2[int(o['res'][0])], int(o['pt'][0]), int(o['fr'][0]))
    for A in list(range(0, 41, 5)) + [60, 90]:
        Ns = np.arange(1, TF+1)
        o = sim32.run(lay, np.full(len(Ns), c+A), c+A+Ns, L=0, maxf=1500)
        print('A%3d' % A, ''.join(str(int(p)) if r == 16 else {4: 'o', 2: 'p', 0: 't'}.get(int(r), '?') for r, p in zip(o['res'], o['pt'])))


def items83(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay.get('planets', [])):
        if p['p'][0] > 1152: continue
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    if lay.get('wind'):
        s.append(('wind_ability_off', lambda l: dict(l, wind=[dict(w, item='ability_off') for w in l['wind']]), {}))
    return s


def summ():
    Y = Y_()
    L = Y.TESS_L; m1 = Y.main1()
    c = int(sim32.run(Y.main1(room=False), [L], [L], L=L, maxf=900)['core_f'][0])
    A, N = Y.ROOM_A, Y.ROOM_N
    o = sim32.run(m1, [L, c+A], [L, c+A+N], L=L, maxf=2400)
    print('tess L', L, 'core_f', c, 'room push', [c+A, c+A+N], '->', CODE2[int(o['res'][1])], 'pt', int(o['pt'][1]), 'pt_f', int(o['pt_f'][1]))
    o = sim32.run(m1, [L], [L], L=L, maxf=7200); print('tess idle', CODE2[int(o['res'][0])], 'pt', int(o['pt'][0]), int(o['fr'][0]))
    ws = []
    for L2 in range(0, 241, 30):
        ws.append(int((sim32.run(Y.main1(room=False), [L2], [L2], L=L2, maxf=900)['res'] == 17)[0]))
    print('main1 core for L 0..240/30', ws)
    lay2 = dict(Y.main2(Y.ANSWER), star=Y.STAR)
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
    import t126
    Y = Y_(); Ls = (0,); As = range(0, 300, 3); Ns = range(1, int(Y.FUEL*90)+2, 1)
    for k in range(3):
        lay2 = Y.main2(k); t0 = time.time()
        r = t126.wrong_grid(lay2, Ls, As, Ns, items83(lay2), maxf=1600)
        print('P%d' % k, 'answer' if k == Y.ANSWER else 'wrong', r, 'sum', sum(r.values()), '%.0fs' % (time.time()-t0), flush=True)


if __name__ == '__main__':
    dict(ev=ev, oh=ohscan, room=room, sum=summ, wrong=wrong)[sys.argv[1]]()
