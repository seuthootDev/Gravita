import json, sys, time, numpy as np, t132h_ps as P, t132h_lay as Y
C = [json.loads(l.split(' ', 3)[3])['refl'][0] for l in open(sys.argv[1]) if l.startswith('OK')]
t0 = time.time(); orig = P.items
for r in C:
    Y.REFL = r; lay = Y.main2(1); its = orig(lay)
    its = sorted(its, key=lambda i: {'shield': 0, 'p0_gravity_down': 1}.get(i[0], 2))
    bad = None
    for it in its:
        P.items = lambda _l, it=it: [it]
        if P.wins(lay, Ls=range(0, 300, 10), As=range(0, 301, 4), Nst=1, maxf=1600, stop=True)[it[0]]: bad = it[0]; break
    P.items = orig
    print(json.dumps(r), 'BAD ' + bad if bad else 'OK', '%.0fs' % (time.time()-t0), flush=True)
    if not bad: break
