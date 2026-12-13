# T127c 틀린 요소 자리: 행성 S(k=0) / 반사판(k=2). 모든 아이템 설정(items83)에서 본 맵 2 WIN 0인 자리.
import sys, numpy as np, sim32, t127c_lay as Y
from t127cx import items83
As = np.arange(0, 301, 6); Ns = np.arange(1, 55, 2)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()


def allzero(lay):
    for nm, fn, kw in items83(lay):
        l = fn(lay) if fn else lay
        o = sim32.run(l, AA, AA+NN, L=0, maxf=1500, **kw)
        if (o['res'] == 1).any(): return nm
    return None


if __name__ == '__main__':
    k = int(sys.argv[1]); rng = np.random.default_rng(int(sys.argv[2]))
    avoid = [(Y.G, 130), (Y.PM, 120), (Y.SHIP, 150), (Y.OH, 80), (Y.WIND['p'], 170)] + [(q, 70) for q in Y.RAIL]
    for it in range(int(sys.argv[3])):
        p = (float(np.round(rng.uniform(250, 1090), 1)), float(np.round(rng.uniform(70, 590), 1)))
        if any(np.hypot(p[0]-a[0], p[1]-a[1]) < r for a, r in avoid): continue
        lay = Y.main2(-1)
        if k == 0:
            lay['planets'] = lay['planets'] + [dict(Y.PS, p=p)]; desc = ''
        else:
            ang = float(np.round(rng.uniform(-np.pi/2, np.pi/2), 4)); lay['refl'] = [dict(Y.REFL, p=p, ang=ang)]; desc = 'ang %.4f' % ang
        r = allzero(lay)
        print('ZERO' if r is None else 'fail:' + r, list(p), desc, flush=True)
