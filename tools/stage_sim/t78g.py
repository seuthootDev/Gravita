# T78 Stage 44(돌풍 + 직선 바람, 정지 배치 + 주기 돌풍) Goal 칸 지도 — t76bg 틀 + 띠 하나 + 지름길(행성 중력 제거)을 첫 단계 조건에.
#  구조: 우주선 → FRB 행성(중력이 휘고 파면이 밀어 냄) → 띠(밀려 들어온 배를 실어 나름) → Goal.
#  칸 점수 = 기본 L 창(t76bg와 같은 "좋은 L", 원형). 제외 칸 = 방치(모든 L, 2칸 팽창)·돌풍 끔(행성 ability_off)·띠 끔(띠 ability_off)이 지나는 칸.
#  (끔 제외는 GOK개 이하 계획이 지나는 칸은 살린다 — 0이면 후보가 거의 없음, t78c로 실제 WIN 수를 다시 잰다.)
#  중력 끔 칸은 제외하지 않는다(지름길이 쓰는 길). 기본 창 60~LMAX 칸이 있으면 행성 gravity_off L 창도 잰다.
#  출력 = 기본 L 창 60~LMAX 이고 (제거 L 창 ≥ 2 × 기본 또는 제거에서 방치 WIN)인 칸 상위. 셋째 인자 = 조건 없이 진단.
#  사용: python t78g.py <seed> <수>
import os, sys, json, time, numpy as np
from t76bg import visits, C, NX, NY, BAD, NST, FRAC
from sim18 import run

LST = 4; LMAX = int(os.environ.get('LMAX', 130)); GMIN = float(os.environ.get('GMIN', 180))
GOK = int(os.environ.get('GOK', 2))  # 돌풍 끔(L 0 기준 N 칸)이 지나도 되는 계획 수
WOK = int(os.environ.get('WOK', 1))  # 띠 끔(L 15개 × N 칸 합)이 지나도 되는 계획 수


def dil(e):
    e = e.reshape(NY, NX); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d.ravel()


def lwin(M, Ls):
    good = np.zeros((len(Ls), M.shape[2]), bool)
    for i in range(len(Ls)):
        r = np.zeros(M.shape[2], int); m = np.zeros(M.shape[2], int)
        for j in range(M.shape[1]):
            r = np.where(M[i, j], r + 1, 0); m = np.maximum(m, r)
        good[i] = ((m*NST >= 30) | M[i, -1]) & (M[i].mean(0) <= FRAC)
    g2 = np.concatenate([good, good]); best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(g2)):
        r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
    return np.minimum(best, len(Ls))*LST


def item(lay, pl=None, wi=None):
    P = dict(lay['planets'][0], **({'item': pl} if pl else {}))
    W = dict(lay['wind'][0], **({'item': wi} if wi else {}))
    return dict(lay, planets=[P], wind=[W])


def cells(lay, diag=False):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, 180, LST); Ns = np.arange(0, NF + 1, NST)
    M = visits(lay, Ls, Ns)
    excl = dil(M[:, 0, :].any(0))
    excl |= visits(item(lay, pl='ability_off'), [0], Ns)[0].sum(0) > GOK
    excl |= visits(item(lay, wi='ability_off'), Ls[::3], Ns).sum((0, 1)) > WOK
    best = lwin(M, Ls); px, py = lay['planets'][0]['p']
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX) or best[c] > LMAX or np.hypot((c % NX)*C+12-px, (c//NX)*C+12-py) < GMIN: best[c] = 0
    if not (best >= 60).any():
        return best, None, None
    MO = visits(item(lay, pl='gravity_off'), Ls, Ns)
    return best, lwin(MO, Ls), MO[:, 0, :].any(0)


def rand_lay_b(rng):
    # MODE=B: 띠가 먼저(출발 직후 우주선이 지나는 자리, 방향 무작위) → 띠가 실어 간 곳에 FRB 행성(파면이 띠 길 밖으로 밀어 냄).
    sy = rng.uniform(160, 480); v = float(rng.choice([120, 160, 200, 240])); fuel = float(rng.choice([0.8, 1.0, 1.2]))
    bx = rng.uniform(260, 460); by = sy + rng.uniform(-40, 40)
    lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=fuel,
               wind=[dict(p=(round(bx), round(by)), size=(round(rng.uniform(160, 300)), round(rng.uniform(110, 200))), ang=round(rng.uniform(-80, 80) % 360))])
    o = run(lay, [0], [int(rng.integers(0, int(fuel*60) + 1))], L=0, maxf=700, trace=True)
    k = int(rng.integers(90, 240)); dead = int(o['fr'][0]) or 700
    if k >= dead - 5: return None
    x, y, vx, vy, _ = o['tr'][k]; s = np.hypot(vx[0], vy[0]); d = rng.uniform(40, 110)*rng.choice([-1, 1])
    px = x[0] - vy[0]/s*d; py = y[0] + vx[0]/s*d
    if not (380 < px < 900 and 100 < py < 540): return None
    lay['planets'] = [dict(p=(round(px), round(py)), cls=int(rng.integers(0, 3)), ab='frb', phase=0.0)]
    return lay


def rand_lay(rng):
    if os.environ.get('MODE') == 'B':
        for _ in range(30):
            lay = rand_lay_b(rng)
            if lay: return lay
        return None
    # 띠를 돌풍에 밀린 길 위에 둔다: 띠 없이 (L, 꾹) 몇 개를 돌려 밀린 계획 하나를 고르고, 밀린 뒤 K프레임 자리에 띠 중심.
    for _ in range(20):
        sy = rng.uniform(160, 480); v = float(rng.choice([120, 160, 200, 240])); fuel = float(rng.choice([0.8, 1.0, 1.2]))
        px = rng.uniform(380, 700); py = sy + rng.uniform(-120, 120)
        P = dict(p=(round(px), round(py)), cls=int(rng.integers(0, 3)), ab='frb', phase=0.0)
        lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=fuel, planets=[P])
        Ls = rng.integers(0, 180, 12); NF = int(round(fuel*60)); Nn = rng.integers(NF//3, NF + 1, 12)
        cand = []
        for L, N in zip(Ls, Nn):
            o = run(dict(lay, planets=[dict(P, phase=L/60.0)]), [0], [N], L=0, maxf=900, trace=True)
            f0 = int(o['frb_f'][0]); dead = int(o['fr'][0]) or 900
            if f0 < 0: continue
            k = f0 + int(rng.integers(15, 70))
            if k >= dead - 5 or k >= len(o['tr']): continue
            x, y, vx, vy, _ = o['tr'][k]
            if 150 < x[0] < 1000 and 90 < y[0] < 560 and np.hypot(x[0]-px, y[0]-py) > 90: cand.append((x[0], y[0], vx[0], vy[0]))
        if not cand: continue
        x, y, vx, vy = cand[int(rng.integers(len(cand)))]
        ang = np.degrees(np.arctan2(vy, vx)) + rng.uniform(-110, 110)
        lay['wind'] = [dict(p=(round(x), round(y)), size=(round(rng.uniform(160, 300)), round(rng.uniform(110, 200))), ang=round(ang % 360))]
        return lay
    return None


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time(); diag = len(sys.argv) > 3
    for i in range(cnt):
        lay = rand_lay(rng)
        if lay is None: continue
        best, ob, odrift = cells(lay)
        if ob is None: continue
        ok = (best >= 60) & ((ob >= 2*best) | odrift) if not diag else (best >= 60)
        if ok.any():
            top = np.argsort(-(best*ok))[:4]
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c]), int(ob[c]), bool(odrift[c])) for c in top if ok[c]],
                  json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
