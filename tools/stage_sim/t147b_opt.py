# T147b 견고 국소 탐색(t147a_opt 틀, 위험물 그대로 + L도 흔듦): 해법 c = (L, A1, N1, gap, N2) 다섯 조작을 ±8 흔든 연속 WIN 띠
#  최솟값을 올리게 배치·해법을 함께 흔듦. 혜성 = 한 줄(lane: 가로지르는 점 c·각 ang·속력 sp·위상 phi, 간격 4초, 시작·끝 맵 밖 + 164 = C20).
#  조건: 해법이 캐링턴을 지남, 밀기 1·밀기 2 각각 없으면 짐, 중력건·캐링턴·밀리초 펄서 무효면 짐, 초거대 → 원본이면 해법 근처에 새 승리.
# python t147b_opt.py <in.json> <out.json> <secs> [seed] [c=L,A1,N1,gap,N2]
import sys, os, json, time, copy, numpy as np, sim40, t147b_g as S
W_, H_ = 1600, 756; MAXF = S.MAXF
def lane(l):
    c = l['lane']; u = np.array([np.cos(np.radians(c['ang'])), np.sin(np.radians(c['ang']))]); p_ = np.array(c['c']); sp = c['sp']
    def exitd(p, u):
        ts = []
        for i, lim in ((0, (-164, W_ + 164)), (1, (-164, H_ + 164))):
            if abs(u[i]) > 1e-9: ts += [(lim[0] - p[i])/u[i], (lim[1] - p[i])/u[i]]
        return min(t for t in ts if t > 0)
    back = exitd(p_, -u); tot = back + exitd(p_, u); n = int(np.ceil(tot/(sp*4.0))); per = 4.0*n; st = p_ - u*back
    l['comet'] = [dict(p=(round(float(st[0]), 1), round(float(st[1]), 1)), v=(round(float(u[0]*sp), 1), round(float(u[1]*sp), 1)),
                       phase=round((c['phi'] + 4.0*i) % per, 4), period=per) for i in range(n)]
    return l
def run1(l, cs, **kw):
    cs = np.maximum(np.asarray(cs), 0); out = {}
    for L in sorted(set(int(x) for x in cs[:, 0])):
        idx = np.where(cs[:, 0] == L)[0]; c = cs[idx]; A = L + c[:, 1]; B = A + c[:, 2]; A2 = B + c[:, 3]; B2 = A2 + c[:, 4]
        q = sim40.run(l, A, B, A2=A2, B2=B2, L=L, maxf=L + MAXF, **kw)
        for k in ('res', 'geo_f', 'fuel', 'got'):
            out.setdefault(k, np.zeros(len(cs), np.float64))[idx] = q[k]
    return out
D = np.arange(-8, 9)
def bands(l, c):
    P = []
    for k in range(5):
        for d in D: v = list(c); v[k] += d; P.append(v)
    q = run1(l, P); win = (q['res'] == 1) & (q['geo_f'] > 0); fu = q['fuel']; w = []
    for k in range(5):
        wk = win[k*17:(k+1)*17].copy(); fk = fu[k*17:(k+1)*17]
        if k in (2, 4):
            for j in range(9, 17):
                if fk[j - 1] <= 1e-9: wk[j:] = False; break
        if not wk[8]: w.append(0); continue
        a = b = 8
        while a > 0 and wk[a - 1]: a -= 1
        while b < 16 and wk[b + 1]: b += 1
        w.append(b - a + 1)
    return w
XPEN = 0.0
def lband(l, c, R=30):
    P = [[c[0] + d] + list(c[1:]) for d in range(-R, R + 1)]
    q = run1(l, [[p[0] % 240] + p[1:] for p in P]); w = (q['res'] == 1) & (q['geo_f'] > 0)
    if not w[R]: return 0
    a = b = R
    while a > 0 and w[a - 1]: a -= 1
    while b < 2*R and w[b + 1]: b += 1
    return b - a + 1
