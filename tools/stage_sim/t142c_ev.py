# T142c 배치 하나 평가: evals + robust_best + 성운 놓기. python t142c_ev.py <json>[:i] [out.json]
import sys, os, json, numpy as np, t142c_g as S
fn, _, ix = sys.argv[1].partition(':'); l = json.load(open(fn))
if ix: l = l[int(ix)][1]
l.pop('amax', None); l['clouds'] = []
os.environ.setdefault('DMIN', '4'); s = S.evals(l); print(s, flush=True)
rb = S.robust_best(l, int(os.environ.get('RK', 60))); print(rb, flush=True)
if rb:
    nb = S.place_nebula(l, np.array(rb['cell']), tries=8000); print('neb', nb)
    if nb and len(sys.argv) > 2: l['clouds'] = [nb]; json.dump(l, open(sys.argv[2], 'w'))
