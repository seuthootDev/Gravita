# T68 탐색 3: 반사판 무작위(폭풍 아래 오른쪽, 초록으로 휜 길을 왼쪽 아래로 되돌림) + Goal 칸 점수(거친 격자).
#  끔 칸(판 끔·폭풍 끔·레일 끔)은 판과 무관 → _t68/off.npy 한 번. 사용: python t68r.py <seed> <수>
import sys, os, numpy as np
from t68a import LAY
from t68g import cover, window, CELL
NS = np.arange(0, 91, 2); STEP = 6; Ls = np.arange(0, 360, STEP)


def offmap():
    f = '_t68/off.npy'
    if os.path.exists(f): return np.load(f)
    base = dict(LAY, refl=[])
    Hr = cover(base, Ls, NS[::2]).any(axis=(0, 1))
    Hs = cover(LAY, Ls[::4], NS[::2], geo_on=False).any(axis=(0, 1))
    Hl = cover(LAY, Ls[::4], NS[::2], rail_on=False).any(axis=(0, 1))
    off = Hr | Hs | Hl; np.save(f, off); return off


def hudmask(ny, nx):
    m = np.zeros((ny, nx), bool)
    for iy in range(ny):
        for ix in range(nx):
            x = ix*CELL+12; y = iy*CELL+12
            if (x > 840 and y > 600) or (x < 560 and y < 150) or y < 40 or y > 716 or x < 40 or x > 1688 or np.hypot(x-1080, y-308) < 140 or np.hypot(x-440, y-370) < 250: m[iy, ix] = True
    return m


def score(lay, off, hm):
    H = cover(lay, Ls, NS)
    early = H[Ls < 30].any(axis=(0, 1)); bad = off | early | hm
    ny, nx = H.shape[2:]; out = []
    for iy, ix in zip(*np.where(H.any(axis=(0, 1)) & ~bad)):
        W = H[:, :, iy, ix]
        good = np.array([(lambda v: max([0]+[len(s) for s in ''.join('1' if a else '0' for a in v).split('0')]))(w)*2 >= 30 or w[-1] for w in W])
        r = m = 0
        for g in good: r = r+1 if g else 0; m = max(m, r)
        out.append((m*STEP, int(ix*CELL+12), int(iy*CELL+12), int(W.sum())))
    out.sort(reverse=True); return out


if __name__ == '__main__':
    off = offmap(); hm = hudmask(*off.shape)
    if len(sys.argv) < 3: sys.exit()
    rng = np.random.default_rng(int(sys.argv[1]))
    for k in range(int(sys.argv[2])):
        p = (int(rng.integers(1170, 1420)), int(rng.integers(420, 650))); ang = float(np.radians(rng.uniform(-100, -35))); ln = int(rng.integers(120, 240))
        lay = dict(LAY, refl=[dict(p=p, ang=ang, len=ln)])
        s = score(lay, off, hm)
        print('REFL', p, round(ang, 3), ln, s[:3], flush=True)
