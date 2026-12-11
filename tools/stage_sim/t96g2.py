# T96g2 Stage 55 피날레를 마그네타로 다시(INBOX 2026-12-11): SGR 링(몸체 40 → 영향권 200, 5 px/프레임, 300 중 32프레임)에 안 죽게
#  링 위상(sgr_phase)·자리를 고른다. sim27(t96g 함수에 sim27을 끼움). 표본 = t96g.sample55(퍼즐 표에서 피날레 진입 원소, 추진은 진입에서 자름).
#  사용: python t96g2.py base | phase <json F> | search <seed> <sec> | mixed <seed> <sec>   (NUMBA_NUM_THREADS=8)
import os, sys, json, time, numpy as np
import sim27, t96g as G
G.sim24 = sim27
CACHE = '_t96g2_s55.json'

def sample():
    if os.path.exists(CACHE): return {None if k == 'none' else k: v for k, v in json.load(open(CACHE)).items()}
    S = G.sample55(n=3000); json.dump({('none' if k is None else k): v for k, v in S.items()}, open(CACHE, 'w')); return S

def goal(F, S, ring=True):
    s0 = sim27.SGR_STEP
    if not ring: sim27.SGR_STEP = 1e-6
    try: O = G.run55(F['P'], F['wind'], F['G'], S, wb_x=F['wb_x'])
    finally: sim27.SGR_STEP = s0
    n = sum(len(v) for v in S.values()); w = sum(int((o['res'] == 1).sum()) for o in O.values())
    if os.environ.get('SCORE') == 'min': w = min(float((o['res'] == 1).mean()) for o in O.values())*n  # 기본·지름길 중 낮은 쪽
    codes = {}
    for o in O.values():
        for k, v in zip(*np.unique(o['res'][o['res'] != 1], return_counts=True)): codes[G.CODE.get(int(k), int(k))] = codes.get(G.CODE.get(int(k), int(k)), 0) + int(v)
    sol = [int(O[None]['res'][0]), int(O[None]['res'][1]), int(O['gravity_off']['res'][0])]
    return w/n, codes, sol

def tune_phase(F, S, step=5, passes=2):
    """마그네타(ab == magnetar)마다 위상(초)을 0~5 훑어 최고로 — 하나씩, passes번."""
    F = json.loads(json.dumps(F)); idx = [i for i, p in enumerate(F['P']) if p.get('ab') == 'magnetar']
    for _ in range(passes):
        for i in idx:
            best = (-1, 0)
            for k in range(0, 300, step):
                F['P'][i]['phase'] = k/60.0; g = goal(F, S)[0]
                if g > best[0]: best = (g, k)
            F['P'][i]['phase'] = best[1]/60.0
    return F, goal(F, S)

PICK = {"P": [{"cls": 0, "p": [1947, 481], "ab": "magnetar", "spin": -1, "phase": 1.6833333333333333}, {"cls": 0, "p": [2123, 270], "ab": "magnetar", "spin": 1, "phase": 1.1833333333333333},
              {"cls": 0, "p": [2263, 488], "ab": "magnetar", "spin": -1, "phase": 0.6666666666666666}, {"cls": 0, "p": [2429, 245], "ab": "magnetar", "spin": 1, "phase": 0.05}], "wind": [], "G": [2542, 328], "wb_x": 2761}
# 위상(초) = 101/71/40/3 프레임 ÷ 60. 엔진 sgr_phase에 같은 초를 넣는다.

def sub(S, n):
    return {k: v[:n] for k, v in S.items()}

def bad_sets(F, S):
    """링 끈 궤적(링은 길을 안 바꾸고 죽이기만 함) → 원소마다 마그네타 j의 '죽는 위상'(프레임 0~299) 표. 반환 (ok[n], bad[j][n,300], 마그 번호)."""
    s0 = sim27.SGR_STEP; sim27.SGR_STEP = 1e-6
    try: O = G.run55(F['P'], F['wind'], F['G'], S, trace=True, wb_x=F['wb_x'])
    finally: sim27.SGR_STEP = s0
    mi = [i for i, p in enumerate(F['P']) if p.get('ab') == 'magnetar']; oks = []; bads = [[] for _ in mi]
    for it, o in O.items():
        T = np.asarray(o['tr'])[:, :2, :]; sh = np.array([r[0] for r in S[it]]); n = T.shape[2]
        dn = np.where(o['res'] != 0, o['fr'], T.shape[0]); oks.append(o['res'] == 1)
        fr = np.arange(T.shape[0])[:, None]; alive = fr <= dn[None, :] + 1
        for q, i in enumerate(mi):
            px, py = F['P'][i]['p']; d = np.hypot(T[:, 0] - px, T[:, 1] - py)
            dp = np.vstack([d[:1], d[:-1]]); lo = np.minimum(d, dp); hi = np.maximum(d, dp)
            B = np.zeros((n, 300), bool)
            for k in range(32):
                R1 = 40 + 5*k; m = alive & (R1 + 8 >= lo) & (R1 - 13 <= hi)
                f, e = np.nonzero(m); B[e, (k - f - sh[e]) % 300] = True
            bads[q].append(B)
    return np.concatenate(oks), [np.concatenate(b) for b in bads], mi

