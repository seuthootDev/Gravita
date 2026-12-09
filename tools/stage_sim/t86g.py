# T86 Stage 50(큰 맵 1600×900, 단원 9 마무리) 구간 2 무작위 탐색.
#  구간 1 = Stage 49 핵심 고정(출발 직선 옆 블루 Small + 자이언트 Large 빔 타이밍, 49 좌표 그대로).
#  구간 2 = 자이언트를 넘은 뒤: TGF 행성(무작위, 기준 경로 옆) + 직선 바람 띠(TGF 뒤 기준 경로 위) + 진입 원(= 탐색 Goal) 칸.
#  계획 = L(위상 트릭: 자이언트·TGF phase + L/60, LST 간격) × N1(출발과 동시 추진 길이) × A2(둘째 추진 시작, 연료가 다할 때까지 꾹).
#  칸 점수 = 좋은 L 원형 연속(프레임). 좋은 L = 그 칸을 지나는 계획 ≥ KMIN 이고 비율 ≤ FRAC.
#  제외 = 방치(모든 L)·둘째 추진 없음(N1만, 꾹 포함)이 지나는 칸(2칸 팽창), 행성 GMIN 안, 맵 가장자리.
#  상위 칸 재검: TGF 능력 끔 / 바람 끔 / TGF 제거(중력·능력 끔) 계획 수 → 출력(점수 순).
#  사용: python t86g.py <seed> <수>    env FUEL(기본 무작위 1.2/1.4/1.6), MINB(기본 60)
import os, sys, json, time, numpy as np
from sim19 import run
from sim9 import PLANET

C = int(os.environ.get('CELL', 24)); WB = (0, 0, 1600, 900); NX, NY = WB[2] // C, WB[3] // C; PER = 240; LST = int(os.environ.get('LST', 8)); ASTEP = int(os.environ.get('ASTEP', 15))
FRAC = float(os.environ.get('FRAC', 0.6)); KMIN = int(os.environ.get('KMIN', 6)); GMIN = 110
CORE = dict(ship=(100, 357), v0=(260, 0), wb=WB, vmax=float(os.environ.get('VMAX', 410)),
            planets=[dict(p=(694, 406), cls=2, ab='giant', dir=-101.3, phase=3.0), dict(p=(376, 280), cls=0, ab='blue', dir=105.5)])


def with_L(lay, L):
    pl = [dict(p, phase=p.get('phase', 0.0) + L/60.0) if p.get('ab') in ('giant', 'tgf') else p for p in lay['planets']]
    return dict(lay, planets=pl)


def plans(NF):
    N1, A2 = [], []
    for n in range(21, NF - 5, int(os.environ.get('NSTEP', 6))):
        N1.append(n); A2.append(-1)          # 둘째 없음
        for a in range(n + 12, 460, ASTEP):
            N1.append(n); A2.append(a)
    N1.append(NF); A2.append(-1)              # 출발부터 꾹
    return np.array(N1), np.array(A2)


