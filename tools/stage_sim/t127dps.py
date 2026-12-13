# T127d 틀린 요소 자리: 오렌지 행성 M · 오렌지 바람 띠. 본 맵 2 격자(L × A × N, 연료 ×1.5 포함) × 아이템 설정 전부 WIN 0 + 그럴듯한 자리.
# 사용: python t127dps.py pm|wind <seed> <초>
import sys, time, json, numpy as np
import sim32, t127d_lay as Y

PER = 300


def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay.get('planets', [])):
        if p['p'][0] > 1152: continue
        its = ('gravity_up', 'gravity_down', 'gravity_off') + (('ability_off',) if p.get('ab') else ())
        for it in its:
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    if lay.get('wind'):
        s.append(('wind_ab_off', lambda l: dict(l, wind=[dict(w, item='ability_off') for w in l['wind']]), {}))
    return s


def wins(lay, Ls=range(0, PER, 15), As=range(0, 151, 6), Nmax=None, Nst=2, maxf=1300, stop=True):
    Nmax = Nmax or int(round(lay['fuel']*90))
    LL, AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(Ls)), np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay
        o = sim32.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, shift=np.r_[0, LL], **kw)
        out[nm] = int((o['res'] == 1).sum())
        if stop and out[nm]: break
    return out


def search(kind, seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    G = np.array(Y.G)
    while time.time() - t0 < secs:
        if kind == 'pm':
            p = G + rng.uniform(-330, 330, 2)
            if not (80 < p[0] < 1070 and 80 < p[1] < 570): continue
            if min(np.hypot(*(p - np.array(q))) for q in (Y.G, Y.MGR['p'], Y.MAGO['p'], Y.SHIP)) < 150: continue
            el = dict(planets=[dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), cls=1)])
        else:
            p = G + rng.uniform(-320, 320, 2)
            if not (120 < p[0] < 1030 and 110 < p[1] < 540): continue
            if min(np.hypot(*(p - np.array(q))) for q in (Y.G, Y.MGR['p'], Y.MAGO['p'], Y.SHIP)) < 150: continue
            ang = float(np.degrees(np.arctan2(*(G - p)[::-1])) + rng.uniform(-50, 50))
            el = dict(wind=[dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), size=(float(rng.choice([200, 240, 280])), 110.0), ang=round(ang, 2))])
        lay = Y.main2(-1)
        for key, v in el.items(): lay[key] = list(lay.get(key, [])) + v
        k += 1
        w = wins(lay)
        if not any(w.values()):
            d = float(np.hypot(*(p - G)))
            print('OK d %.0f' % d, json.dumps(el), flush=True)
    print('tried', k)


if __name__ == '__main__':
    search(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]))
