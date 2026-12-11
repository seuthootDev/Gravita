# T96x Stage 45 피날레: 은하수 길 빼고 바람 띠만 + 정거장을 띠와 겹쳐 더 많이(sim27). 퍼즐 = T79 배치 그대로, 진입 = 옛 Goal 웜홀.
#  사용: python t96x.py state | check [json] | fin | drop | sol | harness out.json n
import sys, json, numpy as np, sim27
sys.modules['sim26'] = sim27
import t96p as K, t96p_b as B
def lay(c, L, item=False):
    l = K.old_lay(L, item='gravity_down' if item else None); l['wb'] = (0, 0, 1400, c['H']); l['G'] = tuple(c['G'])
    l['worm'] = [dict(p=K.OLDG, partner=1, off=(0, 0), r=26.0), dict(p=tuple(c['X1']), partner=0, off=(0, 0))]
    l['wind'] = l['wind'] + [dict(p=(b[0], b[1]), size=(b[2], b[3]), ang=b[4] if len(b) > 4 else 0.0) for b in c['belts']]
    l['charger'] = l['charger'] + [tuple(p) for p in c['ch']]
    l['fin'] = dict(p=K.OLDG, r=44.0, vmax=c.get('vmax', 900.0))
    return l
_E = []
def E():
    if not _E: _E.append(K.entries())
    return _E[0]
def goal_rate(c, trace=False):
    e = E(); return e, K.run_rows(lambda L, it: lay(c, L, it), e, trace=trace)
def puzzle(c):
    out = {}
    for key, it in (('old', False), ('item', True)):
        T = K.table(K.item_lay if it else K.old_lay, key)
        N = K.run_rows(lambda L, it2: lay(c, L, it2), B.rows_of(T, it), maxf=4000)
        out[key] = dict(new_win=int(((N['res'] == 1) & (T['res'] != 1)).sum()), new_endless=int(((N['res'] == 0) & (T['res'] != 0)).sum()),
                        lost_win=int(((N['res'] != 1) & (T['res'] == 1)).sum()))
    return out
def report(c, puz=True):
    e, o = goal_rate(c); win = o['res'] == 1
    for nm, m in (('base', e[:, 1] == 0), ('star', (e[:, 1] == 0) & (e[:, 7] == 1)), ('item', e[:, 1] == 1)):
        print(nm, 'goal %d/%d = %.1f%%' % ((win & m).sum(), m.sum(), 100.0*(win & m).sum()/max(m.sum(), 1)), K.cnt(o['res'][m]))
    ff = (o['fr'] - e[:, 6])[win]; print('finale frames', np.percentile(ff, [0, 50, 100]) if len(ff) else '-', 'star kept', int((o['got'] & win & (e[:, 7] == 1)).sum()))
    if puz: print('puzzle', puzzle(c))
    return e, o
def _lay_acc(c, L, item=False):
    l = lay(c, L, item)
    for w, b in zip(l['wind'][1:], c['belts']):
        if len(b) > 5: w['acc'] = float(b[5])
    return l
def rate(c, e=None, mask=None):
    e = E() if e is None else e
    o = K.run_rows(lambda L, it: _lay_acc(c, L, it), e)
    return (o['res'] == 1).mean(), o
def rect_pts(b, n=7):
    a = np.radians(b[4]); ca, sa = np.cos(a), np.sin(a)
    u = np.linspace(-.5, .5, n)[:, None]*b[2]; v = np.linspace(-.5, .5, n)[None, :]*b[3]
    return np.stack([b[0] + u*ca - v*sa, b[1] + u*sa + v*ca], -1).reshape(-1, 2)
def inside(b, P, pad=0):
    a = np.radians(b[4]); rx = P[:, 0] - b[0]; ry = P[:, 1] - b[1]
    lx = rx*np.cos(a) + ry*np.sin(a); ly = -rx*np.sin(a) + ry*np.cos(a)
    return (abs(lx) < b[2]/2 + pad) & (abs(ly) < b[3]/2 + pad)
def overlap(bs):
    for i in range(len(bs)):
        for j in range(len(bs)):
            if i != j and inside(bs[j], rect_pts(bs[i])).any(): return True
    return False
