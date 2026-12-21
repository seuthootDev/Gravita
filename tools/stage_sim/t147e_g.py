# T147e Stage 125 퍼즐: 출발(뒤 반복 FRB) → 초거대 기둥 → 밀기 1 → 강화 블루 빔 → 가속 반사판(강화 TGF 영역 안) → 밀기 2(잠김 밖) → 캐링턴 → 허리케인 고리 → 웜홀 입구(임시 Goal).
# 기준 궤적을 앞으로 돌리며 요소를 붙이고(gen) 5차원 표본(L,a1,N1,g,N2)으로 점수(score) → 국소 탐색. python t147e_g.py <seed> <secs> [seed.json] → t147e_g_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147e_fast as F
W, H = 2000, 756; MF = 1000; FAIL = {}
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def xy(l, S, maxf=MF):
    q = F.run(l, *[[s] for s in S], maxf=maxf, trace=True); return int(q['res'][0]), np.array([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def objs(l): return [o['p'] for k in ('planets', 'geo', 'storm') for o in l[k]]
def far(l, p, d): return all(math.hypot(p[0]-o[0], p[1]-o[1]) >= d for o in objs(l))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def side_pt(T, k, off):
    h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*np.array([-math.sin(h), math.cos(h)]), math.degrees(h)
def prefix(r):
    U = r.uniform; v = U(110, 170); y0 = U(180, 576); a = U(-20, 20); vm = round(U(280, 420))
    l = dict(ship=(230., round(y0, 1)), v0=rd(v*u(a)), wb=(0, 0, W, H), fuel=1.0, margin=160., vmax=float(vm), planets=[], geo=[], storm=[], refl=[], worm=[])
    p = np.array(l['ship']) + u(180 + a + U(-35, 35))*U(100, 140)
    if not inb(p, 45): return no('frb')
    S = [int(U(0, 720)), int(U(30, 80)), int(U(15, 32)), 0, 0]
    l['planets'].append(dict(p=rd(p), cls=0, ab='frb', strong=True, phase=round(U(0, 3), 2)))
    q, T = xy(l, S)
    ks = [k for k in range(20, len(T)-2) if 170 < T[k, 0]-230 < 330 and inb(T[k], 80)]
    if not ks: return no('jet0')
    k = ks[r.integers(len(ks))]; sd = r.choice([-1, 1]); c, h = side_pt(T, k, sd*U(140, 210))   # 초거대 기둥(S): 옆에서 길을 가로지름
    if not inb(c, 20): return no('jet')
    to = T[k, :2] - c; l['planets'].append(dict(p=rd(c), cls=0, ab='giant', strong=True, dir=round(math.degrees(math.atan2(to[1], to[0])) + U(-12, 12), 1), phase=round(U(0, 4), 2)))
    q, T = xy(l, S); k1 = S[1] + S[2]
    ks = [k for k in range(max(k1, 30), len(T)-2) if 480 < T[k, 0] < 900 and inb(T[k], 110)]   # 강화 블루: 빔 축이 길을 지나 꺾음
    if not ks: return no('blue0')
    for _ in range(12):
        k = ks[r.integers(len(ks))]; h = math.degrees(math.atan2(T[k, 3], T[k, 2])); d = h + r.choice([-1, 1])*U(40, 95); b = T[k, :2] - u(d)*U(70, 130)
        if inb(b, 30) and far(l, b, 180) and abs((d+180) % 360-180) < 100:
            l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(b), cls=int(r.integers(0, 2)), ab='blue', strong=True, dir=round((d+180) % 360-180, 1)))
            q, T2 = xy(l2, S)
            if q in (0, 4) and len(T2) >= k + 90: return l2, S, k, T2
    return no('blue')
