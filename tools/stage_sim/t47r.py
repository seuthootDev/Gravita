# T47 Stage 25(자기장 + 가스 구름) 배치 탐색 = t45r(구름 필수성: 결정이 구름 안, noD 0) + t46r 필터(행성 제거·중력 끔으로 못 닿음, 자기장 끔 닿음 10% 이하).
#  배치: 출발 + 자기장 행성 하나(spin ±1, M/L) + 구름 하나(방치 궤적 중 자기장 영역 또는 영향권 안 한 점, 몸체 + 30과 안 겹침).
#  좋은 칸 = noD 계획 0, D이고 연료 70% 이상 계획 8개 이상, 자기장 끔 닿음 <= 10%. 점수 = min(시작이 구름 안 WIN, A 칸 수×4).
#  튜플 (점수, D-WIN, 시작 안, 자기장 끔 닿음, A칸, x, y). 사용: python t47r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from t45r import cells
from scipy.ndimage import binary_dilation
UI = [(688, 470, 1152, 648), (0, 0, 380, 140)]


def gen(rng):
    while True:
        sx = rng.uniform(80, 360); sy = rng.uniform(150, 560)
        if sx < 380 and sy < 140: continue
        cls = int(rng.choice([1, 2])); body, Rp = S.PLANET[cls][:2]
        px = rng.uniform(460, 860); py = rng.uniform(170, 430)
        d0 = np.hypot(px-sx, py-sy)
        if d0 < Rp + 20: continue
        u = np.array([px-sx, py-sy])/d0; perp = np.array([-u[1], u[0]])*rng.choice([-1, 1])
        tgt = np.array([px, py]) + perp*(body+S.MAG_MARGIN)*rng.uniform(0.2, 1.8)
        v = tgt - (sx, sy); sp = rng.uniform(70, 200); v = v/np.hypot(*v)*sp
        lay = dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])),
                   planets=[dict(p=(round(px), round(py)), cls=cls, ab='mag', spin=int(rng.choice([1, -1])))])
        o = S.run(lay, [0], [0], maxf=900, trace=True)
        if o['res'][0] in (0, 1): continue
        X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
        end = o['fr'][0]-1; d = np.hypot(X-px, Y-py)
        zone = np.nonzero((d < Rp) & (np.arange(len(X)) < end))[0]
        if len(zone) < 40: continue
        k = int(rng.choice(zone)); r = float(rng.choice([80, 95, 110])); cx, cy = X[k], Y[k]
        if np.hypot(cx-px, cy-py) < r + body + 30 or np.hypot(cx-sx, cy-sy) < r + 60: continue
        if not (r < cx < 1152-r and r < cy < 648-r): continue
        if (cx - r < 380 and cy - r < 140): continue
        lay['clouds'] = [dict(p=(round(cx), round(cy)), r=r)]
        lay['amax'] = int(min(k + 120, 400))
        return lay


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3); As = np.arange(0, lay['amax'], 4)
    Hn, A, N, o = cells(lay, As, lens)
    Hg, _, _, _ = cells(lay, As, lens, grav=False)
    Hr, _, _, _ = cells(lay, As, lens, grav=False, ability_on=False)
    Ha, _, _, _ = cells(lay, As, lens, ability_on=False)
    body = S.PLANET[lay['planets'][0]['cls']][0]
    okf = (o['used'] >= 0.7) & (o['dmin'] >= body + 20)
    bad = Hg.any(2) | Hr.any(2)
    ys, xs = np.mgrid[0:bad.shape[0], 0:bad.shape[1]] * 24
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    p = lay['planets'][0]['p']; c = lay['clouds'][0]
    ok &= np.hypot(xs-p[0], ys-p[1]) > body + 70
    ok &= np.hypot(xs-c['p'][0], ys-c['p'][1]) > c['r'] + 50
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    out = []
    for gy, gx in zip(*np.nonzero(~bad & ok)):
        h = Hn[gy, gx]
        if (h & ~o['D']).any(): continue
        W = h & okf & o['D']
        if W.sum() < 8 or Ha[gy, gx].sum() > W.sum()*0.1: continue
        nA = len(set(A[W].tolist())); si = int((W & o['s_in']).sum())
        out.append((min(si, nA*4), int(W.sum()), si, int(Ha[gy, gx].sum()), nA, gx*24, gy*24))
    out.sort(reverse=True)
    return out[:top]


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:3]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
