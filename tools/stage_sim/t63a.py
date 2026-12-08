# T63 Stage 35 구간 1: Stage 34 모양(요정 급유 -> 태양 스침)을 큰 맵(1728x756)에 두고, 살아서 경계(x >= XB)를 넘는
# 입력(B1 x A2 x 둘째 길이)의 그 순간 상태를 모은다. 구간 2(t63b)는 이 상태에서 추진 없이 시작한다.
# python t63a.py <out.npz> [DY] [XB]
import sys, time, numpy as np
import sim14 as S

WB = (0, 0, 1728, 756)


def lay1(dy=54):
    return dict(ship=(173, 403 + dy), v0=(-157, -90), fuel=0.52, vmax=600.0, wb=WB,
                planets=[dict(p=(258, 255 + dy), cls=2, ab='sprite', fan=90)],
                sun=[dict(p=(697, 317 + dy), period=0.0, on=1.2, phase=0.0)])


def grid():
    B = []; A = []; Ln = []
    for b in range(8, 31, 2):
        for a in range(100, 324, 4):
            for l in list(range(1, 32)) + [999]:
                B.append(b); A.append(a); Ln.append(l)
    return np.array(B), np.array(A), np.array(Ln)


def exits(lay, B1, A2, Ln, xb=1000, maxf=900, **kw):
    n = len(B1)
    o = S.run(lay, np.zeros(n, int), B1, L=0, A2=A2, B2=A2 + Ln, maxf=maxf, trace=True, **kw)
    st = np.full((n, 7), np.nan)  # x, y, vx, vy, fuel, t, heat(없음=0)
    T = len(o['tr']); dead = np.where(o['fr'] > 0, o['fr'] - 1, T)
    for t in range(T):
        x, y, vx, vy, fu = o['tr'][t]
        m = np.isnan(st[:, 0]) & (t < dead) & (x >= xb)
        if m.any():
            st[m] = np.stack([x[m], y[m], vx[m], vy[m], fu[m], np.full(m.sum(), t), np.zeros(m.sum())], 1)
    return st, o


if __name__ == '__main__':
    out = sys.argv[1]; dy = int(sys.argv[2]) if len(sys.argv) > 2 else 54; xb = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    B1, A2, Ln = grid(); t0 = time.time()
    if len(sys.argv) > 4: k = int(sys.argv[4]); B1, A2, Ln = B1[:k], A2[:k], Ln[:k]
    lay = lay1(dy); st, o = exits(lay, B1, A2, Ln, xb)
    ok = ~np.isnan(st[:, 0])
    # 경계를 넘을 때 추진이 끝났는지(둘째 끝 = min(A2+Ln, 연료 소진))
    thr_done = (A2 + np.minimum(Ln, 40) <= st[:, 5]) | (st[:, 4] <= 0)
    print('n', len(B1), 'cross', int(ok.sum()), 'done', int((ok & thr_done).sum()), round(time.time() - t0, 1), 's')
    res = o['res']; print('res', {int(k): int((res == k).sum()) for k in np.unique(res)})
    np.savez(out, B1=B1, A2=A2, Ln=Ln, st=st, ok=ok & thr_done, res=res, fr=o['fr'], sprite_f=o['sprite_f'])
    s = st[ok]
    if len(s):
        print('y at cross', np.percentile(s[:, 1], [0, 10, 50, 90, 100]).round())
        print('ang deg', np.percentile(np.degrees(np.arctan2(s[:, 3], s[:, 2])), [0, 10, 50, 90, 100]).round())
        print('speed', np.percentile(np.hypot(s[:, 2], s[:, 3]), [0, 50, 100]).round(), 't', np.percentile(s[:, 5], [0, 50, 100]))
