# T102 Stage 60 정밀 표(sim26). 행성 0 = P, 1 = FRB, 2 = 마그네타. env T102 = 배치 json(G·GR·star 포함). L = 스칼라 출발 프레임(run마다).
#  사용: python t102c.py [sum|items|sol L A N|map L|star x0 x1 y0 y1 step|plot out.png "L,A,N ..."]
#   env LST·AST·NST(기본 6·2·2), AMAX(140), MAXF(1000).
import os, sys, json, numpy as np
import sim26 as S
LAY = json.loads(os.environ['T102']); NF = int(round(LAY['fuel']*60))
LST = int(os.environ.get('LST', 6)); AST = int(os.environ.get('AST', 2)); NST = int(os.environ.get('NST', 2)); AMAX = int(os.environ.get('AMAX', 140))
MAXF = int(os.environ.get('MAXF', 1000))
Ls = np.arange(0, 900, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.unique(np.r_[np.arange(0, NF + 1, NST), NF])
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 11: 'JET', 12: 'FOUT', 14: 'SGR'}
NAMES = ['P', 'FRB', '마그네타']


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def tab(lay, Ls=Ls, As=As, Ns=Ns, ring=True, **kw):
    AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
    s0 = S.SGR_STEP
    if not ring: S.SGR_STEP = 1e-6
    try:
        R = []; G = []; U = []
        for L in Ls:
            L = int(L); o = S.run(lay, L + AA, L + AA + NN, L=L, maxf=L + MAXF, **kw)
            R.append(o['res']); G.append(o['got']); U.append(o['used'])
    finally: S.SGR_STEP = s0
    sh = (len(Ls), len(As), len(Ns)); R = np.array(R).reshape(sh)
    return R == 1, (R == 1) & np.array(G).reshape(sh), R, np.array(U).reshape(sh)


def circ(ok, Ls):
    ok = list(ok); n = len(ok)
    if all(ok): return n, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b, bs


def report(nm, W, St, Ls=Ls, U=None):
    st = Ls[1] - Ls[0] if len(Ls) > 1 else 1
    g, gs = circ(W.any((1, 2)), Ls); sg, ss = circ(St.any((1, 2)), Ls); tot = int(W.any((1, 2)).sum())*st
    wa = As[W.any((0, 2))]
    hi = int((W & (U >= 0.7)).sum()) if U is not None else -1
    print(f'{nm}: WIN {int(W.sum())} (연료70%+ {hi}) 창 {g*st} {gs} 합 {tot} | A {wa.min() if len(wa) else "-"}~{wa.max() if len(wa) else "-"} | 별 창 {sg*st} {ss} 별/WIN {St.sum()/max(1, W.sum()):.3f} | 방치 {int(W[:, :, 0].sum())} 꾹(A0) {int(W[:, 0, -1].sum())}')


