# T96y Stage 45 피날레 다시(2026-12-12 INBOX): 수평 바람 띠 + 그 위에 줄지은 정거장 → 급유하며 밀면 더 빨라져 Goal. 퍼즐 = T79 그대로, 진입 = 옛 Goal 웜홀.
#  sim31(엔진 = 시뮬). 사용: python t96y45.py occ H | state | fin | drop | push | harness out.json n
import sys, json, time, numpy as np, sim31
sys.modules['sim26'] = sim31
import t96p as K, t96p_b as B
def lay(c, L, item=False):
    l = K.old_lay(L, item='gravity_down' if item else None); l['wb'] = (0, 0, 1400, c['H']); l['G'] = tuple(c['G']) if c.get('G') else None
    l['worm'] = [dict(p=K.OLDG, partner=1, off=(0, 0), r=26.0), dict(p=tuple(c['X1']), partner=0, off=(0, 0))]
    if c.get('rail'): l['rail'] = l['rail'] + [dict(pts=[tuple(p) for p in c['rail']])]
    l['wind'] = l['wind'] + [dict(p=(b[0], b[1]), size=(b[2], b[3]), ang=b[4], acc=float(b[5]) if len(b) > 5 else 120.0) for b in c['belts']]
    l['charger'] = l['charger'] + [tuple(p) for p in c['ch']]
    l['fin'] = dict(p=K.OLDG, r=44.0, vmax=c.get('vmax', 900.0))
    return l
_E = []
def E():
    if not _E: _E.append(K.entries())
    return _E[0]
def run(c, e=None, trace=False, **kw):
    e = E() if e is None else e
    return K.run_rows(lambda L, it: lay(c, L, it), e, trace=trace, **kw)
def puzzle(c):
    out = {}
    for key, it in (('old', False), ('item', True)):
        T = K.table(K.item_lay if it else K.old_lay, key)
        N = K.run_rows(lambda L, it2: lay(c, L, it2), B.rows_of(T, it), maxf=4000)
        out[key] = dict(new_win=int(((N['res'] == 1) & (T['res'] != 1)).sum()), new_endless=int(((N['res'] == 0) & (T['res'] != 0)).sum()),
                        lost_win=int(((N['res'] != 1) & (T['res'] == 1)).sum()))
    return out
