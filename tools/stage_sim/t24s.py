# T24 배치 랜덤 탐색: '#' 칸(연료 65% 이상만 닿음, 늘 켜짐·끔으론 못 닿음, 8개 이상) 수가 많은 배치.
import sys, time, numpy as np, t24map as M
def score(lay, maxf=480):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, 8); lens = np.arange(0, F+1, 4)
    Hn, L, N = M.cells(lay, Ls, lens, maxf=maxf)
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    Hon, _, _ = M.cells(on, Ls[:1], lens, maxf=maxf)
    Hoff, _, _ = M.cells(lay, Ls[:1], lens, maxf=maxf, pulsar_on_flag=False)
    low = N < 0.65*F
    lc = Hn[:, :, low].sum(2); hc = Hn[:, :, ~low].sum(2); oo = Hon.any(2) | Hoff.any(2)
    good = (lc == 0) & (hc >= 6) & ~oo
    ys, xs = np.mgrid[0:good.shape[0], 0:good.shape[1]] * M.CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 460))
    px, py = pu['p']; ok &= np.hypot(xs-px, ys-py) > 120
    g = good & ok
    return int(g.sum()), g
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); res = []
    for i in range(n):
        sx = rng.uniform(80, 300); sy = rng.uniform(140, 520)
        ang = rng.uniform(-0.6, 0.6); sp = rng.uniform(60, 130)
        lay = dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))), fuel=float(rng.choice([1.0, 1.25, 1.5, 2.0])),
                   pulsar=[dict(p=(round(rng.uniform(400, 800)), round(rng.uniform(180, 460))), on=float(rng.choice([1.0, 1.5, 2.0, 3.0])), off=float(rng.choice([1.5, 2.0, 3.0, 4.0])), phase=0.0)])
        s, g = score(lay); res.append((s, lay))
    res.sort(key=lambda r: -r[0])
    for s, lay in res[:6]: print(s, lay)
    print('time', round(time.time()-t0, 1))
