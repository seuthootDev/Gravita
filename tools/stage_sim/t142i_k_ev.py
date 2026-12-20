# T142i 3판 평가: python t142i_k_ev.py <file.json> [i ...] — t142i_g.evals + 아이템 방치(L 1f) + 1f 띠
import sys, os, json, numpy as np
os.environ.setdefault('AMAX', '200')
import t142i_k as k, t142i_g as g, sim37
from t142i_g import variant, PER
def idle_items(l):
    out = {}
    for it in ('ability_off', 'gravity_down', 'gravity_off'):
        for kind in ('smbh', 'geo', 'storm', 'planets', 'clouds'):
            for j in range(len(l.get(kind, []))):
                q = json.loads(json.dumps(l)); q[kind][j]['item'] = it
                w = sum(sim37.run(q, [999999], [999999], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in range(0, PER))
                if w: out[f'{kind}{j}:{it}'] = int(w)
    return out
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); idx = [int(x) for x in sys.argv[2:]] or range(len(d))
    for i in idx:
        l = d[i]; g0 = l['g0']; os.environ['GMIN0'] = str(max(0, g0 - 80)); os.environ['GMAX'] = str(g0 + 80)
        s = g.evals(l, (12, 10, 2, 20, 3)); ref = l['ref']
        q = sim37.run(l, [ref[0] + ref[1]], [ref[0] + ref[1] + ref[2]], A2=[ref[3]], B2=[ref[3] + ref[4]], L=ref[0], maxf=ref[0] + 1500)
        print(i, ref, l['band'], 'used', round(float(q['used'][0]), 2), 'fr', int(q['fr'][0]) - ref[0], s, flush=True)
        if os.environ.get('ITEMS'): print('  items', idle_items(l), flush=True)
