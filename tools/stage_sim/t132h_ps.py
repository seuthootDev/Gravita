# T132h 틀린 요소 자리(본 맵 2): ● 오렌지 행성 L · ▲ 오렌지 반사판. 격자(L × A × N, 연료 ×1.5) × 아이템 전부 WIN 0.
# 사용: python t132h_ps.py pl|refl <cfg.json> <seed> <초>
import sys, time, json, math, numpy as np, sim33, t132h_lay as Y, t132h_s as S
PER = 300

def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay.get('planets', [])):
        its = ('gravity_up', 'gravity_down', 'gravity_off') + (('ability_off',) if p.get('ab') else ())
        for it in its:
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    for i, t in enumerate(lay.get('turret', [])):
        def fn(l, i=i):
            ts = [dict(q) for q in l['turret']]; ts[i]['item'] = 'ability_off'; return dict(l, turret=ts)
        s.append(('t%d_off' % i, fn, {}))
    for i, t in enumerate(lay.get('pulsar', [])):
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['pulsar']]; ps[i]['item'] = it; return dict(l, pulsar=ps)
            s.append(('pu%d_%s' % (i, it), fn, {}))
    if lay.get('refl'):
        s.append(('refl_off', lambda l: dict(l, refl=[dict(r, item='ability_off') for r in l['refl']]), {}))
    return s

def wins(lay, Ls=range(0, PER, 15), As=range(0, 151, 6), Nst=2, maxf=1300, stop=True):
    Nmax = int(round(lay['fuel']*90))
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay; c = 0
        for L in Ls:
            o = sim33.run(l, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=int(L), maxf=int(L)+maxf, **kw)
            c += int((o['res'] == 1).sum())
            if stop and c: break
        out[nm] = c
        if stop and c: break
    return out

def el_lay(el):
    lay = Y.main2(-1)
    for key, v in el.items(): lay[key] = list(lay.get(key, [])) + v
    return lay

if __name__ == '__main__':
    kind, cf, seed, secs = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
    if cf != '-': S.setup(json.load(open(cf)))
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0; G = np.array(Y.G)
    while time.time() - t0 < secs:
        p = G + rng.uniform(-330, 330, 2)
        if not (90 < p[0] < 1060 and 90 < p[1] < 560): continue
        avoid = [Y.G, Y.MGR['p'], Y.MAGO['p'], Y.SHIP, Y.OH, Y.PL['p'], Y.GUN['p'], Y.LASER['p'], Y.PULSAR['p']]
        if min(np.hypot(*(p - np.array(q))) for q in avoid) < (170 if kind == 'pl' else 120): continue
        if kind == 'refl' and (np.hypot(*(p - np.array(Y.PLO['p']))) < 125 or np.hypot(*(p - np.array(Y.STAR))) < 75): continue
        if kind == 'pl': el = dict(planets=[dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), cls=2)])
        else: el = dict(refl=[dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), ang=round(float(rng.uniform(-math.pi, math.pi)), 3), len=120.0)])
        k += 1; w = wins(el_lay(el))
        if not any(w.values()):
            print('OK d %.0f' % float(np.hypot(*(p - G))), json.dumps(el), flush=True)
    print('tried', k)
