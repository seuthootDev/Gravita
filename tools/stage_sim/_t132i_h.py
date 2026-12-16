import json, sys
l = dict(ship=(90.0, 378.0), v0=(200.0, 0.0), wb=(0, 0, 1600, 756), fuel=0.6, margin=160.0, vmax=600.0,
         geo=[dict(p=(320.0, 378.0), r=80.0, flip=1.5, phase=0.0)],
         planets=[dict(p=(640.0, 110.0), cls=0, ab='ice'), dict(p=(620.0, 660.0), cls=0, ab='fire'),
                  dict(p=(900.0, 720.0), cls=1, ab='sprite', fan=-100.0), dict(p=(880.0, 378.0), cls=0, ab='frb', phase=0.0),
                  dict(p=(1250.0, 378.0), cls=2)],
         turret=[dict(kind='tanker', p=(900.0, 30.0), aim=150.0, reach=300.0, period=300, phase=0.0)],
         G=(1530.0, 378.0))
for a in sys.argv[1:]:
    k, v = a.split('='); exec(f"l{k} = {v}")
json.dump(l, open('../../_tmp/t132i/m.json', 'w'))