def ok(l, c):
    global XPEN; XPEN = 0.0
    tk = l['fuel']*60; L, A, N1, G, N2 = c
    if N1 > tk - 3 or N1 < 4 or N2 < 3 or G < 6: return False
    q = run1(l, [c, (L, A, N1, G, 0), (L, A, 0, G + N1, N2)])
    if not (q['res'][0] == 1 and q['res'][1] != 1 and q['res'][2] != 1 and q['geo_f'][0] > 0): return False
    if os.environ.get('XAL'):  # 초거대 기둥을 원본이 못 닿는 자리(축 거리 XAL0~XAL1)에서 건넘
        x0, x1 = (float(x) for x in os.environ['XAL'].split(','))
        qt = sim40.run(l, [L + A], [L + A + N1], A2=[L + A + N1 + G], B2=[L + A + N1 + G + N2], L=L, maxf=L + MAXF, trace=True)
        xy = np.array([[t[0][0], t[1][0]] for t in qt['tr']]); p = l['planets'][1]; d = np.radians(p['dir']); u = np.array([np.cos(d), np.sin(d)])
        rel = xy - np.array(p['p']); al = rel @ u; sd = rel @ np.array([-u[1], u[0]]); k = int(np.argmin(np.abs(sd) + 1000*(al < 0)))
        if abs(sd[k]) >= 40: return False
        XPEN = (max(0.0, x0 - al[k]) + max(0.0, al[k] - x1))/8
    for v in ('gun_off', 'geo_off', 'ms_off'):
        if run1(S.variant(l, v), [c])['res'][0] == 1: return False
    return True
def viol(l, c):
    n = 0.0; BODY = {0: 40, 1: 50, 2: 62}
    for p in l['planets']:
        d = float(np.hypot(l['G'][0] - p['p'][0], l['G'][1] - p['p'][1])); n += max(0.0, BODY[p['cls']] + 45 - d)/20
    if not (60 < l['G'][0] < W_ - 60 and 60 < l['G'][1] < H_ - 60): n += 1
    Ls = list(range(0, 240, 12))
    for _, qv in [('base', l)] + S.item_variants(l):  # 방치(L 12f씩) + 아이템 하나 방치
        n += sum(int(run1(qv, [(L, 0, 0, 0, 0)])['res'][0] == 1) for L in Ls) if _ == 'base' else int(any(run1(qv, [(L, 0, 0, 0, 0)])['res'][0] == 1 for L in Ls[::2]))
    return round(n, 3)
def score(l, c, thr=-1e9):
    w = bands(l, c)
    if min(w)*3 + sum(min(x, 13) for x in w) < thr: return (-1000, -99)
    if not ok(l, c): return (-1000, -99)
    v = viol(l, c)
    pa = max(0, int(os.environ.get('AMIN', 10)) - c[1]) + XPEN
    if os.environ.get('SGW'):  # 초거대 → 원본이면 출발 L 띠가 SGW 이상 넓어져야(초거대 기둥이 창 끝을 정함)
        pa += max(0, int(os.environ['SGW']) - (lband(S.variant(l, 'sg_off'), c) - lband(l, c)))  # 밀기 1은 출발 뒤 AMIN 이상(출발 순간 밀기 = 판단 아님)
    if v: return (min(w)*3 + sum(min(x, 13) for x in w) - 100*v - 6*pa, -v - pa)
    return (min(w)*3 + sum(min(x, 13) for x in w) - 6*pa, min(w) - pa)
