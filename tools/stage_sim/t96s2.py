# T96s2 Stage 20 피날레 다시(INBOX 2026-12-11): T96s Z 홈통 대신 띄엄띄엄 짧은 판 4~7장 + 화염·얼음 S 쌍.
# 퍼즐·진입 = t96k 그대로(옛 Goal 웜홀 입구 판정 26 → 출구 X). 판·쌍·출구·Goal을 모두 자유 변수로 두고 sim26으로 직접 탐색.
#  사용: python t96s2.py search <seed> <초> [시작 json] | one <json> | check [json] | harness <out.json>
import sys, os, json, time, numpy as np, sim26 as S, t96k as K, t96s as T, t96k_chute as C
LF = K.LF; NAMES = K.NAMES
GAP, LMIN, LMAX = 74.0, 35.0, 108.0
LIM = [int(os.environ.get('S2LIM', 1500))]; MAXF = [1500]; STM = [int(os.environ.get('S2STM', 10))]; NWW = [float(os.environ.get('S2NWW', 0.01))]; GX = [float(os.environ.get('S2GX', 150))]; BOW = [float(os.environ.get('S2BOW', 0.1))]

def build(P):
    """P: X, G, boards=[[x,y,ang(rad),len]], pairs=[[cx,cy,a(rad),D]] (D = 두 중심 사이, 화염 = c + u*D/2, 얼음 = c - u*D/2)."""
    lay = K.old_lay()
    lay['worm'] = [dict(p=(84, 300), partner=1, off=(0.0, 0.0), r=26.0), dict(p=(round(P['X'][0], 1), round(P['X'][1], 1)), partner=0, off=(0.0, 0.0))]
    lay['refl'] = [dict(p=(round(b[0], 1), round(b[1], 1)), ang=round(b[2], 4), len=round(b[3], 1)) for b in P['boards']]
    Pl = []
    for c in P['pairs']:
        u = np.array([np.cos(c[2]), np.sin(c[2])]); pf = np.array(c[:2]) + u*c[3]/2; pi = np.array(c[:2]) - u*c[3]/2
        Pl += [dict(p=(round(float(pf[0]), 1), round(float(pf[1]), 1)), cls=0, ab='fire'), dict(p=(round(float(pi[0]), 1), round(float(pi[1]), 1)), cls=0, ab='ice')]
    lay['planets'] = lay['planets'] + Pl; lay['G'] = (float(round(P['G'][0])), float(round(P['G'][1])))
    xs = [p['p'][0] + 40 for p in Pl] + [b[0] + b[3]/2 for b in P['boards']] + [P['G'][0], P['X'][0]]
    lay['wb'] = (0, 0, int(np.ceil((max(xs) + 120)/8)*8), 648)
    return lay

def segs(lay):
    out = []
    for b in lay['refl']:
        c = np.array(b['p']); t = np.array([np.cos(b['ang']), np.sin(b['ang'])]); out.append((c - t*b['len']/2, c + t*b['len']/2))
    return out

def _pd(p, s):
    v = s[1]-s[0]; k = np.clip((p-s[0]) @ v / (v @ v), 0, 1); return float(np.hypot(*(p - s[0] - k*v)))
def seg_dist(a, b): return min(_pd(a[0], b), _pd(a[1], b), _pd(b[0], a), _pd(b[1], a))

def mingap(lay):
    S_ = segs(lay); return min(seg_dist(S_[i], S_[j]) for i in range(len(S_)) for j in range(i+1, len(S_)))

