# T63 Stage 35 탐색 2: 요정 급유 -> 태양 스침 -> 반사판 -> Goal (큰 맵).
# 태양·요정 영향권을 벗어나 둘 다에서 멀어지는 첫 순간(추진 끝난 뒤) 상태 = "출구". 그 뒤는 중력 없는 직선이라
# 반사판(선분, 반사 x0.9)과 Goal 원(26 + 18)을 해석적으로 판정한다. 마지막에 t63v로 sim14 전체 재검.
# 아이템 지름길 후보 = 태양 중력 제거(직선으로 반사판에) 출구도 같은 식으로 잰다.
# python t63r.py <seed> <count> <out.jsonl> [layjson]
import sys, json, time, numpy as np
import sim14 as S
import t63s
REJ = dict(n=0, hold=0, used=0, off=0)
W_, H_ = 1728, 756; SUN_R = 340; MG = 160; GR = 44.0; FLYMAX = 1800


def grid(F):
    B = []; A = []; Ln = []
    for b in range(4, F + 1, 3):
        for a in range(b + 20, 560, 4):
            for l in list(range(2, F + 1, 2)) + [999]:
                B.append(b); A.append(a); Ln.append(l)
    return np.array(B), np.array(A), np.array(Ln)


def exits(lay, B1, A2, Ln, chunk=6000, maxf=1300, **kw):
    n = len(B1); st = np.full((n, 6), np.nan); gz = np.full(n, 1e9)  # x y vx vy t fuel_used ; 태양 최근접
    sun = lay['sun'][0]['p']; spr = lay['planets'][0]['p']; sr = S.PLANET[lay['planets'][0]['cls']][1]
    for k in range(0, n, chunk):
        sl = slice(k, min(n, k + chunk)); m = sl.stop - sl.start
        o = S.run(lay, np.zeros(m, int), B1[sl], L=0, A2=A2[sl], B2=A2[sl] + Ln[sl], maxf=maxf, trace=True, **kw)
        T = len(o['tr']); dead = np.where(o['fr'] > 0, o['fr'] - 1, T)
        s = np.full((m, 6), np.nan); g = np.full(m, 1e9)
        tend = A2[sl] + np.minimum(Ln[sl], 999)
        for t in range(T):
            x, y, vx, vy, fu = o['tr'][t]
            al = t < dead
            ds = np.hypot(x - sun[0], y - sun[1]); dp = np.hypot(x - spr[0], y - spr[1])
            g = np.where(al, np.minimum(g, ds), g)
            out = al & np.isnan(s[:, 0]) & (ds > SUN_R + 4) & (dp > sr + 4) & ((x - sun[0]) * vx + (y - sun[1]) * vy > 0) \
                & ((x - spr[0]) * vx + (y - spr[1]) * vy > 0) & ((t >= tend) | (fu <= 0)) & (t > A2[sl])
            if out.any():
                s[out] = np.stack([x[out], y[out], vx[out], vy[out], np.full(out.sum(), t), 1 - fu[out] / lay['fuel']], 1)
        st[sl] = s; gz[sl] = g
    return st, gz


def seg_hit(st, rp, ang, ln):
    # 직선 p + v t 가 반사판 선분(두께 무시)과 만나는 t>0, 반사 뒤 상태. 반환 (hit, x, y, vx, vy, t)
    ux, uy = np.cos(ang), np.sin(ang); nx, ny = -uy, ux
    px = st[:, 0] - rp[0]; py = st[:, 1] - rp[1]; vx = st[:, 2]; vy = st[:, 3]
    dn = px * nx + py * ny; vn = vx * nx + vy * ny
    with np.errstate(divide='ignore', invalid='ignore'):
        t = np.where(np.abs(vn) > 1e-6, -(dn - np.sign(dn) * 9.0) / vn, -1)
    s_ = (px + vx * t) * ux + (py + vy * t) * uy
    hit = (t > 0) & (np.abs(s_) < ln / 2) & (dn * vn < 0)
    hx = st[:, 0] + vx * t; hy = st[:, 1] + vy * t
    rvx = (vx - 2 * vn * nx) * 0.9; rvy = (vy - 2 * vn * ny) * 0.9
    return hit, hx, hy, rvx, rvy, t