def rest(r, pre):
    U = r.uniform; l, S, k, T = copy.deepcopy(pre); k1 = S[1] + S[2]
    ks = [j for j in range(k + 40, min(len(T)-2, k + 150)) if inb(T[j], 90) and far(l, T[j], 120)]   # 가속 반사판 → 강화 TGF(튕긴 자리가 영역 안)
    if not ks: return no('refl0')
    for _ in range(14):
        j = ks[r.integers(len(ks))]; h = math.degrees(math.atan2(T[j, 3], T[j, 2])); t = r.choice([-1, 1])*U(60, 130); nd = h + t
        if math.cos(math.radians(nd)) < .1: continue
        l2 = copy.deepcopy(l); l2['refl'] = [dict(p=rd(T[j, :2] + u(h)*9), ang=round(math.radians(h + t/2), 4), len=round(U(80, 120), 1), boost=True)]
        q, T2 = xy(l2, S)
        if len(T2) < j + 60: continue
        g = T2[j + int(U(10, 40)), :2] + r.choice([-1, 1])*U(85, 125)*u(nd + 90)
        if inb(g, 45) and far(l2, g, 185): break
    else: return no('refl')
    l = l2; l['planets'].append(dict(p=rd(g), cls=int(r.integers(0, 2)), ab='tgf', strong=True, phase=0.0))
    S[3] = max(0, j + int(U(8, 30)) - k1); S[4] = int(U(10, 24)); A2 = k1 + S[3]
    l['planets'][-1]['phase'] = round(((-(S[0] + A2) + int(U(125, 215))) % 240)/60, 2)   # 밀기 2 = 섬광 뒤 125~215f(잠김 풀린 뒤, 다음 섬광 전)
    q, T = xy(l, S)
    if q not in (0, 4) or len(T) < A2 + S[4] + 70: return no('tgf')
    ks = [k for k in range(A2 + S[4] + 5, min(len(T)-2, A2 + 170)) if inb(T[k], 120) and far(l, T[k], 170)]   # 캐링턴
    if not ks: return no('car0')
    k = ks[r.integers(len(ks))]; rc = U(80, 110); c, _ = side_pt(T, k, r.choice([-1, 1])*U(0, .6)*rc)
    if not inb(c, 90): return no('car')
    l['geo'].append(dict(p=rd(c), r=round(rc, 1), flip=4.0, phase=round(U(0, 4), 2), strong=True)); q, T = xy(l, S); ins = np.where(np.hypot(*(T[:, :2]-c).T) < rc)[0]
    if q not in (0, 4) or not len(ins) or len(T) < ins.max() + 60: return no('car2')
    ks = [k for k in range(ins.max() + 15, min(len(T)-2, ins.max() + 130)) if inb(T[k], 90) and far(l, T[k], 170)]   # 허리케인 → 웜홀 입구
    if not ks: return no('hu0')
    k = ks[r.integers(len(ks))]; sd = int(r.choice([-1, 1])); c, _ = side_pt(T, k, sd*U(68, 86))
    if not inb(c, 50): return no('hu')
    l['storm'].append(dict(p=rd(c), r=40., strong=True, spin=int(r.choice([-1, 1])))); q, T = xy(l, S); ins = np.where(np.hypot(*(T[:, :2]-c).T) < 88)[0]
    if q not in (0, 4) or not len(ins): return no('hu2')
    ks = [k for k in range(ins.max() + 15, min(len(T)-2, ins.max() + 75)) if inb(T[k], 60) and far(l, T[k], 110)]
    if not ks: return no('goal')
    l['G'] = rd(T[ks[r.integers(len(ks))], :2]); l['GR'] = 40.; return l, S
def samples(S, n=26000, per=720, seed=7, step=10):  # L 격자 × 나머지 표본(L마다 같은 표본)
    r = np.random.default_rng(seed); Ls = np.arange(0, per, step); m = n//len(Ls); tk = 60
    a = r.integers(max(0, S[1]-60), S[1]+60, m); nn = r.integers(4, 46, m); g = r.integers(max(0, S[3]-60), S[3]+70, m); n2 = r.integers(5, 36, m); n2 = np.minimum(n2, np.maximum(tk-nn, 3))
    return Ls, a, nn, g, n2
def res(l, X, key='res', maxf=MF):
    Ls, a, n, g, m = X; k = len(a); return F.run(l, np.repeat(Ls, k), *[np.tile(x, len(Ls)) for x in (a, n, g, m)], maxf=maxf)[key].reshape(len(Ls), k)
def single(l, X):  # 밀기 2 없음
    a1 = np.repeat(np.arange(0, 180, 9), 8); n1 = np.tile(np.arange(4, 60, 7), 20); z = np.zeros_like(a1)
    return res(l, (X[0], a1, n1, z, z)) == 1
def idle(l, step=2):
    return F.run(l, np.arange(0, 720, step), 0, 0, 0, 0, maxf=MF)['res'] == 1
BD = np.arange(-9, 10)
def bands(l, S, tank=60, code=1, maxf=MF):  # robust 비슷: 해법 둘레 ±9f, 뒤 조작은 ±8 안에서 다시 맞춤
    r = np.random.default_rng(3); C = r.integers(-8, 9, (60, 5)); C[0] = 0; rows = []; tag = []
    for k in range(5):
        for i, d in enumerate(BD):
            for c in C:
                v = np.array(S); v[k] += d
                for j in range(k+1, 5): v[j] += c[j]
                rows.append(v); tag.append((k, i))
    P = np.maximum(np.array(rows), 0); P[:, 4] = np.minimum(P[:, 4], np.maximum(tank - P[:, 2], 0)); w = F.run(l, *P.T, maxf=maxf)['res'] == code; Hh = np.zeros((5, 19), bool)
    for (k, i), x in zip(tag, w): Hh[k, i] |= x
    out = []
    for h in Hh:
        if not h[9]: out.append(0); continue
        i = j = 9
        while i > 0 and h[i-1]: i -= 1
        while j < 18 and h[j+1]: j += 1
        out.append(j-i+1)
    return out
