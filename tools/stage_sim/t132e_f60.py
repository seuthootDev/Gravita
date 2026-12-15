# T132e 2바퀴: Stage 60 틀(t102_full.json, 위아래 뒤집기 전 좌표)에 화염 행성을 얹어 출발 창을 줄이는 자리 찾기(sim33).
#  사용: python t132e_f60.py grid x0 x1 y0 y1 step cls  |  env LST(12)
import os, sys, json, numpy as np
import sim33 as S
sys.modules['sim26'] = S
os.environ.setdefault('T102', open(os.path.join(os.path.dirname(__file__) or '.', 't102_full.json'), encoding='utf8').read())
os.environ.setdefault('LST', '12')
sys.argv, _a = ['t102c', 'lib'], sys.argv
src = open(os.path.join(os.path.dirname(__file__) or '.', 't102c.py'), encoding='utf8').read().split("if __name__ == '__main__':")[0]
exec(src)
sys.argv = _a


def with_fire(lay, p, cls):
    return dict(lay, planets=list(lay['planets']) + [dict(p=list(p), cls=cls, ab='fire')])


def summ(lay):
    W, St, R, U = tab(lay)
    st = Ls[1] - Ls[0]; win = W.any((1, 2)); tot = int(win.sum())*st
    return W, St, R, U, tot


if __name__ == '__main__' and sys.argv[1] == 'grid':
    x0, x1, y0, y1, stp, cls = (int(v) for v in sys.argv[2:8])
    body = S.PLANET[cls][0]
    for x in range(x0, x1 + 1, stp):
        for y in range(y0, y1 + 1, stp):
            if np.hypot(x - LAY['ship'][0], y - LAY['ship'][1]) < body + 60: continue
            if any(np.hypot(x - p['p'][0], y - p['p'][1]) < body + S.PLANET[p['cls']][0] + 40 for p in LAY['planets']): continue
            lay = with_fire(LAY, (x, y), cls); W, St, R, U, tot = summ(lay)
            if W.sum() == 0: continue
            sol = one(228, 41, 22, lay)[0]
            bc = np.bincount(R.ravel(), minlength=16)
            print((x, y), 'WIN', int(W.sum()), '창합', tot, '별/WIN %.2f' % (St.sum()/W.sum()), '해법', sol, 'res', {k: int(v) for k, v in enumerate(bc) if v}, flush=True)


def with_frb(lay, p, cls, phase=None):
    pl = [dict(q) for q in lay['planets']]; pl[1]['p'] = list(p); pl[1]['cls'] = cls
    if phase is not None: pl[1]['phase'] = phase
    return dict(lay, planets=pl)


if __name__ == '__main__' and sys.argv[1] == 'frb':
    x0, x1, y0, y1, stp, cls = (int(v) for v in sys.argv[2:8])
    body = S.PLANET[cls][0]
    for x in range(x0, x1 + 1, stp):
        for y in range(y0, y1 + 1, stp):
            if np.hypot(x - LAY['ship'][0], y - LAY['ship'][1]) < body + 50: continue
            if any(np.hypot(x - p['p'][0], y - p['p'][1]) < body + S.PLANET[p['cls']][0] + 30 for i, p in enumerate(LAY['planets']) if i != 1): continue
            lay = with_frb(LAY, (x, y), cls); W, St, R, U, tot = summ(lay)
            if W.sum() == 0: continue
            st = Ls[1] - Ls[0]; g, gs = circ(W.any((1, 2)), Ls)
            print((x, y), 'WIN', int(W.sum()), '창합', tot, '최장', g*st, '별/WIN %.2f' % (St.sum()/W.sum()), '해법', one(228, 41, 22, lay)[0], '연료70', int((W & (U >= 0.7)).sum()), flush=True)


def ev(lay, tag=''):
    W, St, R, U, tot = summ(lay); n = max(1, int(W.sum()))
    Wm = summ(with_item(lay, 2, 'ability_off'))[0]; Wf = summ(with_item(lay, 1, 'ability_off'))[0]
    st = Ls[1] - Ls[0]; g, gs = circ(W.any((1, 2)), Ls)
    print(tag, 'WIN', n, '창합', tot, '최장', g*st, '별/WIN %.2f' % (St.sum()/n), '방치', int(W[:, :, 0].sum()), '꾹', int(W[:, 0, -1].sum()),
          '마그무효 x%.2f' % (Wm.sum()/n), 'FRB무효 x%.2f' % (Wf.sum()/n), '연료70', int((W & (U >= 0.7)).sum()), flush=True)
    return W, St, R, U


