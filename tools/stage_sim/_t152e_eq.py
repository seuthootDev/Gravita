import numpy as np, t152e_fast as F
l = dict(ship=(100., 400.), v0=(200., 0.), wb=(0, 0, 1600, 756), fuel=.5, margin=160., vmax=450., planets=[dict(p=(520., 300.), cls=2), dict(p=(900., 560.), cls=1, ab='blue', strong=True, dir=-60.)],
         turret=[dict(kind='laser', p=(300., 250.), aim=90., reach=300., period=240, phase=0.3, strong=True), dict(kind='gun', p=(520., 140.), aim=90., reach=100., period=360, phase=0., target=0, up=False, strong=True),
                 dict(kind='freeze', p=(600., 420.), aim=180., reach=400., period=240, phase=1.0, strong=True)], smbh=[dict(p=(1150., 300.), phase=30.)])
print(F.test(l, [0, 10, 20, 30, 15]))