def one(L, A, N, lay=None, **kw):
    o = S.run(lay or LAY, [L + A], [L + A + N], L=L, maxf=L + 2400, **kw)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['mgr_f'][0]), int(o['frb_n'][0])


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    if arg == 'sol':
        L, A, N = (int(v) for v in sys.argv[2:5])
        print('켬', one(L, A, N), '| FRB 무효', one(L, A, N, with_item(LAY, 1, 'ability_off')), '| 마그네타 무효', one(L, A, N, with_item(LAY, 2, 'ability_off')), '| 중력 끔', one(L, A, N, grav=False))
        print('방치', one(L, 0, 0), '꾹', one(L, 0, NF)); sys.exit()
    if arg == 'map':
        L = int(sys.argv[2]); W, St, R, U = tab(LAY, Ls=np.array([L]))
        print('A\\N', ''.join(str(n % 10) for n in Ns))
        for a in range(len(As)): print(f'{As[a]:4d}', ''.join('O' if St[0, a, j] else ('W' if W[0, a, j] else '.:-x#=+*%&@JFtg'[min(int(R[0, a, j]), 14)]) for j in range(len(Ns))))
        sys.exit()
    if arg == 'star':
        x0, x1, y0, y1, stp = (int(v) for v in sys.argv[2:7]); Lq = Ls[::3]
        for gx in range(x0, x1 + 1, stp):
            for gy in range(y0, y1 + 1, stp):
                W, St, R, U = tab(dict(LAY, star=[gx, gy]), Ls=Lq)
                sg, _ = circ(St.any((1, 2)), Lq); print((gx, gy), '별', int(St.sum()), '/', int(W.sum()), '별창', sg*LST*3, '연료70%+별', int((St & (U >= 0.7)).sum()))
        sys.exit()
    if arg == 'plot':
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        wb = LAY.get('wb', [0, 0, 1500, 900])
        fig, ax = plt.subplots(figsize=(wb[2]/100, wb[3]/100)); ax.set_xlim(0, wb[2]); ax.set_ylim(wb[3], 0); ax.set_aspect('equal')
        for p in LAY['planets']:
            b, Rr = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='gray')); ax.add_patch(plt.Circle(p['p'], Rr, fill=False, ls=':'))
            if p.get('ab') == 'magnetar': ax.add_patch(plt.Circle(p['p'], b + S.MGR_MARGIN, fill=False, color='m'))
            if p.get('ab') == 'frb': ax.add_patch(plt.Circle(p['p'], Rr, fill=False, color='c'))
        ax.add_patch(plt.Circle(LAY['G'], LAY.get('GR', 38), color='g', alpha=.5))
        if LAY.get('star'): ax.add_patch(plt.Circle(LAY['star'], 16, color='y', alpha=.6))
        from matplotlib.patches import Ellipse
        for ln in LAY.get('lens', []):
            ax.add_patch(Ellipse(ln['p'], 2*ln['radii'][0], 2*ln['radii'][1], angle=np.degrees(ln.get('rot', 0)), fill=False, color='m'))
        for kk, an in enumerate(sys.argv[3:]):
            L, A, N = map(int, an.split(',')); o = S.run(LAY, [L + A], [L + A + N], L=L, maxf=L + 2400, trace=True)
            X = [t[0][0] for t in o['tr']]; Y = [t[1][0] for t in o['tr']]; e = int(o['fr'][0]) - L or len(X)
            col = 'C%d' % kk; ax.plot(X[:e], Y[:e], col, lw=1, label='%s %s' % (an, CODE.get(int(o['res'][0]))))
            ax.plot(X[A], Y[A], col + 'o'); ax.plot(X[min(A + N, e - 1)], Y[min(A + N, e - 1)], col + 'x', ms=10)
        ax.legend(fontsize=7); fig.savefig(sys.argv[2], dpi=60); sys.exit()
    W, St, R, U = tab(LAY); report('기본', W, St, U=U)
    print('방치', one(0, 0, 0), '꾹', one(0, 0, NF), '톡(N2) WIN', int(W[:, :, Ns == 2].sum()))
    inw = W.any((1, 2)); print('창 안 (A,N≥1) WIN 비율', round(float(W[inw][:, :, 1:].mean()), 3) if inw.any() else 0)
    rows = W.any(2); print('L별 A 띠(WIN 있는 L 몇 개):', [(int(Ls[i]), int(As[rows[i]].min()), int(As[rows[i]].max())) for i in np.where(rows.any(1))[0][::max(1, rows.any(1).sum()//12)]])
    nmin = [int(Ns[W[i, a]].min()) for i in range(len(Ls)) for a in range(len(As)) if W[i, a].any()]
    print('줄마다 최소 N 분포', np.percentile(nmin, [0, 25, 50, 75, 100]) if nmin else '-', '최대 N WIN', int(Ns[W.any((0, 1))].max()) if W.any() else '-')
    print('결과 분포', {CODE.get(k, k): int(v) for k, v in enumerate(np.bincount(R.ravel(), minlength=15)) if v})
    for nm, l0, kw in (('링 끔', LAY, dict(ring=False)), ('FRB 무효', with_item(LAY, 1, 'ability_off'), {}), ('마그네타 무효', with_item(LAY, 2, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
        Wx, Sx, Rx, Ux = tab(l0, **kw); report(nm, Wx, Sx, U=Ux)
    if arg == 'items':
        for k in range(3):
            for nm, it in (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert'), ('능력 무효', 'ability_off')):
                if k == 0 and it == 'ability_off': continue
                Wi, Si, Ri, Ui = tab(with_item(LAY, k, it)); print(f'  ×{Wi.sum()/max(1, W.sum()):.2f}', end=' '); report(f'{NAMES[k]} {nm}', Wi, Si, U=Ui)
        for si in (('fuel_boost',), ('shield',)):
            Wi, Si, Ri, Ui = tab(LAY, ship_items=si); print(f'  ×{Wi.sum()/max(1, W.sum()):.2f}', end=' '); report(str(si), Wi, Si, U=Ui)
