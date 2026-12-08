# T67 Stage 37 최종 검사(1프레임 L 0~359 × N 0~72, 씬 값). 출발 창·별 창·꾹 WIN·끔·방치·아이템.
#  사용: python t67c.py [items]   (items = 아이템 행도 L 2프레임 간격으로)
import sys, numpy as np
from sim16 import run
LAY = dict(ship=(100, 172), v0=(200, 0), fuel=1.2, G=(900, 400), star=(614, 314),
           planets=[dict(p=(878, 198), cls=1)], geo=[dict(p=(473, 151), r=83.0, flip=3.0, phase=3.0)])
NS = np.arange(0, 73)


def tab(lay, Ls, **kw):
    W = []; S = []
    for L in Ls:
        o = run(lay, np.full(len(NS), L), L + NS, L=L, maxf=1500, **kw)
        W.append(o['res'] == 1); S.append((o['res'] == 1) & o['got'])
    return np.array(W), np.array(S)


def longest(rowok, Ls):
    b = r = 0; s = e = None; bs = None
    for L, g in zip(Ls, rowok):
        if g: r += 1; s = L if r == 1 else s
        else: r = 0
        if r > b: b = r; bs = (s, L)
    return b, bs


def maxrun(v):
    r = m = 0
    for x in v: r = r + 1 if x else 0; m = max(m, r)
    return m


def report(name, W, S, Ls, step=1):
    good = [maxrun(w) >= 30 or w[-1] for w in W]
    g, gs = longest(good, Ls)
    sg, ss = longest([maxrun(s) >= 10 for s in S], Ls)
    hold = [w[-1] for w, ok in zip(W, good) if ok]
    early = int(W[[i for i, L in enumerate(Ls) if L < 30]].sum())
    print(f'{name}: WIN {int(W.sum())} 출발 창 {g*step} {gs} | 별 창 {sg*step} {ss} 별/WIN {S.sum()/max(1,W.sum()):.3f} | '
          f'꾹 WIN {np.mean(hold) if hold else 0:.2f} | L<30 WIN {early} | 방치 WIN {int(W[:, 0].sum())}')
    return gs


if __name__ == '__main__':
    Ls = list(range(0, 360)); W, S = tab(LAY, Ls)
    gs = report('기본', W, S, Ls)
    for L in (gs[0], 150, 180, 220, gs[1]):
        i = Ls.index(L); w = np.where(W[i])[0]; s = np.where(S[i])[0]
        print(f'  L {L}: WIN 길이 {w.min() if len(w) else "-"}~{w.max() if len(w) else "-"} ({len(w)}) 별 길이 {list(s[[0,-1]]) if len(s) else "-"} ({len(s)})')
    Wo, _ = tab(LAY, [180]); Wf, _ = tab(LAY, [180], geo_on=False); Wg, _ = tab(LAY, [180], grav=False)
    print('폭풍 끔 WIN', int(Wf.sum()), '중력 끔 WIN', int(Wg.sum()))
    for L, A, B in ((180, 180, 240), (200, 200, 234), (180, 0, 0)):
        o = run(LAY, [A], [B], L=L, maxf=1500)
        print(f'해법 L{L} [{A},{B}] res {int(o["res"][0])} fr {int(o["fr"][0])} used {float(o["used"][0]):.3f} star {bool(o["got"][0])} geo_f {int(o["geo_f"][0])}')
    if len(sys.argv) > 1:
        L2 = list(range(0, 360, 2))
        for nm, lay, kw in [('폭풍 능력 무효', dict(LAY, geo=[dict(LAY['geo'][0], item='ability_off')]), {}),
                            ('행성 강화', dict(LAY, planets=[dict(LAY['planets'][0], item='gravity_up')]), {}),
                            ('행성 약화', dict(LAY, planets=[dict(LAY['planets'][0], item='gravity_down')]), {}),
                            ('행성 제거', dict(LAY, planets=[dict(LAY['planets'][0], item='gravity_off')]), {}),
                            ('행성 역중력', dict(LAY, planets=[dict(LAY['planets'][0], item='gravity_invert')]), {}),
                            ('연료 1.5배', LAY, dict(ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]:
            NSb = NS
            if nm == '연료 1.5배': globals()['NS'] = np.arange(0, 109)
            Wi, Si = tab(lay, L2, **kw); report(nm, Wi, Si, L2, 2); globals()['NS'] = NSb
