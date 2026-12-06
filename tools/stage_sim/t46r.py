# T46 Stage 24(자기장 + 단원 2 오브젝트) 배치 탐색 = t34r(능력 행성 + 반사판/정거장)을 자기장으로 넓힘.
#  자기장 행성 spin은 무작위(±1), 영역 여유 = MAG_MARGIN. 점수·칸 지도는 t34r.score 그대로
#  (min(WIN 70%+, 오브젝트 켬에서만, 자기장 끔/켬 차이, A 칸 수×6), 오브젝트 끔 WIN이 많으면 버림).
#  score(T46): 행성 제거(중력·자기장 끔)도 못 닿고, 끝까지 꾹이 아닌 WIN(70%+) 수 = 점수. 튜플 (점수, A칸, W, 저연료, 판 끔 W, 자기장 끔 W, 방치, x, y)
#  사용: python t46r.py <seed> <seconds> <refl|ch> [mode 0 묶인 출발 / 1 멀리서 / -1 섞음]
import sys, time, numpy as np, sim12 as S, t34r as R
from scipy.ndimage import binary_dilation
OB = 'refl'; MODE = -1
def gen(rng):
    while True:
        cp = int(rng.choice([0, 1, 2])); pp = rng.uniform([300, 160], [880, 440]); bp, Rp = S.PLANET[cp][:2]
        if any(R.circ_rect(pp[0], pp[1], bp + S.MAG_MARGIN, rc) for rc in R.UI): continue
        marg = S.MAG_MARGIN; mode = MODE if MODE >= 0 else int(rng.integers(2))
        if mode == 0:
            th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(bp+marg+10, Rp-10)
            s = np.sqrt(S.PLANET[cp][2]/r0) * rng.uniform(0.55, 1.0) * rng.choice([-1, 1])
            sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)]); vx, vy = -np.sin(th)*s, np.cos(th)*s
        else:
            sx, sy = rng.uniform([60, 60], [1090, 590]); u = pp - (sx, sy); d = np.hypot(*u)
            if d < Rp: continue
            perp = np.array([-u[1], u[0]])/d * rng.choice([-1, 1]); tgt = pp + perp*(bp+marg)*rng.uniform(0.3, 1.6)
            v = tgt-(sx, sy); s = rng.uniform(80, 260); vx, vy = v/np.hypot(*v)*s
        if sx < 60 or sx > 1090 or sy < 50 or sy > 600 or (sx < 380 and sy < 140) or (sx > 680 and sy > 470): continue
        if np.hypot(sx-pp[0], sy-pp[1]) < bp + marg + 5: continue
        lay = dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice([0.7, 0.9, 1.2, 1.5])),
                   planets=[dict(p=(round(pp[0]), round(pp[1])), cls=cp, ab='mag', spin=int(rng.choice([1, -1])))])
        F = int(round(lay['fuel']*60)); A = rng.integers(0, 160, 12); N = rng.integers(0, F+1, 12)
        o = S.run(lay, A, A+N, L=0, maxf=700, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); j = int(rng.integers(12))
        end = int(o['fr'][j]) - 2 if o['fr'][j] > 0 else len(X) - 1
        if end < 40: continue
        fi = int(rng.integers(25, end)); op = np.array([X[fi, j], Y[fi, j]])
        if not (80 < op[0] < 1070 and 70 < op[1] < 560): continue
        if (op[0] < 400 and op[1] < 140) or (op[0] > 660 and op[1] > 450): continue
        if np.hypot(*(op-pp)) < bp + 40: continue
        if np.hypot(op[0]-sx, op[1]-sy) < 60: continue
        if OB == 'refl': lay['refl'] = [dict(p=(round(op[0]), round(op[1])), ang=round(float(rng.uniform(0, np.pi)), 2), len=float(rng.choice([160, 200, 240])))]
        else: lay['charger'] = [(round(op[0]), round(op[1]))]
        return lay
def score(lay, top=3):
    # t34r.score + 행성 제거(중력·자기장 끔)도 못 닿아야 하고, 끝까지 꾹(N >= F)이 아닌 WIN을 센다(길이로 고르는 판단).
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] in (0, 1): return []
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, A, N, o = R.cells(lay, lens)
    Ho, _, _, _ = R.cells(lay, lens, refl_on=False); Ha, _, _, _ = R.cells(lay, lens, ability_on=False)
    Hg, _, _, _ = R.cells(lay, lens, grav=False); Hr, _, _, _ = R.cells(lay, lens, grav=False, ability_on=False)
    okf = (o['used'] >= 0.7) & (N < F); low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2) | Hr.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * R.CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0] + 110
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf
        if W.sum() < 4 or (h & low).sum() > W.sum()*0.2: continue
        if Ho[gy, gx].sum() > W.sum()*0.1 or Ha[gy, gx].sum() > W.sum()*0.1: continue
        nA = len(set(A[W].tolist()))
        out.append((min(int(W.sum()), nA*4), nA, int(W.sum()), int((h & low).sum()), int(Ho[gy, gx].sum()), int(Ha[gy, gx].sum()), int(idle['res'][0]), gx*R.CELL, gy*R.CELL))
    out.sort(reverse=True)
    return out[:top]
if __name__ == '__main__':
    OB = sys.argv[3]; MODE = int(sys.argv[4]) if len(sys.argv) > 4 else -1
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:3]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
