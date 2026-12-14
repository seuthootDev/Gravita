# T132a Stage 91 배치(탐색용, 씬 값과 같게 유지)
SHIP = (110.0, 388.0); V0 = (148.9, 13.8)
FIRE = (686.0, 281.7); ICE = (716.7, 468.7)
REFL = dict(p=(929.4, 291.6), ang=2.965, len=102.0)
RAIL = [(1040, 410), (1120, 500), (976.3, 509.5), (1034.3, 564.6)]
BIG = dict(p=(1231.9, 475.9), cls=2)
G = (1350.0, 234.0)
STAR = (1374.0, 584.0)
FUEL = 1.2
PULSAR = dict(p=(452.3, 679.3), on=1.26, off=1.13, phase=0.0)
def lay(big_item=None, refl=True, rail=True, G=None, extra=(), pulsar=PULSAR, pul_item=None, fire_item=None, ice_item=None, **kw):
    l = dict(ship=SHIP, v0=V0, wb=(0, 0, 1440, 756), fuel=FUEL,
             planets=[dict(p=FIRE, cls=1, ab='fire', item=fire_item), dict(p=ICE, cls=0, ab='ice', item=ice_item)] + [dict(BIG, item=big_item)] + [dict(e) for e in extra])
    if refl: l['refl'] = [dict(REFL)]
    if rail: l['rail'] = [dict(pts=RAIL)]
    if G: l['G'] = G
    if pulsar: l['pulsar'] = [dict(pulsar, item=pul_item)]
    l.update(kw)
    return l
