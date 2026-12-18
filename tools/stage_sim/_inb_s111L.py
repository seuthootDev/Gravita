import json, sys, numpy as np, sim36, _inb_s111 as M
cs = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0   # 혜성 위상 이동(초)
l = M.lay()
for c in l['comet']: c['phase'] = round((c['phase'] + cs) % c['period'], 4)
l0 = json.load(open('t142a_final.json'))
def scan(l, rel):
    out = []
    for L in range(0, 480, 2):
        q = sim36.run(l, [L+rel[0]], [L+rel[1]], A2=[L+rel[2]], B2=[L+rel[3]], L=L, maxf=L+1300)
        out.append('#' if q['res'][0] == 1 else '.')
    return ''.join(out)
for nm, rel in [('base', (8,36,212,233)), ('star', (0,30,168,174))]:
    print(nm, 'old', scan(l0, rel)); print(nm, 'new', scan(l, rel))