def ray_goal(x, y, vx, vy, cx, cy, tmax):
    # 각 (칸, 입력) 직선이 칸 원 반경 GR 안에 드는 첫 t (없으면 inf), t <= tmax
    sp2 = np.maximum(vx * vx + vy * vy, 1e-9)
    dx = cx[:, None] - x[None, :]; dy = cy[:, None] - y[None, :]
    tc = (dx * vx[None, :] + dy * vy[None, :]) / sp2[None, :]
    d2 = dx * dx + dy * dy - tc * tc * sp2[None, :]
    ok = d2 < GR * GR
    th = np.sqrt(np.maximum(GR * GR - d2, 0) / sp2[None, :])
    t0 = np.maximum(tc - th, 0)
    good = ok & (tc + th > 0) & (t0 <= tmax[None, :])
    return np.where(good, t0, np.inf)


def tleave(x, y, vx, vy):
    # 맵 + 여유 밖으로 나가는 t
    tx = np.where(vx > 0, (W_ + MG - x) / np.maximum(vx, 1e-9), np.where(vx < 0, (-MG - x) / np.minimum(vx, -1e-9), 1e9))
    ty = np.where(vy > 0, (H_ + MG - y) / np.maximum(vy, 1e-9), np.where(vy < 0, (-MG - y) / np.minimum(vy, -1e-9), 1e9))
    return np.minimum(tx, ty)


def cells(lay):
    gx, gy = np.meshgrid(np.arange(48, W_ - 47, 24), np.arange(48, H_ - 47, 24)); cx = gx.ravel().astype(float); cy = gy.ravel().astype(float)
    sun = lay['sun'][0]['p']; spr = lay['planets'][0]['p']
    k = (np.hypot(cx - sun[0], cy - sun[1]) > SUN_R + 20) & (np.hypot(cx - spr[0], cy - spr[1]) > 320) & ~((cx < 400) & (cy < 140)) \
        & ~((cx > 1100) & (cy > H_ - 200))
    return cx[k], cy[k]


def direct(st, cx, cy):
    v = np.nonzero(~np.isnan(st[:, 0]))[0]; s = st[v]
    D = np.zeros((len(cx), len(st)), bool)
    D[:, v] = np.isfinite(ray_goal(s[:, 0], s[:, 1], s[:, 2], s[:, 3], cx, cy, tleave(s[:, 0], s[:, 1], s[:, 2], s[:, 3])))
    return D


def wins(st, rp, ang, ln, cx, cy, sun, D=None):
    v = ~np.isnan(st[:, 0]); s = np.where(v[:, None], st, 0)
    hit, hx, hy, rvx, rvy, t1 = seg_hit(s, rp, ang, ln)
    hit &= v
    # 반사 뒤 태양 영향권에 다시 들어가면 직선 아님 -> 버림(멀어지는 쪽만)
    hit &= ((hx - sun[0]) * rvx + (hy - sun[1]) * rvy > 0) | (np.hypot(hx - sun[0], hy - sun[1]) > 900)
    hit &= t1 < tleave(s[:, 0], s[:, 1], s[:, 2], s[:, 3])
    hi = np.nonzero(hit)[0]
    W = np.zeros((len(cx), len(st)), bool)
    if len(hi):
        tl = tleave(hx[hi], hy[hi], rvx[hi], rvy[hi])
        tg = ray_goal(hx[hi], hy[hi], rvx[hi], rvy[hi], cx, cy, tl)
        tot = s[hi, 4][None, :] + (t1[hi][None, :] + tg) * 60
        W[:, hi] = np.isfinite(tg) & (tot < FLYMAX)
    if D is None: D = direct(st, cx, cy)
    return W, D


def a2w(W, B1, A2):
    best = 0
    for b in np.unique(B1[W]):
        a = np.unique(A2[W & (B1 == b)]); cur = bb = 1
        for i in range(1, len(a)):
            cur = cur + 1 if a[i] - a[i - 1] == 4 else 1; bb = max(bb, cur)
        best = max(best, bb * 4)
    return best


