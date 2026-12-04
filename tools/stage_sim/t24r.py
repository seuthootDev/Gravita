# T24 강건 탐색: 좋은 칸(t24s 조건) 중 (출발 L × 추진 길이) WIN 덩어리가 넓은 Goal을 찾는다.
# 덩어리 = L ±4 프레임 × 길이 ±6 프레임이 모두 닿는 해법 수(침식). maxf 600.
import sys, time, numpy as np, t24map as M
from scipy.ndimage import binary_erosion, binary_dilation
LOWF = 0.4
def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))
def score(lay, maxf=600, top=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, 4); lens = np.arange(0, F+1, 2)
    Hn, L, N = M.cells(lay, Ls, lens, maxf=maxf)
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    Hon, _, _ = M.cells(on, Ls[:1], lens, maxf=maxf)
    Hoff, _, _ = M.cells(lay, Ls[:1], lens, maxf=maxf, pulsar_on_flag=False)
    low = N < LOWF*F
    lc = binary_dilation(Hn[:, :, low].any(2), iterations=1); oo = binary_dilation(Hon.any(2) | Hoff.any(2), iterations=3)
    cand = ~lc & ~oo
    ys, xs = np.mgrid[0:cand.shape[0], 0:cand.shape[1]] * M.CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    px, py = pu['p']; ok &= np.hypot(xs-px, ys-py) > 120
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    out = []
    for gy, gx in zip(*np.nonzero(cand & ok)):
        W = Hn[gy, gx].reshape(len(lens), len(Ls))  # meshgrid(Ls, lens) → [len, L]
        e = binary_erosion(W, np.ones((7, 3), bool), border_value=0)
        out.append((int(e.sum()), int(W.sum()), gx*M.CELL, gy*M.CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        sx = rng.uniform(80, 320); sy = rng.uniform(130, 520)
        px = rng.uniform(380, 820); py = rng.uniform(150, 420)
        if rect_dist(px, py, 690, 570, 1128, 632) < 262: continue
        if 688 < px < 1128 and py > 470: continue
        if sx < 380 and sy < 110: continue
        ang = rng.uniform(-0.7, 0.7); sp = rng.uniform(50, 130)
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))), fuel=float(rng.choice([1.0, 1.5, 2.0, 2.5])),
                    pulsar=[dict(p=(round(px), round(py)), on=float(rng.choice([1.0, 1.5, 2.0, 2.5])), off=float(rng.choice([1.5, 2.0, 2.5, 3.0])), phase=0.0)])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); res = []
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('time', round(time.time()-t0, 1))