def penalty(lay):
    S_ = segs(lay); pen = 0.0
    for b in lay['refl']: pen += max(0.0, b['len'] - LMAX)/50 + max(0.0, LMIN - b['len'])/50
    for i in range(len(S_)):
        for j in range(i+1, len(S_)):
            d = seg_dist(S_[i], S_[j])
            if d < GAP: pen += (GAP - d)/50 + 0.02  # 교차(거리 0)도 연속 벌점
    P = [np.array(p['p']) for p in lay['planets'][2:]]; X = np.array(lay['worm'][1]['p']); G = np.array(lay['G'])
    for p in P:
        pen += sum(max(0.0, 52 - _pd(p, s)) for s in S_)/50
        pen += max(0.0, 45 - p[1])/50 + max(0.0, p[1] - 603)/50 + max(0.0, 1250 - p[0])/50
        pen += max(0.0, 85 - np.hypot(*(p - X)))/50 + max(0.0, 85 - np.hypot(*(p - G)))/50
    for i in range(len(P)):
        for j in range(i+1, len(P)): pen += max(0.0, 92 - np.hypot(*(P[i] - P[j])))/50
    for s in S_:
        for e in s: pen += max(0.0, 25 - e[1])/50 + max(0.0, e[1] - 623)/50 + max(0.0, 1230 - e[0])/50
        pen += max(0.0, 40 - _pd(G, s))/20 + max(0.0, 30 - _pd(X, s))/50
    pen += max(0.0, 40 - G[1])/50 + max(0.0, G[1] - 608)/50 + max(0.0, 40 - X[1])/50 + max(0.0, X[1] - 608)/50
    pen += max(0.0, GX[0] - np.hypot(*(G - X)))/50
    return pen

_NI = {}
def ni():
    if not _NI:
        A, Bc, got, fr, base = T.noinput(); _NI.update(A=A, Bc=Bc, got=got, fr=fr, base=base)
    return _NI

def score(P):
    lay = build(P); pen = penalty(lay); d = ni(); r = right_set(); n0 = len(d['A'])
    qq = S.run(lay, np.concatenate([d['A'], r['A']]), np.concatenate([d['Bc'], r['B']]), L=LF, maxf=LF+MAXF[0])
    q = {k: (v[:n0] if hasattr(v, '__len__') and len(v) == n0 + r['n'] else v) for k, v in qq.items()}
    nw = int((qq['res'][n0:] == 1).sum()); pen += NWW[0]*nw; w = q['res'] == 1  # 끝없음은 1500에서 못 셈(아직 나는 중) — 채택 때 puzzle_ok(4000)로
    st = float((w & (q['steam_f'] >= STM[0])).mean()); bo = float((w & (q['bounces'] >= 2)).mean())  # 김 10프레임 이상 / 판 2번 이상
    sc = 0.5*float(w.mean()) + 0.1*float(np.minimum(q['steam_f'], 10).mean()/10) + 0.3*st + BOW[0]*bo - pen - 0.0005*max(0.0, float(np.median((q['fr']-d['fr'])[w])) - 300 if w.any() else 0)
    return sc, dict(win=round(float(w.mean()), 4), base=round(float(w[d['base']].mean()), 3), late=round(float(w[~d['base']].mean()), 3),
                    star=round(float(w[d['got']].mean()), 3), steam=round(st, 3), bo=round(bo, 3), nw=nw, pen=round(pen, 3), nb=len(P['boards'])), lay, q

def rnd(rng):
    X = [rng.uniform(1300, 1480), rng.uniform(250, 560)]
    G = [X[0] + rng.uniform(-150, 300), rng.uniform(60, 580)]
    nb = int(rng.integers(4, 8)); B = []
    for k in range(nb):
        if k < 2:  # 늦은 갈래(아래왼쪽 105~136°)를 받는 판
            th = np.radians(rng.uniform(105, 136)); r = rng.uniform(60, 180)
            B.append([X[0] + r*np.cos(th), X[1] + r*np.sin(th), rng.uniform(-np.pi/2, np.pi/2), rng.uniform(50, 100)])
        else:
            B.append([rng.uniform(1250, 1750), rng.uniform(40, 600), rng.uniform(-np.pi/2, np.pi/2), rng.uniform(50, 100)])
    while np.hypot(G[0]-X[0], G[1]-X[1]) < 300: G = [X[0] + rng.uniform(-150, 350), rng.uniform(60, 580)]
    npair = int(rng.integers(1, 3)); PR = []; v = np.array(G) - np.array(X); ang = np.arctan2(v[1], v[0])
    for _ in range(npair):  # X→G 선 위(± 60)에 쌍 축이 그 선과 거의 수직
        t = rng.uniform(0.3, 0.85); c = np.array(X) + t*v + rng.normal(0, 30, 2)
        PR.append([float(c[0]), float(c[1]), float(ang + np.pi/2 + rng.normal(0, 0.4) + (np.pi if rng.random() < .5 else 0)), rng.uniform(130, 200)])
    return dict(X=X, G=G, boards=B, pairs=PR)

