# T69 탐색 2: 무작위 배치(블랙홀·길 끝·출구 행성) + Goal 칸 점수. 정지 배치, L = 0.
#  좋은 칸 = 근점 부근 추진(A ∈ [p−24, p+10])이 WIN, 이른 추진(A+N ≤ p−20)·방치 WIN 0, 블랙홀 제거·길 없앰 WIN 0.
#  점수 = A 창(어떤 N이든 WIN인 A의 최장 연속, 2프레임 간격 → ×2). 행성 제거 WIN 여부도 출력(지름길 후보).
#  사용: python t69r.py <seed> <수>
import sys, numpy as np, time
from sim16 import run
from t69a import mk, peri
from t68g import CELL, GR
NS = np.arange(0, 31); FMAX = 640


def cover(lay, As, NS, **kw):
    wb = lay['wb']; nx = wb[2]//CELL; ny = wb[3]//CELL
    AA, NN = np.meshgrid(As, NS, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    H = np.zeros((len(A), ny, nx), bool)
    cx = (np.arange(nx)+0.5)*CELL; cy = (np.arange(ny)+0.5)*CELL
    o = run(lay, A, A+N, L=0, maxf=FMAX, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    F = X.shape[0]; fr = np.where(o['res'] == 0, 10**9, o['fr'])
    valid = np.arange(F)[:, None] < fr[None, :] - 1
    for j in range(len(A)):
        v = valid[:, j]; px = X[v, j]; py = Y[v, j]
        ix = np.floor(px/CELL).astype(int); iy = np.floor(py/CELL).astype(int)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                jx = ix+dx; jy = iy+dy; ok = (jx >= 0) & (jx < nx) & (jy >= 0) & (jy < ny)
                jx = jx[ok]; jy = jy[ok]; d = np.hypot(px[ok]-cx[jx], py[ok]-cy[jy]) < GR
                H[j, jy[d], jx[d]] = True
    return H.reshape(len(As), len(NS), ny, nx)


def hudmask(ny, nx):
    m = np.zeros((ny, nx), bool)
    for iy in range(ny):
        for ix in range(nx):
            x = ix*CELL+12; y = iy*CELL+12
            if (x > 560 and y > 470) or (x < 380 and y < 110) or y < 36 or y > 612 or x < 36 or x > 1116: m[iy, ix] = True
    return m


def score(lay, p, hm=None):
    As = np.arange(0, p+24, 3)
    H = cover(lay, As, NS)
    early = np.zeros(H.shape[2:], bool)
    for i, A in enumerate(As):
        for j, N in enumerate(NS):
            if N == 0 or A + N <= p - 20: early |= H[i, j]
    Hb = cover(dict(lay, bh=[], bh_item=[]), As[::4], NS[1::3]).any(axis=(0, 1))
    Hl = cover(lay, As[::4], NS[1::3], rail_on=False).any(axis=(0, 1))
    Hp = cover(dict(lay, planets=[]), As[::2], NS[::2]) if lay['planets'] else None
    if hm is None: hm = hudmask(*early.shape)
    bad = early | Hb | Hl | hm
    near = (As >= p-24) & (As <= p+10)
    out = []
    for iy, ix in zip(*np.where(H[near].any(axis=(0, 1)) & ~bad)):
        W = H[:, :, iy, ix]; rowA = W.any(axis=1)
        r = m = 0
        for g in rowA: r = r+1 if g else 0; m = max(m, r)
        pw = int(Hp[:, :, iy, ix].sum()) if Hp is not None else -1
        out.append((m*3, int(ix*CELL+12), int(iy*CELL+12), int(W.sum()), pw))
    out.sort(reverse=True); return out


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); hm = None
    for k in range(int(sys.argv[2])):
        t0 = time.time()
        bh = (int(rng.integers(500, 900)), int(rng.integers(160, 460)))
        dE = rng.uniform(260, 360); aE = rng.uniform(np.radians(120), np.radians(240))
        E = (bh[0] + dE*np.cos(aE), bh[1] + dE*np.sin(aE))
        if not (300 < E[0] < 900 and 120 < E[1] < 560): print('E', file=sys.stderr); continue
        base = np.arctan2(bh[1]-E[1], bh[0]-E[0]); sg = rng.choice([-1, 1]); tgt = rng.uniform(38, 52); got = None
        for dd in range(14, 70, 2):
            dl = np.radians(dd)*sg; lay = mk(bh, E, base + dl); pf, pd, ps, res, fr, ex = peri(lay, maxf=420)
            if res != 5 and pd >= tgt: got = (dl, pf, pd, ps); break
        if got is None or got[2] > 60: print('noaim', bh, file=sys.stderr); continue
        dl, pf, pd, ps = got
        P = (int(rng.integers(150, 1000)), int(rng.integers(100, 560))); cls = int(rng.integers(0, 3))
        if np.hypot(P[0]-bh[0], P[1]-bh[1]) < 200: print('P', file=sys.stderr); continue
        lay = mk(bh, E, base + dl, P, cls)
        q = peri(lay, maxf=420)
        if abs(q[0]-pf) > 3 or abs(q[1]-pd) > 4: print('Pbend', file=sys.stderr); continue
        s = score(lay, pf); print('scored', len(s), f'{time.time()-t0:.1f}', file=sys.stderr)
        if s: print('HIT', bh, tuple(round(v) for v in E), round(float(np.degrees(base+dl)), 1), P, cls, 'peri', pf, round(pd), round(ps), s[:3], f'{time.time()-t0:.1f}s', flush=True)
