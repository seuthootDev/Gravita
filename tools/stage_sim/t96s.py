# T96s Stage 20 피날레 다시: 일렬 홈통(T96k) 대신 굽이·핀볼식 튕김. 퍼즐·진입 = t96k 그대로(옛 Goal 웜홀 입구 판정 26).
import sys, numpy as np, sim26 as S, t96k as K
LF = K.LF; NAMES = K.NAMES

def noinput():
    o = K.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]
    return o['A'][w], np.minimum(o['B'][w], r0['fr'][w]), r0['got'][w], r0['fr'][w], (o['A'][w]-LF) < 20

def bare(X=(1300, 400), W=2400, H=1400):
    lay = K.old_lay(); lay['wb'] = (0, -400, W, H); lay['G'] = None
    lay['worm'] = [dict(p=(84, 300), partner=1, off=(0.0, 0.0), r=26.0), dict(p=X, partner=0, off=(0.0, 0.0))]
    return lay

if __name__ == '__main__' and sys.argv[1] == 'fan':
    A, Bc, got, fr, base = noinput(); X = (1300, 400); lay = bare(X)
    o = S.run(lay, A, Bc, L=LF, maxf=LF+int(fr.max())+40, trace=True); T = np.array([np.stack(t) for t in o['tr']])
    P = np.array([T[min(int(fr[k])-LF+1, T.shape[0]-1), :, k] for k in range(len(A))])
    print('res', {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(o['res'], return_counts=True))}, 'warped', int(o['warped'].sum()))
    ang = np.degrees(np.arctan2(P[:, 3], P[:, 2])); sp = np.hypot(P[:, 2], P[:, 3])
    print('pos x %.1f..%.1f y %.1f..%.1f' % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()))
    for nm, m in (('base', base), ('late', ~base), ('star', got)):
        print(nm, m.sum(), 'ang', np.round(np.percentile(ang[m], [0, 50, 100]), 1), 'sp', np.round(np.percentile(sp[m], [0, 50, 100])))

# --- 핀볼 상자 탐색: 닫힌 상자(판 4장) + 안에 흩은 범퍼 + 김 렌즈가 상자 안에 오는 화염·얼음 S 쌍 ---
def seg_d(p, b):
    c = np.array(b['p']); u = np.array([np.cos(b['ang']), np.sin(b['ang'])]); d = np.asarray(p, float) - c
    t = np.clip(d @ u, -b['len']/2, b['len']/2); return float(np.hypot(*(d - t*u)))

def box_lay(X, x0, x1, y0, y1, bumps, pairs, G):
    lay = K.old_lay()
    lay['worm'] = [dict(p=(84, 300), partner=1, off=(0.0, 0.0), r=26.0), dict(p=tuple(map(float, X)), partner=0, off=(0.0, 0.0))]
    cx, cy = (x0+x1)/2, (y0+y1)/2
    R = [dict(p=(float(x0), cy), ang=-1.5708, len=float(y1-y0)+8), dict(p=(float(x1), cy), ang=-1.5708, len=float(y1-y0)+8),
         dict(p=(cx, float(y0)), ang=0.0, len=float(x1-x0)+8), dict(p=(cx, float(y1)), ang=0.0, len=float(x1-x0)+8)]
    lay['refl'] = R + [dict(p=(round(b[0], 1), round(b[1], 1)), ang=round(b[2], 4), len=round(b[3], 1)) for b in bumps]
    P = []
    for (c, a, D, fl) in pairs:
        u = np.array([np.cos(a), np.sin(a)]); pf = np.asarray(c) + u*D/2*fl; pi = np.asarray(c) - u*D/2*fl
        P += [dict(p=(round(float(pf[0]), 1), round(float(pf[1]), 1)), cls=0, ab='fire'), dict(p=(round(float(pi[0]), 1), round(float(pi[1]), 1)), cls=0, ab='ice')]
    lay['planets'] = lay['planets'] + P; lay['G'] = (float(round(G[0])), float(round(G[1])))
    xs = [p['p'][0] for p in P] + [x1]
    lay['wb'] = (0, 0, int(np.ceil((max(xs)+120)/8)*8), 648)
    return lay