def _refl_board(F, th, r, T, L):
    """F에서 방향 th(도) 빛줄기를 거리 r에서 받아 T로 보내는 판(가운데 = 맞는 점, 길이 L)."""
    d = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); p = np.asarray(F, float) + r*d
    a = -d; b = np.asarray(T, float) - p; b /= np.hypot(*b); n = a + b; n /= np.hypot(*n)
    p = p - n*9.0  # 접촉 거리(HULL) 만큼 판을 뒤로
    return [float(p[0]), float(p[1]), float(np.arctan2(-n[0], n[1])), float(L)]

def rnd_lens(rng):
    """씨앗: G 바로 앞에 쌍(축 ⟂ 다가오는 방향 u, 김 렌즈를 지나 Goal), 출구 부채 조각마다 판이 G로 보냄."""
    X = np.array([rng.uniform(1320, 1460), rng.uniform(470, 560)])
    G = X + np.array([rng.uniform(-60, 260), -rng.uniform(320, 440)])
    u = G - X; u /= np.hypot(*u); s_ = rng.uniform(40, 80); c = G - u*s_
    pair = [float(c[0]), float(c[1]), float(np.arctan2(u[1], u[0]) + np.pi/2 + (np.pi if rng.random() < .5 else 0)), rng.uniform(150, 190)]
    B = []
    for (ta, tb) in ((-115, -100), (-70, -55)):  # 위 부채 양쪽 조각(가운데는 바로 렌즈로)
        B.append(_refl_board(X, (ta+tb)/2, rng.uniform(110, 220), G, rng.uniform(55, 90)))
    B.append(_refl_board(X, rng.uniform(115, 128), rng.uniform(50, 100), G, rng.uniform(60, 100)))  # 늦은 갈래
    for _ in range(int(rng.integers(1, 4))):  # 덤 판(Goal 왼쪽 가림 등)
        B.append([float(G[0] + rng.uniform(-160, 60)), float(G[1] + rng.uniform(-90, 90)), rng.uniform(-np.pi/2, np.pi/2), rng.uniform(50, 100)])
    return dict(X=[float(X[0]), float(X[1])], G=[float(G[0]), float(G[1])], boards=B, pairs=[pair])

def rnd_cluster(rng):
    """씨앗: Goal을 쌍 바로 앞에(쌍 중력이 Goal 쪽으로 끌어 김을 지나 Goal), 판은 그 둘레에 흩음."""
    X = np.array([rng.uniform(1300, 1480), rng.uniform(380, 560)])
    ang = np.radians(rng.uniform(-150, -20)); G = X + rng.uniform(260, 420)*np.array([np.cos(ang), np.sin(ang)])
    G[1] = np.clip(G[1], 90, 560); v = G - X; v /= np.hypot(*v)
    c = G + v*rng.uniform(50, 110) + rng.normal(0, 25, 2)  # 쌍 가운데 = Goal 너머
    pair = [float(c[0]), float(c[1]), float(np.arctan2(v[1], v[0]) + np.pi/2 + rng.normal(0, 0.5) + (np.pi if rng.random() < .5 else 0)), rng.uniform(100, 170)]
    B = [[float(X[0] + rng.uniform(-120, -40)), float(X[1] + rng.uniform(30, 90)), rng.uniform(-0.3, 0.9), rng.uniform(60, 100)]]
    for _ in range(int(rng.integers(3, 6))):
        q = (X + G)/2 + rng.normal(0, 130, 2)
        B.append([float(q[0]), float(q[1]), rng.uniform(-np.pi/2, np.pi/2), rng.uniform(50, 100)])
    return dict(X=[float(X[0]), float(X[1])], G=[float(G[0]), float(G[1])], boards=B, pairs=[pair])

