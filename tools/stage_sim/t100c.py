# T100 Stage 58 정밀 표(sim23, shift로 L을 한 run에). 행성 0 = P(보통), 1 = 마그네타. env T100 = 배치 json(G·star 포함).
#  사용: python t100c.py [sum|sol L A N|items|map L|goal x0 x1 y0 y1 step|star x0 x1 y0 y1 step|plot out.png "L,A,N ..."]
#   sum: 출발 창(원형), A 띠(렌즈 안 밀기 시작), 링 끔·마그네타 무효·중력 끔 대조, 방치·꾹·톡, 별, 연료 70% 이상 WIN.
#   env LST·AST(기본 3·2), AMAX(140), NST(1).
import os, sys, json, numpy as np
import sim23 as S
LAY = json.loads(os.environ['T100']); NF = int(round(LAY['fuel']*60))
LST = int(os.environ.get('LST', 3)); AST = int(os.environ.get('AST', 2)); AMAX = int(os.environ.get('AMAX', 140)); NST = int(os.environ.get('NST', 1))
Ls = np.arange(0, 300, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.arange(0, NF + 1, NST)
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 14: 'SGR'}


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def tab(lay, Ls=Ls, As=As, Ns=Ns, ring=True, **kw):
    LL, AA, NN = (v.ravel() for v in np.meshgrid(Ls, As, Ns, indexing='ij'))
    s0 = S.SGR_STEP
    if not ring: S.SGR_STEP = 1e-6
    try:
        res = []; got = []; used = []
        for i in range(0, len(LL), 200000):
            o = S.run(lay, AA[i:i+200000], AA[i:i+200000] + NN[i:i+200000], L=0, maxf=900, shift=LL[i:i+200000], **kw)
            res.append(o['res']); got.append(o['got']); used.append(o['used'])
    finally: S.SGR_STEP = s0
    sh = (len(Ls), len(As), len(Ns)); R = np.concatenate(res).reshape(sh)
    return R == 1, (R == 1) & np.concatenate(got).reshape(sh), R, np.concatenate(used).reshape(sh)


def circ(ok, Ls):
    ok = list(ok); n = len(ok)
    if all(ok): return n, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b, bs


def report(nm, W, St, Ls, As=As, U=None):
    st = Ls[1] - Ls[0] if len(Ls) > 1 else 1
    g, gs = circ(W.any((1, 2)), Ls); sg, ss = circ(St.any((1, 2)), Ls)
    wa = As[W.any((0, 2))]
    hi = int((W & (U >= 0.7)).sum()) if U is not None else -1
    print(f'{nm}: WIN {int(W.sum())} (연료70%+ {hi}) 창 {g*st} {gs} | A {wa.min() if len(wa) else "-"}~{wa.max() if len(wa) else "-"} | 별 창 {sg*st} {ss} 별/WIN {St.sum()/max(1, W.sum()):.3f} | 방치 {int(W[:, :, 0].sum())} 꾹(A0) {int(W[:, 0, -1].sum())}')