def off(l, key, i):
    l = copy.deepcopy(l); l[key][i]['item'] = 'ability_off'; return l
def score(l, S, X=None):
    X = X or samples(S); w = res(l, X) == 1; n = int(w.sum())
    if n < 8: return dict(s=n*1e-4, n=n)
    Lw = float(w.any(1).mean()); dens = float(w.sum()/max(w.any(1).sum(), 1)/w.shape[1])   # 열린 L에서 이기는 표본 비율(넓은 띠)
    s1 = single(l, X); id_ = int(idle(l, 4).sum()); Ls1 = float(s1.any(1).mean())
    o = dict(n=n, Lw=round(Lw, 3), dens=round(dens, 4), one=round(Ls1, 3), idle=id_)
    o['jet'] = round(float((res(off(l, 'planets', 1), X) == 1).any(1).mean()), 3)
    o['s'] = min(dens/.02, 2.)*min(1, Lw/.18)*max(.05, 1-4*max(0, Lw-.38))*(1/(1+3*Ls1))*(1 if id_ == 0 else .3)*(.6+min(.4, max(0, o['jet']-Lw)*4))
    return o
def mut(l, r, sc):
    l = copy.deepcopy(l)
    for _ in range(r.integers(1, 4)):
        k = r.integers(0, 12)
        if k < 4: q = l['planets'][k]; q['p'] = rd(np.array(q['p']) + r.normal(0, 8*sc, 2))
        elif k == 4: q = l['planets'][r.integers(1, 3)]; q['dir'] = round(q['dir'] + r.normal(0, 5*sc), 1)
        elif k == 5: q = l['planets'][[0, 1, 3][r.integers(3)]]; q['phase'] = round((q['phase'] + r.normal(0, .4*sc)) % (3 if q['ab'] == 'frb' else 4), 2)
        elif k == 6: q = l['refl'][0]; q['p'] = rd(np.array(q['p']) + r.normal(0, 6*sc, 2)); q['ang'] = round(q['ang'] + r.normal(0, .05*sc), 4)
        elif k == 7: q = l['geo'][0]; q['p'] = rd(np.array(q['p']) + r.normal(0, 10*sc, 2)); q['phase'] = round((q['phase'] + r.normal(0, .4*sc)) % 4, 2)
        elif k == 8: q = l['storm'][0]; q['p'] = rd(np.array(q['p']) + r.normal(0, 8*sc, 2))
        elif k == 9: l['G'] = rd(np.array(l['G']) + r.normal(0, 12*sc, 2))
        elif k == 10: l['vmax'] = float(round(l['vmax'] + r.normal(0, 12*sc)))
        else: l['v0'] = rd(np.array(l['v0']) + r.normal(0, 5*sc, 2))
    return l
def ok(l):
    j, b = l["planets"][1], l["planets"][2]   # 기둥은 블루보다 왼쪽(겹쳐 보이지 않게)
    if os.environ.get("SEP") and (b["p"][0] - j["p"][0] < 70 or abs(abs(j["dir"]) - 90) > 9): return False
    P = l['planets']; d = lambda a, b: math.hypot(a[0]-b[0], a[1]-b[1])
    return all(inb(q['p'], 25) for q in P) and inb(l['G'], 50) and all(d(P[i]['p'], P[j]['p']) > 165 for i in range(4) for j in range(i)) and d(l['geo'][0]['p'], l['storm'][0]['p']) > l['geo'][0]['r'] + 92 \
        and all(d(q['p'], o['p']) > 130 for q in P for o in l['geo'] + l['storm']) and all(d(l['G'], o['p']) > 95 for o in P + l['storm']) and d(l['ship'], P[0]['p']) > 75
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); pool = []; ng = 0; nok = 0
    if len(sys.argv) > 3:
        pool = [tuple(x) for x in json.load(open(sys.argv[3]))][:int(os.environ.get('TOP', 4))]; pool = [(score(l, S), l, S) for o, l, S in pool]
    else:
        while time.time() - t0 < secs*.6:
            pre = prefix(r)
            if not pre: continue
            for _ in range(6):
                ng += 1; x = rest(r, pre)
                if x and ok(x[0]): nok += 1; pool.append((score(*x),) + x)
        print('gen', ng, 'ok', nok, FAIL); pool.sort(key=lambda o: -o[0]['s']); pool = pool[:6]
    print([round(o[0]['s'], 4) for o in pool]); it = 0
    while time.time() - t0 < secs and pool:
        i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2]))
        if not ok(l2): continue
        o2 = score(l2, S); it += 1
        if o2['s'] > o['s']: pool[i] = (o2, l2, S)
    pool.sort(key=lambda o: -o[0]['s']); json.dump(pool, open(f't147e_g_{seed}.json', 'w')); print('it', it)
    for o in pool[:5]: print(o[0], o[2])
