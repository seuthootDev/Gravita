# T52 4판 구간 2(t51e 방식): 구간 1(t52b 수렴 배치) + 자기장 행성 M(얼음 뒤 수렴 경로 근처, 등급·회전 무작위).
#  계획 = A1 {0, 40, 80} × N1 {ncap, +6, +12} × (서리 나옴 fe + d, d 0..150 step 3, 남은 연료 끝까지 꾹).
#  칸 점수 = 9쌍 모두 d 연속 창 >= 24프레임이면 창 길이 최소값. 나쁨 = 둘째 추진 없음 · 한 번 밀기 0.5% 초과 · 서리 끔 · 자기장 끔 · M 제거 · I 제거.
#  사용: python t52e.py <구간1 이름> <seed> <초>
import sys, time, numpy as np, sim12 as S
from t50s import ras, C, GX, GY
from t50r import hidden
from t52b import state
SEG = {
 'V1': dict({'ship': (222, 515), 'v0': (306, -18), 'vmax': 350.0, 'fuel': 1.08, 'ncap': 21, 'planets': [{'p': (820, 410), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'V2': dict({'ship': (262, 440), 'v0': (297, -80), 'vmax': 350.0, 'fuel': 0.95, 'ncap': 20, 'planets': [{'p': (825, 362), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'V3': dict({'ship': (138, 349), 'v0': (262, 48), 'vmax': 300.0, 'fuel': 0.6, 'ncap': 16, 'planets': [{'p': (736, 359), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'V4': dict({'ship': (114, 602), 'v0': (241, -23), 'vmax': 300.0, 'fuel': 0.88, 'ncap': 27, 'planets': [{'p': (596, 452), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'V5': dict({'ship': (161, 543), 'v0': (218, -20), 'vmax': 300.0, 'fuel': 1.27, 'ncap': 38, 'planets': [{'p': (739, 390), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'U1': dict({'ship': (269, 323), 'v0': (268, -16), 'vmax': 300.0, 'fuel': 0.82, 'ncap': 15, 'planets': [{'p': (768, 185), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'U2': dict({'ship': (156, 212), 'v0': (250, 94), 'vmax': 350.0, 'fuel': 1.0, 'ncap': 39, 'planets': [{'p': (706, 502), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'U3': dict({'ship': (125, 465), 'v0': (262, 9), 'vmax': 300.0, 'fuel': 0.68, 'ncap': 18, 'planets': [{'p': (650, 584), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'U4': dict({'ship': (150, 166), 'v0': (231, 148), 'vmax': 300.0, 'fuel': 0.53, 'ncap': 12, 'planets': [{'p': (494, 510), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'U5': dict({'ship': (105, 274), 'v0': (253, 126), 'vmax': 350.0, 'fuel': 0.92, 'ncap': 32, 'planets': [{'p': (587, 593), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'U6': dict({'ship': (136, 566), 'v0': (202, -127), 'vmax': 300.0, 'fuel': 1.17, 'ncap': 29, 'planets': [{'p': (581, 168), 'cls': 0, 'ab': 'ice'}]}, wb=(0, 0, 1728, 756), margin=160),
 'T1': {'ship': (229, 395), 'v0': (97, 44), 'vmax': 300.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.83, 'ncap': 90, 'planets': [{'p': (828, 550), 'cls': 0, 'ab': 'ice'}]},
 'T2': {'ship': (240, 579), 'v0': (127, -36), 'vmax': 300.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.63, 'ncap': 78, 'planets': [{'p': (859, 520), 'cls': 0, 'ab': 'ice'}]},
 'T3': {'ship': (153, 362), 'v0': (106, -11), 'vmax': 300.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.9, 'ncap': 90, 'planets': [{'p': (725, 197), 'cls': 0, 'ab': 'ice'}]},
 'T4': {'ship': (275, 302), 'v0': (110, -36), 'vmax': 300.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.83, 'ncap': 86, 'planets': [{'p': (896, 213), 'cls': 0, 'ab': 'ice'}]},
 'S4a': {'ship': (278, 388), 'v0': (97, -23), 'vmax': 250.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.77, 'ncap': 70, 'planets': [{'p': (853, 131), 'cls': 0, 'ab': 'ice'}]},
 'S4b': {'ship': (161, 605), 'v0': (95, 8), 'vmax': 250.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.83, 'ncap': 72, 'planets': [{'p': (784, 540), 'cls': 0, 'ab': 'ice'}]},
 'S2a': {'ship': (259, 316), 'v0': (86, 55), 'vmax': 250.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.88, 'ncap': 69, 'planets': [{'p': (824, 539), 'cls': 0, 'ab': 'ice'}]},
}


def path(seg):  # 기준 경로: 첫 추진 (0, ncap) → fe + d(0/30/60/90) 뒤 끝까지 꾹
    F = int(round(seg['fuel']*60)); nc = seg['ncap']
    ok, fe, *_ = state(seg, np.array([0]), np.array([nc]), k=0); fe = int(fe[0]); out = []
    for d in (0, 30, 60, 90):
        o = S.run(seg, [0], [nc], A2=np.array([fe+d]), B2=np.array([fe+d+F-nc]), maxf=1500, trace=True)
        X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']]); VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
        e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X)
        out.append((fe, X[:e], Y[:e], VX[:e], VY[:e]))
    return out


def gen(rng, seg, P):
    fe, X, Y, VX, VY = P[int(rng.integers(len(P)))]
    if len(X) < fe+40: return None
    j = int(rng.integers(fe+20, min(len(X), fe+300)))
    vv = np.array([VX[j], VY[j]]); vv /= np.hypot(*vv)+1e-9; sg = rng.choice([-1, 1])
    cm = int(rng.choice([0, 1])); bm, Rm = S.PLANET[cm][:2]; off = rng.uniform(bm+15, bm+S.MAG_MARGIN+30)
    mx = X[j] - vv[1]*sg*off; my = Y[j] + vv[0]*sg*off
    I = seg['planets'][0]
    if not (bm+40 < mx < 1728-bm-40 and bm+40 < my < 756-bm-40) or hidden(mx, my): return None
    if np.hypot(mx-I['p'][0], my-I['p'][1]) < S.PLANET[I['cls']][1] + Rm + 20: return None
    return dict(seg, planets=[I, dict(p=(round(mx), round(my)), cls=cm, ab='mag', spin=int(rng.choice([-1, 1])))])


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); nc = lay['ncap']
    A = np.repeat([0, 40, 80], 3); N = np.tile([nc, nc+6, nc+12], 3); N = np.minimum(N, F-6)
    ok, fe, *_ = state(lay, A, N, k=0)
    if not ok.all(): return []
    ds = np.arange(0, 150, 3)
    R = np.array([(a, a+n, w+d, w+d+F-n) for a, n, w in zip(A, N, fe) for d in ds])
    H = ras(lay, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3).reshape(GY, GX, len(A), len(ds)).astype(np.int8)
    k = int(__import__("os").environ.get("KWIN", 8)); run = H[..., :len(ds)-k+1].copy()
    for j in range(1, k): run &= H[..., j:len(ds)-k+1+j]
    allok = run.any(3).all(2)
    I, M = lay['planets']; bm = S.PLANET[M['cls']][0]; bi = S.PLANET[I['cls']][0]
    ys, xs = np.mgrid[0:GY, 0:GX]*C
    ok = allok & (xs >= 60) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & (np.hypot(xs-M['p'][0], ys-M['p'][1]) > bm+40) & (np.hypot(xs-I['p'][0], ys-I['p'][1]) > bi+80)
    if not ok.any(): return []
    ok &= ~np.vectorize(hidden)(xs, ys)
    z = np.zeros(len(A), int)
    bad = ras(lay, A, A+N, z, z, 4).any(2)
    In = {a: b for a, b in I.items() if a != 'ab'}; Mn = {a: b for a, b in M.items() if a not in ('ab', 'spin')}
    Nb = np.unique(np.linspace(0, F-6, 6).astype(int)); Ab = np.repeat([0, 40, 80], len(Nb)); Nb = np.tile(Nb, 3)
    for l in (dict(lay, planets=[In, M]), dict(lay, planets=[I, Mn]), dict(lay, planets=[I]), dict(lay, planets=[M])):
        if not (ok & ~bad).any(): return []
        fb = state(l, Ab, Nb, k=0)[1]; fb = np.where(fb >= 0, fb, 150)  # 서리 영역 안 지나면 150 기준
        Rb = np.array([(a, a+n, w+d, w+d+F-n) for a, n, w in zip(Ab, Nb, fb) for d in ds])
        bad |= ras(l, np.r_[R[:, 0], Rb[:, 0]], np.r_[R[:, 1], Rb[:, 1]], np.r_[R[:, 2], Rb[:, 2]], np.r_[R[:, 3], Rb[:, 3]], 4).any(2)
    ok &= ~bad
    if not ok.any(): return []
    AA, NN = np.meshgrid(np.arange(0, 300, 4), np.arange(0, F+1, 3), indexing='ij'); z = np.zeros(AA.size, int)
    sf = ras(lay, AA.ravel(), AA.ravel()+NN.ravel(), z, z, 3).mean(2); ok &= sf <= 0.005
    cnt = H.sum(3).min(2)
    out = [(int(cnt[gy, gx])*3, round(float(sf[gy, gx])*100, 2), int(gx*C), int(gy*C)) for gy, gx in zip(*np.nonzero(ok))]
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    seg = SEG[sys.argv[1]]; rng = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3]); t0 = time.time(); res = []; n = 0
    P = path(seg)
    while time.time()-t0 < secs:
        lay = gen(rng, seg, P)
        if lay is None: continue
        s = score(lay); n += 1
        if s: res.append((s[0][0], s, lay)); print('HIT', s, lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', n, 'time', round(time.time()-t0, 1))
