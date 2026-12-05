# T32 Stage 17(화염 입문) 배치 탐색 2: 우주선이 화염 행성 곁에서 접선 속도로 출발한다(묶인 궤도).
#  방치하면 열 영역을 여러 번 지나 과열(HEAT). 일찍 한 번에 밀어 빠져나가면 산다. 늦게 밀면 화염 끔에선 닿는데 화염 켬이면 터진다.
#  (t32r: 출발 직후 곧은 길에서 미는 배치는 과열 실패가 드물고 화염이 결과를 거의 안 바꿨다 — 과열은 묶인 궤도에서만 생긴다.)
# 좋은 칸 = 화염 켬 WIN(연료 70% 이상) 많고, 화염 끔에서만 닿는 계획(= 늦게 밀기) 많고, 중력 끔으로 못 닿음, 방치는 HEAT.
# 점수 = min(첫 근점 25프레임 전까지 미는 WIN 수, 창 A 칸 수×6, 화염 끔에서만 닿는 수) - 늦은(A>=32, 근점 근처) WIN 수/2.
#  (처음 점수 min(WIN, 화염 끔에서만)으로 고른 배치는 창이 첫 근점(출발 뒤 약 70프레임)에 있어 근점 점화였다.) 사용: python t32o.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
CELL = 24
AS = np.arange(0, 241, 8)
def cells(lay, lens, maxf=1200, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, A, N, o
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] != 8: return []
    io = S.run(lay, [0], [0], L=0, maxf=400, trace=True, ability_on=False); p0 = lay['planets'][0]['p']
    rr = np.array([np.hypot(t[0][0]-p0[0], t[1][0]-p0[1]) for t in io['tr']]); peri = int(np.argmin(rr[:200]))  # 첫 근점 프레임
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, A, N, o = cells(lay, lens); Hi, _, _, oi = cells(lay, lens, ability_on=False); Hg, _, _, _ = cells(lay, lens, grav=False)
    okf = o['used'] >= 0.7; low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    p = lay['planets'][0]['p']; ok &= np.hypot(xs-p[0], ys-p[1]) > 200
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf; We = W & (A < peri-25); Wl = h & (A >= peri-25) & (A < peri+60)  # 근점 근처(늦게) WIN은 반목표라 깎는다
        if We.sum() < 6 or (h & low).sum() > W.sum()*0.15: continue
        offonly = int((Hi[gy, gx] & ~h).sum())
        nA = len(set(A[We].tolist()))  # 창 폭(A 칸 수, 8프레임 간격)
        out.append((min(int(We.sum()), offonly, nA*6) - int(Wl.sum())//2, nA, int(We.sum()), int(Wl.sum()), offonly, int(idle['fr'][0]), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        cls = int(rng.choice([1, 2])); R = (200, 240, 280)[cls]
        px = rng.uniform(300, 850); py = rng.uniform(170, 420)
        th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(140, R-15)
        sx = px + r0*np.cos(th); sy = py + r0*np.sin(th)
        if sx < 60 or sx > 1090 or sy < 50 or sy > 600 or (sx < 380 and sy < 140): continue
        if sx > 680 and sy > 470: continue
        if py + R > 478 and px + R > 688: continue
        sgn = rng.choice([-1, 1]); sp = rng.uniform(60, 260)
        vx = -np.sin(th)*sgn*sp; vy = np.cos(th)*sgn*sp
        return dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice([0.6, 0.8, 1.0, 1.2])),
                    planets=[dict(p=(round(px), round(py)), cls=cls, ab='fire')])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
