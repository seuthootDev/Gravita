# T137d 틀린 요소 자리(본 맵 2, sim34): ● 오렌지 행성 S · ▲ 오렌지 웜홀(입구·출구). 격자(L × A × N, 연료 ×1.5까지) × 아이템 전부 WIN 0.
# 사용: python t137d_wr.py pl|worm <seed> <초>  /  python t137d_wr.py chk  (지금 배치의 ●·▲ 전체 검사, stop 없음)
import sys, time, json, math, numpy as np, sim34, t137d_lay as Y

def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay.get('planets', [])):
        for it in ('gravity_up', 'gravity_down', 'gravity_off') + (('ability_off',) if p.get('ab') else ()):
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    for i, t in enumerate(lay.get('turret', [])):
        def fn(l, i=i):
            ts = [dict(q) for q in l['turret']]; ts[i]['item'] = 'ability_off'; return dict(l, turret=ts)
        s.append(('t%d_off' % i, fn, {}))
    return s

def wins(lay, Ls=range(0, 240, 16), As=range(0, 151, 6), Nst=2, maxf=1300, stop=True):
    Nmax = int(round(lay['fuel']*90))
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay; c = 0
        for L in Ls:
            o = sim34.run(l, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=int(L), maxf=int(L)+maxf, **kw)
            c += int((o['res'] == 1).sum())
            if stop and c: break
        out[nm] = c
        if stop and c: break
    return out

AV = lambda: [Y.G, Y.SHIP, Y.LAVA['p'], Y.LN2['p'], Y.J1['p'], Y.J2['p'], Y.J3['p'], Y.J4['p'], Y.FREEZE['p'], Y.REFL['p']]
if __name__ == '__main__':
    kind = sys.argv[1]
    if kind == 'chk':
        for k in (0, 1):
            t0 = time.time(); r = wins(Y.main2(k), Ls=range(0, 240, 12), As=range(0, 201, 6), Nst=1, stop=False)
            print('WRONG%d' % k, 'sum', sum(r.values()), {a: b for a, b in r.items() if b}, '%.0fs' % (time.time()-t0), flush=True)
        sys.exit()
    seed, secs = int(sys.argv[2]), float(sys.argv[3]); rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    S = np.array(Y.SHIP); u = np.array(Y.V0)/np.hypot(*Y.V0)
    while time.time() - t0 < secs:
        if kind == 'pl':
            p = np.array(Y.REFL['p']) + rng.uniform(-330, 330, 2)
            if not (80 < p[0] < 1360 and 80 < p[1] < 676): continue
            if min(np.hypot(*(p - np.array(q))) for q in AV()) < 150: continue
            Y.PLS = dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), cls=0); kk = 0; desc = Y.PLS
        else:
            a = S + u*rng.uniform(140, 420); b = np.array([rng.uniform(80, 1360), rng.uniform(80, 676)])
            if min(np.hypot(*(a - np.array(q))) for q in AV()) < 90 or min(np.hypot(*(b - np.array(q))) for q in AV()) < 110: continue
            if np.hypot(*(a - b)) < 300: continue
            Y.WORM = [(round(float(a[0]), 1), round(float(a[1]), 1)), (round(float(b[0]), 1), round(float(b[1]), 1))]; kk = 1; desc = Y.WORM
        k += 1; w = wins(Y.main2(kk))
        if not any(w.values()): print('OK', json.dumps(desc), flush=True)
    print('tried', k)
