# T68 Stage 38 탐색 2: Goal 칸 지도. 궤적을 (L, N)마다 한 번 뽑아 24px 칸마다 WIN(L,N)을 만들고
#  칸 점수 = 출발 창(좋은 L: WIN N 연속 >= 30 또는 끝까지 꾹 WIN). 끔(폭풍·판·레일) WIN 칸·L<30 WIN 칸 제외.
#  사용: python t68g.py   (배치는 LAY, env 없음)
import sys, numpy as np, time
from sim16 import run
from t68a import LAY as BASE
CELL = 24; GR = 26 + 18; FMAX = 700


def lay_default():
    return BASE


def cover(lay, Ls, NS, **kw):
    wb = lay.get('wb'); nx = wb[2]//CELL; ny = wb[3]//CELL
    H = np.zeros((len(Ls), len(NS), ny, nx), bool)
    cx = (np.arange(nx)+0.5)*CELL; cy = (np.arange(ny)+0.5)*CELL
    for li, L in enumerate(Ls):
        o = run(lay, np.full(len(NS), L), L+NS, L=L, maxf=L+FMAX, trace=True, **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])  # (F, n)
        F = X.shape[0]; fr = np.where(o['res'] == 0, 10**9, o['fr'])
        valid = (np.arange(F)[:, None] + L) < fr[None, :] - 1  # 실패 프레임 전까지
        for j in range(len(NS)):
            v = valid[:, j]; px = X[v, j]; py = Y[v, j]
            ix = np.floor(px/CELL).astype(int); iy = np.floor(py/CELL).astype(int)
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    jx = ix+dx; jy = iy+dy
                    ok = (jx >= 0) & (jx < nx) & (jy >= 0) & (jy < ny)
                    jx = jx[ok]; jy = jy[ok]
                    d = np.hypot(px[ok]-cx[jx], py[ok]-cy[jy]) < GR
                    H[li, j, jy[d], jx[d]] = True
    return H


def maxrun(v):
    r = m = 0
    for x in v: r = r+1 if x else 0; m = max(m, r)
    return m


def window(W, step):  # W (L, N)
    good = np.array([maxrun(w) >= 30 or w[-1] for w in W])
    return maxrun(good)*step, good


if __name__ == '__main__':
    lay = lay_default(); NS = np.arange(0, 91); step = 3; Ls = np.arange(0, 360, step)
    t = time.time(); H = cover(lay, Ls, NS); print('cover', time.time()-t, file=sys.stderr)
    Hs = cover(lay, Ls[::4], NS[::3], geo_on=False).any(axis=(0, 1))
    Hr = cover(lay, Ls[::2], NS[::3], refl_on=False).any(axis=(0, 1))
    Hl = cover(lay, Ls[::4], NS[::3], rail_on=False).any(axis=(0, 1))
    early = H[Ls < 30].any(axis=(0, 1))
    bad = Hs | Hr | Hl | early
    ny, nx = H.shape[2:]; res = []
    for iy in range(ny):
        for ix in range(nx):
            if bad[iy, ix] or not H[:, :, iy, ix].any(): continue
            W = H[:, :, iy, ix]; w, good = window(W, step)
            frac = W[good].mean() if good.any() else 0
            res.append((w, ix*CELL+12, iy*CELL+12, int(W.sum()), round(float(frac), 2)))
    res.sort(reverse=True)
    for r in res[:25]: print(r)
    np.save('_t68/H.npy', H)
    print('H cells', int(H.any(axis=(0,1)).sum()), 'bad', int(bad.sum()), 'Hs', int(Hs.sum()), 'Hr', int(Hr.sum()), 'Hl', int(Hl.sum()), 'early', int(early.sum()))
