# T96n 탐색: 옛 Goal 웜홀(판정 26) → 출구 E → 붉은 요정(부채꼴 급유) → 태양 스윙 → Goal(길이 모이는 곳).
#  Goal 없이 진입 표본 궤적을 그려 "요정 부채꼴을 지나고 태양 곁(≤ sd)을 돈 뒤" 지나는 칸 중 가장 많이 지나는 곳에 Goal.
#  사용: python t96n_s.py <seed> <개수> [W] [H]
import sys, time, numpy as np, t96n as K
SPR_B, SPR_R, HALF = 62, 280, np.radians(40)
TURN, MINF = float(__import__("os").environ.get("T96N_TURN", 100)), 90
VMAX = [None]; FR = [44.0]
def lay(E, P, fan, Sn, G, W=2000, H=648, wr=26.0, extra=()):
    l = K.old_lay()
    if VMAX[0]: l['fin'] = dict(p=K.OLDG, r=FR[0], vmax=float(VMAX[0]))
    l['wb'] = (0, 0, W, H); l['G'] = tuple(G)
    l['worm'] = l['worm'] + [dict(p=K.OLDG, partner=3, off=(0, 0), r=wr), dict(p=tuple(E), partner=2, off=(0, 0))] + list(extra)
    l['planets'] = l['planets'] + [dict(p=tuple(P), cls=2, ab='sprite', fan=fan)]
    l['sun'] = l['sun'] + [dict(p=tuple(Sn), period=0)]
    return l
def geom_ok(E, P, Sn, W, H):
    if Sn[0] < 1520 or P[0] < 1400 or E[0] < 1250: return False
    if np.hypot(P[0]-Sn[0], P[1]-Sn[1]) < 62+100+60: return False
    if np.hypot(E[0]-Sn[0], E[1]-Sn[1]) < 140 or np.hypot(E[0]-P[0], E[1]-P[1]) < 110: return False
    for q, m in ((E, 30), (P, 70), (Sn, 60)):
        if not (m <= q[0] <= W-m and m <= q[1] <= H-m): return False
    return True
