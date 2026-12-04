# T16 재설계: Stage 8 "연료 나눠 쓰기" 배치 탐색.
# 무작위 배치(우주선·행성 A·B·연료)마다 두 구간 해법(첫 구간은 출발 직후 [0,l1), 둘째 [c,c+l2))과
# 단일 구간 해법 전부의 궤적을 래스터로 찍어, "두 구간 WIN 덩어리 + 단일 WIN 0" Goal 칸을 찾는다.
# 래스터는 근사다. 고른 후보는 verify()로 sim8b.run(goal=...) 정밀 검사한다.
import numpy as np, sim8b as S, sys, json
from goalmap8b import raster, GS, NX, NY
PANEL = (690, 570, 1128, 632)


def rect_dist(px, py, r):
    dx = max(r[0]-px, 0, px-r[2]); dy = max(r[1]-py, 0, py-r[3]); return np.hypot(dx, dy)


def two_grid(lay, F, step=6, cstep=10, cmax=480):
    A1 = []; B1 = []; A2 = []; B2 = []
    for l1 in range(4, F-3, step):
        for c in range(l1+20, cmax, cstep):
            for l2 in range(4, F-l1+1, step):
                A1.append(0); B1.append(l1); A2.append(c); B2.append(c+l2)
    return [np.array(v) for v in (A1, B1, A2, B2)]


def single_grid(F, amax=600, astep=4, lstep=2):
    AA, LL = np.meshgrid(np.arange(0, amax, astep), np.arange(2, F+1, lstep))
    return AA.ravel(), (AA+LL).ravel()


def candidates(lay, maxf=720):
    F = int(round(lay['fuel']*60))
    a1, b1, a2, b2 = two_grid(lay, F)
    o2 = S.run(lay, a1, b1, A2=a2, B2=b2, maxf=maxf, trace=True); H2 = raster(o2, len(a1))
    sa, sb = single_grid(F)
    o1 = S.run(lay, sa, sb, maxf=maxf, trace=True); H1 = raster(o1, len(sa)).any(0)
    oi = S.run(lay, [0], [0], maxf=maxf, trace=True); Hi = raster(oi, 1)[0]
    og = S.run(lay, [0], [F], grav=False, maxf=maxf, trace=True); Hg = raster(og, 1)[0]
    u = o2['used']*100; ok = (u >= 70) & (u <= 95)
    cnt = (H2 & ok[:, None]).sum(0)
    if not (cnt >= 12).any(): return []
    Hr = np.zeros_like(H1)
    for i in range(len(lay['planets'])):  # 행성 하나를 지워도 지나는 칸은 버린다(두 행성 모두 필수)
        l2 = dict(lay); l2['planets'] = [p for j, p in enumerate(lay['planets']) if j != i]
        o3 = S.run(l2, a1, b1, A2=a2, B2=b2, maxf=maxf, trace=True); Hr |= raster(o3, len(a1)).any(0)
    out = []
    for c in np.nonzero(cnt >= 12)[0]:
        if H1[c] or Hi[c] or Hg[c] or Hr[c]: continue
        gx = (c % NX)*GS; gy = (c//NX)*GS
        if not (60 <= gx <= 1090 and 60 <= gy <= 590) or (gx < 400 and gy < 120): continue
        if rect_dist(gx, gy, PANEL) < 40: continue
        if any(np.hypot(gx-p['p'][0], gy-p['p'][1]) < 110 for p in lay['planets']): continue
        out.append(((gx, gy), int(cnt[c])))
    out.sort(key=lambda t: -t[1])
    return out


def verify(lay, maxf=900):
    F = int(round(lay['fuel']*60))
    AA, LL = np.meshgrid(np.arange(0, 600), np.arange(1, F+1)); sa = AA.ravel(); sb = sa + LL.ravel()
    o1 = S.run(lay, sa, sb, maxf=maxf)
    a1, b1, a2, b2 = two_grid(lay, F, step=2, cstep=4)
    o2 = S.run(lay, a1, b1, A2=a2, B2=b2, maxf=maxf)
    w = o2['res'] == 1; u = o2['used']*100
    good = w & (u >= 70) & (u <= 95)
    idle = S.run(lay, [0], [0], maxf=1500)['res'][0]
    ng = S.run(lay, [0], [F], grav=False, maxf=1500)['res'][0]
    rm = []
    for i in range(len(lay['planets'])):
        l2 = dict(lay); l2['planets'] = [p for j, p in enumerate(lay['planets']) if j != i]
        rm.append(int((S.run(l2, a1, b1, A2=a2, B2=b2, maxf=maxf)['res'] == 1).sum()))
    return dict(single=int((o1['res'] == 1).sum()), two=int(w.sum()), good=int(good.sum()),
                star_ok=int((good & o2['got']).sum()) if lay.get('star') else None,
                cheap=int((w & (u < 70)).sum()), idle=int(idle), nograv=int(ng), rm=rm,
                o2=o2, a1=a1, b1=b1, a2=a2, b2=b2)


def rand_layout(rng):
    while True:
        ang = np.radians(rng.uniform(-45, 45)); sp = rng.uniform(40, 140)
        ship = (int(rng.uniform(60, 200)), int(rng.uniform(140, 560)))
        pa = (int(rng.uniform(280, 580)), int(rng.uniform(110, 540)))
        pb = (int(rng.uniform(600, 960)), int(rng.uniform(100, 540)))
        ca, cb = int(rng.integers(0, 3)), int(rng.integers(0, 3))
        if np.hypot(pa[0]-pb[0], pa[1]-pb[1]) < 300: continue
        if np.hypot(ship[0]-pa[0], ship[1]-pa[1]) < S.PLANET[ca][1] + 20: continue
        if any(rect_dist(p[0], p[1], PANEL) < S.PLANET[c][1] for p, c in ((pa, ca), (pb, cb))): continue
        return dict(ship=ship, v0=(round(sp*np.cos(ang), 1), round(sp*np.sin(ang), 1)),
                    fuel=round(float(rng.choice([1.0, 1.25, 1.5, 1.75, 2.0])), 2),
                    planets=[dict(p=pa, cls=ca), dict(p=pb, cls=cb)])


if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0; N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    rng = np.random.default_rng(seed)
    for k in range(N):
        lay = rand_layout(rng); cs = candidates(lay)
        if cs:
            print(json.dumps(dict(lay=lay, cands=cs[:5]), default=int), flush=True)
