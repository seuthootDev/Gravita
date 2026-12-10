# T96 Stage 55 배치 생성 2안(sim21): 출발 → 은하수 길(N1 = 길 위 밀기) → 길 출구 바로 앞 정거장(모두 급유) → 급유 뒤 N2 밀기 →
#  마그네타 꺾임(들어갈 때 속력이 꺾임 각) → 문 칸. 탱크 < 필요한 총 추진이라 "길에서 써야 급유가 산다".
#  표 = L(SGR 위상) × N1 × N2(급유 다음 프레임부터). 문 칸(반경 72) 조건: 방치 WIN 0 · 출발 창 ≥ 60 · 정거장 끔 WIN ≤ 10% ·
#  마그네타 무효 ≤ 25% · 첫 마그네타 중력 제거 WIN ≥ 2배 또는 방치 WIN · N1 이웃 띠.
#  사용: python t96c.py <seed> <수>
import sys, json, numpy as np
import sim21
from sim21 import run
C = 24; NX, NY = 67, 38


def disk(R):
    k = int(np.ceil(R/C)); return [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]


DISK = disk(46.0); DISKW = disk(84.0)  # 46 = 확실히 들어감(WIN 셈), 84 = 스치기라도 함(제외 조건)
Ls = np.arange(0, 300, 25)
RAIL = [(220, 780), (420, 750), (560, 640), (680, 560)]
E = np.array(RAIL[-1], float); D = E - np.array(RAIL[-2]); D /= np.hypot(*D); NRM = np.array([-D[1], D[0]])
BASE = dict(fuel=0.6, ship=[100, 780], v0=[180, 0], wb=[0, 0, 1600, 900], vmax=410, rail=[dict(pts=RAIL)], G=[-999, -999],
            charger=[[float(E[0] + D[0]*70), float(E[1] + D[1]*70)]])


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def grid(lay, nst=3):
    NF = int(round(lay['fuel']*60)); N1s = np.arange(0, NF + 1, nst); N2s = np.arange(0, NF + 1, nst)
    s0 = sim21.SGR_STEP; sim21.SGR_STEP = 1e-6
    try: chf = run(lay, np.zeros(len(N1s), int), N1s, L=0, maxf=600)['charge_f']
    finally: sim21.SGR_STEP = s0
    a2 = np.where(chf >= 0, chf + 1, 9999)
    LL, I1, NN = (v.ravel() for v in np.meshgrid(Ls, np.arange(len(N1s)), N2s, indexing='ij'))
    return N1s, N2s, LL, N1s[I1], a2[I1], NN


def cover(lay, G, wide=False, **kw):
    N1s, N2s, LL, N1, AA, NN = G
    o = run(lay, np.zeros(len(LL), int), N1, L=0, A2=AA, B2=AA + NN, maxf=800, trace=True, shift=LL, **kw)
    V = np.zeros((len(LL), NY, NX), bool); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        if f % 2: continue
        alive = (dead == 0) | (f < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    Dd = np.zeros_like(V)
    for dy, dx in (DISKW if wide else DISK): Dd |= np.roll(np.roll(V, dy, 1), dx, 2)
    return Dd.reshape(len(Ls), len(N1s), len(N2s), -1)


def circ(ok):
    n = len(ok)
    if ok.all(): return n
    b = r = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0; b = max(b, min(r, n))
    return b


def make(rng):
    lay = json.loads(json.dumps(BASE)); lay['fuel'] = float(rng.choice([0.5, 0.6, 0.7]))
    m = E + D*rng.uniform(260, 420) + NRM*rng.choice([-1, 1])*rng.uniform(60, 115)
    if not (100 < m[0] < 1300 and 100 < m[1] < 800): return None
    lay['planets'] = [dict(cls=0, p=[float(m[0]), float(m[1])], ab='magnetar', spin=int(rng.choice([-1, 1])), phase=0.0)]
    s0 = sim21.SGR_STEP; sim21.SGR_STEP = 1e-6
    try: o = run(lay, [0], [20], L=0, maxf=600, trace=True)
    finally: sim21.SGR_STEP = s0
    if o['mgr_f'][0] < 10 or o['res'][0] not in (0, 4): return None
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']]); V = np.array([(t[2][0], t[3][0]) for t in o['tr']])
    far = np.where(np.hypot(*(P - m).T) > 170)[0]; far = far[far > o['exit_f'][0] + 20]
    if len(far) < 20: return None
    i = int(far[0]); st = P[i]; vd = V[i]/max(np.hypot(*V[i]), 1)
    cls = int(rng.choice([1, 2])); q = st + vd*rng.uniform(150, 380) + np.array([-vd[1], vd[0]])*rng.choice([-1, 1])*rng.uniform(80, 200)
    if not (100 < q[0] < 1500 and 100 < q[1] < 800) or np.hypot(*(q - m)) < 300: return None
    lay['planets'].append(dict(cls=cls, p=[float(q[0]), float(q[1])]))
    return lay


def score(lay):
    G = grid(lay); M = cover(lay, G); MW = cover(lay, G, wide=True); idle = MW[:, 0, 0].any(0)
    win = M.any((1, 2)); cand = win.any(0) & ~idle
    if not cand.any(): return []
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*25
    cand &= (wl >= 60)
    if not cand.any(): return []
    nb = M.reshape(-1, M.shape[-1]).sum(0)
    Mc = cover(lay, G, wide=True, charger_on=False).reshape(-1, M.shape[-1]).sum(0)
    Ma = cover(with_item(lay, 0, 'ability_off'), G, wide=True).reshape(-1, M.shape[-1]).sum(0)
    ok = cand & (Mc <= 0.25*nb) & (Ma <= 0.25*nb)
    if not ok.any(): return []
    IT = [(k, it) for k in (0, 1) for it in ('gravity_off', 'gravity_down', 'gravity_up', 'gravity_invert')]; sc = []
    for k, it in IT:
        Mo = cover(with_item(lay, k, it), G); no_ = Mo.reshape(-1, M.shape[-1]).sum(0); io = Mo[:, 0, 0].any(0)
        sc.append(np.where(io, 99.0, no_/np.maximum(nb, 1)))
    sc = np.array(sc); best_it = sc.argmax(0); no = sc.max(0)
    out = []; m = lay['planets'][0]['p']
    for c in np.where(ok)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (850 < x < 1520 and 100 < y < 800): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 140 for p in lay['planets']): continue
        if no[c] < 2: continue
        W = M[..., c]; band = (W[:, 1:] & W[:, :-1]).sum()
        if band < 6 or band < 0.4*W[:, 1:].sum(): continue
        k, it = IT[best_it[c]]
        out.append([round(float(wl[c]) + 0.1*nb[c] + (40 if (k, it) == (0, 'gravity_off') else 0), 1), x, y, int(wl[c]), int(nb[c]), f'{k}:{it}', round(float(no[c]), 1), int(Mc[c]), int(Ma[c])])
    return out


if __name__ == '__main__':
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    for _ in range(cnt):
        lay = make(rng)
        if lay is None: continue
        r = score(lay)
        if r:
            r.sort(reverse=True)
            print(json.dumps(dict(best=r[0], n=len(r), alt=r[1:4], lay=lay), default=lambda v: v.item()), flush=True)
