# T162d Stage 150 층 3 생성기(sim44 직접, 둘째 바퀴). 입력 t162c_L2.json(층 1·2 지도) + t162d_fin_7.json[0](피날레 — 손 안 댐).
#  세 층 같은 지도: 층 3 요소(붕괴 웜홀 셋·조석 거성·붕괴 마그네타·검은 요정)와 피날레 요소·Goal은 모든 층에 있음 -> 끝에 층 1·2 다시 잼.
#  [층 3] 붕괴 나이 age0 = A3(초) · 출발 L + 밀기(A 뒤 N) -> ● 초가속 반사판(층 2와 같은 자리) -> ▲ 강착류 띠(방 B 답, 층 3만)가 블랙홀에서
#   먼 쪽으로 들어 올림 -> 붕괴 웜홀 입구(닿는 때 = 출구 A/B/C: A = 피날레 쪽, B = 블랙홀 곁 -> 지평선, C = 검은 요정 부채꼴 -> HEAT)
#   -> 출구 A -> 조석 거성 스윙바이·마그네타 곁 -> 피날레 진입 (1770, 369) -> 피날레(손 안 댐) -> Goal.
from __future__ import annotations
import sys, os, json, math, copy, time, numpy as np, warnings
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sim44 as M
warnings.simplefilter('ignore')
DIR = os.path.dirname(os.path.abspath(__file__)); E = os.environ.get; V_ = np.array; FAIL = {}
W, H, PER = 2800, 1000, 720; HLO, HHI = .15, .22
SRC = json.load(open(os.path.join(DIR, 't162c_L2.json'))); FIN = json.load(open(os.path.join(DIR, 't162d_fin_7.json')))[0]
L1 = SRC['l1']; C = tuple(L1['collapse']['p']); REFL = SRC['l2']['EA']['refl'][0]; ENT = FIN['E']; GF = tuple(FIN['_g']['G'])
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def fin_els():
    o = dict(refl=[], wind=[])
    for k, e in FIN['els']:
        k = e.get('_k', k); o[{'R': 'refl', 'W': 'wind'}[k]].append({a: b for a, b in e.items() if a != '_k'})
    return o
def lay3(l, mode=3, tri=True, worm=True, refl=True, off=()):
    """l = 층 3 후보 dict(A3, fu3, EB(▲), L3(웜홀·거성·마그네타·요정)). mode 1·2 = 층 1·2 재검(같은 지도 + 그 층 문·나이·탱크)."""
    o = {k: copy.deepcopy(v) for k, v in L1.items() if k not in ('HA', '_i', 'G')}
    age = {1: 0.0, 2: float(SRC['l2']['age2']), 3: float(l.get('A3', 0))}[mode]
    o['collapse'] = dict(o['collapse'], age0=age, fin_u=float(FIN['FU']), rate=float(FIN['RATE']), kmax=float(FIN['KM']))
    o['fin'] = dict(p=tuple(ENT[0]), r=30., vmax=float(FIN['VF'])); o['G'] = GF; o['GR'] = 26.
    fe = fin_els(); o['refl'] = ([copy.deepcopy(REFL)] if (refl and mode >= 2) else []) + fe['refl']; o['wind'] = list(fe['wind'])
    if tri and mode == 3 and l.get('EB'): o['wind'] += copy.deepcopy(l['EB']['wind'])
    for k, v in (l.get('L3') or {}).items():
        if k == 'worm' and not worm: continue
        o[k] = list(o.get(k, [])) + copy.deepcopy(list(v))
    for k, i in off: o[k][i] = dict(o[k][i], item='ability_off')
    if mode == 1: o['tess'] = dict(hole=[tuple(L1['HA'])], room=None, points=[]); o['fuel'] = 1e-6
    elif mode == 2: o['tess'] = dict(hole=[tuple(SRC['l2']['HB'])], room=None, points=[], pull=float(SRC['l2']['pull2'])); o['fuel'] = float(SRC['l2']['fu2'])
    else: o['fuel'] = float(l['fu3'])
    return o