def best_goal(l, C, E, P, fan, Sn, W, H, sd=230):
    l = dict(l, G=(-9999, -9999)); q = K.run(l, C, maxf=3200, trace=True)
    tr = np.array([np.stack(t) for t in q['tr']]); x = tr[:, 0, :]; y = tr[:, 1, :]; nf = x.shape[0]
    fr = np.minimum(q['fr'], nf).astype(int); fr[q['res'] == 0] = nf
    # 웜홀 통과 뒤(출구 근처 처음 들른 프레임)부터
    dE = np.hypot(x-E[0], y-E[1]); ex = np.argmax(dE < 30, axis=0); ok = (dE < 30).any(axis=0)
    dP = np.hypot(x-P[0], y-P[1]); ang = np.arctan2(y-P[1], x-P[0]); da = np.abs((ang - np.radians(fan) + np.pi) % (2*np.pi) - np.pi)
    infan = (dP >= SPR_B+30) & (dP < SPR_R) & (da <= HALF)
    dS = np.hypot(x-Sn[0], y-Sn[1])
    t = np.arange(nf)[:, None]; alive = t < fr[None, :]; post = t >= ex[None, :]
    fan_t = np.where(infan & post & alive, t, nf).min(axis=0)  # 첫 부채꼴
    hd = np.unwrap(np.arctan2(tr[:, 3, :], tr[:, 2, :]), axis=0); h0 = hd[np.clip(ex, 0, nf-1), np.arange(x.shape[1])]
    turned = np.abs(hd - h0[None, :]) >= np.radians(TURN)
    sun_t = np.where(turned & post & alive & (t > fan_t[None, :]) & (t >= ex[None, :] + MINF), t, nf).min(axis=0)
    good = alive & (t >= sun_t[None, :]) & ok[None, :]
    pre = alive & (t < sun_t[None, :])
    cs = 20; nx = W//cs + 1; ny = H//cs + 1; cnt = np.zeros((ny, nx), int); bad = np.zeros((ny, nx), int)
    for k in range(x.shape[1]):
        for m, A in ((pre[:, k], bad), (good[:, k], cnt)):
            if not m.any(): continue
            cx = (x[m, k]//cs).astype(int); cy = (y[m, k]//cs).astype(int); v = (cx >= 0) & (cx < nx) & (cy >= 0) & (cy < ny)
            u = np.unique(cy[v]*nx + cx[v]); M = np.zeros(ny*nx, bool); M[u] = True; M = M.reshape(ny, nx)
            D = M.copy(); D[1:] |= M[:-1]; D[:-1] |= M[1:]; D2 = D.copy(); D2[:, 1:] |= D[:, :-1]; D2[:, :-1] |= D[:, 1:]
            A += D2
    cnt = np.where(bad > 0.02*x.shape[1], 0, cnt)
    for k in range(0):
        m = good[:, k]
        if not m.any(): continue
        cx = (x[m, k]//cs).astype(int); cy = (y[m, k]//cs).astype(int); v = (cx >= 0) & (cx < nx) & (cy >= 0) & (cy < ny)
        u = np.unique(cy[v]*nx + cx[v]); M = np.zeros(ny*nx, bool); M[u] = True; M = M.reshape(ny, nx)
        D = M.copy(); D[1:] |= M[:-1]; D[:-1] |= M[1:]; D2 = D.copy(); D2[:, 1:] |= D[:, :-1]; D2[:, :-1] |= D[:, 1:]
        cnt += D2
    best = (0, None)
    for iy, ix in zip(*np.unravel_index(np.argsort(-cnt.ravel())[:200], cnt.shape)):
        X, Y = ix*cs + cs//2, iy*cs + cs//2
        if not (1250 <= X <= W-40 and 40 <= Y <= H-40): continue
        if np.hypot(X-Sn[0], Y-Sn[1]) < 150 or np.hypot(X-P[0], Y-P[1]) < 110 or np.hypot(X-E[0], Y-E[1]) < 160: continue
        best = (cnt[iy, ix]/x.shape[1], (int(X), int(Y))); break
    return best
def rnd(rng, W, H):
    E = (rng.uniform(1260, W-40), rng.uniform(40, H-40))
    a = np.radians(rng.uniform(-200, -50)); dpe = rng.uniform(160, 330); P = (E[0]+np.cos(a)*dpe, E[1]+np.sin(a)*dpe)
    fan = np.degrees(np.arctan2(E[1]-P[1], E[0]-P[0])) + rng.uniform(-60, 60)
    Sn = (rng.uniform(1520, W-80), rng.uniform(80, H-80))
    return E, P, fan, Sn
if __name__ == '__main__':
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); W = int(sys.argv[3]) if len(sys.argv) > 3 else 2000; H = int(sys.argv[4]) if len(sys.argv) > 4 else 648
    R, r0, w, C = K.entries(); sub = C[np.random.default_rng(1).choice(len(C), 250, replace=False)]
    rng = np.random.default_rng(seed); t0 = time.time(); res = []
    for i in range(cnt):
        E, P, fan, Sn = rnd(rng, W, H)
        if not geom_ok(E, P, Sn, W, H): continue
        l = lay(E, P, fan, Sn, (0, 0), W, H); s, G = best_goal(l, sub, E, P, fan, Sn, W, H)
        if G is None: continue
        res.append((s, E, P, fan, Sn, G))
        if time.time() - t0 > 240: break
    res.sort(key=lambda t: -t[0])
    for s, E, P, fan, Sn, G in res[:8]:
        print('%.3f E (%d,%d) P (%d,%d) fan %.0f Sun (%d,%d) G %s' % (s, *E, *P, fan, *Sn, G))
    print('tried', len(res), 'time %.0f' % (time.time()-t0))