def rnd_box(rng):
    w = rng.uniform(150, 300); h = rng.uniform(380, 560); y1 = rng.uniform(560, 610); y0 = max(30.0, y1 - h)
    x0 = rng.uniform(1300, 1450); x1 = x0 + w
    X = (rng.uniform(x0+30, x1-30), rng.uniform(y1-70, y1-30))
    G = (rng.uniform(x0+30, x1-30), rng.uniform(y0+30, y0+(y1-y0)*0.45))
    bumps = []
    for _ in range(int(rng.integers(2, 6))):
        for _t in range(20):
            b = (rng.uniform(x0+25, x1-25), rng.uniform(y0+25, y1-25), rng.uniform(-np.pi/2, np.pi/2), rng.uniform(40, 100))
            bd = dict(p=b[:2], ang=b[2], len=b[3])
            if seg_d(X, bd) > 45 and seg_d(G, bd) > 45: bumps.append(b); break
    pairs = []; kw = dict(X=X, x0=x0, x1=x1, y0=y0, y1=y1, bumps=bumps, pairs=pairs, G=G)
    for _ in range(int(rng.integers(2, 5))):
        for _t in range(40):
            pr = ((rng.uniform(x0, x1), rng.uniform(y0, y1)), rng.uniform(0, np.pi), rng.uniform(150, 210), 1 if rng.random() < .5 else -1)
            if valid(box_lay(**dict(kw, pairs=pairs + [pr]))): pairs.append(pr); break
    return kw

def valid(lay):
    for p in lay['planets'][2:]:
        if p['p'][1] < 45 or p['p'][1] > 603: return False
        if any(seg_d(p['p'], b) < 52 for b in lay['refl']): return False
        if np.hypot(p['p'][0]-lay['G'][0], p['p'][1]-lay['G'][1]) < 80: return False
        if np.hypot(p['p'][0]-lay['worm'][1]['p'][0], p['p'][1]-lay['worm'][1]['p'][1]) < 80: return False
    return True

def evl(lay, A, Bc, base, maxf=LF+3000):
    q = S.run(lay, A, Bc, L=LF, maxf=maxf); win = q['res'] == 1
    return float(win.mean()), float(win[base].mean()), float(win[~base].mean()), q

if __name__ == '__main__' and sys.argv[1] == 'box':
    import time, pickle
    seed, cnt = int(sys.argv[2]), int(sys.argv[3]); rng = np.random.default_rng(seed)
    A, Bc, got, fr, base = noinput(); t0 = time.time(); out = []
    for i in range(cnt):
        kw = rnd_box(rng); lay = box_lay(**kw)
        if not valid(lay): continue
        a, b, l, q = evl(lay, A, Bc, base); win = q['res'] == 1
        fa = (q['fr'] - fr)[win]; st = q['steam_f'][win]
        out.append((a, b, l, float(np.median(st/np.maximum(fa, 1))) if win.any() else 0, float(np.median(q['bounces'][win])) if win.any() else 0, kw))
        if time.time() - t0 > 260: break
    out.sort(key=lambda t: (-t[0], -t[3]))
    print('tried', len(out), '%.0fs' % (time.time()-t0))
    pickle.dump(out[:30], open('_t96s_box_%d.pkl' % seed, 'wb'))
    for t in out[:8]: print('all %.3f base %.3f late %.3f steamfrac %.2f bounces %.0f' % t[:5], 'bumps', len(t[5]['bumps']), 'pairs', len(t[5]['pairs']))

# --- 굽은 홈통(지그재그): 꺾은선 축 + 양 벽(마이터 이음) + 양 끝 판 + 마디마다 좌우 번갈아 화염·얼음 S 쌍 ---
def _miter(pts, off):
    pts = [np.asarray(p, float) for p in pts]; out = []
    for i, p in enumerate(pts):
        ns = []
        for j in (i-1, i):
            if 0 <= j < len(pts)-1:
                d = pts[j+1]-pts[j]; d /= np.hypot(*d); ns.append(np.array([-d[1], d[0]]))
        if len(ns) == 1: out.append(p + ns[0]*off)
        else:
            m = ns[0]+ns[1]; m /= np.hypot(*m); out.append(p + m*off/max(m @ ns[0], 0.3))
    return out

def bd(a, b, ext=0.0):
    a = np.asarray(a, float); b = np.asarray(b, float); c = (a+b)/2; v = b-a
    return dict(p=(round(float(c[0]), 1), round(float(c[1]), 1)), ang=round(float(np.arctan2(v[1], v[0])), 4), len=round(float(np.hypot(*v)+ext), 1))

