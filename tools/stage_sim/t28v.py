# T28 Stage 15 (b) 반사판 + 충전 정거장 탐색. 출발(왼쪽으로 날아감) → 판(꺾어 위오른쪽) → 곧은 길 위 정거장 → Large 행성 위 → Goal.
# Stage 13 줄(정거장·행성 상대 위치)을 시작안으로 흔든다. 펄서 없음 → L=0, 계획 = 추진 시작 A × 길이 N(t26r.cells).
# 나쁜 칸 = 정거장 끔(N ≤ F)·반사판 끔·중력 끔으로 닿는 칸. 사용: python t28v.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion, binary_dilation
import t26r
CELL = t26r.CELL


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+40, 3)
    Hn, A, N, o = t26r.cells(lay, lens)
    if not (o['charge_f'] >= 0).any() or not (o['bounces'] > 0).any(): return []
    used = o['used']; okf = (used >= 0.7) & (used <= 0.95) & (o['dmin'] >= 72) & (o['bounces'] > 0)
    if not okf.any(): return []
    AS0 = t26r.AS; t26r.AS = np.arange(0, 401, 8)  # 정거장 끔은 판 뒤 늦은 추진까지
    bad = t26r.cells(lay, np.arange(0, F+1, 3), maxf=1300, charger_on=False)[0].any(2); t26r.AS = AS0
    bad |= t26r.cells(lay, lens, grav=False)[0].any(2)
    bad |= t26r.cells(lay, lens, refl_on=False)[0].any(2)
    oo = binary_dilation(bad, iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 180
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    for c in lay['charger']: ok &= np.hypot(xs-c[0], ys-c[1]) > 120
    r = lay['refl'][0]['p']; ok &= np.hypot(xs-r[0], ys-r[1]) > 200
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        W = (Hn[gy, gx] & okf).reshape(len(lens), len(t26r.AS))
        e = binary_erosion(W, np.ones((3, 3), bool), border_value=0)
        if W.sum(): out.append((int(e.sum()), int(W.sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def two(lay, a_step=16, g_step=12):  # 정거장 끔 + 두 구간(합 = 지급량) 거친 검사 → WIN 수
    F = int(round(lay['fuel']*60)); A1 = []; B1 = []; A2 = []; B2 = []
    for a in range(0, 244, a_step):
        for n1 in range(0, F+1, 4):
            for a2 in range(a+n1+2, a+n1+500, g_step):
                A1.append(a); B1.append(a+n1); A2.append(a2); B2.append(a2+F-n1)
    w = 0
    for k in range(0, len(A1), 20000):
        sl = slice(k, k+20000)
        o = S.run(lay, np.array(A1[sl]), np.array(B1[sl]), L=0, A2=np.array(A2[sl]), B2=np.array(B2[sl]), maxf=1500, charger_on=False)
        w += int((o['res'] == 1).sum())
    return w


def gen(rng):
    while True:
        bx = rng.uniform(110, 320); by = rng.uniform(330, 540)
        ao = rng.uniform(-0.8, -0.3); u = np.array([np.cos(ao), np.sin(ao)]); w = np.array([-u[1], u[0]])
        th = rng.uniform(-0.5, 0.6); D = rng.uniform(100, 250)
        e = np.array([np.cos(th), np.sin(th)]); sx, sy = bx + D*e[0], by + D*e[1]; din = -e
        if np.dot(din, u) > 0.5: continue  # 꺾임이 작으면 판 의미 없음
        if not (60 < sx < 1090 and 60 < sy < 600) or (sx > 660 and sy > 440) or (sx < 370 and sy < 100): continue
        n = u - din; n /= np.linalg.norm(n); t = np.array([-n[1], n[0]])
        rx, ry = bx - n[0]*12, by - n[1]*12; rl = float(rng.choice([140, 180, 220]))
        ends = [(rx + t[0]*rl/2*k, ry + t[1]*rl/2*k) for k in (-1, 1)]
        if any(not (15 < q[0] < 1137 and 15 < q[1] < 633) for q in ends): continue
        dc = rng.uniform(120, 300); cx, cy = bx + u[0]*dc, by + u[1]*dc
        al = rng.uniform(480, 720); pp = rng.choice([-1, 1], p=[0.25, 0.75])*rng.uniform(160, 250)
        px, py = bx + u[0]*al + w[0]*pp, by + u[1]*al + w[1]*pp
        cls = int(rng.choice([1, 2], p=[0.3, 0.7])); R = (200, 240, 280)[cls]
        if not (200 < px < 1050 and 100 < py < 520) or t26r.rect_dist(px, py, 688, 480, 1128, 632) < R + 4: continue
        if not (60 < cx < 1090 and 60 < cy < 560) or np.hypot(cx-px, cy-py) < 120: continue
        sp = rng.uniform(60, 100)
        return dict(margin=int(rng.choice([160, 10])), ship=(round(sx), round(sy)), v0=(round(sp*din[0]), round(sp*din[1])),
                    fuel=float(rng.choice([1.0, 1.25, 1.5])), refl=[dict(p=(round(rx), round(ry)), ang=round(float(np.arctan2(t[1], t[0])), 2), len=rl)],
                    charger=[(round(cx), round(cy))], planets=[dict(p=(round(px), round(py)), cls=cls)])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time()
    for i in range(n):
        if time.time() - t0 > 250: break
        lay = gen(rng); s = score(lay)
        if s and s[0][0] >= 4:
            g = dict(lay, G=(int(s[0][2]), int(s[0][3]))); print('HIT', s[0][0], s, lay, 'two', two(g), flush=True)
    print('time', round(time.time()-t0, 1), 'n', i+1, flush=True)
