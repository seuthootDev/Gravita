# T132c Stage 93 배치(탐색용, 씬 값과 같게 유지)
import numpy as np
SHIP = (300.0, 205.0); V0 = (80.0, 0.0)
SPR = dict(p=(300.0, 420.0), cls=1, ab='sprite', fan=-90.0)     # 붉은 요정 M(부채꼴 위)
SUN = dict(p=(820.0, 380.0), period=3.0, on=1.2, phase=0.0)
E = (700.0, 90.0); X = (1410.0, 650.0)                       # 웜홀 입구 → 출구
PM = dict(p=(1272.0, 517.0), cls=1)
G = (1358.0, 145.0)
WB = (0, 0, 1440, 756); FUEL = 0.6; VMAX = 600.0
TANKER = None; SEAL = None
def lay(sun=None, spr=None, pm=None, worm=True, G=G, tanker='d', seal='d', fuel=None, star=None, **kw):
    tk = TANKER if tanker == 'd' else tanker; sl = SEAL if seal == 'd' else seal
    l = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL if fuel is None else fuel, vmax=VMAX,
             sun=[dict(sun or SUN)], planets=[dict(spr or SPR)] + ([dict(pm or PM)] if pm is not False else []),
             turret=[dict(t) for t in (tk, sl) if t])
    if worm: l['worm'] = [dict(p=E, partner=1, off=(0.0, 0.0)), dict(p=X, partner=0, off=(0.0, 0.0))]
    if G: l['G'] = G
    if star: l['star'] = star
    l['margin'] = kw.pop('margin', 0.0); l.update(kw); return l
