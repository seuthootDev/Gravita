import json, sys, numpy as np, sim33
from t132a_h import lay, probe
kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
for lab, f in (('base', None), ('fireoff', 0), ('iceoff', 1), ('both', 'all')):
    l = lay(**kw)
    if f == 'all':
        for p in l['planets']: p['item'] = 'ability_off'
    elif f is not None: l['planets'][f]['item'] = 'ability_off'
    o = probe(l)
    print(lab)
    for a in (0, 30, 60, 84):
        row = [x for x in o if x[0] == a]
        print('%3d' % a, ' '.join(('%4s' % x[6]) if x[6] is not None else ' %s%s' % ({2: 'P', 4: 'O', 8: 'H', 0: 'T', 3: 'M'}.get(x[2], '?'), 'x' if x[3] == 0 else 's') for x in row))