def perturb(P, rng, s):
    Q = json.loads(json.dumps(P)); k = rng.integers(0, 7)
    if k == 0: Q['X'] = [Q['X'][0] + rng.normal()*8*s, Q['X'][1] + rng.normal()*8*s]
    elif k == 1: Q['G'] = [Q['G'][0] + rng.normal()*15*s, Q['G'][1] + rng.normal()*15*s]
    elif k in (2, 3):
        b = Q['boards'][rng.integers(len(Q['boards']))]
        b[0] += rng.normal()*10*s; b[1] += rng.normal()*10*s; b[2] += rng.normal()*0.08*s; b[3] = float(np.clip(b[3] + rng.normal()*8*s, LMIN, LMAX))
    elif k == 4:
        c = Q['pairs'][rng.integers(len(Q['pairs']))]
        c[0] += rng.normal()*10*s; c[1] += rng.normal()*10*s; c[2] += rng.normal()*0.1*s; c[3] = float(np.clip(c[3] + rng.normal()*8*s, 95, 220))
    elif k == 5 and rng.random() < 0.5:  # 판 더하기/빼기(4~7장)
        if len(Q['boards']) < 7 and rng.random() < 0.5:
            Q['boards'].append([rng.uniform(1250, 1750), rng.uniform(40, 600), rng.uniform(-np.pi/2, np.pi/2), rng.uniform(50, 100)])
        elif len(Q['boards']) > 4: Q['boards'].pop(int(rng.integers(len(Q['boards']))))
    else:  # 전체 이동
        dx, dy = rng.normal()*6*s, rng.normal()*6*s
        for b in Q['boards']: b[0] += dx; b[1] += dy
        for c in Q['pairs']: c[0] += dx; c[1] += dy
        Q['G'] = [Q['G'][0] + dx, Q['G'][1] + dy]
        if rng.random() < 0.7: Q['X'] = [Q['X'][0] + dx, Q['X'][1] + dy]
    return Q

_R = {}
def right_set():
    # 옛 표에서 오른쪽 끝(x 1152)으로 맵 밖에 나간 입력만 피날레(x > 1230)에 닿을 수 있다 — 넓은 맵에서 결과·프레임이 달라지는 것
    if not _R:
        o = K.old_sets(); lay = K.old_lay(); lay['wb'] = (0, 0, 4000, 648)
        n = S.run(lay, o['A'], o['B'], L=LF, maxf=LF+4000); r0 = S.run(K.old_lay(), o['A'], o['B'], L=LF, maxf=LF+4000)
        m = np.where((r0['res'] == 4) & ((n['res'] != 4) | (n['fr'] != r0['fr'])))[0]
        _R.update(A=o['A'][m], B=o['B'][m], n=len(m))
    return _R

def puzzle_ok(lay):
    r = right_set(); q = S.run(lay, r['A'], r['B'], L=LF, maxf=LF+4000)
    e = dict(new_win=int((q['res'] == 1).sum()), new_endless=int((q['res'] == 0).sum()))
    return e['new_win'] == 0 and e['new_endless'] == 0, e

if __name__ == '__main__' and sys.argv[1] == 'search':
    seed, TL = int(sys.argv[2]), float(sys.argv[3]); rng = np.random.default_rng(seed); t0 = time.time()
    start = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    gbest = (-9, None, None); restarts = 0
    while time.time() - t0 < TL:
        P = start if start is not None else rnd(rng); restarts += 1
        best, info, lay, q = score(P); it = 0; stall = 0
        lim = 1e9 if start is not None else LIM[0]
        while it < lim and time.time() - t0 < TL:
            it += 1; Q = perturb(P, rng, rng.choice([0.3, 1.0, 2.5])); s, inf, ly, _ = score(Q)
            if s > best:
                if s > gbest[0] and penalty(ly) == 0 and not puzzle_ok(ly)[0]: continue
                best, info, P = s, inf, Q; stall = 0
            else: stall += 1
            if start is None and it == 400 and best < 0.3: break
        if best > gbest[0]:
            gbest = (best, info, P); print('restart %d %.4f' % (restarts, best), info, '%.0fs' % (time.time()-t0), flush=True)
        start = None
    json.dump(gbest[2], open('_s2_best%d.json' % seed, 'w')); print('best', gbest[0], gbest[1], 'restarts', restarts)

FIN_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 't96s2_best.json')
def fin_lay(path=FIN_JSON):
    return build(json.load(open(path)))