def one(L, A, N, lay=None, **kw):
    o = S.run(lay or LAY, [A], [A + N], L=0, maxf=2400, shift=[L], **kw)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['mgr_f'][0])


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    if arg == 'sol':
        L, A, N = (int(v) for v in sys.argv[2:5])
        print('켬', one(L, A, N), '| 마그네타 무효', one(L, A, N, with_item(LAY, 1, 'ability_off')), '| 중력 끔', one(L, A, N, grav=False))
        print('방치', one(L, 0, 0), '꾹', one(L, 0, NF))
        sys.exit()
    if arg == 'map':
        i = int(sys.argv[2]); W, St, R, U = tab(LAY, Ls=np.array([i]))
        print('A N', ''.join(str(n % 10) for n in Ns))
        for a in range(len(As)): print(f'{As[a]:4d}', ''.join('S' if St[0, a, j] else ('W' if W[0, a, j] else '.:-x#=+*%&@!?$~'[min(int(R[0, a, j]), 14)]) for j in range(len(Ns))))
        sys.exit()
    if arg in ('goal', 'star'):
        x0, x1, y0, y1, stp = (int(v) for v in sys.argv[2:7]); Lq = Ls[::4]; out = []
        for gx in range(x0, x1 + 1, stp):
            for gy in range(y0, y1 + 1, stp):
                lay = dict(LAY, **({'G': [gx, gy]} if arg == 'goal' else {'star': [gx, gy]}))
                W, St, R, U = tab(lay, Ls=Lq)
                if not W.any(): continue
                g, _ = circ(W.any((1, 2)), Lq); sg, _ = circ(St.any((1, 2)), Lq); wa = As[W.any((0, 2))]
                Wo, *_ = tab(with_item(lay, 1, 'ability_off'), Ls=Lq)
                bad = int(W[:, :, 0].sum() + W[:, 0, -1].sum())
                out.append(((gx, gy), 'win', int(W.sum()), 'hi', int((W & (U >= 0.7)).sum()), '창', g*LST*4, 'A', int(wa.min()), int(wa.max()), '무효', int(Wo.sum()), 'bad', bad, '별창', sg*LST*4, '별', int(St.sum())))
        for r in out: print(*r)
        sys.exit()
    if arg == 'plot':
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
        for p in LAY['planets']:
            b, Rr = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='gray')); ax.add_patch(plt.Circle(p['p'], Rr, fill=False, ls=':'))
            if p.get('ab') == 'magnetar': ax.add_patch(plt.Circle(p['p'], b + S.MGR_MARGIN, fill=False, color='m'))
        ax.add_patch(plt.Circle(LAY['G'], 26, color='g', alpha=.5))
        if LAY.get('star'): ax.add_patch(plt.Circle(LAY['star'], 16, color='y', alpha=.6))
        for ln in LAY.get('lens', []):
            from matplotlib.patches import Ellipse
            ax.add_patch(Ellipse(ln['p'], 2*ln['radii'][0], 2*ln['radii'][1], angle=np.degrees(ln.get('rot', 0)), fill=False, color='m'))
        for kk, an in enumerate(sys.argv[3:]):
            L, A, N = map(int, an.split(',')); o = S.run(LAY, [A], [A + N], L=0, maxf=2400, trace=True, shift=[L])
            X = [t[0][0] for t in o['tr']]; Y = [t[1][0] for t in o['tr']]; e = int(o['fr'][0]) or len(X)
            col = 'C%d' % kk; ax.plot(X[:e], Y[:e], col, lw=1, label='%s %s' % (an, CODE.get(int(o['res'][0]))))
            ax.plot(X[A], Y[A], col + 'o'); ax.plot(X[min(A + N, e - 1)], Y[min(A + N, e - 1)], col + 'x', ms=10)
        ax.legend(); fig.savefig(sys.argv[2], dpi=60); sys.exit()
    W, St, R, U = tab(LAY); report('기본', W, St, Ls, U=U)
    print('방치', one(0, 0, 0), '꾹', one(0, 0, NF), '톡(N2) WIN', int(W[:, :, 2].sum()) if NST == 1 else '-')
    inw = W.any((1, 2)); print('창 안 (A,N≥1) WIN 비율', round(float(W[inw][:, :, 1:].mean()), 3) if inw.any() else 0)
    for L in Ls[::10]:
        r = np.bincount(R[Ls == L].ravel(), minlength=15); print(f'  L {L}: WIN {int(W[Ls == L].sum())} 결과', {CODE.get(k, k): int(v) for k, v in enumerate(r) if v})
    for nm, l0, kw in (('링 끔', LAY, dict(ring=False)), ('마그네타 무효', with_item(LAY, 1, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
        Wx, Sx, Rx, Ux = tab(l0, **kw); report(nm, Wx, Sx, Ls, U=Ux)
    if arg == 'items':
        for k, pn in ((0, '행성P'), (1, '마그네타')):
            for nm, it in (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert'), ('능력 무효', 'ability_off')):
                if k == 0 and it == 'ability_off': continue
                Wi, Si, Ri, Ui = tab(with_item(LAY, k, it)); report(f'{pn} {nm}', Wi, Si, Ls, U=Ui)
        for si in (('fuel_boost',), ('shield',)):
            Wi, Si, Ri, Ui = tab(LAY, ship_items=si); report(str(si), Wi, Si, Ls, U=Ui)
