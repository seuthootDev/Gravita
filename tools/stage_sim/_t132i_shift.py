# 배치 전체를 dy만큼 옮김: python _t132i_shift.py in out dy
import sys, json
l = json.load(open(sys.argv[1])); dy = float(sys.argv[3]); f = lambda p: [p[0], p[1] + dy]
l['ship'] = f(l['ship']); l['G'] = f(l['G'])
for o in l['geo'] + l['planets'] + l['turret']: o['p'] = f(o['p'])
if l.get('star'): l['star'] = f(l['star'])
json.dump(l, open(sys.argv[2], 'w'))