if __name__ == '__main__' and sys.argv[1] == 'occ':  # 옛 실패 줄(Goal·피날레 없음)이 아래 띠 격자 칸(50px)을 지나는 수
    H = int(sys.argv[2]); t = time.time(); c = dict(H=H, X1=(-500, -500), belts=[], ch=[], G=None)
    xs = np.arange(0, 1400, 50); ys = np.arange(750, H, 50); M = np.zeros((len(ys), len(xs)), int)
    for key, it in (('old', False), ('item', True)):
        T = K.table(K.item_lay if it else K.old_lay, key); R = B.rows_of(T, it)[T['res'] != 1]
        o = K.run_rows(lambda L, it2: lay(c, L, it2), R, trace=True, maxf=3000)
        for tr in o['tr']:
            p = tr[:, :2]; p = p[(p[:, 1] >= 750) & (p[:, 1] < H) & (p[:, 0] >= 0) & (p[:, 0] < 1400)]
            if len(p): M[np.unique(((p[:, 1] - 750)//50).astype(int)), :] += 0; s = set(zip(((p[:, 1] - 750)//50).astype(int), (p[:, 0]//50).astype(int)))
            else: s = ()
            for a, b in s: M[a, b] += 1
    np.set_printoptions(linewidth=300); print('x', xs)
    for i, y in enumerate(ys): print(y, M[i])
    print('%.0fs' % (time.time() - t))
if __name__ == '__main__' and sys.argv[1] == 'state':
    e = E(); print('entries', len(e), 'item', int(e[:, 1].sum()))
    o = K.run_rows(lambda L, it: (K.item_lay if it else K.old_lay)(L), e, trace=True)
    st = np.array([o['tr'][i][min(e[i, 6], len(o['tr'][i]) - 1)] for i in range(len(e))])
    sp = np.hypot(st[:, 2], st[:, 3]); ang = np.degrees(np.arctan2(st[:, 3], st[:, 2]))
    print('ang pct', np.round(np.percentile(ang, [0, 5, 25, 50, 75, 95, 100]), 1), 'sp', np.round(np.percentile(sp, [0, 5, 50, 95, 100])), 'fuel', np.round(np.percentile(st[:, 4], [0, 50, 100]), 2))
def chan(q):
    """q = dict(H, X1, rail, Y, xw(서쪽 끝), xe(동쪽 끝), h(반 띠 두께), tilt(안쪽 기울기 도), acc, gx, nch, split(띠 몇 개로 이어 붙임))"""
    n = q.get('split', 1); L = (q['xe'] - q['xw'])/n; belts = []
    for k in range(n):
        cx = q['xw'] + L*(k + .5)
        belts.append((cx, q['Y'] - q['h']/2, L, q['h'], 180 - q['tilt'], q['acc']))   # 위 반: 서쪽 + 아래로
        belts.append((cx, q['Y'] + q['h']/2, L, q['h'], 180 + q['tilt'], q['acc']))   # 아래 반: 서쪽 + 위로
    xs = np.linspace(q['xe'] - 40, q['gx'] + 70, q['nch']) if q['nch'] else []
    return dict(H=q['H'], X1=q['X1'], rail=q.get('rail'), belts=belts, ch=[(float(x), float(q['Y'])) for x in xs], G=(q['gx'], q['Y']), vmax=q.get('vmax', 900.0))
def ev(c, e=None, puz=False):
    e = E() if e is None else e; o = run(c, e); win = o['res'] == 1
    r = dict(all=round(win.mean(), 4), base=round(win[e[:, 1] == 0].mean(), 4), star=round(win[(e[:, 1] == 0) & (e[:, 7] == 1)].mean(), 4), item=round(win[e[:, 1] == 1].mean(), 4))
    ff = (o['fr'] - e[:, 6])[win]; r['ff'] = np.percentile(ff, [0, 50, 100]).astype(int).tolist() if len(ff) else None
    r['fail'] = K.cnt(o['res'][~win])
    if puz: r['puzzle'] = puzzle(c)
    return r
def drops(c, e=None):
    bs = c['belts']; top = [b for i, b in enumerate(bs) if i % 2 == 0]; bot = [b for i, b in enumerate(bs) if i % 2 == 1]
    f = lambda cc: round((run(cc, e)['res'] == 1).mean(), 4)
    return dict(none=f(dict(c, belts=[])), no_top=f(dict(c, belts=bot)), no_bot=f(dict(c, belts=top)), no_rail=f(dict(c, rail=None)))
Q0 = dict(H=972, X1=(420, 790), rail=[(420, 790), (425, 840), (400, 868), (350, 872)], Y=870, xw=40, xe=400, h=40, tilt=15, acc=200, gx=70, nch=4, split=3)
if __name__ == '__main__' and sys.argv[1] == 'try':
    q = dict(Q0, **json.loads(sys.argv[2])) if len(sys.argv) > 2 else Q0; c = chan(q); t = time.time()
    print(ev(c, puz='puz' in sys.argv)); print(drops(c)); print('%.0fs' % (time.time() - t))
def line(q):
    """한 줄 띠: q = dict(H, X1, rail, Y(띠 가운데), xw, xe, h(띠 두께), ang(바람 방향 도), acc, gx, gy, ch[(x,y)], split)"""
    n = q.get('split', 3); L = (q['xe'] - q['xw'])/n
    belts = [(q['xw'] + L*(k + .5), q['Y'], L, q['h'], q['ang'], q['acc']) for k in range(n)]
    return dict(H=q['H'], X1=q['X1'], rail=q['rail'], belts=belts, ch=[tuple(p) for p in q.get('ch', [])], G=(q['gx'], q['gy']), vmax=q.get('vmax', 900.0))
def paths(c, e=None):
    e = E() if e is None else e; o = run(c, e, trace=True); ys = []
    for i, tr in enumerate(o['tr']):
        f0 = int(e[i, 6]); seg = tr[f0:int(o['fr'][i]) + 1]
        ys.append(seg[:, :2])
    return o, ys
def ydist(c, xs=range(60, 441, 40)):
    o, P = paths(c); out = []
    for x in xs:
        v = [p[np.argmin(abs(p[:, 0] - x)), 1] for p in P if len(p) and abs(p[:, 0] - x).min() < 8]
        out.append((x, len(v), np.round(np.percentile(v, [0, 5, 50, 95, 100])).astype(int).tolist() if v else None))
    return out
L0 = dict(H=972, X1=(420, 790), rail=[[420, 790], [430, 850], [400, 878], [360, 872]], Y=845, xw=40, xe=380, h=50, ang=150, acc=240, gx=70, gy=870, split=3)
if __name__ == '__main__' and sys.argv[1] == 'line':
    q = dict(L0, **json.loads(sys.argv[2])) if len(sys.argv) > 2 else L0; c = line(q); t = time.time()
    print(ev(c, puz='puz' in sys.argv))
    f = lambda cc: round((run(cc)['res'] == 1).mean(), 4)
    print('none', f(dict(c, belts=[])), 'drop each', [f(dict(c, belts=[b for k, b in enumerate(c['belts']) if k != i])) for i in range(len(c['belts']))])
    if 'y' in sys.argv: [print(r) for r in ydist(c)]
    print('%.0fs' % (time.time() - t))
def inside_frac(c, e=None):
    """피날레 중 띠 안에 있는 프레임 비율(길 위 제외 근사: 길 끝 x보다 서쪽만)"""
    o, P = paths(c, e); b = c['belts']; xe = c['rail'][-1][0] if c.get('rail') else 1e9; fr = []
    for p in P:
        p = p[p[:, 0] < xe - 5]
        if not len(p): continue
        m = np.zeros(len(p), bool)
        for bb in b: m |= (abs(p[:, 0] - bb[0]) <= bb[2]/2) & (abs(p[:, 1] - bb[1]) <= bb[3]/2)
        fr.append(m.mean())
    return float(np.mean(fr)) if fr else 0.0
def mk(p, H=972):
    # p = [ry(길 끝 y), Y, h, ang, acc, gx, gy]; 길: X1 (430,780) → 내려와 서쪽으로 꺾어 (400, ry)
    ry, Y, h, ang, acc, gx, gy = p
    return line(dict(H=H, X1=(430, 780), rail=[[430, 780], [438, 835], [425, 870], [400, ry]], Y=Y, xw=max(20, gx - 40), xe=410, h=h, ang=ang, acc=acc, gx=gx, gy=gy, split=1))
def score(p, e):
    c = mk(p); o = run(c, e); r = (o['res'] == 1).mean()
    if r < 0.8: return r - 1, r, 0, 0
    r0 = (run(dict(c, belts=[]), e)['res'] == 1).mean(); fi = inside_frac(c, e)
    return r - max(0, r0 - 0.05) + 0.3*min(fi, 0.9) + 0.0003*p[4], r, r0, fi
STEPP = (3, 5, 5, 3, 20, 5, 5)
if __name__ == '__main__' and sys.argv[1] == 'climb':
    p = json.loads(sys.argv[2]); rng = np.random.default_rng(int(sys.argv[3])); t = time.time()
    e = E(); sub = e[np.random.default_rng(1).choice(len(e), 400, replace=False)]; s = score(p, sub); print('start', s)
    while time.time() - t < float(sys.argv[4]) if len(sys.argv) > 4 else 200:
        q = list(p)
        for k in rng.choice(len(q), int(rng.integers(1, 3)), replace=False): q[k] = q[k] + int(rng.integers(-2, 3))*STEPP[k]
        q[4] = min(max(q[4], 120), 360); q[2] = max(q[2], 40)
        s2 = score(q, sub)
        if s2[0] > s[0]: p, s = q, s2
    print('best', [round(float(x), 4) for x in s], json.dumps(p))
def push(c, cases=((0, 12), (0, 30), (0, 60), (20, 30), (40, 30), (10, 200), (0, 400), (60, 20))):
    e = E(); base = run(c, e)['res'] == 1; out = []
    for d, n in cases:
        res = np.zeros(len(e), int)
        for (L, it) in set((int(x[0]), int(x[1])) for x in e):
            idx = np.where((e[:, 0] == L) & (e[:, 1] == it))[0]; q = e[idx]
            r = K.S.run(lay(c, L, bool(it)), q[:, 2], q[:, 3], A2=q[:, 4], B2=q[:, 5], A3=q[:, 6] + d, B3=q[:, 6] + d + n, maxf=4000); res[idx] = r['res']
        out.append(((d, n), round((res == 1).mean(), 4), round((res[base] == 1).mean(), 4)))
    return out
def stations(c, e=None):
    o, P = paths(c, e); hit = np.array([[np.hypot(p[:, 0] - x, p[:, 1] - y).min() < 38 if len(p) else False for (x, y) in c['ch']] for p in P])
    return hit.mean(0).round(3).tolist(), float(np.median(hit.sum(1)))
PC = ((0, 30), (0, 60), (0, 400), (20, 30), (10, 200))
def push_sub(c, e):
    rs = []
    for d, n in PC:
        res = np.zeros(len(e), int)
        for (L, it) in set((int(x[0]), int(x[1])) for x in e):
            idx = np.where((e[:, 0] == L) & (e[:, 1] == it))[0]; q = e[idx]
            res[idx] = K.S.run(lay(c, L, bool(it)), q[:, 2], q[:, 3], A2=q[:, 4], B2=q[:, 5], A3=q[:, 6] + d, B3=q[:, 6] + d + n, maxf=4000)['res']
        rs.append((res == 1).mean())
    return min(rs), float(np.mean(rs))
def mk2(p, H=972):
    # p = [rx(길 끝 x), ry, Y, h, ang, acc, gx, gy, gr(사용 안 함)]
    rx, ry, Y, h, ang, acc, gx, gy = p[:8]
    return line(dict(H=H, X1=(430, 780), rail=[[430, 780], [438, 835], [rx + 25, 870], [rx, ry]], Y=Y, xw=max(20, gx - 40), xe=rx + 10, h=h, ang=ang, acc=acc, gx=gx, gy=gy, split=1))
def score2(p, e):
    c = mk2(p); r = (run(c, e)['res'] == 1).mean()
    if r < 0.85: return r - 2, r, 0, 0, 0
    r0 = (run(dict(c, belts=[]), e)['res'] == 1).mean(); fi = inside_frac(c, e); pm, pa = push_sub(c, e)
    return r + pm + pa - max(0, r0 - 0.05) + 0.3*min(fi, 0.9), r, r0, fi, pm
STEP2 = (5, 3, 5, 5, 3, 20, 5, 5)
if __name__ == '__main__' and sys.argv[1] == 'climb2':
    p = json.loads(sys.argv[2]); rng = np.random.default_rng(int(sys.argv[3])); t = time.time(); T = float(sys.argv[4])
    e = E(); sub = e[np.random.default_rng(1).choice(len(e), 300, replace=False)]; s = score2(p, sub); print('start', [round(float(x), 3) for x in s])
    while time.time() - t < T:
        q = list(p)
        for k in rng.choice(len(q), int(rng.integers(1, 3)), replace=False): q[k] = q[k] + int(rng.integers(-2, 3))*STEP2[k]
        q[5] = min(max(q[5], 120), 300); q[3] = max(q[3], 40); q[0] = min(q[0], 420)
        s2 = score2(q, sub)
        if s2[0] > s[0]: p, s = q, s2; print([round(float(x), 3) for x in s], p, flush=True)
    print('best', [round(float(x), 3) for x in s], json.dumps(p))
P_FIN = [395, 866, 875, 110, 160, 300, 60, 880]   # climb3 결과(정거장 급유 + 밀기 포함): 길 끝 (395,866) · 띠 가운데 y 875 두께 110 · 바람 160°(서쪽, 20° 아래) · accel 300 · Goal (60,880)
FIN = dict(mk2(P_FIN, H=1040), ch=[(355, 860), (295, 859), (235, 863), (175, 869), (125, 874)])   # 정거장 5개 = 궤적 가운데 y 위에 60px 간격(with_st). 맵 1040 = 비행 중 조작 안내 글자가 Goal·정거장을 안 덮게(972에서 겹침)
if __name__ == '__main__' and sys.argv[1] == 'fin':
    t = time.time(); c = FIN; print(json.dumps(c)); r = ev(c, puz=True); print(r)
    f = lambda cc: round(float((run(cc)['res'] == 1).mean()), 4)
    print('drop: belt', f(dict(c, belts=[])), 'rail', f(dict(c, rail=None)), 'stations', f(dict(c, ch=[])))
    print('stations pass', stations(c))
    for nm, cc in (('belt y-8', dict(c, belts=[(b[0], b[1] - 8) + b[2:] for b in c['belts']])), ('belt y+8', dict(c, belts=[(b[0], b[1] + 8) + b[2:] for b in c['belts']])),
                   ('acc-20', dict(c, belts=[b[:5] + (b[5] - 20,) for b in c['belts']])), ('acc+20', dict(c, belts=[b[:5] + (b[5] + 20,) for b in c['belts']])),
                   ('ang-3', dict(c, belts=[b[:4] + (b[4] - 3,) + b[5:] for b in c['belts']])), ('ang+3', dict(c, belts=[b[:4] + (b[4] + 3,) + b[5:] for b in c['belts']])),
                   ('G y-10', dict(c, G=(c['G'][0], c['G'][1] - 10))), ('G y+10', dict(c, G=(c['G'][0], c['G'][1] + 10)))):
        print('neighbour', nm, f(cc))
    e = E(); o0 = run(c, e); win = o0['res'] == 1
    for d, n in ((0, 400), (40, 400), (10, 30)):
        res = np.zeros(len(e), int); fr = np.zeros(len(e), int)
        for (L, it) in set((int(x[0]), int(x[1])) for x in e):
            idx = np.where((e[:, 0] == L) & (e[:, 1] == it))[0]; q = e[idx]
            r_ = K.S.run(lay(c, L, bool(it)), q[:, 2], q[:, 3], A2=q[:, 4], B2=q[:, 5], A3=q[:, 6] + d, B3=q[:, 6] + d + n, maxf=4000); res[idx] = r_['res']; fr[idx] = r_['fr']
        m = win & (res == 1); print('push d %d n %d goal %.4f' % (d, n, (res == 1).mean()), 'finale frames median nopush %d push %d' % (np.median((o0['fr'] - e[:, 6])[m]), np.median((fr - e[:, 6])[m])))
    for nm, L, (a, b, a2, b2) in K.SOL:
        o = K.S.run(lay(c, L, nm == 'item'), [a], [b], A2=[a2], B2=[b2], maxf=4000)
        print('sol', nm, K.NAMES.get(int(o['res'][0])), 'engine fr', int(o['fr'][0]) + L + 1, 'star', bool(o['got'][0]), 'fin_f', int(o['fin_f'][0]) + L, 'fuel %.2f' % o['fuel'][0])
    print('%.0fs' % (time.time() - t))
if __name__ == '__main__' and sys.argv[1] == 'harness':  # python t96y45.py harness out.json n — 진입 n줄(약화 1/4) + 피날레 안에서 밀기 8줄
    e = E(); o = run(FIN, e); rng = np.random.default_rng(0); n = int(sys.argv[3])
    ib = np.where(e[:, 1] == 0)[0]; ii = np.where(e[:, 1] == 1)[0]
    idx = sorted(rng.choice(ib, n - n//4, replace=False).tolist() + rng.choice(ii, n//4, replace=False).tolist()); out = []
    for i in idx:
        L, it, a, b, a2, b2 = (int(v) for v in e[i, :6])
        out.append(dict(L=L, item=bool(it), thrust=[L + a, L + b, L + a2, L + b2], res=K.NAMES.get(int(o['res'][i])), fr=int(o['fr'][i]) + L + 1, star=bool(o['got'][i]), age=int(o['fr'][i] - o['fin_f'][i])))
    for i, (d, nn) in zip(idx[:8], ((0, 12), (0, 30), (20, 30), (40, 30), (60, 12), (10, 60), (5, 6), (0, 400))):
        L, it, a, b, a2, b2 = (int(v) for v in e[i, :6]); fe = int(e[i, 6])
        r = K.S.run(lay(FIN, L, bool(it)), [a], [b], A2=[a2], B2=[b2], A3=[fe + d], B3=[fe + d + nn], maxf=4000)
        out.append(dict(L=L, item=bool(it), thrust=[L + a, L + b, L + a2, L + b2, L + fe + d, L + fe + d + nn], res=K.NAMES.get(int(r['res'][0])),
                        fr=int(r['fr'][0]) + L + 1, star=bool(r['got'][0]), push=[d, nn], age=int(r['fr'][0] - r['fin_f'][0])))
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})
def with_st(c, e, n=5, gap=60):
    o, P = paths(c, e); x0 = c['rail'][-1][0] - 40; ch = []
    for k in range(n):
        x = x0 - gap*k; v = [p[np.argmin(abs(p[:, 0] - x)), 1] for p in P if len(p) and abs(p[:, 0] - x).min() < 8]
        ch.append((int(x), int(round(np.median(v))) if v else c['G'][1]))
    return dict(c, ch=ch)
PC3 = ((0, 400), (10, 30), (0, 60), (20, 200), (40, 400), (0, 12))
def score3(p, e):
    c = mk2(p); r = (run(c, e)['res'] == 1).mean()
    if r < 0.9: return r - 3, r, 0, 0, 0
    c = with_st(c, e); r0 = (run(dict(c, belts=[]), e)['res'] == 1).mean(); fi = inside_frac(c, e)
    global PC; PC = PC3; pm, pa = push_sub(c, e)
    return r + pm + pa - max(0, r0 - 0.05) + 0.3*min(fi, 0.9), r, r0, fi, pm
if __name__ == '__main__' and sys.argv[1] == 'climb3':
    p = json.loads(sys.argv[2]); rng = np.random.default_rng(int(sys.argv[3])); t = time.time(); T = float(sys.argv[4])
    e = E(); sub = e[np.random.default_rng(1).choice(len(e), 300, replace=False)]; s = score3(p, sub); print('start', [round(float(x), 3) for x in s])
    while time.time() - t < T:
        q = list(p)
        for k in rng.choice(len(q), int(rng.integers(1, 3)), replace=False): q[k] = q[k] + int(rng.integers(-2, 3))*STEP2[k]
        q[5] = min(max(q[5], 120), 300); q[3] = max(q[3], 40); q[0] = min(q[0], 420)
        s2 = score3(q, sub)
        if s2[0] > s[0]: p, s = q, s2; print([round(float(x), 3) for x in s], p, flush=True)
    print('best', [round(float(x), 3) for x in s], json.dumps(p))
