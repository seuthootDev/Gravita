# T66 끔·아이템 검사(step 4): 레일 끔·소행성 없앰·행성 중력 아이템·우주선 아이템. python t66k.py
import numpy as np
from t66c import LAY
from t66m import measure
from t40 import runs, longest
def show(name, lay, **kw):
    m = measure(lay, 0, 200, 4, maxf=700, **kw); W = m['W']
    print(name, 'WIN', int(W.sum()), 'anyWIN L', runs(m['Ls'], W.any(1)), 'good', longest(m['Ls'], m['gl']), 'hold', runs(m['Ls'], W[:, -1]), 'idle', int(W[:, 0].sum()), flush=True)
show('rail off', LAY, rail_on=False)
show('no asteroids', dict(LAY, ast=[]))
for it in ('gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert'):
    show(it, dict(LAY, planets=[dict(LAY['planets'][0], item=it)]))
show('shield', LAY, ship_items=('shield',))
show('fuel_boost', LAY, ship_items=('fuel_boost',))
