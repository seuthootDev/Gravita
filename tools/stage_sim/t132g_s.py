# T132g Stage 97 무작위 배치 + 두께(침식) 점수. 설치탄(바람 띠) → 은하수 길 → 봉인탄 사이 밀기 → 웜홀 → 구름 속 블랙홀 → Goal
# python t132g_s.py <seed> <secs>  → t132g_s_<seed>.json (점수 순 상위 15)
import sys, json, time, copy, numpy as np, sim33
from scipy.ndimage import binary_erosion
W_, H_ = 1600, 756
def U(r, a, b): return float(r.uniform(a, b))
def dv(deg): a = np.radians(deg); return np.array([np.cos(a), np.sin(a)])
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def gen(r):
    # 위 절반: 바람 띠 → 은하수 길 → 마주 쏘는 봉인탄 → 웜홀 입구 / 아래 절반: 웜홀 출구(왼쪽) → 구름 속 블랙홀 → Goal
    y0 = U(r, 230, 330); v = U(r, 90, 140)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=round(U(r, 0.8, 1.4), 2), margin=160.0)
    C = np.array([U(r, 280, 430), y0 + U(r, -15, 15)]); ang = U(r, -80, -40)
    aim = -90 + U(r, -25, 25); reach = U(r, 120, 170); tp = C - dv(aim)*reach
    dep = dict(kind='deploy', p=(float(tp[0]), float(tp[1])), aim=round(aim, 2), reach=round(reach, 1), period=480, phase=round(U(r, 0, 8), 3),
               dep=dict(kind='wind', size=(round(U(r, 130, 220)), round(U(r, 100, 160))), ang=round(ang, 2), acc=120.0))
    l0 = dict(l, turret=[dep]); base = sim33.run(dict(l, turret=[]), [0], [0], L=0, maxf=500, trace=True)['tr']
    bx = np.array([[t[0][0], t[1][0]] for t in base]); best = None
    for L in range(0, 480, 24):
        tr = sim33.run(l0, [L], [L], L=L, maxf=L + 500, trace=True)['tr']
        xy = np.array([[t[0][0], t[1][0]] for t in tr]); m = min(len(xy), len(bx))
        d = np.hypot(*(xy[:m] - bx[:m]).T)
        if d.max() > 70 and (best is None or d.max() > best[0]): best = (d.max(), xy, d)
    if best is None: return None
    _, xy, d = best; ks = [k for k in range(len(d)) if d[k] > 70 and inside(xy[k], 50) and xy[k][0] < 750 and xy[k][1] < y0 - 40]
    if not ks: return None
    G0 = xy[ks[r.integers(min(len(ks), 60))]]
    E = np.array([G0[0] + U(r, 150, 330), U(r, 70, 150)]); Mid = np.array([(G0[0] + E[0])/2 + U(r, -50, 50), U(r, 35, E[1] - 20)])
    de = E - Mid; de /= np.hypot(*de)
    if de[1] > 0.35 or de[1] < -0.2: return None
    n = np.array([-de[1], de[0]])
    W1 = E + de*U(r, 300, 520)
    if not inside(W1, 60): return None
    tq = W1 + de*U(r, 70, 150)
    if not inside(tq, 25): return None
    sa = float(np.degrees(np.arctan2(-de[1], -de[0])))
    seal = dict(kind='shell', p=(float(tq[0]), float(tq[1])), aim=round(sa, 2), reach=round(float(np.hypot(*(tq - E))) + U(r, -100, 30), 1), period=240, phase=round(U(r, 0, 4), 3))
    W2 = np.array([U(r, 120, 450), U(r, 470, 680)])
    BHp = W2 + de*U(r, 200, 420) + n*r.choice([-1, 1])*U(r, 110, 270)
    if not inside(BHp, 70) or BHp[1] < 430: return None
    l['turret'] = [dep, seal]
    l['rail'] = [dict(pts=[tuple(map(float, G0)), tuple(map(float, Mid)), tuple(map(float, E))])]
    l['worm'] = [dict(p=tuple(map(float, W1)), partner=1, off=(0.0, 0.0)), dict(p=tuple(map(float, W2)), partner=0, off=(0.0, 0.0))]
    l['bh'] = [tuple(map(float, BHp))]
    l['clouds'] = [dict(p=tuple(map(float, BHp)), r=round(U(r, 140, 200)))]
    return l
