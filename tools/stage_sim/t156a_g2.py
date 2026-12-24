# T156a 다발 생성기: 요소를 놓을 때마다 후보 자리 K개를 시험해 조작 다발(넓은 표본)이 가장 많이 살아 지나가는 자리를 고른다.
# 점수·opt는 t156a_g 그대로. python t156a_g2.py <seed> <secs> → t156a_p_<seed>.json (gen과 같은 형식)
import sys, json, time, math, copy, os, numpy as np, t156a_g as g, sim42 as S42
V_ = np.array; W, H = g.W, g.H; K = int(os.environ.get('KT', 6)); NE = int(os.environ.get('NE', 900))
def ens(r, l, S, n=NE, stage=0):  # 다발: L 전체 + 정해진 조작 근처(± 넓게)
    t = int(round(l['fuel']*60)); I = lambda c, w, lo=0: np.maximum(lo, c + r.integers(-w, w + 1, n))
    X = [r.integers(0, 240, n), I(S[1], 40), np.clip(I(S[2], 12, 3), 3, t), I(S[3], 50), np.clip(I(S[4], 12, 3), 3, t)]
    if stage < 1: X[1] = X[1]*0; X[2] = X[2]*0
    if stage < 4: X[3] = X[3]*0; X[4] = X[4]*0
    return X
def surv(l, X, xth, need=None):
    q = g.go(l, X, trace=True); tr = q['tr']; fr = np.minimum(np.where(q['res'] > 0, q['fr'], len(tr)-1), len(tr)-1); e = np.arange(len(fr))
    xs = V_([tr[f][0][i] for i, f in zip(e, fr)]); a = (xs > xth) | (q['res'] == 1)
    if need: a &= q[need] > 0
    return float(a.mean())