if __name__ == '__main__' and sys.argv[1] == 'search':  # python t96x.py search seed n nbelts H
    import time; rng = np.random.default_rng(int(sys.argv[2])); N = int(sys.argv[3]); nb = int(sys.argv[4]); H = int(sys.argv[5]); t = time.time()
    e = E(); sub = e[np.random.default_rng(1).choice(len(e), 300, replace=False)]; best = []
    while time.time() - t < 250 and len(best) < 10**6:
        N -= 1
        if N < 0: break
        bs = [(int(rng.integers(40, 461)), int(rng.integers(790, H - 39)), int(rng.integers(80, 301)), int(rng.integers(60, 161)),
               int(rng.integers(0, 8))*45, int(rng.choice([120, 180, 240, 300]))) for _ in range(nb)]
        if overlap(bs): continue
        c = dict(H=H, X1=(int(rng.integers(100, 421)), 775), belts=bs, ch=[], G=(int(rng.integers(60, 441)), int(rng.integers(820, H - 39))))
        if any(inside(b, np.array([c['G'], c['X1']]), 20).any() for b in bs): continue
        r, _ = rate(c, sub)
        if r < 0.6: continue
        r0, _ = rate(dict(c, belts=[]), sub); dr = [rate(dict(c, belts=[b for k, b in enumerate(bs) if k != i]), sub)[0] for i in range(nb)]
        best.append((r, r0, max(dr), c))
    best.sort(key=lambda x: -(x[0] - 0.5*x[2] - x[1]))
    for b in best[:8]: print('%.3f no-belt %.3f max-drop %.3f' % b[:3], json.dumps(b[3]))
    print('found', len(best), '%.0fs' % (time.time() - t))
def funnel(p, H=1100):
    """p = (x1, gx, gy, lx, ly, lt, lh, la, rx, ry, rt, rh, ra, acc): 왼벽(동쪽으로 부는 띠, 방향 la) + 오른벽(서쪽, ra)"""
    x1, gx, gy, lx, ly, lt, lh, la, rx, ry, rt, rh, ra, acc = p[:14]; y1 = p[14] if len(p) > 14 else 775
    return dict(H=H, X1=(x1, y1), G=(gx, gy), ch=[], belts=[(lx, ly, lt, lh, la, acc), (rx, ry, rt, rh, ra, acc)])
if __name__ == '__main__' and sys.argv[1] == 'fsearch':  # python t96x.py fsearch seed H
    import time; rng = np.random.default_rng(int(sys.argv[2])); H = int(sys.argv[3]); t = time.time()
    e = E(); sub = e[np.random.default_rng(1).choice(len(e), 300, replace=False)]; best = []
    while time.time() - t < 240:
        x1 = int(rng.integers(150, 400)); gx = x1 + int(rng.integers(-120, 121)); gy = int(rng.integers(900, H - 40))
        if not 50 <= gx <= 450: continue
        lt = int(rng.integers(50, 161)); rt = int(rng.integers(50, 161)); lh = int(rng.integers(150, 400)); rh = int(rng.integers(150, 400))
        lx = int(rng.integers(20, gx)); rx = int(rng.integers(gx, 470)); ly = int(rng.integers(800, H - 60)); ry = int(rng.integers(800, H - 60))
        p = (x1, gx, gy, lx, ly, lt, lh, int(rng.choice([-30, -15, 0, 15, 30])), rx, ry, rt, rh, int(rng.choice([150, 165, 180, 195, 210])), int(rng.choice([180, 240, 300, 360])))
        c = funnel(p, H)
        if overlap(c['belts']) or any(inside(b, np.array([c['G'], c['X1']]), 25).any() for b in c['belts']): continue
        r, _ = rate(c, sub)
        if r < 0.7: continue
        r0 = rate(dict(c, belts=[]), sub)[0]; dl = rate(dict(c, belts=c['belts'][1:]), sub)[0]; dr = rate(dict(c, belts=c['belts'][:1]), sub)[0]
        best.append((r, r0, dl, dr, p))
    best.sort(key=lambda x: -(x[0] - 0.5*max(x[2], x[3]) - x[1]))
    for b in best[:8]: print('%.3f none %.3f -L %.3f -R %.3f' % b[:4], list(b[4]))
    print('found', len(best), '%.0fs' % (time.time() - t))
