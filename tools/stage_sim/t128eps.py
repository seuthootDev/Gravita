# T128e 틀린 요소 자리: ▲ 바람 띠 · ◆ 자기장 행성. 레이저 능력 무효(모든 L 상위) × A × N(연료 ×1.5까지) × 아이템(천체·블랙홀 하나씩) WIN 0.
# 사용: python t128eps.py wind|mag <seed> <초>  /  python t128eps.py check
import sys, time, json, numpy as np
import sim33, t128e_lay as Y


def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for j in range(len(lay.get('planets', []))):
        for it in ('gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
            f = lambda l, it=it, j=j: dict(l, planets=[dict(p, item=it) if i == j else dict(p) for i, p in enumerate(l['planets'])])
            s.append((it + 'P' + str(j), f, {})); s.append((it + 'P' + str(j) + '+boost', f, dict(ship_items=('fuel_boost',))))
    for j in range(len(lay.get('bh', []))):
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            f = lambda l, it=it, j=j: dict(l, bh_item=[it if i == j else None for i in range(len(l['bh']))])
            s.append((it + 'B' + str(j), f, {})); s.append((it + 'B' + str(j) + '+boost', f, dict(ship_items=('fuel_boost',))))
    if lay.get('wind'):
        f = lambda l: dict(l, wind=[dict(w, item='ability_off') for w in l['wind']]); s.append(('wind_off', f, {}))
    return s


def wins(lay, As=range(0, 151, 5), Nst=1, maxf=1500, stop=True):
    lay = dict(lay, turret=[dict(t, item='ability_off') for t in lay['turret']])   # 레이저 끔 = 모든 L의 상위
    Nmax = int(round(lay['fuel']*90))
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay
        o = sim33.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, **kw); w = int((o['res'] == 1).sum())
        out[nm] = w
        if stop and w: break
    return out


def ok_pos(p, r=140):
    if not (90 < p[0] < 1000 and 90 < p[1] < 600): return False
    return min(np.hypot(*(p - np.array(q))) for q in (Y.E, Y.SHIP, Y.OPL["p"], Y.BHP, Y.OH, Y.LASER['p'], Y.FIN['planets'][0]['p'])) >= r


def search(kind, seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    o = sim33.run(Y.main2(-1), [0], [0], L=0, maxf=600, trace=True)
    xs = np.array([t[0][0] for t in o['tr']]); ys = np.array([t[1][0] for t in o['tr']])
    while time.time() - t0 < secs:
        p = np.array([rng.uniform(90, 1000), rng.uniform(90, 600)])
        if not ok_pos(p): continue
        pp = (round(float(p[0]), 1), round(float(p[1]), 1))
        if kind == 'wind':
            ang = float(np.degrees(np.arctan2(Y.E[1]-p[1], Y.E[0]-p[0])) + rng.uniform(-40, 40))
            Y.WIND = dict(p=pp, size=(240.0, 120.0), ang=round(ang, 1), acc=300.0); lay = Y.main2k(1)
        else:
            Y.MAG = dict(p=pp, cls=1, ab='mag', spin=int(rng.choice([-1, 1]))); lay = Y.main2k(2)
        k += 1
        dp = float(np.hypot(xs-p[0], ys-p[1]).min())
        if dp > 160: continue
        if not any(wins(lay).values()):
            print('OK dpath %.0f' % dp, json.dumps(Y.WIND if kind == 'wind' else Y.MAG), flush=True)
    print('tried', k)


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        Y.WIND = json.loads(sys.argv[2]); Y.MAG = json.loads(sys.argv[3])
        for k in (1, 2): print('WRONG', k, wins(Y.main2k(k), stop=False), flush=True)
    else:
        search(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]))
