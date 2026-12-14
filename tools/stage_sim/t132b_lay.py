# T132b Stage 92 배치(탐색용, 씬 값과 같게 유지)
SHIP = (100.0, 450.0); V0 = (150.0, 0.0)
GEO = dict(p=(501.8, 504.7), r=80.2, flip=1.09, phase=0.0)
BH = (766.4, 639.4)
BIG = dict(p=(1025.1, 423.8), cls=2)
G = (1300.0, 500.0)
STAR = None
FUEL = 1.2
LASER = dict(p=(40.0, 450.0), aim=0.0, reach=330.0, period=240, phase=0.0)
AST = [dict(p=(855.4, 239.1), v=(52.3, 8.7), period=6.26, phase=6.26*i/3) for i in range(3)]
def lay(geo=GEO, bh=BH, big=BIG, G=None, laser=LASER, ast=None, star=None, extra=(), bh_item=None, **kw):
    l = dict(ship=SHIP, v0=V0, wb=(0, 0, 1440, 756), fuel=FUEL,
             planets=([dict(big)] if big else []) + [dict(e) for e in extra])
    if geo: l['geo'] = [dict(geo)]
    if bh: l['bh'] = [bh]; l['bh_item'] = [bh_item]
    if G: l['G'] = G
    if laser: l['turret'] = [dict(laser, kind='laser')]
    a = AST if ast is None else ast
    if a: l['ast'] = [dict(x) for x in a]
    if star: l['star'] = star
    l['margin'] = kw.pop('margin', 160.0)
    l.update(kw)
    return l
