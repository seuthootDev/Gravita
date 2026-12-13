# T128b: m2s 후보 배치마다 좋은 칸(정적 ×1.5 띠) 중 건 켬 방치·톡(N ≤ 3)이 어느 L에서도 못 이기는 칸을 정확히 찾는다.
# 사용: python t128bsurv.py <HIT 파일>  (WID env)
import sys, json, os, numpy as np, sim33, t128b
from t128b import *
src = open('t128b.py', encoding='utf-8').read(); a = src.index('def score_s'); b = src.index('def m2s')
f = src[a:b].replace(" & (~idle_g)", "").replace("    order = np.argsort(-sc, axis=None)[:12]", "    order = np.argsort(-sc, axis=None)[:int(os.environ.get('TOPN', 60))]")
f = f.replace("        if ok: return int(sc[i]), g, float(wid[i])", "        if ok: print('  ok cell', g, int(sc[i]), 'wid %.1f' % wid[i], flush=True); keep.append((int(sc[i]), g))")
f = f.replace("    for flat in order:", "    keep = []\n    for flat in order:").replace("    return 0, (0.0, 0.0), 0.0", "    return keep")
exec(compile(f, 'x', 'exec'), globals())
for li, l in enumerate(open(sys.argv[1])):
    if not l.startswith('HIT'): continue
    d = json.loads(l[l.index('{'):]); print('==', li, l[:20], flush=True)
    for s, g in score_s(d['lay'], d['el'])[:3]:
        print('HIT', s, 'surv', json.dumps(dict(lay=d['lay'], el=d['el'], G=g)), flush=True)
