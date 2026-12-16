# T132f Stage 96 배치(손 설계, 씬 값과 같게 유지)
SHIP = (100.0, 260.0); V0 = (220.0, 0.0); FUEL = 1.2
FRZ = dict(kind='freeze', p=(700.0, 260.0), aim=180.0, reach=400.0, period=120, phase=0.0)
LAS = dict(kind='laser', p=(380.0, 60.0), aim=90.0, reach=260.0, period=240, phase=0.0)
M = dict(p=(640.0, 485.0), cls=1)
GUN = dict(kind="gun", p=(770.0, 595.0), aim=-139.8, reach=115.0, period=240, phase=0.0, up=True, target=0)
MAG = dict(p=(1150.0, 380.0), cls=1, ab='mag', spin=1)
TGF = dict(p=(1350.0, 250.0), cls=0, ab='tgf', phase=0.0)
G = (1480.0, 600.0)
def lay(m=M, mag=MAG, tgf=TGF, frz=FRZ, las=LAS, gun=GUN, G=G, **kw):
    l = dict(ship=SHIP, v0=V0, wb=(0, 0, 1600, 756), fuel=FUEL, margin=160.0,
             planets=[dict(m), dict(mag) if mag else dict(p=(5000.0, 5000.0), cls=0), dict(tgf) if tgf else dict(p=(5000.0, 5200.0), cls=0)],
             turret=[dict(t) for t in (frz, las, gun) if t])
    if G: l['G'] = G
    l.update(kw); return l