if __name__ == '__main__' and sys.argv[1] in ('one', 'check'):
    P = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else json.load(open(FIN_JSON))
    s, info, lay, q = score(P); print('score %.4f' % s, info)
    print('wb', lay['wb'], 'G', lay['G'], 'X', lay['worm'][1]['p'], 'mingap %.1f' % mingap(lay), 'pen %.4f' % penalty(lay))
    for b in lay['refl']: print(' refl', b)
    for p in lay['planets'][2:]: print(' planet', p)
    d = ni(); o = K.old_sets()
    for nm, BB in (('noinput', d['Bc']), ('with_input', o['B'][np.where(o['r0']['res'] == 1)[0]])):
        q = S.run(lay, d['A'], BB, L=LF, maxf=LF+3000); w = q['res'] == 1; base, got = d['base'], d['got']
        print(nm, {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}, 'all %.3f base %d/%d late %d/%d star %d/%d' % (w.mean(), w[base].sum(), base.sum(), w[~base].sum(), (~base).sum(), (w & got & q['got']).sum(), got.sum()))
        if nm == 'noinput' and w.any():
            fa = (q['fr']-d['fr'])[w]; print('  finale frames', np.percentile(fa, [0, 50, 100]), 'steam', np.percentile(q['steam_f'][w], [0, 50, 100]), 'peak heat max %.2f' % q['peak_heat'].max(), 'bounces', np.percentile(q['bounces'][w], [0, 50, 100]))
    if sys.argv[1] == 'check':
        print('puzzle', C.puzzle_check(lay))
        for nm, a, b in (('base', 39, 87), ('star', 41, 88), ('idle', 0, 0), ('early hold', 30, 84), ('short', 40, 70), ('late', 50, 104), ('hold', 40, 94)):
            r = S.run(lay, [a], [b], L=LF, maxf=4000)
            print(nm, NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'steam', int(r['steam_f'][0]), 'bounces', int(r['bounces'][0]), 'warp', int(r['warped'][0]), 'fuel %.2f' % r['fuel'][0])

if __name__ == '__main__' and sys.argv[1] == 'harness':
    lay = fin_lay(); d = ni(); cn = S.run(lay, d['A'], d['Bc'], L=LF, maxf=LF+3000)
    out = [dict(a=int(d['A'][i]), b=int(d['Bc'][i]), res=NAMES[int(cn['res'][i])], fr=int(cn['fr'][i]), star=bool(cn['got'][i])) for i in range(len(d['A']))]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT', 'HEAT')})

if __name__ == '__main__' and sys.argv[1] == 'anneal':
    # 담금질: 한 사슬을 길게(온도 T0 → 0), 정체(STALL 회) 시 새로 시작. 전역 최고는 puzzle_check 통과만.
    seed, TL = int(sys.argv[2]), float(sys.argv[3]); rng = np.random.default_rng(seed); t0 = time.time()
    start = json.load(open(sys.argv[4])) if len(sys.argv) > 4 and sys.argv[4] != '-' else None
    T0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.03; CH = float(sys.argv[6]) if len(sys.argv) > 6 else 90.0
    gb = (-9, None, None); n = 0
    while time.time() - t0 < TL:
        if 'best_c' in dir() and len(best_c) > 2: print(' chain', '%.4f' % best_c[0], best_c[2], flush=True); json.dump(best_c[1], open('_s2_chain%d.json' % seed, 'w'))
        P = start if start is not None else (rnd_lens(rng) if os.environ.get('S2SEED') == 'lens' else rnd_cluster(rng) if os.environ.get('S2SEED') == 'cluster' else rnd(rng)); start = None; cur = score(P)[0]; best_c = (cur, P); tc = time.time()
        while time.time() - tc < CH and time.time() - t0 < TL:
            n += 1; Q = perturb(P, rng, rng.choice([0.3, 1.0, 2.5])); s_, inf, ly, _ = score(Q)
            Tt = T0*max(0.0, 1 - (time.time()-tc)/CH) + 1e-6
            if s_ > cur or rng.random() < np.exp((s_ - cur)/Tt): P, cur = Q, s_
            if s_ > best_c[0]: best_c = (s_, Q, inf)
            if s_ > gb[0] and penalty(ly) == 0 and inf['nw'] == 0:
                ok, e = puzzle_ok(ly)
                if ok: gb = (s_, inf, Q); print('%.4f' % s_, inf, '%.0fs' % (time.time()-t0), flush=True)
    if len(best_c) > 2: print(' chain', '%.4f' % best_c[0], best_c[2], flush=True); json.dump(best_c[1], open('_s2_chain%d.json' % seed, 'w'))
    json.dump(gb[2], open('_s2_ann%d.json' % seed, 'w')); print('best', gb[0], gb[1], 'evals', n)
