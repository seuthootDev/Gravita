# T128d 틀린 요소 자리: ▲ 웜홀 짝 · ◆ 행성 M. 급유선 캡슐은 쓴 만큼만 채움 → 한 번 밀기 격자 × 연료 ×1.5(캡슐 상위) × 아이템 WIN 0.
# 사용: python t128dps.py worm|pm <seed> <초>   /  확인: python t128dps.py check
import sys, time, json, numpy as np
import sim33, t128d_lay as Y


def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for j in range(len(lay.get('planets', []))):   # 아이템은 천체 하나에 하나
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            f = lambda l, it=it, j=j: dict(l, planets=[dict(p, item=it) if i == j else dict(p) for i, p in enumerate(l['planets'])])
            s.append((it + str(j), f, {})); s.append((it + str(j) + '+boost', f, dict(ship_items=('fuel_boost',))))
    return s


def wins(lay, As=range(0, 181, 3), Nst=1, maxf=1300, stop=True):
    Nmax = int(round(lay['fuel']*90))
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay
        o = sim33.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, **kw); w = int((o['res'] == 1).sum())
        out[nm] = w
        if stop and w: break
    return out


def worm(a, b): return [dict(p=a, partner=1, off=(0.0, 0.0)), dict(p=b, partner=0, off=(0.0, 0.0))]


def ok_pos(p, r=130):
    if not (90 < p[0] < 1062 and 90 < p[1] < 558): return False
    return min(np.hypot(*(p - np.array(q))) for q in (Y.G, Y.SHIP, Y.PM["p"], Y.REFL["p"])) >= r


def lay_with(el):
    lay = Y.main2(-1, turret=[])
    for key, v in el.items(): lay[key] = list(lay.get(key, [])) + v
    return lay


def search(kind, seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    o = sim33.run(Y.main2(-1, turret=[]), [0], [0], L=0, maxf=600, trace=True)
    xs = np.array([t[0][0] for t in o['tr']]); ys = np.array([t[1][0] for t in o['tr']])
    while time.time() - t0 < secs:
        p = np.array([rng.uniform(90, 1062), rng.uniform(90, 558)])
        if not ok_pos(p): continue
        pp = (round(float(p[0]), 1), round(float(p[1]), 1))
        if kind == 'worm':
            q = np.array([rng.uniform(90, 1062), rng.uniform(90, 558)])
            if not ok_pos(q) or np.hypot(*(p-q)) < 250: continue
            el = dict(worm=worm(pp, (round(float(q[0]), 1), round(float(q[1]), 1))))
        else:
            el = dict(planets=[dict(p=pp, cls=1)])
        k += 1
        if not any(wins(lay_with(el)).values()):
            print('OK dpath %.0f' % float(np.hypot(xs-p[0], ys-p[1]).min()), json.dumps(el), flush=True)
    print('tried', k)


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        for k in (1, 2):
            print('WRONG', k, wins(Y.main2(k, turret=[]), stop=False), flush=True)
    else:
        search(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]))