STEP = (10, 10, 10, 10, 10, 8, 15, 5, 10, 10, 8, 15, 5, 30, 10)
def fscore(p, sub, H):
    c = funnel(p, H)
    if overlap(c['belts']) or any(inside(b, np.array([c['G'], c['X1']]), 25).any() for b in c['belts']): return -9, 0, 0, 0
    r = rate(c, sub)[0]; dl = rate(dict(c, belts=c['belts'][1:]), sub)[0]; dr = rate(dict(c, belts=c['belts'][:1]), sub)[0]
    r0 = rate(dict(c, belts=[]), sub)[0]
    return r - 2*max(0, max(dl, dr) - (r - 0.25)) - max(0, r0 - 0.1) - 0.0003*max(0, p[13] - 300), r, dl, dr, r0
if __name__ == '__main__' and sys.argv[1] == 'climb':  # python t96x.py climb H '[p...]' seed
    import time; H = int(sys.argv[2]); p = json.loads(sys.argv[3]); rng = np.random.default_rng(int(sys.argv[4])); t = time.time()
    e = E(); sub = e[np.random.default_rng(1).choice(len(e), 400, replace=False)]
    s = fscore(p, sub, H); print('start', s)
    while time.time() - t < 230:
        q = list(p)
        for k in rng.choice(len(q), int(rng.integers(1, 4)), replace=False):
            q[k] = int(q[k] + rng.integers(-2, 3)*STEP[k])
        q[13] = int(min(max(q[13], 120), 420))
        if len(q) > 14: q[14] = int(min(max(q[14], 775), 900))
        s2 = fscore(q, sub, H)
        if s2[0] > s[0]: p, s = q, s2
    print('best', s, json.dumps(p))
    c = funnel(p, H); print('full', rate(c)[0], 'none', rate(dict(c, belts=[]))[0], '-L', rate(dict(c, belts=c['belts'][1:]))[0], '-R', rate(dict(c, belts=c['belts'][:1]))[0])
P_FIN = [269, 294, 1120, 192, 940, 103, 385, 0, 362, 936, 154, 263, 165, 300, 795]
FIN = dict(funnel(P_FIN, 1230), ch=[(232, 835), (232, 900), (232, 965), (232, 1030), (300, 1035)])  # 맵 1230: Goal이 화면 아래 조작 안내 글자 위에 오게
def puzzle_acc(c):
    out = {}
    for key, it in (('old', False), ('item', True)):
        T = K.table(K.item_lay if it else K.old_lay, key)
        N = K.run_rows(lambda L, it2: _lay_acc(c, L, it2), B.rows_of(T, it), maxf=4000)
        out[key] = dict(new_win=int(((N['res'] == 1) & (T['res'] != 1)).sum()), new_endless=int(((N['res'] == 0) & (T['res'] != 0)).sum()),
                        lost_win=int(((N['res'] != 1) & (T['res'] == 1)).sum()))
    return out
def sol(c):
    for nm, L, (a, b, a2, b2) in K.SOL:
        l = _lay_acc(c, L, nm == 'item'); o = K.S.run(l, [a], [b], A2=[a2], B2=[b2], maxf=4000)
        print(nm, K.NAMES.get(int(o['res'][0])), 'engine fr', int(o['fr'][0]) + L + 1, 'star', bool(o['got'][0]), 'fin_f', int(o['fin_f'][0]) + L, 'fuel %.2f' % o['fuel'][0])
