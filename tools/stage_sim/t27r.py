# T27 Stage 14(펄서 + 반사판) 배치 탐색. 출발 L(펄서 한 주기) × 출발 직후 추진 길이.
# 좋은 칸 = 정상에서 닿고, 펄서 늘 켜짐·펄서 끔·반사판 끔(한 주기)으로는 못 닿고, 저연료(<70%)로도 못 닿는 칸.
# 점수 = Goal 칸의 (L × 길이) WIN 덩어리 침식 크기. 사용: python t27r.py <seed> <n>
import sys, time, numpy as np, t24map as M
from scipy.ndimage import binary_erosion, binary_dilation
LOWF = 0.7
def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))
def score(lay, maxf=700, top=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, 6); lens = np.arange(0, F+1, 3)
    Hn, L, N = M.cells(lay, Ls, lens, maxf=maxf)
    low = N < LOWF*F
    lc = binary_dilation(Hn[:, :, low].any(2), iterations=1)
    if not (Hn[:, :, ~low].any(2) & ~lc).any(): return []
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    Hon, _, _ = M.cells(on, Ls[:1], lens, maxf=maxf)
    Hoff, _, _ = M.cells(lay, Ls[:1], lens, maxf=maxf, pulsar_on_flag=False)
    Hr, _, _ = M.cells(lay, Ls[::2], lens, maxf=maxf, refl_on=False)
    oo = binary_dilation(Hon.any(2) | Hoff.any(2) | Hr.any(2), iterations=1)
    cand = ~lc & ~oo
    ys, xs = np.mgrid[0:cand.shape[0], 0:cand.shape[1]] * M.CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    px, py = pu['p']; ok &= np.hypot(xs-px, ys-py) > 120
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 200
    out = []
    for gy, gx in zip(*np.nonzero(cand & ok)):
        W = Hn[gy, gx].reshape(len(lens), len(Ls))
        e = binary_erosion(W, np.ones((3, 2), bool), border_value=0)
        out.append((int(e.sum()), int(W.sum()), gx*M.CELL, gy*M.CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    # 구조 탐색: 왼쪽 출발 → 위쪽 펄서에 휘어 → 오른쪽 세로 반사판 → 되튕겨 왼쪽 위 Goal.
    while True:
        sx = rng.uniform(110, 280); sy = rng.uniform(300, 470)
        px = rng.uniform(430, 760); py = sy - rng.uniform(60, 230)
        if rect_dist(px, py, 688, 480, 1128, 632) < 262: continue
        rx = rng.uniform(860, 1070); ry = sy + rng.uniform(-200, 40); rl = float(rng.choice([180, 220, 260]))
        if 660 < rx < 1140 and ry + rl/2 > 470: continue
        if ry - rl/2 < 20: continue
        ang = rng.uniform(-0.35, 0.1); sp = rng.uniform(50, 110)
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))), fuel=float(rng.choice([1.0, 1.25, 1.5])),
                    pulsar=[dict(p=(round(px), round(py)), on=float(rng.choice([1.0, 1.5])), off=float(rng.choice([1.5, 2.0])), phase=0.0)],
                    refl=[dict(p=(round(rx), round(ry)), ang=round(float(np.pi/2 + rng.uniform(-0.4, 0.4)), 2), len=rl)])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); res = []
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s and max(x[1] for x in s) >= 8: res.append((s[0][0], s, lay)); print('HIT', s[0][0], s, lay, flush=True)
    res.sort(key=lambda r: -r[0])
    for r in res[:6]: print(r[0], r[1], r[2])
    print('time', round(time.time()-t0, 1))
