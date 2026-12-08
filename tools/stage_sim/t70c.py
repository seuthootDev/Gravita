# T70 Stage 40 정밀 표(sim16): 길에서 내린 뒤 추진 A(내림 기준) × 길이 N, L = L0 고정. 끔·아이템·출발 L 창.
#  env T70="Ex,Ey;ang;Px,Py;Rx,Ry;rang;rlen;Gx,Gy[;Sx,Sy][;fuel]"  사용: python t70c.py [off] [items] [L]
import sys, os, numpy as np
from sim16 import run
from t70b import mk
L0 = 200; EX = L0 + 257
DEF = "902,209;0.92;1185,280;794,434;0.391;164;996,84"


def parse(s):
    f = s.split(';'); t = lambda v: tuple(float(a) for a in v.split(','))
    lay = mk(t(f[0]), float(f[1]), planets=[(t(f[2]), int(os.environ.get("T70C", 2)))], refl=[(t(f[3]), float(f[4]), float(f[5]))], G=t(f[6]),
             star=t(f[7]) if len(f) > 7 and f[7] else None, fuel=float(f[8]) if len(f) > 8 else 1.0)
    return lay


LAY = parse(os.environ.get('T70', DEF))
AS = np.arange(-120, 420); NMAX = int(round(LAY['fuel']*60))


def tab(lay, AS=AS, NS=None, L=L0, **kw):
    NS = np.arange(0, NMAX+1) if NS is None else NS
    A = np.repeat(EX - L0 + L + AS, len(NS)); N = np.tile(NS, len(AS))
    o = run(lay, A, A+N, L=L, maxf=L+1500, **kw)
    W = (o['res'] == 1).reshape(len(AS), len(NS)); S = (W.ravel() & o['got']).reshape(W.shape)
    return W, S, o


def longest(v):
    b = r = 0; s = bs = None
    for i, g in enumerate(v):
        if g: r += 1; s = i if r == 1 else s
        else: r = 0
        if r > b: b = r; bs = (s, i)
    return b, bs


def report(nm, W, S=None):
    ga = W.any(1); g, gs = longest(ga)
    txt = f'{nm}: WIN {int(W.sum())} A 창 {g} {None if gs is None else (int(AS[gs[0]]), int(AS[gs[1]]))} | 꾹 {W[ga, -1].mean() if ga.any() else 0:.2f} | 방치 {int(W[:, 0].sum())}'
    if S is not None and S.any():
        sg, ss = longest(S.any(1)); txt += f' | 별 {int(S.sum())} 별 A 창 {sg} {(int(AS[ss[0]]), int(AS[ss[1]]))}'
    print(txt, flush=True)


if __name__ == '__main__':
    W, S, o = tab(LAY); report('기본', W, S)
    for i in range(0, len(AS), 15):
        w = np.where(W[i])[0]
        if len(w): print(f'  A {AS[i]}: N {w.min()}~{w.max()} ({len(w)}) 별 {int(S[i].sum())}')
    np.savez('_t70/c.npz', W=W, S=S)
    if 'off' in sys.argv:
        P = LAY['planets'][0]
        for nm, lay, kw in [('판 끔', dict(LAY, refl=[]), {}), ('길 끔', LAY, dict(rail_on=False)), ('폭풍 끔', LAY, dict(geo_on=False)),
                            ('행성 제거', dict(LAY, planets=[dict(P, item='gravity_off')]), {}), ('중력 끔', LAY, dict(grav=False))]:
            report(nm, tab(lay, **kw)[0])
    if 'items' in sys.argv:
        P = LAY['planets'][0]; G = LAY['geo'][0]
        for it in ('gravity_up', 'gravity_down', 'gravity_invert'):
            report('행성 ' + it, tab(dict(LAY, planets=[dict(P, item=it)]))[0])
        report('폭풍 무효', tab(dict(LAY, geo=[dict(G, item='ability_off')]))[0])
        report('연료 1.5배', tab(LAY, NS=np.arange(0, int(NMAX*1.5)+1), ship_items=('fuel_boost',))[0])
        report('보호막', tab(LAY, ship_items=('shield',))[0])
