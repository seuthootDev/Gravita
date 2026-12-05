# T28 Stage 15 배치 탐색 3 ('장벽' 구조, 2026-12-05). 중력이 없으면 반사 뒤 길은 한 줄(추진은 진행 방향뿐).
# 출발 → 반사판 → 반사 줄 위 정거장 → 둘째 추진 → 줄 한쪽 행성(느리면 붙잡힘 = 정거장 필요) → 반대쪽 펄서가 박자 맞춰 Goal 쪽으로 휨.
# 펄서 끔 = 행성 쪽으로만 휨 → Goal(펄서 쪽)에 못 닿음. 계획 = L × n1 × n2(정거장 다음 프레임부터).
# 사용: python t28b.py <seed> <n>
import sys, time, numpy as np, t28s as T
from scipy.ndimage import binary_dilation
SH = T.SH; CELL = T.CELL


def score(lay, Lstep=10, top=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    n1s = np.arange(6, F+1, 6); r = int(round(0.3*F)); Ls = np.arange(0, per, Lstep)
    N1, N2 = np.meshgrid(n1s, np.array([0, r//2, r, F//2, 10**6]), indexing='ij'); a = N1.ravel(); b = N2.ravel()
    o = T.seg(lay, 0, n1s, np.full(len(n1s), 10**6))
    if (o['cf'] >= 0).sum() < 2: return []
    good = np.zeros(SH + (len(Ls), len(a)), bool); bad = np.zeros(SH, bool)
    lim = a + np.minimum(b, F) <= F
    on = dict(lay, pulsar=[dict(pu, on=9.0, off=0.0)])
    for i, L in enumerate(Ls):
        H, o = T.hits(lay, L, a, b)
        fuel_ok = (o['used'] >= 0.6)
        good[:, :, i, :] = H & fuel_ok[None, None, :]
        Hc, _ = T.hits(lay, L, a[lim], np.minimum(b[lim], F-a[lim]), charger_on=False); bad |= Hc.any(2)
        if i % 2 == 0:
            for ly, kw in ((lay, dict(refl_on=False)), (lay, dict(pulsar_on_flag=False)), (on, {}), (lay, dict(grav=False))):
                if kw.get('pulsar_on_flag') is False or ly is on or 'grav' in kw:
                    if i > 0: continue
                Hx, _ = T.hits(ly, L, a, b, **kw); bad |= Hx.any(2)
    bad = binary_dilation(bad, iterations=1)
    ys, xs = np.mgrid[0:SH[0], 0:SH[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    ok &= np.hypot(xs-pu['p'][0], ys-pu['p'][1]) > 110
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 200
    for c in lay['charger']: ok &= np.hypot(xs-c[0], ys-c[1]) > 100
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 140
    out = []
    for gy, gx in zip(*np.nonzero(~bad & ok)):
        W = good[gy, gx]
        if W.sum() >= 3: out.append((int(W.any(1).sum()), int(W.sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def gen(rng):
    while True:
        sx = rng.uniform(110, 330); sy = rng.uniform(150, 500)
        ang = rng.uniform(-0.3, 0.3); sp = rng.uniform(45, 95); dx, dy = np.cos(ang), np.sin(ang)
        rx = rng.uniform(880, 1080); rl = float(rng.choice([180, 220]))
        ry = sy + np.tan(ang)*(rx - sx)
        if ry - rl/2 < 20 or ry + rl/2 > 630 or (660 < rx and ry + rl/2 > 450): continue
        out = rng.uniform(0.25, 0.75)*rng.choice([-1, 1])  # 반사 뒤 방향: 왼쪽 위/아래
        ox, oy = -np.cos(out), np.sin(out)
        nx, ny = ox - dx, oy - dy; nn = np.hypot(nx, ny); nx /= nn; ny /= nn
        rang = round(float(np.arctan2(ny, nx) + np.pi/2), 2)
        # 실제 반사 방향(반올림 각) 다시 계산
        tx, ty = np.cos(rang+np.pi/2), np.sin(rang+np.pi/2); vn = dx*tx + dy*ty; ox, oy = dx - 2*vn*tx, dy - 2*vn*ty
        hx, hy = rx, ry
        d = rng.uniform(160, 320); cx = hx + ox*d; cy = hy + oy*d
        if not (380 < cx < 900 and 60 < cy < 450): continue
        sgn = rng.choice([-1, 1]); cls = int(rng.choice([0, 1, 2]))
        d3 = rng.uniform(80, 240); s3 = rng.uniform(70, 170)
        qx = cx + ox*d3 - oy*s3*sgn; qy = cy + oy*d3 + ox*s3*sgn
        d4 = d3 + rng.uniform(40, 240); s4 = rng.uniform(70, 170)
        px = cx + ox*d4 + oy*s4*sgn; py = cy + oy*d4 - ox*s4*sgn
        if not (100 < qx < 1050 and 90 < qy < 560 and 50 < px < 1100 and 50 < py < 600): continue
        if T.rect_dist(qx, qy, 688, 480, 1128, 632) < 70 or T.rect_dist(px, py, 688, 480, 1128, 632) < 30: continue
        if T.rect_dist(px, py, 0, 0, 380, 110) < 30 or T.rect_dist(qx, qy, 0, 0, 380, 110) < 60: continue
        # 나가는 길과 떨어짐
        def segd(qx_, qy_):
            t = np.clip(((qx_-sx)*(rx-sx)+(qy_-sy)*(ry-sy))/((rx-sx)**2+(ry-sy)**2), 0, 1)
            return np.hypot(qx_-sx-t*(rx-sx), qy_-sy-t*(ry-sy))
        if segd(qx, qy) < (200, 240, 280)[cls] + 10 or segd(px, py) < 200 or segd(cx, cy) < 70: continue
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*dx), round(sp*dy)), fuel=float(rng.choice([0.8, 1.0, 1.2])),
                    pulsar=[dict(p=(round(px), round(py)), on=float(rng.choice([0.5, 1.0])), off=float(rng.choice([1.0, 1.5, 2.0])), phase=0.0)],
                    refl=[dict(p=(round(rx), round(ry)), ang=rang, len=rl)], charger=[(round(cx), round(cy))],
                    planets=[dict(p=(round(qx), round(qy)), cls=cls)])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time()
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s and s[0][1] >= 4: print('HIT', s[0][0], s, lay, flush=True)
    print('time', round(time.time()-t0, 1), flush=True)
