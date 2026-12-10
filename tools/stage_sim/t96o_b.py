# T96o 피날레 배치 짓기 + 평가. lay(cfg) → sim26 배치. 사용: python t96o_b.py <단계>
import sys, numpy as np, t96o as K
W, H = 2400, 756
def lay(c):
    l = K.old_lay(); l['wb'] = (0, 0, c.get('W', W), H); l['G'] = c.get('G', (-9999, -9999))
    l['worm'] = [dict(p=K.OLDG, partner=1, off=(0, 0), r=26.0), dict(p=c['X1'], partner=0, off=(0, 0))]
    l['rail'] = l['rail'] + [dict(pts=p) for p in c.get('rails', [])]
    l['planets'] = l['planets'] + [dict(p=p, cls=k) for p, k in c.get('pl', [])]
    l['charger'] = list(c.get('ch', []))
    l['fin'] = dict(p=K.OLDG, r=44.0, vmax=c.get('vmax', 410.0))
    return l
def states(l, C, maxf=3000):
    o = K.run(l, C, maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in o['tr']]); return o, tr
