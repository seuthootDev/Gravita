import json, time, numpy as np, t132h_ps as P, t132h_lay as Y
C = [json.loads(l.split(' ', 3)[3])['refl'][0] for l in open('t132h_refl.txt') if l.startswith('OK')]
C.sort(key=lambda r: np.hypot(r['p'][0]-Y.G[0], r['p'][1]-Y.G[1]))
t0 = time.time()
for r in C[:14]:
    Y.REFL = r; lay = Y.main2(1)
    # 마그네타 약화를 먼저(걸린 설정)
    its = P.items(lay); its = [i for i in its if i[0] == 'p0_gravity_down'] + [i for i in its if i[0] != 'p0_gravity_down']
    bad = None
    for nm, fn, kw in its:
        l = fn(lay) if fn else lay
        w = P.wins.__wrapped__(l) if hasattr(P.wins, '__wrapped__') else None
        P_items = P.items; P.items = lambda _l, nm=nm, fn=fn, kw=kw: [(nm, fn, kw)]
        res = P.wins(lay, Ls=range(0, 300, 10), As=range(0, 301, 4), Nst=1, maxf=1600, stop=True); P.items = P_items
        if res[nm]: bad = nm; break
    print(r, 'BAD ' + bad if bad else 'OK', '%.0fs' % (time.time()-t0), flush=True)
