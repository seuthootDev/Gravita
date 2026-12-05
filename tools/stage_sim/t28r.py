# T28 Stage 15(펄서 + 반사판 + 충전 정거장) 배치 탐색.
# 추진 모델: 출발 L(펄서 한 주기) × 첫 추진 길이 n1(출발 직후) + 둘째 추진(정거장 지난 다음 프레임부터 끝까지 꾹).
# 두 번 돌린다: 1차(둘째 추진 없음)로 정거장 프레임 cf를 얻고, 2차에서 A2 = cf+1. cf 전까지 궤적은 같다(결정성).
# 좋은 칸 = 정상에서 닿고, 정거장 끔(같은 계획, 급유 없음)·펄서 끔·늘 켜짐·반사판 끔으로 못 닿고, 저연료(<70%)로 못 닿는 칸.
# 사용: python t28r.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion, binary_dilation
CELL = 24; LOWF = 0.7; MODE = 'ret'; MAXF = 1100


def plan(lay, L, N, maxf, **kw):
    """L·N 배열(같은 길이) → (2차 결과, trace X, Y, alive). kw는 2차에만(끄기 인자)."""
    out = []
    for li in np.unique(L):
        idx = np.where(L == li)[0]; n = len(idx)
        o1 = S.run(lay, np.full(n, li), li + N[idx], L=int(li), maxf=int(li)+maxf)
        cf = o1['charge_f']; A2 = np.where(cf >= 0, cf + 1, 10**7); B2 = A2 + 10**6
        o = S.run(lay, np.full(n, li), li + N[idx], L=int(li), A2=A2, B2=B2, maxf=int(li)+maxf, trace=True, **kw)
        o['cf'] = cf; out.append((idx, o))
    return out


def cells(lay, Ls, lens, maxf=None, **kw):
    maxf = maxf or MAXF
    LL, NN = np.meshgrid(Ls, lens); L = LL.ravel(); N = NN.ravel()
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(L)), bool); used = np.zeros(len(L)); cf = np.zeros(len(L), int)
    for idx, o in plan(lay, L, N, maxf, **kw):
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
        gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
        m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
        fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], idx[si]] = True
        used[idx] = o['used']; cf[idx] = o['cf']
    return H, L, N, used, cf


def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))


