# T68 Stage 38 정밀 표(sim16, L 0~359 × N 0~90, 씬 값). 출발 창·별 창·꾹 WIN·끔·방치·아이템.
#  사용: python t68c.py [step] [items]   env T68G="gx,gy" T68S="sx,sy" 로 Goal·별 덮어쓰기
import sys, os, numpy as np
from sim16 import run
from t68a import RAIL, GEO
LAY = dict(ship=(120, 370), v0=(200, 0), fuel=1.5, wb=(0, 0, 1400, 756), rail=[RAIL],
           planets=[dict(p=(440, 370), cls=1)], refl=[dict(p=(1203, 449), ang=-1.179, len=190)], geo=[GEO],
           G=(1068, 468), star=(1162, 500))
if os.environ.get('T68G'): LAY['G'] = tuple(float(v) for v in os.environ['T68G'].split(','))
if os.environ.get('T68S'): LAY['star'] = tuple(float(v) for v in os.environ['T68S'].split(','))
if os.environ.get('T68F'): LAY['fuel'] = float(os.environ['T68F'])
NS = np.arange(0, int(round(LAY['fuel']*60)) + 1)


def tab(lay, Ls, NS=NS, **kw):
    W = []; S = []
    for L in Ls:
        o = run(lay, np.full(len(NS), L), L + NS, L=L, maxf=L + 900, **kw)
        W.append(o['res'] == 1); S.append((o['res'] == 1) & o['got'])
    return np.array(W), np.array(S)


def maxrun(v):
    r = m = 0
    for x in v: r = r + 1 if x else 0; m = max(m, r)
    return m


def longest(rowok, Ls):
    b = r = 0; s = None; bs = None
    for L, g in zip(Ls, rowok):
        if g: r += 1; s = L if r == 1 else s
        else: r = 0
        if r > b: b = r; bs = (s, L)
    return b, bs


def report(name, W, S, Ls, step=1):
    good = [maxrun(w) >= 30 or w[-1] for w in W]
    g, gs = longest(good, Ls)
    sg, ss = longest([maxrun(s) >= 10 for s in S], Ls)
    hold = [w[-1] for w, ok in zip(W, good) if ok]
    early = int(W[[i for i, L in enumerate(Ls) if L < 30]].sum())
    print(f'{name}: WIN {int(W.sum())} 출발 창 {g*step} {gs} | 별 창 {sg*step} {ss} 별/WIN {S.sum()/max(1,W.sum()):.3f} | '
          f'꾹 WIN {np.mean(hold) if hold else 0:.2f} | L<30 WIN {early} | 방치 WIN {int(W[:, 0].sum())}', flush=True)
    return gs, good


if __name__ == '__main__':
    st = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    Ls = list(range(0, 360, st)) if st > 0 else []
    W, S = tab(LAY, Ls) if Ls else (np.zeros((1, 1), bool),)*2
    if not Ls: Ls = [0]
    gs, good = report('기본', W, S, Ls, st)
    for i, L in enumerate(Ls):
        if st and i % max(1, 12 // st) == 0 and W[i].any():
            w = np.where(W[i])[0]; s = np.where(S[i])[0]
            print(f'  L {L}: WIN N {w.min()}~{w.max()} ({len(w)}) 연속 {maxrun(W[i])} 별 {list(s[[0,-1]]) if len(s) else "-"} ({len(s)}) {"good" if good[i] else ""}')
    if st: np.savez('_t68/c.npz', W=W, S=S, Ls=np.array(Ls))
    for L, A, B in ((240, 240, 310), (240, 240, 270), (240, 0, 0)):
        o = run(LAY, [A], [B], L=L, maxf=1500)
        print(f'해법 L{L} [{A},{B}] res {int(o["res"][0])} fr {int(o["fr"][0])} used {float(o["used"][0]):.3f} star {bool(o["got"][0])} geo_f {int(o["geo_f"][0])} board {int(o["board_f"][0])} exit {int(o["exit_f"][0])} bounce {int(o["bounce_f"][0])}')
    if 'off' in sys.argv:
        L2 = list(range(0, 360, 3))
        for nm, kw in [('폭풍 끔', dict(geo_on=False)), ('판 끔', dict(refl_on=False)), ('레일 끔', dict(rail_on=False)), ('중력 끔', dict(grav=False))]:
            Wi, Si = tab(LAY, L2, **kw); print(nm, 'WIN', int(Wi.sum()), flush=True)
    if 'items' in sys.argv:
        L2 = list(range(0, 360, 3))
        P = LAY['planets'][0]
        for nm, lay, kw in [('폭풍 능력 무효', dict(LAY, geo=[dict(GEO, item='ability_off')]), {}),
                            ('행성 강화', dict(LAY, planets=[dict(P, item='gravity_up')]), {}),
                            ('행성 약화', dict(LAY, planets=[dict(P, item='gravity_down')]), {}),
                            ('행성 제거', dict(LAY, planets=[dict(P, item='gravity_off')]), {}),
                            ('행성 역중력', dict(LAY, planets=[dict(P, item='gravity_invert')]), {}),
                            ('연료 1.5배', LAY, dict(NS=np.arange(0, 136), ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]:
            Wi, Si = tab(lay, L2, **kw); report(nm, Wi, Si, L2, 3)