def zig(X, angs, lens, w, bot, sp, s0, gap, gy, ext=4.0, pair_cls=0, skip_inner=True):
    """X = 출구(첫 마디 시작에서 bot 위), angs = 마디 방향(도, 위 = -90), lens = 마디 길이, sp = 쌍 간격(축 길이), s0 = 첫 쌍,
    gap = 벽에서 몸체 표면까지 틈, gy = Goal = 끝에서 축 따라 뒤로 gy."""
    u0 = np.array([np.cos(np.radians(angs[0])), np.sin(np.radians(angs[0]))])
    P = [np.asarray(X, float) - u0*bot]
    for a, L in zip(angs, lens): P.append(P[-1] + L*np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]))
    Lw = _miter(P, w/2); Rw = _miter(P, -w/2)
    R = [bd(Lw[i], Lw[i+1], ext) for i in range(len(P)-1)] + [bd(Rw[i], Rw[i+1], ext) for i in range(len(P)-1)]
    R += [bd(Lw[0], Rw[0], 8), bd(Lw[-1], Rw[-1], 8)]
    lay = K.old_lay()
    lay['worm'] = [dict(p=(84, 300), partner=1, off=(0.0, 0.0), r=26.0), dict(p=tuple(map(float, X)), partner=0, off=(0.0, 0.0))]
    lay['refl'] = R
    # 축 따라 s0, s0+sp, ... 자리에 쌍(좌우 번갈아)
    seglen = np.cumsum([0] + list(lens)); tot = seglen[-1]; Pl = []; s = s0; k = 0
    while s < tot - 30:
        i = int(np.searchsorted(seglen, s, side='right') - 1); i = min(i, len(lens)-1)
        d = (P[i+1]-P[i])/lens[i]; nrm = np.array([-d[1], d[0]]); c = P[i] + d*(s - seglen[i]); side = 1 if k % 2 == 0 else -1
        off = w/2 + gap + 40
        pf = tuple(np.round(c + side*nrm*off, 1)); pi = tuple(np.round(c - side*nrm*off, 1))
        okp = all(45 <= q[1] <= HH[0]-45 and all(seg_d(q, b) >= 50 for b in R) and all(np.hypot(q[0]-o['p'][0], q[1]-o['p'][1]) >= 90 for o in Pl) for q in (pf, pi))
        if okp:
            Pl.append(dict(p=pf, cls=pair_cls, ab='fire')); Pl.append(dict(p=pi, cls=pair_cls, ab='ice')); k += 1
        s += sp
    lay['planets'] = lay['planets'] + Pl
    ue = (P[-1]-P[-2]); ue /= np.hypot(*ue); g = P[-1] - ue*gy; lay['G'] = (float(round(g[0])), float(round(g[1])))
    xs = [p['p'][0] for p in Pl] + [q[0] for q in Lw + Rw]
    lay['wb'] = (0, 0, int(np.ceil((max(xs)+120)/8)*8), HH[0]); lay['_axis'] = [tuple(map(float, p)) for p in P]
    return lay

def zig_ok(lay, npair=3):
    """쌍 npair개 이상(벽·맵·서로 겹치는 쌍은 zig가 뺌), 판이 맵 안."""
    if len(lay['planets']) - 2 < 2*npair: return False
    for p in lay['planets'][2:]:
        if p['p'][1] < 45 or p['p'][1] > HH[0]-45: return False
        if any(seg_d(p['p'], b) < 50 for b in lay['refl']): return False
    for p in lay['planets'][2:]:
        for q in lay['planets'][2:]:
            if p is not q and np.hypot(p['p'][0]-q['p'][0], p['p'][1]-q['p'][1]) < 90: return False
    ys = [b['p'][1] for b in lay['refl']]
    return min(ys) > 20 and max(ys) < HH[0]-20

NSEG = [2, 4]; TILT = [25, 60]; HH = [648]
def rnd_zig(rng):
    n = int(rng.integers(*NSEG)); sgn = 1 if rng.random() < .5 else -1; angs = []
    for i in range(n):
        tilt = rng.uniform(*TILT); angs.append(-90 + sgn*tilt*(1 if i % 2 == 0 else -1))
    lens = [rng.uniform(160, 300) for _ in range(n)]
    return dict(X=(rng.uniform(1300, 1500), rng.uniform(HH[0]-128, HH[0]-68)), angs=angs, lens=lens, w=rng.uniform(52, 80), bot=rng.uniform(25, 50),
                sp=rng.uniform(90, 140), s0=rng.uniform(20, 80), gap=rng.uniform(6, 20), gy=rng.uniform(25, 60))