if __name__ == '__main__' and sys.argv[1] == 'fin':
    e = E(); o = K.run_rows(lambda L, it: _lay_acc(FIN, L, it), e); win = o['res'] == 1
    for nm, m in (('base', e[:, 1] == 0), ('star', (e[:, 1] == 0) & (e[:, 7] == 1)), ('item', e[:, 1] == 1)):
        print(nm, 'goal %d/%d = %.1f%%' % ((win & m).sum(), m.sum(), 100.0*(win & m).sum()/max(m.sum(), 1)), K.cnt(o['res'][m]))
    print('star kept', int((o['got'] & win & (e[:, 7] == 1)).sum()), 'finale frames', np.percentile((o['fr'] - e[:, 6])[win], [0, 50, 100]))
    hit = np.array([[np.hypot(t[:, 0] - x, t[:, 1] - y).min() < 38 for (x, y) in FIN['ch']] for t in K.run_rows(lambda L, it: _lay_acc(FIN, L, it), e, trace=True)['tr']])
    print('station pass rate', hit.mean(0).round(3), 'stations passed median', np.median(hit.sum(1)))
    print('puzzle', puzzle_acc(FIN)); sol(FIN)
if __name__ == '__main__' and sys.argv[1] == 'drop':
    print('full %.4f' % rate(FIN)[0], 'none %.4f' % rate(dict(FIN, belts=[]))[0])
    for i in range(2): print('drop belt', i + 1, '%.4f' % rate(dict(FIN, belts=[b for k, b in enumerate(FIN['belts']) if k != i]))[0])
if __name__ == '__main__' and sys.argv[1] == 'push':  # 피날레 안에서 밀기: 진입 + d 프레임부터 n 프레임
    e = E(); o0 = K.run_rows(lambda L, it: _lay_acc(FIN, L, it), e); base = o0['res'] == 1
    for d, n in ((0, 12), (0, 30), (20, 30), (40, 30), (60, 12), (10, 60)):
        res = np.zeros(len(e), int)
        for (L, it) in set((int(x[0]), int(x[1])) for x in e):
            idx = np.where((e[:, 0] == L) & (e[:, 1] == it))[0]; q = e[idx]
            r = K.S.run(_lay_acc(FIN, L, bool(it)), q[:, 2], q[:, 3], A2=q[:, 4], B2=q[:, 5], A3=q[:, 6] + d, B3=q[:, 6] + d + n, maxf=4000); res[idx] = r['res']
        print('push d %d n %d' % (d, n), 'goal %.3f' % (res == 1).mean(), 'goal among nopush-wins %.3f' % (res[base] == 1).mean())
if __name__ == '__main__' and sys.argv[1] == 'harness':  # python t96x.py harness out.json n — 진입 n줄(약화 1/4) + 피날레 안에서 밀기 8줄
    e = E(); o = K.run_rows(lambda L, it: _lay_acc(FIN, L, it), e); rng = np.random.default_rng(0); n = int(sys.argv[3])
    ib = np.where(e[:, 1] == 0)[0]; ii = np.where(e[:, 1] == 1)[0]
    idx = sorted(rng.choice(ib, n - n//4, replace=False).tolist() + rng.choice(ii, n//4, replace=False).tolist()); out = []
    for i in idx:
        L, it, a, b, a2, b2 = (int(v) for v in e[i, :6])
        out.append(dict(L=L, item=bool(it), thrust=[L + a, L + b, L + a2, L + b2], res=K.NAMES.get(int(o['res'][i])), fr=int(o['fr'][i]) + L + 1, star=bool(o['got'][i]), age=int(o['fr'][i] - e[i, 6])))
    for i, (d, nn) in zip(idx[:8], ((0, 12), (0, 30), (20, 30), (40, 30), (60, 12), (10, 60), (5, 6), (30, 20))):
        L, it, a, b, a2, b2 = (int(v) for v in e[i, :6]); fe = int(e[i, 6])
        r = K.S.run(_lay_acc(FIN, L, bool(it)), [a], [b], A2=[a2], B2=[b2], A3=[fe + d], B3=[fe + d + nn], maxf=4000)
        out.append(dict(L=L, item=bool(it), thrust=[L + a, L + b, L + a2, L + b2, L + fe + d, L + fe + d + nn], res=K.NAMES.get(int(r['res'][0])),
                        fr=int(r['fr'][0]) + L + 1, star=bool(r['got'][0]), push=[d, nn], age=int(r['fr'][0] - fe)))
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})
