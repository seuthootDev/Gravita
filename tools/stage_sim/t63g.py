# T63 Stage 35 탐색 3: 요정 급유 -> 반사판 -> 태양 스침 -> Goal (큰 맵 1728x756, 영향권 안 겹침).
# 1) 태양 없이 요정 출구 직선(영향권 밖, 멀어지는 중, 추진 끝)을 모은다.
# 2) 반사판 무작위 -> 반사된 직선이 태양 후보 자리(40px 격자)를 직선 최근접 [B0, B1] 거리로 지나는 수가 많은 (반사판, 태양)을 고른다.
#    반사 없이 바로 그 띠를 지나는 직선은 적어야 한다(반사판이 핵심).
# 3) sim14 전체(반사판 포함)로 Goal 칸 평가(t63s.arrival): 능력 끔·반사판 끔 WIN <= 5%, 방치·중력 끔 0, 꾹 <= 0.3,
#    도착 사용 연료 60~97% 절반+, 태양 스침 80%+, 비행 <= 30초. 태양 중력 제거(아이템) WIN도 잰다.
# python t63g.py <seed> <count> <out.jsonl>
import sys, json, time, numpy as np
import sim14 as S
import t63s, t63r
W_, H_ = 1728, 756; SUN_R = 340; B0, B1_ = 120, 250


def sprite_exits(lay, B1, A2, Ln):
    l0 = dict(lay); l0.pop('sun', None); l0['sun'] = []
    n = len(B1); spr = lay['planets'][0]['p']; sr = S.PLANET[lay['planets'][0]['cls']][1]
    o = S.run(l0, np.zeros(n, int), B1, L=0, A2=A2, B2=A2 + Ln, maxf=900, trace=True)
    T = len(o['tr']); dead = np.where(o['fr'] > 0, o['fr'] - 1, T); st = np.full((n, 6), np.nan)
    for t in range(T):
        x, y, vx, vy, fu = o['tr'][t]
        out = (t < dead) & np.isnan(st[:, 0]) & (np.hypot(x - spr[0], y - spr[1]) > sr + 4) & \
            ((x - spr[0]) * vx + (y - spr[1]) * vy > 0) & ((t >= A2 + Ln) | (fu <= 0)) & (t > A2)
        if out.any(): st[out] = np.stack([x[out], y[out], vx[out], vy[out], np.full(out.sum(), t), fu[out]], 1)
    return st


def closest(x, y, vx, vy, px, py):
    sp2 = np.maximum(vx * vx + vy * vy, 1e-9)
    tc = ((px[:, None] - x[None, :]) * vx[None, :] + (py[:, None] - y[None, :]) * vy[None, :]) / sp2[None, :]
    d = np.hypot(px[:, None] - x[None, :] - vx[None, :] * tc, py[:, None] - y[None, :] - vy[None, :] * tc)
    return tc, d


def pick(lay, st, rng, ntry=600):
    v = np.nonzero(~np.isnan(st[:, 0]))[0]; s = st[v]
    spr = lay['planets'][0]['p']; sr = S.PLANET[lay['planets'][0]['cls']][1]
    gx, gy = np.meshgrid(np.arange(200, W_ - 199, 40), np.arange(180, H_ - 179, 40)); px = gx.ravel().astype(float); py = gy.ravel().astype(float)
    k = np.hypot(px - spr[0], py - spr[1]) > sr + SUN_R + 20; px = px[k]; py = py[k]
    tcd, dd = closest(s[:, 0], s[:, 1], s[:, 2], s[:, 3], px, py)
    direct = ((dd > B0 - 60) & (dd < B1_ + 120) & (tcd > 0)).sum(1)
    best = None
    for _ in range(ntry):
        rp = (rng.uniform(100, W_ - 100), rng.uniform(90, H_ - 90))
        if np.hypot(rp[0] - spr[0], rp[1] - spr[1]) < sr + 60: continue
        ang = rng.uniform(0, np.pi); ln = rng.uniform(140, 230)
        hit, hx, hy, rvx, rvy, t1 = t63r.seg_hit(s, rp, ang, ln)
        if hit.sum() < 200: continue
        tc, d = closest(hx[hit], hy[hit], rvx[hit], rvy[hit], px, py)
        good = ((d > B0) & (d < B1_) & (tc > 0)).sum(1)
        good = np.where((np.hypot(px - rp[0], py - rp[1]) > SUN_R + 40) & (direct < 0.1 * good), good, 0)
        j = int(np.argmax(good))
        if best is None or good[j] > best[0]:
            best = (int(good[j]), [round(rp[0]), round(rp[1]), round(float(ang), 3), round(ln)], [int(px[j]), int(py[j])])
    return best


