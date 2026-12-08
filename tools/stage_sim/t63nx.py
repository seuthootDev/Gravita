# T63(나) Stage 35 정밀 표: 34 배치 + 고정 폭풍 + 웜홀(입구 = 스침 뒤 모이는 곳, 출구 = 오른쪽 위) + Goal.
# 엔진식 판정(res == 1), 웜홀 lag 0·1 둘 다 WIN만 센다. env T63X="ex,ey:xx,xy:gx,gy:sx,sy[:starx,stary]"
# python t63nx.py tab B1,..   |  off B1  |  info B1,A2,LEN ...  |  star sx,sy B1
import os, sys, json, numpy as np, sim14 as S
from t63n_fan import BASE
P = [tuple(map(int, p.split(','))) for p in os.environ.get('T63X', '708,160:1088,96:1104,48:844,168').split(':')]
E, XO, G, ST = P[:4]; STAR = P[4] if len(P) > 4 else None
A2S = list(range(80, 320, 2)); LENS = list(range(1, 32)) + [999]


def lay(star=None, **items):
    l = json.loads(json.dumps(BASE)); l['G'] = G; l['star'] = star
    l['storm'] = [dict(p=ST, r=40.0)]
    l['worm'] = [dict(p=E, partner=1, off=(0, 0)), dict(p=XO, partner=0, off=(0, 0))]
    if 'sun' in items: l['sun'][0]['item'] = items['sun']
    if 'sprite' in items: l['planets'][0]['item'] = items['sprite']
    return l


def table(l, b1, a2s=A2S, maxf=1200, **kw):
    A2 = np.array([a for a in a2s for _ in LENS]); Ln = np.array([n for _ in a2s for n in LENS]); n = len(A2)
    o0 = S.run(l, np.zeros(n, int), np.full(n, b1), A2=A2, B2=A2 + Ln, maxf=maxf, lag=0, **kw)
    o1 = S.run(l, np.zeros(n, int), np.full(n, b1), A2=A2, B2=A2 + Ln, maxf=maxf, lag=1, **kw)
    W = (o0['res'] == 1) & (o1['res'] == 1)
    return A2, Ln, o0, W, W & o0['got'] & o1['got']


def runs(v):
    out = []; s = None
    for i, x in enumerate(v):
        if x and s is None: s = i
        if not x and s is not None: out.append((s, i - 1)); s = None
    if s is not None: out.append((s, len(v) - 1))
    return out


def report(A2, Ln, o, W, tag='WIN', need=3):
    a2u = np.unique(A2); good = np.array([W[(A2 == a) & (Ln != 999)].sum() >= need for a in a2u])
    rr = [(int(a2u[s]), int(a2u[e])) for s, e in runs(good)]
    print(f'  {tag} {int(W.sum())} hold {int((W & (Ln == 999)).sum())} good A2 runs {rr}')
    return rr


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'tab':
        for b1 in map(int, sys.argv[2].split(',')):
            A2, Ln, o, W, Ws = table(lay(STAR), b1); print('B1', b1, 'codes', dict(zip(*[v.tolist() for v in np.unique(o['res'], return_counts=True)])))
            rr = report(A2, Ln, o, W)
            for a in np.unique(A2)[::8]:
                m = A2 == a
                if W[m].any(): print('   A2', int(a), 'lens', [int(x) for x in Ln[m & W]], 'fail', sorted(set(o['res'][m & ~W].tolist())))
            if STAR: report(A2, Ln, o, Ws, 'STAR', need=1)
            u = o['used'][W & (Ln != 999)]; print('  used pct', np.percentile(u, [10, 50, 90]).round(2) if len(u) else '-', 'low<0.7', float((u < 0.7).mean()) if len(u) else '-')
    if mode == 'off':
        b1 = int(sys.argv[2])
        for nm, l, kw in (('base', lay(), {}), ('worm off', lay(), dict(worm_on=False)), ('ability off', lay(), dict(ability_on=False)),
                          ('sun off', lay(sun='gravity_off'), {}), ('grav off', lay(), dict(grav=False)),
                          ('storm off', dict(lay(), storm=[]), {}),
                          ('sun down', lay(sun='gravity_down'), {}), ('sun up', lay(sun='gravity_up'), {}), ('sun inv', lay(sun='gravity_invert'), {}),
                          ('spr down', lay(sprite='gravity_down'), {}), ('spr up', lay(sprite='gravity_up'), {}), ('spr off', lay(sprite='gravity_off'), {}),
                          ('spr inv', lay(sprite='gravity_invert'), {}), ('fuel_boost', lay(), dict(ship_items=('fuel_boost',))), ('shield', lay(), dict(ship_items=('shield',)))):
            A2, Ln, o, W, _ = table(l, b1, **kw); print(nm, end=''); report(A2, Ln, o, W)
        o = S.run(lay(), [0], [0], maxf=2400); print('idle', int(o['res'][0]), int(o['fr'][0]))
    if mode == 'info':
        for a in sys.argv[2:]:
            b1, a2, ln = map(int, a.split(','))
            for lag in (0, 1):
                o = S.run(lay(STAR), [0], [b1], A2=np.array([a2]), B2=np.array([a2 + ln]), maxf=2400, lag=lag)
                print(a, 'lag', lag, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'heat', round(float(o['peak_heat'][0]), 2),
                      'got', bool(o['got'][0]), 'warped', int(o['warped'][0]), 'peak', round(float(o['peak'][0])))
