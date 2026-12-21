# T147e 피날레 2안 "번개 사다리": 은하수 길 문(드는 방향 하나로) → 마디 넷. 마디마다 모서리 뒤에 강화 블루 S(빔이 다음 마디 방향), 모서리 = 가속 반사판.
#  느린 상한이라 빔이 없으면 행성 중력을 못 벗어나 되떨어짐(빔이 하나라도 꺼지면 실패). 마디 방향이 위-오른쪽/아래-오른쪽으로 번갈아 = 번개 모양.
#  길 출구(0,0) 바로 앞이 첫 모서리(제트 넷 = 반사판 넷). python t147e_fin2.py <seed> <secs> → t147e_fin2_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147e_fast as F
sim = F._sim40e; GR = 44.0; NE = 21
JA = np.radians(np.linspace(-1.2, 1.2, NE))   # 드는 방향 흔들기(여유 확인용)
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def lay(b, G=None, **kw):
    pl = [dict(p=j['p'], cls=0, ab='blue', strong=True, dir=j['dir']) for j in b['js']]
    l = dict(ship=(0., 0.), v0=(1., 0.), wb=(-3000, -3000, 6000, 6000), fuel=.5, margin=0., vmax=float(b['v']), planets=pl, refl=copy.deepcopy(b['rf']))
    if G: l['G'] = G
    return l
def paths(b, T, G=None, l=None, J=JA):
    l = l or lay(b, G); a = math.radians(b['h0']) + J; l['v0'] = np.stack([b['v']*np.cos(a), b['v']*np.sin(a)], 1).ravel(); n = len(J)
    q = sim.run(l, np.full(n, 10**6), np.full(n, 10**6), maxf=T, trace=True); X = np.array([z[:4] for z in q['tr']])
    return q['res'], q['fr'], X, q['bounces']
def win(b, i=None, how=None, J=JA):
    l = lay(b, b['G'])
    if how == 'jet_off': l['planets'][i]['item'] = 'ability_off'; l['planets'][i]['ab'] = None
    if how == 'jet_weak': l['planets'][i]['item'] = 'ability_off'
    if how == 'refl_off': l['refl'].pop(i)
    if how == 'boost_off': [r.update(item='ability_off') for r in l['refl']]
    return float((paths(b, 1200, l=l, J=J)[0] == 1).mean())
def build(r):
    U = r.uniform; v = float(U(140, 215)); up = r.choice([-1, 1]); hs = [up*U(35, 75)*(1 if i % 2 == 0 else -1) + U(-12, 12) for i in range(5)]
    b = dict(v=round(v, 1), h0=round(hs[0], 1), js=[], rf=[]); t0 = 0
    res, fr, X, bo = paths(b, 200)
    for i in range(1, 5):
        best = None
        for _ in range(14):
            ln = U(40, 70) if i == 1 else U(150, 260); m = X[t0:, :2, NE//2]; dd = np.hypot(*(m - m[0]).T); ks = np.where(dd > ln)[0]
            if not len(ks): continue
            k = t0 + int(ks[0]); c = X[k, :2, NE//2]; hin = math.degrees(math.atan2(X[k, 3, NE//2], X[k, 2, NE//2])); hout = hs[i] + U(-8, 8)
            tn = (hout - hin + 180) % 360 - 180
            if not 60 < abs(tn) < 150: continue
            p = c - u(hout)*U(75, 120) + u(hout + 90)*U(-15, 15)
            if any(np.hypot(*(p - np.array(j['p']))) < 150 for j in b['js']): continue
            rc = c + u(hin)*9
            if np.hypot(*(rc - p)) < 62: continue
            b2 = dict(b, js=b['js'] + [dict(p=rd(p), dir=round(hout + U(-5, 5), 1))], rf=b['rf'] + [dict(p=rd(rc), ang=round(math.radians(hin + tn/2), 4), len=round(U(60, 90), 1), boost=False)])
            res, fr, X2, bo = paths(b2, k + 170)
            if (res != 0).any() or bo.min() != i or bo.max() != i: continue
            e = X2[k + 90]; h2 = np.degrees(np.unwrap(np.arctan2(e[3], e[2]))); s = e[:2].std(1).sum() + h2.std() + .1*abs((h2.mean() - hout + 180) % 360 - 180)
            if best is None or s < best[0]: best = (s, b2, X2, k)
        if best is None: return i
        _, b, X, t0 = best
    m = X[:, :2, NE//2]; dd = np.hypot(*(m[t0:] - m[t0]).T); ks = np.where((dd > 170) & (dd < 260))[0]
    if not len(ks): return 'g'
    b['G'] = rd(m[t0 + int(ks[len(ks)//2])])
    if min(np.hypot(*(np.array(b['G']) - np.array(j['p']))) for j in b['js']) < 100: return 'gj'
    b['fr'] = win(b)
    if b['fr'] < .95: return 'fr'
    b['jet_off'] = [win(b, i, 'jet_off') for i in range(4)]; b['jet_weak'] = [win(b, i, 'jet_weak') for i in range(4)]; b['refl_off'] = [win(b, i, 'refl_off') for i in range(4)]; b['boost_off'] = 0.
    b['sp'] = [win(dict(b, v=b['v']*k)) for k in (.97, 1.03)]
    b['wide'] = win(b, J=np.radians(np.linspace(-4, 4, 33)))
    res, fr, X, _ = paths(b, 1200, b['G']); T = X[:int(fr[NE//2]), :2, NE//2]; b['n'] = len(T); b['box'] = [T.min(0).round().tolist(), T.max(0).round().tolist()]
    b['score'] = b['fr'] + .5*b['wide'] - .3*sum(b['jet_off']) - .1*sum(b['jet_weak']) - .1*sum(b['refl_off']) - .0004*float(np.ptp(T, axis=0).max())
    return b
if __name__ == '__main__':
    r = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); best = []; n = 0; D = {}
    while time.time() - t0 < float(sys.argv[2]):
        n += 1; o = build(r)
        if isinstance(o, dict): best.append(o); best.sort(key=lambda x: -x['score']); best = best[:12]
        else: D[o] = D.get(o, 0) + 1
    json.dump(best, open(f't147e_fin2_{sys.argv[1]}.json', 'w')); print('tried', n, D)
    for b in best[:6]: print(round(b['score'], 3), 'v', b['v'], 'n', b['n'], 'wide', round(b['wide'], 2), 'jet_off', np.round(b['jet_off'], 2).tolist(), 'weak', np.round(b['jet_weak'], 2).tolist(), 'refl', b['refl_off'], 'boost_off', b['boost_off'], 'box', b['box'], 'h0', b['h0'])
