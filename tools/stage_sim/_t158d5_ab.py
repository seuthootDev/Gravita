import sys, json, copy, numpy as np, t158d_g as g, t158d_g3 as g3
l = copy.deepcopy(json.load(open('t158d_nm41.json'))[int(sys.argv[1])]); l['L3']['planets'] = []
b = json.load(open('t158d_l2_5.json'))[0]
print('l2_5[0] same base?', all(b[k] == l[k] for k in ('ship','planets','turret','smbh','sun','HA','HB')), b.get('EA') == l['EA'])
print('l2_5 base', g3.recheck12(b))
a = copy.deepcopy(l); a.pop('G', None); a['L3'] = {}; print('noG noL3', g3.recheck12(a))
a = copy.deepcopy(l); a['L3'] = {}; print('G only', g3.recheck12(a))
a = copy.deepcopy(l); a.pop('G', None); print('worm only', g3.recheck12(a))
