# T127b 틀린 요소 자리: 자기장 행성(k=0) / 반사판(k=1). 모든 아이템 설정에서 본 맵 2 WIN 0인 자리.
import sys, numpy as np, sim32, t127b_lay as Y
As = np.arange(0, 201, 6); Ns = np.arange(1, 55, 2)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()


def items82(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay.get('planets', [])):
        if p['p'][0] > 1152: continue
        its = ('gravity_up', 'gravity_down', 'gravity_off') + (('ability_off',) if p.get('ab') else ())
        for it in its:
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    for it in ('gravity_up', 'gravity_down', 'gravity_off'):
        s.append(('bh_' + it, lambda l, it=it: dict(l, bh_item=[it]), {}))
        s.append(('pu_' + it, lambda l, it=it: dict(l, pulsar=[dict(p, item=it) for p in l['pulsar']]), {}))
    return s


def allzero(lay, Ls=(0,)):
    for nm, fn, kw in items82(lay):
        l = fn(lay) if fn else lay
        for L in Ls:
            o = sim32.run(l, L+AA, L+AA+NN, L=L, maxf=1200, **kw)
            if (o['res'] == 1).any(): return nm
    return None


if __name__ == '__main__':
    k = int(sys.argv[1]); rng = np.random.default_rng(int(sys.argv[2]))
    avoid = [(Y.G, 130), (Y.PMO, 120), (Y.BH, 100), (Y.SHIP, 150), (Y.OH, 90), (Y.PU[0]['p'], 80)]
    for it in range(int(sys.argv[3])):
        p = (float(rng.uniform(250, 1090)), float(rng.uniform(70, 590)))
        if any(np.hypot(p[0]-a[0], p[1]-a[1]) < r for a, r in avoid): continue
        lay = Y.main2(-1 if False else 2)   # 답 배치에서 행성 M을 뺀 것 + 요소
        lay['planets'] = [q for q in lay['planets'] if tuple(q['p']) != Y.PMO]
        if k == 0:
            el = dict(Y.MAG, p=p, spin=int(rng.choice([-1, 1]))); lay['planets'] = lay['planets'] + [el]; desc = 'spin %d' % el['spin']
        else:
            ang = float(rng.uniform(-np.pi/2, np.pi/2)); lay['refl'] = [dict(Y.REFL, p=p, ang=ang)]; desc = 'ang %.4f' % ang
        r = allzero(lay)
        print('ZERO' if r is None else 'fail:' + r, np.round(p, 1).tolist(), desc, flush=True)
