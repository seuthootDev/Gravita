# T147a 견고 국소 탐색(직접 목표): 위험 없이 L=0. 해법 c = (A1, N1, gap, N2)의 네 조작을 ±8 흔든 연속 WIN 띠(Robust fixed 식)의
#  최솟값을 올리게 배치·해법을 함께 흔듦. 조건: 해법이 빔·급유·서리를 거침, 정거장 없으면 짐, 밀기 2 없으면 짐, N1 < 탱크 − 3.
# python t147a_opt.py <in.json> <out.json> <secs> [seed] [c=A1,N1,gap,N2]
import sys, os, json, time, copy, numpy as np, sim40, t147a_g as S
l = json.load(open(sys.argv[1])); l = l[0][1] if isinstance(l, list) else l
haz = (l.get('turret', []), l.get('ast', [])); l['turret'] = []; l['ast'] = []
ANC = json.load(open(os.environ['ANCHOR'])) if os.environ.get('ANCHOR') else copy.deepcopy(l); AR = float(os.environ.get('AR', 80))
def anch(q):
    pts = [(p['p'], a['p']) for p, a in zip(q['planets'], ANC['planets'])] + [(q['charger'][0], ANC['charger'][0])]
    return all(np.hypot(p[0] - a[0], p[1] - a[1]) <= AR for p, a in pts) and np.hypot(q['G'][0] - ANC['G'][0], q['G'][1] - ANC['G'][1]) <= 2*AR and q['fuel'] <= float(os.environ.get('FMAX', 0.66))
out = sys.argv[2]; secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
D = np.arange(-8, 9); MAXF = S.MAXF
def bands(l, c):
    P = []
    for k in range(4):
        for d in D: v = list(c); v[k] += d; P.append(v)
    P = np.maximum(np.array(P), 0); A = P[:, 0]; B = A + P[:, 1]; A2 = B + P[:, 2]; B2 = A2 + P[:, 3]
    q = sim40.run(l, A, B, A2=A2, B2=B2, L=0, maxf=MAXF)
    win = (q['res'] == 1) & (q['jet_f'] > 0) & (q['charge_f'] >= 0) & (q['frost_f'] > 0); fu = q['fuel']; w = []
    for k in range(4):
        wk = win[k*17:(k+1)*17].copy(); fk = fu[k*17:(k+1)*17]
        if k in (1, 3):
            for j in range(9, 17):
                if fk[j - 1] <= 1e-9: wk[j:] = False; break
        if not wk[8]: w.append(0); continue
        a = b = 8
        while a > 0 and wk[a - 1]: a -= 1
        while b < 16 and wk[b + 1]: b += 1
        w.append(b - a + 1)
    return w
def ok(l, c):
    tk = l['fuel']*60
    if c[1] > tk - 3 or c[1] < 4 or c[3] < 3: return False
    A, N1, G, N2 = c; v = [(A, N1, G, N2), (A, N1, G, 0), (A, 0, G + N1, N2)]
    q = sim40.run(l, [x[0] for x in v], [x[0] + x[1] for x in v], A2=[x[0] + x[1] + x[2] for x in v], B2=[x[0] + x[1] + x[2] + x[3] for x in v], L=0, maxf=MAXF)
    nc = copy.deepcopy(l); nc['charger'] = []
    q2 = sim40.run(nc, [A], [A + N1], A2=[A + N1 + G], B2=[A + N1 + G + N2], L=0, maxf=MAXF)
    if not (q['res'][1] != 1 and q['res'][2] != 1 and q2['res'][0] != 1 and q['charge_f'][0] > A + N1 + 10): return False
    return True
def viol(l, c):
    A, N1, G, N2 = c; n = 0
    BODY = {0: 40, 1: 50, 2: 62}
    n += sum(max(0.0, BODY[p['cls']] + 45 - float(np.hypot(l['G'][0] - p['p'][0], l['G'][1] - p['p'][1])))/20 + 0.5*(np.hypot(l['G'][0] - p['p'][0], l['G'][1] - p['p'][1]) < BODY[p['cls']] + 45) for p in l['planets'])
    for v in ('sblue_off', 'blue_off', 'ln2_off'):  # 강화·원본 블루·액체질소가 해법에 필요
        n += sim40.run(S.variant(l, v), [A], [A + N1], A2=[A + N1 + G], B2=[A + N1 + G + N2], L=0, maxf=MAXF)['res'][0] == 1
    for _, qv in [('base', l)] + S.item_variants(l):  # 방치(위험 없음 = L 무관) + 아이템 하나 방치
        n += sim40.run(qv, [0], [0], L=0, maxf=MAXF)['res'][0] == 1
    return round(float(n), 3)