if __name__ == '__main__':
    l = json.load(open(sys.argv[1])); l = l[0][1] if isinstance(l, list) else l
    ANC = copy.deepcopy(l); AR = float(os.environ.get('AR', 70))
    out = sys.argv[2]; secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    if 'lane' not in l: l['lane'] = json.loads(os.environ['LANE'])
    lane(l)
    def anch(q):
        pts = [(p['p'], a['p']) for p, a in zip(q['planets'], ANC['planets'])] + [(q['pulsar'][0]['p'], ANC['pulsar'][0]['p']), (q['geo'][0]['p'], ANC['geo'][0]['p'])]
        return all(np.hypot(p[0] - a[0], p[1] - a[1]) <= AR for p, a in pts) and np.hypot(q['G'][0] - ANC['G'][0], q['G'][1] - ANC['G'][1]) <= 2*AR
    c = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
    if c is None:
        import itertools
        tk = int(l['fuel']*60); best = (-2000, 0)
        for L in range(0, 240, 6):
            g = np.array([(L,) + t for t in itertools.product(range(10, 120, 4), range(4, tk - 3, 2), range(6, 240, 6), range(3, tk + 1, 3))])
            q = run1(l, g); win = np.where((q['res'] == 1) & (q['geo_f'] > 0))[0]; r.shuffle(win)
            for i in win[:6]:
                s = score(l, list(g[i]))
                if s > best: best, c = s, [int(x) for x in g[i]]; print('init', L, c, best, flush=True)
    best = score(l, c); t0 = time.time(); it = 0; keep = (best, copy.deepcopy(l), list(c)); print('start', c, best, bands(l, c), flush=True)
    def jit(p, s): return (round(p[0] + float(r.normal(0, s)), 1), round(p[1] + float(r.normal(0, s)), 1))
    while time.time() - t0 < secs:
        it += 1; q = copy.deepcopy(l); c2 = list(c); k = int(r.integers(0, 13)); P = q['planets']
        if k < 3: P[k]['p'] = jit(P[k]['p'], float(os.environ.get('JS', 6))*(1.0 + r.random()*2))
        elif k == 3: q['geo'][0]['p'] = jit(q['geo'][0]['p'], 8); q['geo'][0]['r'] = round(min(100, max(65, q['geo'][0]['r'] + float(r.normal(0, 3)))), 1)
        elif k == 4: q['pulsar'][0]['p'] = jit(q['pulsar'][0]['p'], 10)
        elif k == 5: q['G'] = jit(q['G'], 15)
        elif k == 6: j = int(r.integers(0, 2)); P[j]['dir'] = round(P[j]['dir'] + float(r.normal(0, 3)), 1)
        elif k == 7: q['fuel'] = round(min(0.75, max(0.35, q['fuel'] + float(r.normal(0, 0.03)))), 2)
        elif k == 8: q['v0'] = (round(q['v0'][0] + float(r.normal(0, 4)), 2), round(q['v0'][1] + float(r.normal(0, 4)), 2))
        elif k == 9: q['lane']['phi'] = round((q['lane']['phi'] + float(r.normal(0, 0.15))) % 4.0, 3); q['lane']['c'] = jit(q['lane']['c'], 6); lane(q)
        elif k == 10: q['turret'][0]['phase'] = round((q['turret'][0]['phase'] + float(r.normal(0, 0.1))) % 4.0, 3)
        elif k == 11: q['geo'][0]['phase'] = round((q['geo'][0]['phase'] + float(r.normal(0, 0.06))) % 2.0, 3)
        elif k == 12: q['pulsar'][0]['phase'] = round((q['pulsar'][0]['phase'] + float(r.normal(0, 0.06))) % 2.0, 3)
        if k >= 7 or r.random() < 0.3:
            j = int(r.integers(0, 5)); c2[j] = max(0, c2[j] + int(r.integers(-4, 5)))
        if not anch(q): continue
        T = float(os.environ.get('ANNEAL', 3))*(1 - (time.time() - t0)/secs)
        s = score(q, c2, best[0] - 4*T - 0.5)
        if s[0] > -1000 and (s >= best or r.random() < np.exp((s[0] - best[0])/max(T, 1e-6))):
            if s[1] > keep[0][1] or (s[1] == keep[0][1] and s[0] > keep[0][0]):
                keep = (s, copy.deepcopy(q), list(c2)); o = copy.deepcopy(q); o['_c'] = c2; json.dump(o, open(out, 'w'))
            if s > best: print(round(time.time() - t0), it, 'k', k, c2, s, flush=True)
            best, l, c = s, q, c2
    print('best', keep[0], keep[2], 'iters', it, bands(keep[1], keep[2]))
