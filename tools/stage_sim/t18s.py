# T18 Stage 10 "웜홀 고르기" 배치 탐색(sim10, lag 0·1 둘 다 WIN만 센다).
# 고정: 우주선·행성·블랙홀. 무작위: 파랑 입구(정답 연료 띠의 궤적 위), 주황 입구(덜 민 궤적 위), 파랑 출구·Goal(위쪽 띠), 주황 출구(블랙홀 앞).
import sys, json, numpy as np, sim10 as S
BASE = dict(ship=(90, 100), v0=(80, 0), fuel=1.5, planets=[dict(p=(450, 330), cls=1)], bh=[(150, 560)])
F = 90


def grid(amax=200, astep=2):
    AA, LL = np.meshgrid(np.arange(0, amax, astep), np.arange(1, F+1)); return AA.ravel(), (AA+LL).ravel()


def full(lay, maxf=1100):
    A, B = grid(); r0 = S.run(lay, A, B, maxf=maxf); r1 = S.run(lay, A, B, maxf=maxf, lag=1)
    return A, B, r0, r1


def mk(base, ea, xa, eb, xb, G, offa, offb, star=None):
    lay = dict(base); lay['G'] = G; lay['star'] = star
    lay['worm'] = [dict(p=ea, partner=1, off=offa), dict(p=xa, partner=0, off=offa),
                   dict(p=eb, partner=3, off=offb), dict(p=xb, partner=2, off=offb)]
    return lay


def score(lay):
    A, B, r0, r1 = full(lay)
    w = (r0['res'] == 1) & (r1['res'] == 1); u = r0['used']*100
    ok = w & (u >= 70) & (u <= 95); bad = w & (u < 65)
    bh = (r0['res'] == 5) & (r0['warped'] > 0)
    return dict(win=int(w.sum()), ok=int(ok.sum()), bad=int(bad.sum()), bhwarp=int(bh.sum()),
                starts=sorted(set(A[ok].tolist()))[:3] + ['..'] + sorted(set(A[ok].tolist()))[-2:] if ok.any() else [])


def checks(lay):
    no_w = dict(lay); no_w['worm'] = []
    A, B = grid(); r = S.run(no_w, A, B, maxf=1100)
    ng = S.run(lay, [0], [F], grav=False, maxf=1500); idle = S.run(lay, [0], [0], maxf=1500)
    return dict(direct_win=int((r['res'] == 1).sum()), nograv=int(ng['res'][0]), idle=int(idle['res'][0]), idle_w=int(idle['warped'][0]))


def ent_vel(base, l, A=0, maxf=900):
    o = S.run(base, [A], [A+l], maxf=maxf, trace=True)
    return [(t[0][0], t[1][0], t[2][0], t[3][0]) for t in o['tr']]


def rand(rng):
    la = int(rng.integers(66, 84)); lb = int(rng.integers(30, 56))
    ta = ent_vel(BASE, la); tb = ent_vel(BASE, lb)
    ka = int(rng.integers(150, min(len(ta), 330))); kb = int(rng.integers(150, min(len(tb), 330)))
    ea = ta[ka]; eb = tb[kb]
    if not (60 < ea[0] < 1090 and 60 < ea[1] < 560 and 60 < eb[0] < 1090 and 60 < eb[1] < 560): return None
    if np.hypot(ea[0]-eb[0], ea[1]-eb[1]) < 140: return None
    if any(np.hypot(e[0]-450, e[1]-330) < 130 for e in (ea, eb)): return None
    va = np.array(ea[2:]); da = va/np.linalg.norm(va); vb = np.array(eb[2:]); db = vb/np.linalg.norm(vb)
    xa = (int(rng.uniform(560, 960)), int(rng.uniform(40, 90)))
    D = rng.uniform(110, 220); G = (int(xa[0]+da[0]*D), int(xa[1]+da[1]*D))
    if not (700 < G[0] < 1110 and 60 < G[1] < 150): return None
    bh = np.array(BASE['bh'][0]); Db = rng.uniform(110, 200); xb = bh - db*Db
    if not (40 < xb[0] < 1110 and 40 < xb[1] < 610): return None
    offa = (int(da[0]*30), int(da[1]*30)); offb = (int(db[0]*30), int(db[1]*30))
    return mk(BASE, (int(ea[0]), int(ea[1])), xa, (int(eb[0]), int(eb[1])), (int(xb[0]), int(xb[1])), G, offa, offb)


if __name__ == '__main__':
    seed = int(sys.argv[1]); N = int(sys.argv[2]); rng = np.random.default_rng(seed)
    for k in range(N):
        lay = rand(rng)
        if lay is None: continue
        s = score(lay)
        if s['ok'] < 30 or s['bad'] > 0 or s['bhwarp'] == 0: continue
        c = checks(lay)
        if c['direct_win'] or c['nograv'] == 1 or c['idle'] == 1: continue
        print(json.dumps(dict(lay=lay, s=s, c=c), default=int), flush=True)