def search(lay, rng, nref=int(__import__("os").environ.get("NREF", 400)), top=3):
    global T0
    T0 = time.time()
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = grid(F)
    st, gz = exits(lay, B1, A2, Ln)
    print('  sim', len(B1), round(time.time() - T0, 1), flush=True)
    st[gz >= 170] = np.nan  # 태양을 스친 출구만
    v = ~np.isnan(st[:, 0])
    if v.sum() < 400: return []
    cx, cy = cells(lay); sun = lay['sun'][0]['p']
    D0 = direct(st, cx, cy); res = []
    print('  exits', int(v.sum()), '/', len(st), round(time.time() - T0, 1), flush=True)
    for _ in range(nref):
        rp = (rng.uniform(80, W_ - 80), rng.uniform(80, H_ - 80))
        if np.hypot(rp[0] - sun[0], rp[1] - sun[1]) < SUN_R + 40: continue
        spr = lay['planets'][0]['p']
        if np.hypot(rp[0] - spr[0], rp[1] - spr[1]) < S.PLANET[lay['planets'][0]['cls']][1] + 40: continue
        ang = rng.uniform(0, np.pi); ln = rng.uniform(130, 220)
        W, D = wins(st, rp, ang, ln, cx, cy, sun, D0)
        n = W.sum(1); n[D.sum(1) > 0.05 * n] = 0
        n[(np.hypot(cx - rp[0], cy - rp[1]) < 110)] = 0
        c = int(np.argmax(n))
        if n[c] < 18: REJ["n"] += 1; continue
        Wc = W[c]
        key = B1 * 1000 + A2; wk = np.unique(key[Wc])
        hf = np.mean([(Wc & (key == k) & (Ln == 999)).any() for k in wk])
        if hf > 0.35: REJ["hold"] += 1; continue
        used = st[Wc, 5]
        if ((used >= 0.6) & (used <= 0.97)).mean() < 0.4: REJ["used"] += 1; continue
        res.append(dict(refl=[round(rp[0]), round(rp[1]), round(float(ang), 3), round(ln)], G=[int(cx[c]), int(cy[c])], nwin=int(n[c]),
                        a2=a2w(Wc, B1, A2), nb=len(np.unique(B1[Wc])), hold=round(float(hf), 2), graze=round(float((gz[Wc] < 170).mean()), 2)))
    res.sort(key=lambda r: -(min(r['a2'], 120) + 10 * r['nb'] + min(r['nwin'], 300) / 5))
    if not res: return []
    # 상위만 능력 끔 / 태양 제거 재검
    sa, _ = exits(lay, B1, A2, Ln, ability_on=False)
    so, _ = exits(dict(lay, sun=[dict(lay['sun'][0], item='gravity_off')]), B1, A2, Ln)
    out = []
    for r in res[:12]:
        rp = r['refl'][:2]; c = np.nonzero((cx == r['G'][0]) & (cy == r['G'][1]))[0][0]
        Wa, Da = wins(sa, rp, r['refl'][2], r['refl'][3], cx[c:c + 1], cy[c:c + 1], sun)
        Wo, Do = wins(so, rp, r['refl'][2], r['refl'][3], cx[c:c + 1], cy[c:c + 1], sun)
        r['off'] = int(Wa.sum() + Da.sum()); r['soff'] = int(Wo.sum() + Do.sum())
        Wo1 = Wo[0] | Do[0]
        r['soff_a2'] = a2w(Wo1, B1, A2) if Wo1.any() else 0
        if r["off"] > 0.05 * r["nwin"]: REJ["off"] += 1; continue
        out.append(r)
    return out[:top]


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]
    rng = np.random.default_rng(seed); t0 = time.time(); t63s.FMAX = 0.6
    fixed = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
    for i in range(cnt):
        lay = fixed if fixed else t63s.gen(rng)
        r = search(lay, rng)
        if r:
            line = json.dumps(dict(lay=lay, best=r)); print('HIT', line, flush=True)
            with open(out, 'a') as fh: fh.write(line + '\n')
        if time.time() - t0 > 240: break
    print(REJ); print('done', i + 1, round(time.time() - t0, 1), 's', flush=True)