def tr_xy(l, L, A, N):
    q = sim33.run(l, [A], [A + N], L=L, maxf=L + 1400, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def place_goal(r, l):
    # 웜홀 출구 뒤(구름 속) 밀기만 이기게: 밀기 시작 A ±25, 길이 N ±12 궤적에서 모두 먼 자리를 Goal로
    boards = []
    for L in range(0, 480, 16):
        q = sim33.run(l, [L], [L], L=L, maxf=L + 1400)
        if q['board_f'][0] >= 0 and q['warped'][0]: boards.append(L)
    if len(boards) < 3: return None
    L = boards[r.integers(len(boards))]
    q0, x0 = tr_xy(l, L, L, 0)
    jmp = np.where(np.hypot(*np.diff(x0, axis=0).T) > 60)[0]
    if not len(jmp): return None
    A = L + int(jmp[0]) + int(r.integers(5, 70)); N = int(r.integers(12, int(l['fuel']*60) - 6))
    q, xy = tr_xy(l, L, A, N)
    if not q['tr']: return None
    oth = [tr_xy(l, L, a2, n2)[1] for (a2, n2) in ((A, 0), (A, max(0, N - 12)), (A, N + 12), (A - 25, N), (A + 25, N))]
    k0 = int(jmp[0]) + (A - L)
    ks = [k for k in range(k0 + 15, len(xy)) if inside(xy[k], 60) and all(len(ix) and np.hypot(*(ix - xy[k]).T).min() > 40 for ix in oth)]
    if not ks: return None
    k = ks[r.integers(min(len(ks), 200))]
    l = dict(l); l['G'] = (float(xy[k, 0]), float(xy[k, 1])); return l
def lattice(l, Lst=8, Ast=6, Nst=3, A=(60, 480), **kw):
    nmax = int(np.ceil(l['fuel']*60))
    LS = np.arange(0, 480, Lst); AS = np.arange(A[0], A[1], Ast); NS = np.arange(0, nmax + 3, Nst)
    res = np.zeros((len(LS), len(AS), len(NS)), np.int8); used = np.zeros(res.shape)
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
    for i, L in enumerate(LS):
        q = sim33.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1400, **kw)
        res[i] = q['res'].reshape(len(AS), len(NS)); used[i] = q['used'].reshape(len(AS), len(NS))
    return LS, AS, NS, res, used
def core(W): return binary_erosion(W, structure=np.ones((3, 3, 3), bool), border_value=0)
def idle_n(l, step=2): return sum(int(sim33.run(l, [L], [L], L=int(L), maxf=int(L) + 1400)['res'][0] == 1) for L in range(0, 480, step))
def without(l, kind):
    q = copy.deepcopy(l)
    if kind in ('deploy', 'shell'): q['turret'] = [t for t in q['turret'] if t['kind'] != kind]
    elif kind == 'rail': q['rail'] = []
    elif kind == 'worm': q['worm'] = []
    elif kind == 'bh_weak': q['bh_item'] = ['gravity_down']
    return q
def evals(l, full=True, st=(8, 6, 3)):
    LS, AS, NS, res, used = lattice(l, *st); W = res == 1
    if W.sum() < 40: return None
    C = core(W); s = dict(W=int(W.sum()), core=int(C.sum()))
    nmax = int(np.ceil(l['fuel']*60)); hold = np.zeros(W.shape[:2], bool)
    for i, L in enumerate(LS):
        hold[i] = sim33.run(l, L + AS, L + AS + nmax + 10, L=int(L), maxf=int(L) + 1400)['res'] == 1
    top = (hold | W[:, :, NS >= nmax - 6].any(axis=2)) & W.any(axis=2); s['unb'] = round(float(top.sum() / max(W.any(axis=2).sum(), 1)), 3)
    s['Lw'] = round(float(W.any(axis=(1, 2)).mean()), 3); s['fuel_ok'] = round(float((W & (used <= 0.9)).sum() / W.sum()), 3)
    s['idle'] = int(W[:, :, 0].sum())
    if full and C.sum() >= 15 and not s['idle']:
        s['idle'] = idle_n(l, 4)
        for k in ('deploy', 'shell'):
            W2 = lattice(without(l, k), *st)[3] == 1; s[k] = round(float((W2 ^ W).sum() / W.sum()), 3)
        dep = min(s['deploy'], s['shell'])
        Wb = W & ~top[:, :, None]; Cb = core(Wb); s['bcore'] = int(Cb.sum())
        g = W.any(axis=2)[W.any(axis=(1, 2))]; s['Afrac'] = round(float(g.mean()), 3)
        s['score'] = float(Cb.sum() * (1.05 - s['Afrac'])**2 * (0 if s['idle'] else 1) * (1 - s['unb'])**3 * s['fuel_ok'] * (1.0 if s['Lw'] <= 0.6 else 0.4) * min(1, dep*4))
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; allv = []; i = 0; st = dict(gen=0, goal=0, ev=0)
    while time.time() - t0 < secs:
        i += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; l = place_goal(r, l)
        if not l: continue
        st['goal'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1; allv.append(s)
        if s.get('score', 0) > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132g_s_{seed}.json', 'w'), default=float)
    import collections
    print('idle>0', sum(1 for v in allv if v['idle']), 'core<15', sum(1 for v in allv if v['core'] < 15), 'unb>.5', sum(1 for v in allv if v['unb'] > .5),
          'Lw>.6', sum(1 for v in allv if v['Lw'] > .6), 'shell<.1', sum(1 for v in allv if v.get('shell', 1) < .1), 'scored', sum(1 for v in allv if 'score' in v))
    print('tries', i, st, 'kept', len(best), 'sec', round(time.time() - t0))
