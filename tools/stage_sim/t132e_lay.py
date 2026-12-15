# T132e Stage 95 배치(탐색용, 씬 값과 같게 유지). 1728×756, 퍼즐(왼쪽) + 피날레(오른쪽).
import numpy as np
P = dict(
    SHIP=(110.0, 330.0), V0=(150.0, 0.0),
    MGR=dict(p=(330.0, 510.0), cls=0, ab='magnetar', spin=1, phase=0.0),   # [1] 마그네타 S
    PM=dict(p=(640.0, 340.0), cls=1),                                       # [2] 행성 M (렌즈를 덮음)
    CH=(880.0, 352.0),                                                      # [3] 충전 정거장
    FIRE=dict(p=(1090.0, 290.0), cls=1, ab='fire'),                          # [3] 화염 행성 M
    REFL=dict(p=(1150.0, 420.0), ang=0.3, len=110.0),                       # [4] 반사판
    FINP=(1420.0, 400.0), FINR=60.0,
    JETS=[], FREFL=[],
    G=(1640.0, 380.0), STAR=None, FUEL=0.6, VMAX=600.0,
)
WB = (0, 0, 1728, 756)


def lay(p=None, mgr=True, pm=True, ch=True, fire=True, refl=True, fin=True, finale=True, G='d', items=None, **kw):
    p = dict(P, **(p or {})); items = items or {}
    pl = []
    if mgr: pl.append(dict(p['MGR'], item=items.get('mgr')))
    if pm: pl.append(dict(p['PM'], item=items.get('pm')))
    if fire: pl.append(dict(p['FIRE'], item=items.get('fire')))
    l = dict(ship=p['SHIP'], v0=p['V0'], wb=WB, fuel=p['FUEL'], vmax=p['VMAX'], planets=pl)
    rf = []
    if refl: rf.append(dict(p['REFL']))
    if finale:
        l['planets'] = pl + [dict(j) for j in p['JETS']]
        rf += [dict(r) for r in p['FREFL']]
    if rf: l['refl'] = rf
    if ch: l['charger'] = [p['CH']]
    if fin: l['fin'] = dict(p=p['FINP'], r=p['FINR'], vmax=900.0)
    l['G'] = p['G'] if G == 'd' else G
    if p['STAR']: l['star'] = p['STAR']
    l.update(kw); return l