if __name__ == '__main__' and sys.argv[1] == 'zig':
    import time, pickle
    seed, cnt = int(sys.argv[2]), int(sys.argv[3]); rng = np.random.default_rng(seed)
    if len(sys.argv) > 4: NSEG[:] = [int(sys.argv[4]), int(sys.argv[4])+1]; TILT[:] = [float(sys.argv[5]), float(sys.argv[6])]; HH[0] = int(sys.argv[7]) if len(sys.argv) > 7 else 648
    A, Bc, got, fr, base = noinput(); t0 = time.time(); out = []; nv = 0
    for i in range(cnt):
        kw = rnd_zig(rng); lay = zig(**kw)
        if not zig_ok(lay): continue
        nv += 1; a, b, l, q = evl(lay, A, Bc, base); win = q['res'] == 1
        fa = (q['fr'] - fr)[win]; st = q['steam_f'][win]
        out.append((a, b, l, float(np.median(st/np.maximum(fa, 1))) if win.any() else 0, float(np.median(q['bounces'][win])) if win.any() else 0, kw))
        if time.time() - t0 > 260: break
    out.sort(key=lambda t: (-t[0], -t[3]))
    print('tried', i+1, 'valid', nv, '%.0fs' % (time.time()-t0))
    for nseg in (2, 3):
        print('--', nseg, 'segments')
        for t in [t for t in out if len(t[5]['angs']) == nseg and t[0] >= 0.9][:8] or [t for t in out if len(t[5]['angs']) == nseg][:3]:
            print('all %.3f base %.3f late %.3f steamfrac %.2f bounces %.0f' % t[:5], 'angs', np.round(t[5]['angs']), 'lens', np.round(t[5]['lens']), 'w %.0f gap %.0f sp %.0f' % (t[5]['w'], t[5]['gap'], t[5]['sp']))
    out.sort(key=lambda t: (-(t[0] >= 0.95), -t[3])); pickle.dump(out[:40] + [t for t in out if len(t[5]['angs']) == 3][:40], open('_t96s_zig_%d.pkl' % seed, 'wb'))

DMIN = [0.0]
def perturb(kw, rng, s=1.0):
    k = dict(kw); k['angs'] = [a + rng.normal(0, 3*s) for a in kw['angs']]; k['lens'] = [L + rng.normal(0, 10*s) for L in kw['lens']]
    k['X'] = (kw['X'][0] + rng.normal(0, 8*s), kw['X'][1] + rng.normal(0, 8*s))
    for nm, sd in (('w', 3), ('bot', 3), ('sp', 5), ('s0', 6), ('gap', 2), ('gy', 4)): k[nm] = kw[nm] + rng.normal(0, sd*s)
    k['w'] = max(k['w'], 48); k['gap'] = max(k['gap'], 4); k['bot'] = max(k['bot'], 22); k['gy'] = max(k['gy'], 22)
    return k

def rkw(kw):
    r = lambda v: round(float(v), 1)
    return {k: ((r(v[0]), r(v[1])) if k == 'X' else [r(x) for x in v] if isinstance(v, list) else r(v)) for k, v in kw.items()}

GMIN = [38.0]; SW = [0.25]; ROB = [False]
def score(kw, A, Bc, fr, base, npair=3):
    kw = rkw(kw); lay = zig(**kw)
    dG = min(seg_d(lay['G'], b) for b in lay['refl'])
    if not zig_ok(lay, npair): return -1, None
    a, b, l, q = evl(lay, A, Bc, base); win = q['res'] == 1
    if ROB[0]:  # 견고성: 출구 ±1.5 흔든 둘의 최소 승률, 끝 열·피날레 길이 벌점
        for dx, dy in ((1.5, -1.0), (-1.5, 1.0)):
            l2 = zig(**dict(kw, X=(kw['X'][0]+dx, kw['X'][1]+dy))); l2['wb'] = lay['wb']; a = min(a, evl(l2, A, Bc, base)[0])
        a -= 0.5*max(0.0, float(q['heat'].max()) - 0.6) + 0.002*max(0.0, float((q['fr']-fr).max()) - 220)
    sf = float(np.median(q['steam_f'][win]/np.maximum((q['fr']-fr)[win], 1))) if win.any() else 0
    dmin = min(abs(kw['angs'][i+1]-kw['angs'][i]) for i in range(len(kw['angs'])-1))
    return a + SW[0]*sf - max(0.0, DMIN[0]-dmin)/DMIN[0] - max(0.0, GMIN[0]-dG)/10, (a, b, l, sf, float(np.median(q['bounces'][win])) if win.any() else 0)