def gen2(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=g.rd((U(70, 110), U(200, 560))), v0=g.rd(U(float(os.environ.get('V0L', 230)), float(os.environ.get('V0H', 300)))*g.u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.35, .7), 2), margin=160., vmax=float(round(U(360, 455))),
             planets=[], pulsar=[], geo=[], refl=[], cs=dict(x=round(U(200, 300), 1), tilt=round(U(-14, 14), 1), up=int(sg()), ph=round(U(0, 4), 2)))
    t = l['fuel']*60; S = [int(U(0, 240)), 0, 0, 0, 0]
    def best(make, xth, stage, lo, hi=1.01, need=None):  # 후보 K개 중 다발 생존 최대(lo~hi 안)
        B = None
        for _ in range(K):
            c = make()
            if c is None: continue
            l2, S2 = c; X = ens(r, l2, S2, stage=stage); s = surv(l2, X, xth, need)
            if lo <= s <= hi and (B is None or s > B[0]): B = (s, l2, S2)
        return B
    q, T = g.xy(dict(l, cs=None), S)
    def at(T, a, b, m=80, k0=3):
        k = [k for k in range(k0, len(T)-2) if a < T[k, 0] < b and g.inb(T[k], m)]; return int(r.choice(k)) if k else None
    def mk_pu():
        k = at(T, 230, 360)
        if k is None: return None
        l2 = copy.deepcopy(l); l2['pulsar'] = [dict(p=g.rd(g.side(T, k, sg()*U(float(os.environ.get('PUL', 130)), float(os.environ.get('PUH', 240))))[0]), on=1.0, off=1.0, phase=round(U(0, 1), 2), strong=True)]; return l2, list(S)
    B = best(mk_pu, 420, 0, .2, .6)
    if not B: return g.no('pu')
    _, l, S = B; info = [round(B[0], 2)]; q, T = g.xy(dict(l, cs=None), S)
    def mk_st():
        k = at(T, 400, 580)
        if k is None: return None
        l2 = copy.deepcopy(l); s1 = sg(); l2['planets'] = [dict(p=g.rd(g.side(T, k, s1*U(100, 140))[0]), cls=0, ab='fire', strong=True), dict(p=g.rd(g.side(T, k, -s1*U(80, 115))[0]), cls=0, ab='ice', strong=True)]
        q2, T2 = g.xy(dict(l2, cs=None), S); st = [i for i in range(len(T2)) if g.insteam(l2, T2[i, :2])]
        if len(st) < 6: return None
        S2 = list(S); S2[1] = st[0] + int(U(0, .6)*len(st)); S2[2] = int(U(.45, .95)*t); return l2, S2
    B = best(mk_st, 720, 1, .25*info[0])
    if not B: return g.no('steam')
    _, l, S = B; info.append(round(B[0], 2)); q, T = g.xy(dict(l, cs=None), S)
    def mk_M():
        k = at(T, 660, 880, 90, S[1])
        if k is None: return None
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=g.rd(g.side(T, k, sg()*U(130, 220))[0]), cls=1)); return l2, list(S)
    B = best(mk_M, 950, 1, .4*info[-1])
    if not B: return g.no('M')
    _, l, S = B; info.append(round(B[0], 2)); q, T = g.xy(dict(l, cs=None), S)
    def mk_spr():
        k = at(T, 860, 1060, 90, S[1])
        if k is None: return None
        c = int(r.choice([0, 1])); b = S42.PLANET[c][0]; p, _ = g.side(T, k, sg()*U(b + 45, S42.PLANET[c][1] - 35)); fan = math.degrees(math.atan2(T[k, 1]-p[1], T[k, 0]-p[0]))
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=g.rd(p), cls=c, ab='sprite', fan=round(fan, 1), strong=True)); return l2, list(S)
    B = best(mk_spr, 1100, 1, .25*info[-1], need='sprite_f')
    if not B: return g.no('spr')
    _, l, S = B; info.append(round(B[0], 2)); q, T = g.xy(dict(l, cs=None), S)
    def mk_geo():
        k = at(T, 1040, 1260, 90, S[1] + S[2])
        if k is None: return None
        l2 = copy.deepcopy(l); l2['geo'] = [dict(p=g.rd(g.side(T, k, U(-30, 30))[0]), r=round(U(70, 115), 1), flip=float(r.choice([2.0, 4.0])), phase=round(U(0, 4), 2), strong=True)]
        gi = [i for i in range(S[1] + S[2], len(T)) if g.dist(T[i, :2], l2['geo'][0]['p']) < l2['geo'][0]['r']]
        if not gi: return None
        S2 = list(S); S2[3] = max(3, gi[0] + int(U(0, 18)) - S[1] - S[2]); S2[4] = int(U(.4, .95)*t); return l2, S2
    B = best(mk_geo, 1300, 4, .2*info[-1])
    if not B: return g.no('geo')
    _, l, S = B; info.append(round(B[0], 2)); q, T = g.xy(dict(l, cs=None), S)
    def mk_rf():
        k = at(T, 1220, 1440, 70, S[1] + S[2] + S[3])
        if k is None: return None
        h = math.atan2(T[k, 3], T[k, 2]); a = h + math.pi/2 + sg()*math.radians(U(25, 60))
        l2 = copy.deepcopy(l); l2['refl'] = [dict(p=g.rd(T[k, :2] + 8*V_([math.cos(h), math.sin(h)])), ang=round(a, 3), len=round(U(90, 150)), boost=True)]
        return (l2, list(S)) if g.ok(l2) else None
    B = best(mk_rf, 1450, 4, .12*info[-1], need='bounces')
    if not B: return g.no('rf')
    _, l, S = B; info.append(round(B[0], 2)); l['_info'] = info; return l, S
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); C = []; ng = it = 0
    while time.time() - t0 < secs:
        ng += 1; x = gen2(r)
        if not x: continue
        l, S = x; it += 1; v, G, info = g.goal(l, S)
        if v < float(os.environ.get('VG', .1)): g.no('goal'); continue
        l['G'] = G; o = g.score(l, S); C.append((dict(o, v=round(v, 2), info=info, ens=l['_info']), l, o.get('sol', S)))
    C.sort(key=lambda o: -o[0]['s']); pool = C[:6]; print('gen2', ng, 'built', it, 'scored', len(C), g.FAIL, round(time.time()-t0))
    json.dump(pool, open(f't156a_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 2))]: print({k: o[0].get(k) for k in ('s', 'n', 'Lw', 'dens', 'drop', 'steam', 'band', 'ens', 'idle')}, o[2])