def score(lay, top=3, Lstep=8, nstep=4):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, Lstep); lens = np.arange(4, F+1, nstep)
    q = plan(lay, Ls[::3].repeat(4), np.tile(lens[::max(1, len(lens)//4)][:4], len(Ls[::3])), 600)
    if sum((o['cf'] >= 0).sum() for _, o in q) < 3: return []
    Hn, L, N, used, cf = cells(lay, Ls, lens)
    if (cf >= 0).sum() < 0.1*len(cf): return []
    # 실제 연료 사용 = 누른 총량 / 지급량. 1 − 남은/지급량은 급유 때문에 작게 나온다 → 첫 구간 + 급유 전까지 쓴 양으로 근사하지 않고 n1 기준만 본다.
    low = N < 0.35*F  # 첫 구간이 너무 짧으면(거의 무추진) 제외
    lc = binary_dilation(Hn[:, :, low].any(2), iterations=1)
    if not (Hn[:, :, ~low].any(2) & ~lc).any(): return []
    Hc = cells(lay, Ls, lens, charger_on=False)[0].any(2)
    if (Hn[:, :, ~low].any(2) & ~Hc & ~lc).sum() < 6: return []
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    Hon = cells(on, Ls[:1], lens)[0]
    Hoff = cells(lay, Ls[:1], lens, pulsar_on_flag=False)[0]
    Hr = cells(lay, Ls[::2], lens, refl_on=False)[0]
    oo = binary_dilation(Hon.any(2) | Hoff.any(2) | Hr.any(2), iterations=1)
    cand = ~lc & ~oo & ~Hc
    ys, xs = np.mgrid[0:cand.shape[0], 0:cand.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    px, py = pu['p']; ok &= np.hypot(xs-px, ys-py) > 110
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 200
    for c in lay['charger']: ok &= np.hypot(xs-c[0], ys-c[1]) > 100
    for p in lay.get('planets', []): ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 140
    out = []
    for gy, gx in zip(*np.nonzero(cand & ok)):
        W = Hn[gy, gx].reshape(len(lens), len(Ls))
        e = binary_erosion(W, np.ones((2, 2), bool), border_value=0)
        if W.sum(): out.append((int(e.sum()), int(W.sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def gen(rng):
    # 구조: 왼쪽 출발 → 오른쪽 반사판 → 되튕겨 가운데 정거장 → 급유 뒤 다시 밀어 펄서 옆을 지나 Goal.
    while True:
        sx = rng.uniform(100, 300); sy = rng.uniform(150, 470)
        ang = rng.uniform(-0.45, 0.45); sp = rng.uniform(50, 110)
        rx = rng.uniform(850, 1080); rl = float(rng.choice([180, 220, 260]))
        ry = sy + np.tan(ang)*(rx - sx) + rng.uniform(-60, 60)
        if ry - rl/2 < 20 or ry + rl/2 > 630: continue
        if 660 < rx and ry + rl/2 > 450: continue
        rang = round(float(np.pi/2 + rng.uniform(-0.5, 0.5)), 2)
        dx, dy = np.cos(ang), np.sin(ang); nx, ny = np.cos(rang+np.pi/2), np.sin(rang+np.pi/2)
        vn = dx*nx + dy*ny; ox, oy = dx - 2*vn*nx, dy - 2*vn*ny  # 반사 방향
        if ox > -0.3: continue
        d = rng.uniform(220, 480); cx = rx + ox*d + rng.uniform(-40, 40); cy = ry + oy*d + rng.uniform(-40, 40)
        if not (380 < cx < 860 and 70 < cy < 440): continue
        def segd(qx, qy):
            t = np.clip(((qx-sx)*(rx-sx)+(qy-sy)*(ry-sy))/((rx-sx)**2+(ry-sy)**2), 0, 1)
            return np.hypot(qx-sx-t*(rx-sx), qy-sy-t*(ry-sy))
        if segd(cx, cy) < 80: continue
        pout = MODE == 'out' or (MODE == 'pl' and rng.random() < 0.5)
        if pout:  # 펄서가 나가는 길 옆(Stage 14처럼 반사 각도를 박자가 정함)
            t = rng.uniform(0.35, 0.75); side = rng.choice([-1, 1])*rng.uniform(150, 250)
            px = sx + (rx-sx)*t - dy*side; py = sy + (ry-sy)*t + dx*side
        else:
            d2 = rng.uniform(100, 320); side = rng.choice([-1, 1])*(rng.uniform(50, 160) if MODE == 'ret2' else rng.uniform(90, 230))
            px = cx + ox*d2 - oy*side; py = cy + oy*d2 + ox*side
        if not (60 < px < 1090 and 40 < py < 600): continue
        if MODE == 'pl':  # 정거장 너머 행성(느리면 붙잡힘 → 급유 필요, Stage 13 원리)
            cls = int(rng.choice([1, 2])); d3 = rng.uniform(120, 320); s3 = rng.choice([-1, 1])*rng.uniform(100, 240)
            qx = cx + ox*d3 - oy*s3; qy = cy + oy*d3 + ox*s3
            if not (120 < qx < 1030 and 100 < qy < 540) or rect_dist(qx, qy, 688, 480, 1128, 632) < 90: continue
            if np.hypot(qx-px, qy-py) < 300 or segd(qx, qy) < (240, 280)[cls-1] + 10 or np.hypot(qx-rx, qy-ry) < 200: continue
        if (not pout and MODE in ('ret', 'pl') and segd(px, py) < 170) or (MODE == 'ret2' and segd(px, py) < 120) or np.hypot(px-sx, py-sy) < 200: continue
        if rect_dist(px, py, 688, 480, 1128, 632) < 262: continue
        return dict(margin=10, ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([0.8, 1.0, 1.2])),
                    pulsar=[dict(p=(round(px), round(py)), on=float(rng.choice([1.0, 1.5] if MODE == 'ret2' else [1.0, 1.5])), off=float(rng.choice([0.5, 0.75] if MODE == 'ret2' else [1.5, 2.0])), phase=0.0)],
                    refl=[dict(p=(round(rx), round(ry)), ang=rang, len=rl)], charger=[(round(cx), round(cy))],
                    **({'planets': [dict(p=(round(qx), round(qy)), cls=cls)]} if MODE == 'pl' else {}))


if __name__ == '__main__':
    MODE = sys.argv[3] if len(sys.argv) > 3 else 'ret'
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); res = []
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s and max(x[1] for x in s) >= 4: res.append((s[0][0], s, lay)); print('HIT', s[0][0], s, lay, flush=True)
    res.sort(key=lambda r: -r[0])
    for r in res[:6]: print(r[0], r[1], r[2])
    print('time', round(time.time()-t0, 1), flush=True)