if __name__ == '__main__' and sys.argv[1] == 'refine':
    import time, pickle
    src, idx, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); HH[0] = int(sys.argv[5]) if len(sys.argv) > 5 else 648
    DMIN[0] = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0; SW[0] = float(sys.argv[8]) if len(sys.argv) > 8 else 0.25; ROB[0] = len(sys.argv) > 9
    L = pickle.load(open(src, 'rb'))
    kw = L[idx][5] if isinstance(L, list) else L
    rng = np.random.default_rng(seed); A, Bc, got, fr, base = noinput(); t0 = time.time()
    best, info = score(kw, A, Bc, fr, base); print('start', round(best, 3), info)
    while time.time() - t0 < 250:
        k = perturb(kw, rng, rng.choice([0.3, 1.0, 2.0])); sc, inf = score(k, A, Bc, fr, base)
        if sc > best: best, info, kw = sc, inf, k
    print('best %.3f' % best, 'all %.3f base %.3f late %.3f steamfrac %.2f bounces %.0f' % info)
    kw = rkw(kw); print(kw, 'dG %.1f' % min(seg_d(zig(**kw)['G'], b) for b in zig(**kw)['refl']))
    pickle.dump(kw, open(sys.argv[6] if len(sys.argv) > 6 else '_t96s_ref.pkl', 'wb'))

def fin_lay():
    """T96s 최종 배치(zig 탐색 seed 4 → refine: 꺾임 ≥ 70°, 값 0.1 반올림, Goal이 모든 벽에서 ≥ 38 — 벽 밖 길이 Goal 판정 44에 안 닿게)."""
    return zig(**FIN)
FIN = dict(X=(1478.4, 596.1), angs=[-36.9, -107.5, -37.0], lens=[157.5, 225.7, 230.7], w=76.9, bot=26.1, sp=108.3, s0=13.7, gap=10.2, gy=40.2)

if __name__ == '__main__' and sys.argv[1] == 'check':
    import t96k_chute as C
    lay = fin_lay(); A, Bc, got, fr, base = noinput(); o = K.old_sets()
    print('wb', lay['wb'], 'G', lay['G'], 'X', lay['worm'][1]['p'])
    for b in lay['refl']: print(' refl', b)
    for p in lay['planets'][2:]: print(' planet', p)
    for nm, BB in (('noinput', Bc), ('with_input', o['B'][np.where(o['r0']['res'] == 1)[0]])):
        q = S.run(lay, A, BB, L=LF, maxf=LF+3000); win = q['res'] == 1
        print(nm, {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}, 'base %d/%d late %d/%d star %d/%d' % (win[base].sum(), base.sum(), win[~base].sum(), (~base).sum(), (win & got & q['got']).sum(), got.sum()))
        if nm == 'noinput':
            fa = q['fr']-fr; print('  finale frames', np.percentile(fa, [0, 50, 100]), 'steam', np.percentile(q['steam_f'], [0, 50, 100]), 'frost max', int(q['frost_f'].max()),
                  'peak heat max %.2f' % q['peak_heat'].max(), 'bounces', np.percentile(q['bounces'], [0, 50, 100]))
    print('puzzle', C.puzzle_check(lay))
    for nm, a, b in (('base', 39, 87), ('star', 41, 88), ('idle', 0, 0), ('early hold', 30, 84), ('short', 40, 70), ('late', 50, 104), ('hold', 40, 94)):
        r = S.run(lay, [a], [b], L=LF, maxf=4000)
        print(nm, NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'steam', int(r['steam_f'][0]), 'bounces', int(r['bounces'][0]), 'warp', int(r['warped'][0]), 'fuel %.2f' % r['fuel'][0])
    # 출구 자리 흔들기(±20): 새 WIN이 이웃에서도 0인지
    import itertools
    for dx, dy in itertools.product((-3, 0, 3), (-3, 0, 3)):
        l2 = zig(**dict(FIN, X=(FIN['X'][0]+dx, FIN['X'][1]+dy)))
        l2['wb'] = lay['wb']; q = S.run(l2, A, Bc, L=LF, maxf=LF+3000); print(' jitter', dx, dy, 'win %.3f' % (q['res'] == 1).mean())
