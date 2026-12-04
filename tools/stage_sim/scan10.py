# T18: Stage 10 배치 탐색. 출발·블랙홀은 Stage 9 흐름(근점 점화) 고정, 웜홀 A는 근점 점화 출구 경로 위.
# 워프 전 경로가 지나는 칸(어떤 창이든)은 Goal 후보에서 뺀다(이른 점화가 웜홀 없이 Goal에 닿는 문제, 첫 탐색에서 발견).
# B 위치 × 출구 행성(등급·위치) × Goal(래스터, 워프 뒤 칸만). 필터: 방치·이른 점화는 A에 안 들어가거나 Goal에 못 닿음.
import numpy as np, sim10 as S, time
GS = 20; NX = 1152//GS+1; NY = 648//GS+1
OFF = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if i*i+j*j <= 5]
RAD = {0: 200, 1: 240, 2: 280}
BASE = dict(ship=(1010, 120), v0=(-200, 0), fuel=0.5, vmax=1100, bh=[(320, 260)])
PF = 180  # 방치 근점 프레임(t10a)


def rect_d(x, y): return np.hypot(max(690-x, 0, x-1128), max(570-y, 0, y-632))


def raster(o, n, post=True):
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); Wp = np.array([t[4] for t in o['tr']]); F = len(X)
    fr = o['fr']; alive = (np.arange(F)[:, None] < np.where(fr > 0, fr-1, F)[None, :]) & ((Wp > 0) == post)
    cx = np.round(X/GS).astype(int); cy = np.round(Y/GS).astype(int)
    hits = np.zeros((n, NX*NY), bool); ii = np.broadcast_to(np.arange(n), X.shape)
    for dx, dy in OFF:
        gx = cx+dx; gy = cy+dy; m = alive & (gx >= 0) & (gx < NX) & (gy >= 0) & (gy < NY)
        hits[ii[m], (gy*NX+gx)[m]] = True
    return hits


def grid(lay, step=3, maxf=650, lag=0):
    AA, LL = np.meshgrid(np.arange(0, PF+40, step), np.arange(6, 31, 3)); A = AA.ravel(); B = A+LL.ravel()
    o = S.run(lay, A, B, maxf=maxf, trace=True, lag=lag); o['A'] = A; o['B'] = B; return o


def goalmap(lay):
    o = grid(lay); n = len(o['A']); H = raster(o, n); Hp = raster(o, n, post=False).any(0)
    idle = S.run(lay, [0], [0], maxf=650, trace=True); Hi = raster(idle, 1)[0] | raster(idle, 1, post=False)[0] | Hp
    u = o['used']*100; ok = (u >= 70) & (u <= 95); cheap = u < 70; early = o['B'] < PF-15
    cnt = lambda m: (H & m[:, None]).sum(0)
    return cnt(ok), cnt(cheap), cnt(early), Hi


if __name__ == '__main__':
    t0 = time.time(); best = []
    for Apos in [(466, 564), (440, 530)]:
        for bx in range(200, 1080, 80):
            for by in range(200, 520, 80):
                if np.hypot(bx-320, by-260) < 330 or np.hypot(bx-Apos[0], by-Apos[1]) < 250 or rect_d(bx, by) < 60: continue
                worm = [dict(p=Apos, partner=1, off=(0, 0)), dict(p=(bx, by), partner=0, off=(34, 34))]
                for cls in [0, 1, 2]:
                    for px in range(bx-120, bx+400, 60):
                        for py in range(by-120, by+360, 60):
                            if not (60 < px < 1100 and 60 < py < 590): continue
                            if np.hypot(px-bx, py-by) < RAD[cls]*0.45 or np.hypot(px-320, py-260) < 330 or rect_d(px, py) < RAD[cls]-20: continue
                            if np.hypot(px-Apos[0], py-Apos[1]) < RAD[cls]+30: continue
                            if abs(py-120) < RAD[cls]*0.5 and px > 500: continue
                            lay = dict(BASE, worm=worm, planets=[dict(p=(px, py), cls=cls)])
                            ok, ch, ea, Hi = goalmap(lay)
                            for c in np.nonzero(ok)[0]:
                                gx = (c % NX)*GS; gy = (c//NX)*GS
                                if not (60 <= gx <= 1100 and 60 <= gy <= 590) or Hi[c] or rect_d(gx, gy) < 50 or (gx < 370 and gy < 110): continue
                                if ch[c] == 0 and ea[c] == 0 and ok[c] >= 6 and np.hypot(gx-bx, gy-by) > 150:
                                    best.append((int(ok[c]), Apos, (bx, by), cls, (px, py), (gx, gy)))
        print('A', Apos, 't', round(time.time()-t0), len(best), flush=True)
    best.sort(key=lambda b: -b[0]); seen = set()
    for b in best:
        k = b[1:5]
        if k in seen: continue
        seen.add(k); print(b)
        if len(seen) >= 40: break