if __name__ == '__main__' and sys.argv[1] == 'ev':
    for s in sys.argv[2:]:
        x, y, c = (int(v) for v in s.split(','))
        ev(with_frb(LAY, (x, y), c), s)


def with_mg(lay, p, cls):
    pl = [dict(q) for q in lay['planets']]; pl[2]['p'] = list(p); pl[2]['cls'] = cls
    return dict(lay, planets=pl)


if __name__ == '__main__' and sys.argv[1] == 'mg':
    x0, x1, y0, y1, stp, cls = (int(v) for v in sys.argv[2:8])
    for x in range(x0, x1 + 1, stp):
        for y in range(y0, y1 + 1, stp):
            lay = with_mg(LAY, (x, y), cls); W, St, R, U, tot = summ(lay)
            if W.sum() == 0 or tot > 600: continue
            ev(lay, f'{x},{y},{cls}')


if __name__ == '__main__' and sys.argv[1] == 'rnd':
    seed = int(sys.argv[2]); rng = np.random.default_rng(seed); import time; t0 = time.time()
    while time.time() - t0 < float(sys.argv[3]):
        pl = [dict(q) for q in LAY['planets']]
        f = np.array(pl[1]['p']) + rng.uniform(-90, 90, 2); m = np.array(pl[2]['p']) + rng.uniform(-50, 50, 2)
        pl[1]['p'] = [round(float(f[0])), round(float(f[1]))]; pl[2]['p'] = [round(float(m[0])), round(float(m[1]))]
        v0 = [round(float(LAY['v0'][0] + rng.uniform(-30, 30))), round(float(LAY['v0'][1] + rng.uniform(-25, 15)))]
        lay = dict(LAY, planets=pl, v0=v0)
        if np.hypot(*(f - np.array(LAY['ship']))) < 70: continue
        W, St, R, U, tot = summ(lay)
        if tot > 560 or W.sum() < 3000 or W[:, :, 0].sum() or W[:, 0, -1].sum(): continue
        Wm = summ(with_item(lay, 2, 'ability_off'))[0]
        if Wm.sum() > 0.4*W.sum(): continue
        ev(lay, json.dumps(dict(frb=pl[1]['p'], mg=pl[2]['p'], v0=v0)))


if __name__ == '__main__' and sys.argv[1] == 'rnd2':
    seed = int(sys.argv[2]); rng = np.random.default_rng(seed); import time; t0 = time.time(); n = 0
    while time.time() - t0 < float(sys.argv[3]):
        pl = [dict(q) for q in LAY['planets']]
        f = np.array(pl[1]['p']) + rng.uniform(-90, 90, 2); m = np.array(pl[2]['p']) + rng.uniform(-50, 50, 2)
        pl[1]['p'] = [round(float(f[0])), round(float(f[1]))]; pl[2]['p'] = [round(float(m[0])), round(float(m[1]))]
        v0 = [round(float(LAY['v0'][0] + rng.uniform(-30, 30))), round(float(LAY['v0'][1] + rng.uniform(-25, 15)))]
        lay = dict(LAY, planets=pl, v0=v0)
        if np.hypot(*(f - np.array(LAY['ship']))) < 70: continue
        W, St, R, U, tot = summ(lay); n += 1
        print(n, tot, int(W.sum()), int(W[:, :, 0].sum()), int(W[:, 0, -1].sum()), pl[1]['p'], pl[2]['p'], v0, flush=True)


if __name__ == '__main__' and sys.argv[1] == 'storm':
    c = LAY['planets'][1]['p']
    for R in [int(v) for v in sys.argv[2].split(',')]:
        for T in [int(v) for v in sys.argv[3].split(',')]:
            for sg in (1, -1):
                lay = dict(LAY, storm=[dict(orbit=(c[0], c[1], float(R), sg*2*np.pi*60/T, 0.0), r=40.0)])
                W, St, R_, U, tot = summ(lay)
                if W.sum() == 0: print(R, T, sg, 'WIN 0'); continue
                ev(lay, f'R{R} T{T} s{sg}')
