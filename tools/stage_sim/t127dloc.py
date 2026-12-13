# T127d 처음 배치(HIT 397)에서 오렌지 자기장 행성만 옮겨 C13(영역 겹침 금지) 맞추기. 사용: python t127dloc.py <seed> <초>
import sys, time, json, numpy as np
import t127d
from t127d import score
base = json.loads(open('../../_tmp/c397.txt').read().split(' ', 3)[3]) if False else None
line = open('../../_tmp/c397.txt').read(); d = json.loads(line[line.index('{'):])
lay0, el0 = d['lay'], d['el']
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); k = 0
while time.time() - t0 < float(sys.argv[2]):
    mcls = int(rng.choice([0, 1])); ocls = int(rng.choice([0, 1]))
    mg = np.array(lay0['planets'][0]['p']) + rng.uniform(-40, 40, 2)
    om = np.array(el0['p']) + rng.uniform(-90, 90, 2)
    if np.hypot(*(om-mg)) < (100+10*mcls) + (130+10*ocls) + 6: continue
    lay = dict(lay0, planets=[dict(lay0['planets'][0], p=(round(float(mg[0]), 1), round(float(mg[1]), 1)), cls=mcls)])
    el = dict(el0, p=(round(float(om[0]), 1), round(float(om[1]), 1)), cls=ocls)
    k += 1
    s, g, lc = score(lay, el)
    if s >= 30: print('HIT', s, 'lcov %.2f' % lc, json.dumps(dict(lay=lay, el=el, G=g)), flush=True)
print('tried', k)
