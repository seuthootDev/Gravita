# T96 Stage 55 배치 생성(sim21): 출발 → 은하수 길(길 위 밀기 N1 = 내리는 속력) → 마그네타 꺾임 → 정거장(급유) → 행성 P2가 휘는 길 → 문 칸.
#  표 = L(shift, SGR 위상) × N1(출발과 함께 밀기 길이) × A2(둘째 추진 시작, 출발 뒤 절대 프레임) × N2(둘째 길이, 99 = 꾹).
#  문 칸(반경 72 원판) 조건: 방치 WIN 0 · 출발 창 ≥ 60 · 정거장 끔 WIN ≤ 25% · 마그네타 무효/중력 끔 WIN ≤ 25% ·
#  첫 마그네타 중력 제거 WIN ≥ 2배 또는 방치 WIN(지름길) · 연료 2/3 이상 WIN 있음.
#  사용: python t96g.py <seed> <수> → 줄마다 [점수, 칸 x, y, 창, WIN, 제거 WIN, 정거장 끔 WIN] + 배치 json.
import os, sys, json, numpy as np
import sim21
from sim21 import run
C = 24; NX, NY = 67, 38; R = 72.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
Ls = np.arange(0, 300, 25); N1s = np.arange(0, 73, 4); A2s = np.arange(150, 451, 40); N2s = np.array([0, 10, 20, 99])
RAIL = [(220, 780), (420, 750), (560, 640), (680, 560)]
BASE = dict(fuel=1.0, ship=[100, 780], v0=[180, 0], wb=[0, 0, 1600, 900], vmax=410, rail=[dict(pts=RAIL)], G=[-999, -999])


def grid():
    LL, N1, AA, NN = (v.ravel() for v in np.meshgrid(Ls, N1s, A2s, N2s, indexing='ij'))
    return LL, N1, AA, NN


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def cover(lay, **kw):
    LL, N1, AA, NN = grid()
    o = run(lay, np.zeros(len(LL), int), N1, L=0, A2=AA, B2=AA + NN, maxf=900, trace=True, shift=LL, **kw)
    V = np.zeros((len(LL), NY, NX), bool); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        if f % 2: continue
        alive = (dead == 0) | (f < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    return D.reshape(len(Ls), len(N1s), len(A2s), len(N2s), -1)


def circ(ok):
    n = len(ok)
    if ok.all(): return n
    b = r = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0; b = max(b, min(r, n))
    return b


def make(rng):
    lay = json.loads(json.dumps(BASE)); lay['fuel'] = float(rng.choice([0.8, 1.0, 1.2]))
    e = np.array(RAIL[-1], float); d = e - np.array(RAIL[-2]); d /= np.hypot(*d); nrm = np.array([-d[1], d[0]])
    sp = int(rng.choice([-1, 1])); m = e + d*rng.uniform(140, 260) + nrm*rng.choice([-1, 1])*rng.uniform(30, 85)
    lay['planets'] = [dict(cls=0, p=[float(m[0]), float(m[1])], ab='magnetar', spin=sp, phase=0.0)]
    s0 = sim21.SGR_STEP; sim21.SGR_STEP = 1e-6
    try:
        nc = int(rng.choice([20, 30, 40])); o = run(lay, [0], [nc], L=0, maxf=500, trace=True)
    finally: sim21.SGR_STEP = s0
    if o['mgr_f'][0] < 15 or o['res'][0] not in (0, 4): return None
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']]); V = np.array([(t[2][0], t[3][0]) for t in o['tr']])
    far = np.where(np.hypot(*(P - m).T) > 150)[0]; far = far[far > o['exit_f'][0] + 10]
    if len(far) < 40: return None
    i = int(far[0] + rng.integers(0, 40)); st = P[i]; vd = V[i]/max(np.hypot(*V[i]), 1)
    if not (60 < st[0] < 1540 and 60 < st[1] < 840): return None
    lay['charger'] = [[float(st[0]), float(st[1])]]
    cls = int(rng.choice([1, 2])); q = st + vd*rng.uniform(160, 360) + np.array([-vd[1], vd[0]])*rng.choice([-1, 1])*rng.uniform(150, 260)
    if not (80 < q[0] < 1520 and 80 < q[1] < 820) or np.hypot(*(q - m)) < 260: return None
    lay['planets'].append(dict(cls=cls, p=[float(q[0]), float(q[1])]))
    return lay


def score(lay):
    M = cover(lay); idle = M[:, 0, :, 0].any((0, 1))
    win = M.any((1, 2, 3))  # (L, cell)
    cand = win.any(0) & ~idle
    if not cand.any(): return []
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*25
    cand &= (wl >= 60) & (wl <= 275)
    if not cand.any(): return []
    nb = M.reshape(-1, M.shape[-1]).sum(0)
    Mc = cover(lay, charger_on=False).reshape(-1, M.shape[-1]).sum(0)
    Ma = cover(with_item(lay, 0, 'ability_off')).reshape(-1, M.shape[-1]).sum(0)
    Mo = cover(with_item(lay, 0, 'gravity_off')); no = Mo.reshape(-1, M.shape[-1]).sum(0); idle_o = Mo[:, 0, :, 0].any((0, 1))
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (120 < x < 1520 and 100 < y < 800) or (x < 420 and y < 180): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 140 for p in lay['planets']): continue
        if np.hypot(x - lay['charger'][0][0], y - lay['charger'][0][1]) < 120: continue
        if Mc[c] > 0.25*nb[c] or Ma[c] > 0.25*nb[c]: continue
        if not (no[c] >= 2*nb[c] or idle_o[c]): continue
        W = M[..., c]
        band = (W[:, 1:] & W[:, :-1]).sum()  # N1 이웃 둘 다 WIN(4프레임 띠) 수
        if band < 6 or band < 0.3*W[:, 1:].sum(): continue
        out.append([round(float(wl[c]) + 0.1*nb[c], 1), x, y, int(wl[c]), int(nb[c]), int(no[c]), int(Mc[c])])
    return out


if __name__ == '__main__':
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    for _ in range(cnt):
        lay = make(rng)
        if lay is None: continue
        r = score(lay)
        if r:
            r.sort(reverse=True); b = r[0]
            print(json.dumps(dict(best=b, n=len(r), lay=lay), default=lambda v: v.item()), flush=True)