def score(l, c):
    if not anch(l) or not ok(l, c): return (-1000, -99)
    w = bands(l, c)
    if sum(w) == 0: return (-900, -99)
    v = viol(l, c)
    if v: return (min(w)*3 + sum(min(x, 13) for x in w) - 100*v, -v)
    return (min(w)*3 + sum(min(x, 13) for x in w), min(w))
c = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
if c is None:  # 거친 격자에서 시작 해법 고르기
    tk = int(l['fuel']*60); best = (-2, 0)
    for A in range(0, 120, 6):
        for N1 in range(4, tk - 3, 3):
            for G in range(0, 300, 8):
                for N2 in (4, 8, 12, 16):
                    pass
    import itertools
    g = np.array(list(itertools.product(range(0, 120, 4), range(4, tk - 3, 2), range(0, 300, 6), range(3, int(tk*0.7), 3))))
    A = g[:, 0]; B = A + g[:, 1]; A2 = B + g[:, 2]; B2 = A2 + g[:, 3]
    q = sim40.run(l, A, B, A2=A2, B2=B2, L=0, maxf=MAXF)
    win = (q['res'] == 1) & (q['jet_f'] > 0) & (q['charge_f'] >= 0) & (q['frost_f'] > 0)
    idx = np.where(win)[0]; r.shuffle(idx); print('cands', len(idx), flush=True)
    for i in idx[:400]:
        s = score(l, list(g[i]))
        if s > best: best, c = s, [int(x) for x in g[i]]
    print('init', c, best, flush=True)
best = score(l, c); t0 = time.time(); it = 0; keep = (best, copy.deepcopy(l), list(c))
def jit(p, s): return (round(p[0] + float(r.normal(0, s)), 1), round(p[1] + float(r.normal(0, s)), 1))
while time.time() - t0 < secs:
    it += 1; q = copy.deepcopy(l); c2 = list(c); k = int(r.integers(0, 10)); P = q['planets']
    if k < 4: P[k]['p'] = jit(P[k]['p'], float(os.environ.get('JS', 6)) * (1.0 + r.random()*2))
    elif k == 4: q['charger'] = [jit(q['charger'][0], 10)]
    elif k == 5: q['G'] = jit(q['G'], 15)
    elif k == 6:
        j = [i for i, p in enumerate(P) if p.get('ab') == 'blue'][int(r.integers(0, 2))]; P[j]['dir'] = round(P[j]['dir'] + float(r.normal(0, 3)), 1)
    elif k == 7: q['fuel'] = round(min(0.75, max(0.35, q['fuel'] + float(r.normal(0, 0.03)))), 2)
    elif k == 8: q['v0'] = (round(q['v0'][0] + float(r.normal(0, 4)), 2), round(q['v0'][1] + float(r.normal(0, 4)), 2))
    if k >= 8 or r.random() < 0.3:
        j = int(r.integers(0, 4)); c2[j] = max(0, c2[j] + int(r.integers(-4, 5)))
    s = score(q, c2)
    T = float(os.environ.get('ANNEAL', 3))*(1 - (time.time() - t0)/secs)
    if s[0] > -1000 and (s >= best or r.random() < np.exp((s[0] - best[0])/max(T, 1e-6))):
        if s[1] > keep[0][1] or (s[1] == keep[0][1] and s[0] > keep[0][0]): keep = (s, copy.deepcopy(q), list(c2)); o = copy.deepcopy(q); o['turret'], o['ast'] = haz; o['_c'] = c2; json.dump(o, open(out, 'w'))
        if s > best: print(round(time.time() - t0), it, 'k', k, c2, s, flush=True)
        best, l, c = s, q, c2
print('best', keep[0], keep[2], 'iters', it)
