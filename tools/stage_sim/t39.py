# T39 Stage 9 완화 탐색: 4차 타이밍 기준(출발 창 = 좋은 출발 L의 최장 연속 구간)을 잰다.
# 좋은 출발 L = 출발과 동시에 누르는 길이 중 WIN이 연속 30프레임 이상, 또는 끝까지 꾹 WIN.
import sys, json, numpy as np
from sim9m import run

BASE = dict(ship=[80, 299], v0=[52, -3], fuel=1.5,
            planets=[dict(p=[386, 444], cls=1), dict(p=[749, 339], cls=0)],
            moons=[dict(c=0, cls=1, R=173, w=-0.317, ph=6.1816), dict(c=1, cls=2, R=140, w=0.573, ph=5.0139)],
            G=[900, 520], star=[630, 468])


def table(lay, L0, L1, ls=1, ns=1, moon_on=None, star=False, maxf=1500):
    ff = int(round(lay['fuel']*60)); lens = list(range(ns, ff+1, ns))
    if lens[-1] != ff: lens.append(ff)
    lens.append(10**6)  # 끝까지 꾹(연료 바닥)과 같지만 구별용
    Ls = np.arange(L0, L1, ls)
    g = [(L, n) for L in Ls for n in lens]
    Lv = np.array([a for a, _ in g]); N = np.array([b for _, b in g])
    r = run(lay, Lv, Lv, Lv+N, moon_on=moon_on, maxf=maxf)
    w = (r['res'] == 1)
    if star: w &= r['got']
    W = w.reshape(len(Ls), len(lens))
    return Ls, lens, W, r


def good(Ls, lens, W, ns):
    need = int(np.ceil(30/ns))
    gl = []
    for i in range(len(Ls)):
        row = W[i, :-1]; best = 0; cur = 0
        for v in row:
            cur = cur+1 if v else 0; best = max(best, cur)
        gl.append(best >= need or W[i, -1])
    gl = np.array(gl); best = 0; cur = 0; bs = None; s0 = None
    for i, v in enumerate(gl):
        if v:
            if cur == 0: s0 = Ls[i]
            cur += 1
            if cur > best: best = cur; bs = (s0, Ls[i])
        else: cur = 0
    return gl, best, bs


def report(lay, L0=0, L1=900, ls=3, ns=3, star=False):
    Ls, lens, W, r = table(lay, L0, L1, ls, ns, star=star)
    gl, best, bs = good(Ls, lens, W, ns)
    print('window frames ~', best*ls, bs, 'winL', [int(x) for x in Ls[W.any(1)]][:60])
    return Ls, lens, W

if __name__ == '__main__':
    import time; t = time.time(); report(BASE); print(time.time()-t)
