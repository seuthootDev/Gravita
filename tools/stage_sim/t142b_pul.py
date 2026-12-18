# T142b 펄서 자리 훑기: 펄서가 출발 창을 좁히게(끄면 넓어짐 = 지름길). python t142b_pul.py <json> x0 x1 y0 y1 step [phase]
import sys, os, json, copy, numpy as np, t142b_g as S
os.environ['NEEDBO'] = '1'
l = json.load(open(sys.argv[1])); x0, x1, y0, y1, stp = map(float, sys.argv[2:7]); ST = (6, 12, 4, 24, 4)
def ev(q):
    ax, o = S.lattice(q, ST); W = o['res'] == 1; g = S.goodmask(o, W) & ~W[..., :1] & ~W[:, :, :1]
    return round(float(g.any(axis=(1, 2, 3, 4)).mean()), 3), int(g.sum())
q0 = S.variant(l, 'pu_off'); print('pu_off', ev(q0), flush=True)
res = []
for x in np.arange(x0, x1, stp):
    for y in np.arange(y0, y1, stp):
        p = np.array([x, y])
        if np.hypot(*(p - np.array(l['ship']))) < 90 or not S.far(dict(l, pulsar=[]), p, 90): continue
        q = copy.deepcopy(l); q['pulsar'][0]['p'] = (float(x), float(y))
        if len(sys.argv) > 7: q['pulsar'][0]['phase'] = float(sys.argv[7])
        Lw, G = ev(q); res.append((Lw, G, float(x), float(y)))
        print(Lw, G, int(x), int(y), flush=True)
