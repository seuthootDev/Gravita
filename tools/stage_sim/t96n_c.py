# T96n 모으기: 후보(E,P,fan,Sn)의 태양 스윙 뒤 길이 모이는 곳에 둘째 웜홀 입구(판정 RC) → 출구 X2 → 출구 앞 Goal(거리 d, 도착 방향 가운데).
#  사용: python t96n_c.py "Ex,Ey:Px,Py:fan:Sx,Sy" X2x,X2y [RC] [d]
import sys, numpy as np, t96n as K, t96n_s as T, t96n_chk as Ch
def collect(E, P, fan, Sn, W=2000, H=648, RC=34.0, n=600):
    R, r0, w, C = K.entries(); sub = C[np.random.default_rng(2).choice(len(C), n, replace=False)]
    l = T.lay(E, P, fan, Sn, (-9999, -9999), W, H); q = K.run(l, sub, maxf=3200, trace=True)
    tr = np.array([np.stack(t) for t in q['tr']]); x = tr[:, 0, :]; y = tr[:, 1, :]; nf = x.shape[0]
    fr = np.minimum(q['fr'], nf).astype(int); fr[q['res'] == 0] = nf; t = np.arange(nf)[:, None]; alive = t < fr[None, :]
    dE = np.hypot(x-E[0], y-E[1]); ex = np.argmax(dE < 30, axis=0); ok = (dE < 30).any(axis=0); post = t >= ex[None, :]
    dP = np.hypot(x-P[0], y-P[1]); da = np.abs((np.arctan2(y-P[1], x-P[0]) - np.radians(fan) + np.pi) % (2*np.pi) - np.pi)
    infan = (dP >= 92) & (dP < 280) & (da <= np.radians(40)); fan_t = np.where(infan & post & alive, t, nf).min(axis=0)
    hd = np.unwrap(np.arctan2(tr[:, 3, :], tr[:, 2, :]), axis=0); h0 = hd[np.clip(ex, 0, nf-1), np.arange(x.shape[1])]
    turned = np.abs(hd - h0[None, :]) >= np.radians(T.TURN)
    st = np.where(turned & post & alive & (t > fan_t[None, :]) & (t >= ex[None, :] + T.MINF), t, nf).min(axis=0)
    good = alive & (t >= st[None, :]) & ok[None, :]; pre = alive & post & (t < st[None, :])
    best = (0, None)
    for X in range(1250, W-40, 10):
        mx = (np.abs(x[::2] - X) < RC)
        if not (mx & good[::2]).any(): continue
        for Y in range(40, H-40, 10):
            if np.hypot(X-Sn[0], Y-Sn[1]) < 150 or np.hypot(X-P[0], Y-P[1]) < 110 or np.hypot(X-E[0], Y-E[1]) < 120: continue
            d = np.hypot(x[::2]-X, y[::2]-Y) < RC
            if (d & pre[::2]).any(axis=0).mean() > 0.01: continue
            s = (d & good[::2]).any(axis=0).mean()
            if s > best[0]: best = (s, (X, Y))
    return best
def full(E, P, fan, Sn, C2, X2, RC, d, W=2000, H=648, ang=None):
    l = T.lay(E, P, fan, Sn, (0, 0), W, H, extra=[dict(p=tuple(C2), partner=5, off=(0, 0), r=RC), dict(p=tuple(X2), partner=4, off=(0, 0))])
    if ang is None:  # 도착 방향: Goal 없이 돌려 출구 뒤 첫 프레임 속도
        l2 = dict(l, G=(-9999, -9999)); R, r0, w, C = K.entries(); sub = C[::7]; q = K.run(l2, sub, maxf=3200, trace=True)
        tr = np.array([np.stack(tt) for tt in q['tr']]); dd = np.hypot(tr[:, 0, :]-X2[0], tr[:, 1, :]-X2[1]); hit = (dd < 3).any(axis=0)
        k = np.argmax(dd < 3, axis=0); v = tr[k, 2:4, np.arange(tr.shape[2])][hit]; ang = np.degrees(np.arctan2(np.median(v[:, 1]), np.median(v[:, 0])))
        print('arrive dir median %.0f spread' % ang, np.round(np.percentile(np.degrees(np.arctan2(v[:, 1], v[:, 0])), [5, 50, 95])))
    l['G'] = (round(X2[0] + d*np.cos(np.radians(ang))), round(X2[1] + d*np.sin(np.radians(ang))))
    return l
if __name__ == '__main__':
    p = sys.argv[1].split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
    X2 = tuple(map(float, sys.argv[2].split(','))); RC = float(sys.argv[3]) if len(sys.argv) > 3 else 34.0; d = float(sys.argv[4]) if len(sys.argv) > 4 else 65
    s, C2 = collect(E, P, fan, Sn, RC=RC); print('collector', C2, 'sub %.3f' % s)
    l = full(E, P, fan, Sn, C2, X2, RC, d); print('G', l['G'])
    g, sw, sn, c, q, C, r0, w = Ch.goal_rate(l); win = q['res'] == 1
    print('goal %.4f star %d/%d' % (g, sw, sn), c, 'finale frames', np.percentile(q['fr'][win] - r0['fr'][w][win], [0, 50, 100]))
    if len(sys.argv) > 5: print('puzzle', Ch.puzzle_check(l))