def ANg(t, sA=6, sN=3, nA=40): return [(a, n) for a in range(0, nA*sA, sA) for n in range(3, t + 1, sN)]
def rc1(l, Ls=np.arange(PER)):  # 층 1: L마다 방치 -> 문 A(17)
    q = runX(lay3(l, 1), [Ls, 0*Ls, 0*Ls], 900); return q['res'] == 17
def rc2(l, Ls=np.arange(PER), sA=6, sN=3, nA=40, **kw):  # 층 2: L x (A, N) -> 문 B
    AN = ANg(int(round(SRC['l2']['fu2']*60)), sA, sN, nA); LL = np.repeat(Ls, len(AN)); AA = np.tile([a for a, n in AN], len(Ls)); NN = np.tile([n for a, n in AN], len(Ls))
    q = runX(lay3(l, 2, **kw), [LL, AA, NN], 900); return (q['res'] == 17).reshape(len(Ls), len(AN))
def window(w): return float(np.asarray(w).mean())
def bands(w):
    w = list(np.asarray(w, bool)); n = len(w)
    if all(w): return [n]
    if not any(w): return []
    k = w.index(False); w = w[k:] + w[:k]; out = []; c = 0
    for v in w + [False]:
        if v: c += 1
        elif c: out.append(c); c = 0
    return sorted(out)
def wd(w): return 0 if HLO <= w <= HHI else min(abs(w - HLO), abs(w - HHI))
def runX(lay, X, maxf, trace=False):  # X = [Ls, As, Ns] 같은 길이(N 0 = 안 밂). 붕괴 나이가 L에 따라 달라 L마다 run 하나
    Ls, As, Ns = [np.asarray(x, int) for x in X]; out = dict(res=np.zeros(len(Ls), int), fr=np.zeros(len(Ls), int)); TR = [None]*len(Ls)
    for L in np.unique(Ls):
        ix = np.nonzero(Ls == L)[0]; A = [int(L + As[i]) if Ns[i] > 0 else 10**7 for i in ix]; B = [int(L + As[i] + Ns[i]) if Ns[i] > 0 else 10**7 for i in ix]
        q = M.run(lay, A, B, L=int(L), maxf=int(L) + maxf, trace=trace)
        out['res'][ix] = q['res']; out['fr'][ix] = q['fr']
        if trace:
            X_ = V_([a[0] for a in q['tr']]); Y_ = V_([a[1] for a in q['tr']])
            for j, i in enumerate(ix):
                e = int(q['fr'][j]) - int(L) if q['res'][j] > 0 else len(X_)
                xx = np.full(maxf, np.nan); yy = np.full(maxf, np.nan); m = min(e, maxf, len(X_)); xx[:m] = X_[:m, j]; yy[:m] = Y_[:m, j]; TR[i] = (xx, yy)
    if trace: out['X'] = np.stack([t[0] for t in TR], 1); out['Y'] = np.stack([t[1] for t in TR], 1)
    return out
if __name__ == '__main__' and sys.argv[1] == 'rc0':
    l = dict(A3=0, fu3=.6); t0 = time.time(); w1 = rc1(l); print('L1 w', round(window(w1), 3), bands(w1)[:3], round(time.time() - t0, 1)); g2 = rc2(l); w2 = g2.any(1); print('L2 w', round(window(w2), 3), bands(w2)[:3], round(time.time() - t0, 1))
if __name__ == '__main__' and sys.argv[1] == 'time':
    l = dict(A3=float(sys.argv[2]), fu3=.6); lay = lay3(l); r = np.random.default_rng(0); n = int(sys.argv[3])
    X = [r.integers(0, 360, n)//4*4, r.integers(0, 200, n), r.integers(3, 37, n)]; t0 = time.time(); q = runX(lay, X, 700, trace=True); print('t', round(time.time() - t0, 1), np.unique(q['res'], return_counts=True))
    X = q['X']; Y = q['Y']; hit = (np.nanmin(np.hypot(X - REFL['p'][0], Y - REFL['p'][1]), 0) < 40); print('hit refl', hit.mean(), 'alive200', ((q['res'] == 0) | (q['fr'] - X[0].size > 0)).mean())
    alive = np.isfinite(X[300]); print('alive at 300', alive.mean(), 'x at 300 of alive', np.nanpercentile(X[300], [5, 50, 95]) if alive.any() else None)