def evaluate(lay, top=3):
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = t63s.grid(F)
    arr, o = t63s.arrival(lay, B1, A2, Ln, fly=1800)
    reach = arr < 10 ** 9
    if not reach.any(): return []
    CX, CY = t63s.CX, t63s.CY
    sun = lay['sun'][0]; spr = lay['planets'][0]['p']; rf = lay['refl'][0]
    ok = (CX > 60) & (CX < W_ - 60) & (CY > 60) & (CY < H_ - 60) & ~((CX < 400) & (CY < 140)) & ~((CX > 1100) & (CY > H_ - 200))
    ok &= (np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 160) & (np.hypot(CX - spr[0], CY - spr[1]) > 140)
    ok &= np.hypot(CX - rf['p'][0], CY - rf['p'][1]) > 100
    ok &= reach.sum(1) >= 15
    if not ok.any(): return []
    idle, _ = t63s.arrival(lay, np.array([0]), np.array([99999]), np.array([1]))
    nog, _ = t63s.arrival(lay, np.array([F]), np.array([99999]), np.array([1]), grav=False)
    ok &= (idle[:, 0] == 10 ** 9) & (nog[:, 0] == 10 ** 9)
    if not ok.any(): return []
    off_n = (t63s.arrival(lay, B1, A2, Ln, fly=1800, ability_on=False)[0] < 10 ** 9).sum(1)
    rof = (t63s.arrival(lay, B1, A2, Ln, fly=1800, refl_on=False)[0] < 10 ** 9).sum(1)
    R = o['res']; res = []
    nwv = reach.sum(1); ok &= (off_n <= 0.05 * nwv) & (rof <= 0.05 * nwv)
    gzf = ((o['tclose'][None, :] < arr) & reach).sum(1) / np.maximum(nwv, 1); ok &= gzf >= 0.8
    key = B1 * 100000 + A2; ukey, kinv = np.unique(key, return_inverse=True); hk = Ln == 999
    for c in np.nonzero(ok)[0]:
        W = reach[c]; nw = int(W.sum())
        used = 1 - o['farr'][c][W] / lay['fuel']
        if ((used >= 0.6) & (used <= 0.97)).mean() < 0.4: continue
        wk = np.unique(kinv[W]); hw = np.unique(kinv[W & hk])
        hf = len(hw) / max(1, len(wk))
        if hf > 0.35: continue
        run, nbk = t63s.a2run(W, B1, A2)
        nb = np.isin(kinv, wk) & ~W
        res.append(dict(G=[int(CX[c]), int(CY[c])], nwin=nw, a2run=run, nb=nbk, hold=round(float(hf), 2), off=int(off_n[c]), rof=int(rof[c]),
                        cor=int((R[nb] == 10).sum()), tmax=int(arr[c][W].max())))
    res.sort(key=lambda r: -(min(r['a2run'], 120) + 10 * r['nb'] + min(r['nwin'], 200) / 4))
    if not res: return []
    so = t63s.arrival(dict(lay, sun=[dict(sun, item='gravity_off')]), B1, A2, Ln, fly=1800)[0] < 10 ** 9
    for r in res[:top]:
        c = int(np.nonzero((CX == r['G'][0]) & (CY == r['G'][1]))[0][0])
        r['soff'] = int(so[c].sum()); r['soff_a2'] = t63s.a2run(so[c], B1, A2)[0] if so[c].any() else 0
    return res[:top]


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]
    t63s.setgrid(W_, H_); t63s.FMAX = float(__import__('os').environ.get('FMAX', 0.6))
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = t63s.gen(rng); lay.pop('sun')
        F = int(round(lay['fuel'] * 60)); B1, A2, Ln = t63r.grid(F)
        st = sprite_exits(lay, B1, A2, Ln)
        b = pick(lay, st, rng)
        if not b or b[0] < int(__import__("os").environ.get("PMIN", 120)): continue
        lay['refl'] = [dict(p=tuple(b[1][:2]), ang=b[1][2], len=b[1][3])]
        lay['sun'] = [dict(p=tuple(b[2]), period=0.0, on=1.2, phase=0.0)]
        print(' try', b, round(time.time() - t0, 1), json.dumps(lay), flush=True)
        if __import__('os').environ.get('ONLYTRY'): continue
        r = evaluate(lay)
        if r:
            line = json.dumps(dict(lay=lay, best=r)); print('HIT', line, flush=True)
            with open(out, 'a') as fh: fh.write(line + '\n')
        if time.time() - t0 > 240: break
    print('done', i + 1, round(time.time() - t0, 1), 's', flush=True)