def fit_phase(ok, bads, iters=3):
    ph = [0]*len(bads)
    for _ in range(iters):
        for q in range(len(bads)):
            safe = ok.copy()
            for r in range(len(bads)):
                if r != q: safe &= ~bads[r][np.arange(len(ok)), ph[r]]
            cnt = (safe[:, None] & ~bads[q]).sum(0); ph[q] = int(np.argmax(cnt))
    safe = ok.copy()
    for r in range(len(bads)): safe &= ~bads[r][np.arange(len(ok)), ph[r]]
    return ph, safe.mean()

def with_phase(F, mi, ph):
    F = json.loads(json.dumps(F))
    for i, k in zip(mi, ph): F['P'][i]['phase'] = k/60.0
    return F

if __name__ == '__main__':
    a = sys.argv[1]; S = sample(); t0 = time.time()
    print('sample', {k: len(v) for k, v in S.items()}, '%.0fs' % (time.time() - t0), flush=True)
    if a == 'base':
        for nm, F in (('old magnetars', G.FIN55_OLD), ('T96g mag planets', G.FIN55)):
            print(nm, 'ring on', goal(F, S), 'ring off', goal(F, S, ring=False)[:2], '%.0fs' % (time.time() - t0), flush=True)
        F, r = tune_phase(G.FIN55_OLD, S, step=10, passes=1)
        print('old + tuned phase', r, [p['phase'] for p in F['P']], '%.0fs' % (time.time() - t0))
    if a == 'fit':
        F = json.loads(sys.argv[2]) if len(sys.argv) > 2 else G.FIN55_OLD
        ok, bads, mi = bad_sets(F, S); ph, est = fit_phase(ok, bads)
        F2 = with_phase(F, mi, ph); print('ring-off', ok.mean(), 'est', est, 'ph', ph, 'real', goal(F2, S), '%.0fs' % (time.time() - t0)); print(json.dumps(F2))
    if a in ('search', 'mixed'):  # search <seed> <sec> [mode]: 무작위 자리 → 링 끈 궤적으로 Goal 고르기 → 위상 맞춤 → 추정 높은 순
        rng = np.random.default_rng(int(sys.argv[2])); lim = float(sys.argv[3]); St = sub(S, 500); out = []; n = 0
        while time.time() - t0 < lim:
            x = 1770.0 + (rng.uniform(0, 220) if a == 'search' else 0.0); P = []; s0 = rng.choice([-1, 1]); sp0 = int(rng.choice([-1, 1])); npl = 4; side_by = a == 'search' and rng.random() < 0.3
            mg = set(range(4)) if a == 'search' else ({0, 1} if rng.random() < 0.5 else {2, 3})
            for i in range(npl):
                if side_by and i % 2 == 1: x += rng.uniform(-30, 30)
                else: x += rng.uniform(140, 240)
                side = s0*(1 if i % 2 == 0 else -1)
                P.append(dict(cls=0, p=[round(x), round(372 + side*rng.uniform(60, 130) + rng.uniform(-30, 30))], ab='magnetar' if i in mg else 'mag',
                              spin=sp0*(1 if (i % 2 == 0 or side_by) else -1), phase=0.0))
            wind = []
            if rng.random() < 0.4:
                wi = int(rng.integers(0, npl - 1)); wx = (P[wi]['p'][0] + P[wi + 1]['p'][0])/2
                wind = [dict(p=[round(wx), 372 + round(rng.uniform(-60, 60))], size=[200, 140], ang=float(rng.uniform(-25, 25)), acc=120)]
            wb_x = round(max(p['p'][0] for p in P) + 320); n += 1
            s0_ = sim27.SGR_STEP; sim27.SGR_STEP = 1e-6
            try: Ot = G.run55(P, wind, (-9999, 0), {k: v[:300] for k, v in St.items()}, trace=True, wb_x=wb_x)
            finally: sim27.SGR_STEP = s0_
            c, q = G.pick_goal(Ot, max(p['p'][0] for p in P) + 40, wb_x)
            if q is None or c < 0.8*600: continue
            F = dict(P=P, wind=wind, G=[round(float(q[0])), round(float(q[1]))], wb_x=wb_x)
            ok, bads, mi = bad_sets(F, St); ph, est = fit_phase(ok, bads)
            if est < 0.75: continue
            F = with_phase(F, mi, ph); out.append((est, ok.mean(), F)); print('%.3f %.3f' % (est, ok.mean()), json.dumps(F), flush=True)
        out.sort(key=lambda t: -t[0]); print('tried', n)
        for e, o, F in out[:5]: print('TOP %.3f %.3f' % (e, o), json.dumps(F))
    if a == 'refine':  # refine <seed> <sec> '<F json>': 자리·Goal·바람 흔들기 + 위상 다시 맞춤, 점수 = 실제 입력 없이 Goal(전체 표본)
        rng = np.random.default_rng(int(sys.argv[2])); lim = float(sys.argv[3]); best = json.loads(sys.argv[4])
        ok, bads, mi = bad_sets(best, S); ph, _ = fit_phase(ok, bads); best = with_phase(best, mi, ph); bg = goal(best, S)[0]; print('start', bg, flush=True)
        while time.time() - t0 < lim:
            F = json.loads(json.dumps(best)); m = int(rng.integers(1, 4))
            for _ in range(m):
                c = int(rng.integers(0, len(F['P']) + 1 + len(F['wind'])))
                if c < len(F['P']): F['P'][c]['p'] = [F['P'][c]['p'][0] + int(rng.integers(-20, 21)), F['P'][c]['p'][1] + int(rng.integers(-20, 21))]
                elif c == len(F['P']): F['G'] = [F['G'][0] + int(rng.integers(-25, 26)), F['G'][1] + int(rng.integers(-25, 26))]
                else: w = F['wind'][0]; w['p'] = [w['p'][0] + int(rng.integers(-25, 26)), w['p'][1] + int(rng.integers(-25, 26))]; w['ang'] = w['ang'] + float(rng.uniform(-6, 6))
            ok, bads, mi = bad_sets(F, S); ph, est = fit_phase(ok, bads)
            if est < bg - 0.04: continue
            F = with_phase(F, mi, ph); g = goal(F, S)
            if g[0] > bg: best, bg = F, g[0]; print('%.4f' % bg, g[1], g[2], json.dumps(F), flush=True)
        print('BEST %.4f' % bg, json.dumps(best))
    if a == 'check':  # check '<F json>': 전체 표 입력 없이 Goal(t96g.s55) · 퍼즐 그대로(문 밖 WIN·끝없음) · 하나씩 빼기·능력 끔 · 저장 해법
        F = json.loads(sys.argv[2]) if len(sys.argv) > 2 else PICK
        G.s55(F)
        for nm, F_ in (('T96g', G.FIN55), ('new', F)):
            lay = G.lay55(F_); Ls = np.arange(0, 300, 2); N1s = np.arange(0, 46); N2s = np.arange(0, 46, 2); D2s = np.array([0, 10, 20, 30, 40])
            for it in (None, 'gravity_off'):
                l0 = dict(lay, planets=[dict(lay['planets'][0], item=it)] + lay['planets'][1:]) if it else lay
                c = G.chf55(l0, N1s); LL, I1, DD, NN = (v.ravel() for v in np.meshgrid(Ls, np.arange(len(N1s)), D2s, N2s, indexing='ij'))
                AA = c[I1] + 1 + DD; o = sim27.run(l0, np.zeros(len(LL), int), N1s[I1], L=0, A2=AA, B2=AA + NN, maxf=1600, shift=LL)
                print(nm, it, 'WIN', int((o['res'] == 1).sum()), 'WIN without entry', int(((o['res'] == 1) & (o['fin_f'] < 0)).sum()), 'endless', int((o['res'] == 0).sum()), 'entered', int((o['fin_f'] >= 0).sum()), flush=True)
        print('goal', goal(F, S))
        for i in range(len(F['P'])):
            Fd = dict(F, P=[p for j, p in enumerate(F['P']) if j != i]); Fo = dict(F, P=[dict(p, item='ability_off') if j == i else p for j, p in enumerate(F['P'])])
            print('drop', i, round(goal(Fd, S)[0], 3), 'ability off', i, round(goal(Fo, S)[0], 3), flush=True)
        print('all ability off', round(goal(dict(F, P=[dict(p, item='ability_off') for p in F['P']]), S)[0], 3), 'ring off', round(goal(F, S, ring=False)[0], 3))
        for it, rows in (('base', (200, 36, 155, 174)), ('star', (200, 24, 189, 219)), ('item', (200, 45, 5000, 5000))):
            lay = G.lay55(F)
            if it == 'item': lay['planets'] = [dict(lay['planets'][0], item='gravity_off')] + lay['planets'][1:]
            o = sim27.run(lay, [0], [rows[1]], L=0, A2=np.array([rows[2]]), B2=np.array([rows[3]]), maxf=2400, shift=[rows[0]])
            print(it, G.CODE.get(int(o['res'][0])), 'fr', int(o['fr'][0]), 'star', bool(o['got'][0]), 'fin_f', int(o['fin_f'][0]), 'fuel %.3f' % o['fuel'][0])
    if a == 'phase':
        F, r = tune_phase(json.loads(sys.argv[2]), S); print(r, json.dumps(F))
