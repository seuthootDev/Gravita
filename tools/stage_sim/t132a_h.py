import sys, json, numpy as np, sim33
def lay(sy=392, vx=180, vy=0.0, fire=(640, 270), ice=(640, 470), fc=1, ic=0, fuel=1.2):
    return dict(ship=(110.0, sy), v0=(vx, vy), wb=(0, 0, 1440, 756), fuel=fuel,
                planets=[dict(p=fire, cls=fc, ab='fire'), dict(p=ice, cls=ic, ab='ice')])
def probe(l, X=950, abil=True):
    A = np.arange(0, 100, 2); N = np.arange(2, 74, 4)
    PA = np.repeat(A, len(N)); PN = np.tile(N, len(A))
    r = sim33.run(l, PA, PA + PN, maxf=700, trace=True, ability_on=abil)
    T = len(r['tr']); X_ = np.array([r['tr'][t][0] for t in range(T)]); Y_ = np.array([r['tr'][t][1] for t in range(T)])
    out = []
    for e in range(len(PA)):
        k = np.argmax(X_[:, e] >= X)
        ok = X_[k, e] >= X
        out.append((PA[e], PN[e], r['res'][e], r['steam_f'][e], r['frost_f'][e], round(r['peak_heat'][e], 2), round(Y_[k, e]) if ok else None))
    return out
if __name__ == '__main__':
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    l = lay(**kw)
    i = sim33.run(l, [0], [0], maxf=700, trace=True)
    print('idle', i['res'], i['fr'], 'steam', i['steam_f'], 'frost', i['frost_f'], 'heat', i['peak_heat'])
    for t in range(0, min(len(i['tr']), 300), 10): print(' ', t, round(i['tr'][t][0][0]), round(i['tr'][t][1][0]))
    o = probe(l)
    for a in range(0, 100, 6):
        row = [x for x in o if x[0] == a]
        print('%3d' % a, ' '.join(('%4s' % x[6]) if x[6] is not None else ' %s%s' % ({2: 'P', 4: 'O', 8: 'H', 0: 'T'}.get(x[2], '?'), 'x' if x[3] == 0 else 's') for x in row))