def visits(lay, Ls, N1, A2, maxf=900, **kw):
    """→ V[L, plan, cell] bool"""
    out = []
    a2 = np.where(A2 < 0, 5000, A2)
    for L in Ls:
        o = run(dict(with_L(lay, L), G=None, star=None), np.zeros(len(N1), int), N1, A2=a2, B2=a2 + 600, L=0, maxf=maxf, trace=True, **kw)
        V = np.zeros((len(N1), NX*NY), bool); dead = o['fr']
        for k, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (k < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
            idx = np.where(ins)[0]
            V[idx, (y[idx] // C).astype(int)*NX + (x[idx] // C).astype(int)] = True
        out.append(V)
    return np.array(out)


def dil(e, k=2):
    d = e.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d


def window(V, use):
    cnt = V[:, use, :].sum(1); good = (cnt >= KMIN) & (cnt <= FRAC*use.sum())
    g2 = np.concatenate([good, good]); best = np.zeros(V.shape[2], int); r = np.zeros(V.shape[2], int)
    for i in range(len(g2)):
        r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
    return np.minimum(best, V.shape[0])*LST


def rand_lay(rng):
    fuel = float(os.environ.get('FUEL') or rng.choice([1.2, 1.4, 1.6]))
    lay = dict(CORE, fuel=fuel, planets=[dict(p) for p in CORE['planets']])
    o = run(dict(with_L(lay, 120), G=None), [0], [30], L=0, maxf=700, trace=True)
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']])
    idx = [i for i in range(140, len(P)) if 900 < P[i, 0] < 1450 and 200 < P[i, 1] < 760]
    if len(idx) < 10: return None
    i = int(rng.choice(idx)); t = P[min(i + 1, len(P) - 1)] - P[i - 1]; t = t/(np.hypot(*t) + 1e-9)
    nrm = np.array([-t[1], t[0]])*rng.choice([-1, 1]); tc = int(rng.integers(0, 3)); tb, tr = PLANET[tc][0], PLANET[tc][1]
    tp = P[i] + nrm*rng.uniform(tb + 25, tb + 90)
    if not (tb + 40 < tp[0] < WB[2] - tb - 40 and tb + 40 < tp[1] < WB[3] - tb - 40): return None
    lay['planets'].append(dict(p=(round(tp[0]), round(tp[1])), cls=tc, ab='tgf', phase=round(float(rng.uniform(0, 4)), 2)))
    if os.environ.get('NOWIND'): lay['wind'] = []; return lay
    # 바람: TGF를 지난 기준 경로(둘째 추진 = TGF 근처) 위
    o = run(dict(with_L(lay, 120), G=None), [0], [30], A2=np.array([i - 20]), B2=np.array([i + 600]), L=0, maxf=900, trace=True)
    P2 = np.array([(t[0][0], t[1][0]) for t in o['tr']])
    j0 = [j for j in range(i + 20, len(P2)) if np.hypot(*(P2[j] - tp)) > tr*0.8 and 80 < P2[j, 0] < WB[2] - 80 and 80 < P2[j, 1] < WB[3] - 80]
    if len(j0) < 10: return None
    j = int(rng.choice(j0[:max(1, len(j0)//2)]))
    wl, ww = float(rng.choice([300, 360, 420])), float(rng.choice([180, 220]))
    tt = P2[min(j + 1, len(P2) - 1)] - P2[j - 1]; head = np.degrees(np.arctan2(tt[1], tt[0]))
    lay['wind'] = [dict(p=(round(P2[j, 0]), round(P2[j, 1])), size=(wl, ww), ang=round(float(head + rng.choice([-1, 1])*rng.uniform(60, 120)), 1), acc=120.0)]
    return lay


def strip(lay, what):
    if what == 'tgf_off':
        return dict(lay, planets=[dict(p, item='ability_off') if p['ab'] == 'tgf' else p for p in lay['planets']])
    if what == 'tgf_gone':
        return dict(lay, planets=[p for p in lay['planets'] if p['ab'] != 'tgf'])
    if what == 'wind_off':
        return dict(lay, wind=[])
    return lay


def cells(lay):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, PER, LST); N1, A2 = plans(NF)
    V = visits(lay, Ls, N1, A2)
    two = A2 >= 0
    best = window(V, two)
    idle = run(dict(lay, G=None), [0], [0], L=0, maxf=900, trace=True)
    ex = np.zeros(NX*NY, bool)
    for L in Ls[::3]:
        o = run(dict(with_L(lay, L), G=None), [0], [0], L=0, maxf=900, trace=True)
        for k, (x, y, *_) in enumerate(o['tr']):
            if o['fr'][0] and k >= o['fr'][0] - 1: break
            if 0 <= x[0] < NX*C and 0 <= y[0] < NY*C: ex[int(y[0]//C)*NX + int(x[0]//C)] = True
    ex |= V[:, ~two, :].any((0, 1))
    ex = dil(ex.reshape(NY, NX), int(os.environ.get('DIL', 2))).ravel()
    for c in range(NX*NY):
        cx, cy = (c % NX)*C + 12, (c // NX)*C + 12
        if ex[c] or cx < 80 or cy < 80 or cx > WB[2] - 80 or cy > WB[3] - 110 or cx < 900: best[c] = 0; continue
        for p in lay['planets']:
            if np.hypot(cx - p['p'][0], cy - p['p'][1]) < GMIN: best[c] = 0
    return best, V, Ls, N1, A2


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for it in range(cnt):
        lay = rand_lay(rng)
        if lay is None: continue
        best, V, Ls, N1, A2 = cells(lay)
        if best.max() < int(os.environ.get('MINB', 60)): continue
        two = A2 >= 0; base = V[:, two, :].sum((0, 1)); res = []; th = [float(os.environ.get(k, d)) for k, d in (('R0', 0.85), ('R1', 0.5), ('R2', 0.25))]
        for k, nm in enumerate(('tgf_off', 'tgf_gone') if os.environ.get('NOWIND') else ('tgf_off', 'tgf_gone', 'wind_off')):
            Vx = visits(strip(lay, nm), Ls[::2], N1, A2); rx = Vx[:, two, :].sum((0, 1))*2; res.append(rx)
            best[rx > th[k]*np.maximum(1, base)] = 0
        top = [int(c) for c in np.argsort(-best)[:6] if best[c] >= int(os.environ.get('MINB', 60))]
        if os.environ.get('DBG'): print('dbg', int(best.max()), lay['fuel'], lay['planets'][2], lay['wind'], file=sys.stderr, flush=True)
        if not top: continue
        out = []
        for c in top:
            r = [round(float(x[c])/max(1, base[c]), 2) for x in res]
            r = r + [0.0]*(3 - len(r))
            if r[2] <= float(os.environ.get('R2', 0.25)) and r[1] <= float(os.environ.get('R1', 0.5)) and r[0] <= float(os.environ.get('R0', 0.85)):
                out.append(((c % NX)*C + 12, (c // NX)*C + 12, int(best[c]), int(base[c]), r))
        if os.environ.get('DBG'): print('dbg top', [((c % NX)*C + 12, (c // NX)*C + 12, int(best[c]), [round(float(x[c])/max(1, base[c]), 2) for x in res]) for c in top], file=sys.stderr)
        if out:
            print(out, json.dumps(lay), flush=True)
    print('done', round(time.time() - t0), file=sys.stderr)
