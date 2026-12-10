# T99 Stage 57 정밀 검사(1프레임, t98c 바탕): A(출발 뒤 밀기 시작) × N(길이) 표, 끔(화염 능력·중력·반사판), 방치·꾹, 밀기 시작 자리 덩이, 별, 방치 열 진입 h0.
#  사용: python t99c.py [sum|sol A N|items|plot out.png "A,N ..."]   env T99 = 배치 dict(G·star 포함), LF = 출발 프레임(엔진 절대 = LF + A)
import sys, os, numpy as np, sim23 as S
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 8: 'HEAT'}
LAY = eval(os.environ['T99']); F = int(round(LAY['fuel']*60)); LF = int(os.environ.get('LF', 60))
AMAX = int(os.environ.get('AMAX', 160))
def table(**kw):
    As = np.arange(0, AMAX+1); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(LAY, A, A+N, L=0, maxf=2400, trace=kw.pop('trace', False), **kw)
    return As, lens, AA, NN, o
def runs(lens, w):
    out = []; i = 0
    while i < len(w):
        if w[i]:
            j = i
            while j+1 < len(w) and w[j+1]: j += 1
            out.append('%d-%d' % (lens[i], lens[j])); i = j+1
        else: i += 1
    return ','.join(out) or '-'
def one(A, N, **kw):
    o = S.run(LAY, [A], [A+N], L=0, maxf=2400, **kw)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['bounce_f'][0])
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    if cmd == 'sol':
        A, N = int(sys.argv[2]), int(sys.argv[3])
        print('on', one(A, N), 'fire off', one(A, N, ability_on=False), 'refl off', one(A, N, refl_on=False), 'grav off', one(A, N, grav=False))
        print('engine solution_thrust [%d, %d] launch_frame %d' % (LF+A, LF+A+N, LF)); sys.exit()
    if cmd == 'items':
        As, lens, AA, NN, o = table(); W0 = (o['res'] == 1)
        for it in ('gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert', 'ability_off'):
            lay = dict(LAY); lay['planets'] = [dict(p, item=it) for p in LAY['planets']]
            A = AA.ravel(); N = NN.ravel(); oi = S.run(lay, A, A+N, L=0, maxf=2400)
            wi = oi['res'] == 1
            print('%-12s wins %5d (base %d)  idle %s  rowsA %d' % (it, wi.sum(), W0.sum(), one(0, 0) if False else CODE.get(int(S.run(lay, [0], [0], maxf=2400)['res'][0])), len(set(A[wi].tolist()))))
        for si in (('fuel_boost',), ('shield',)):
            A = AA.ravel(); N = NN.ravel(); oi = S.run(LAY, A, A+N, L=0, maxf=2400, ship_items=si); print(si, 'wins', int((oi['res'] == 1).sum()))
        sys.exit()
    if cmd == 'plot':
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
        for p in LAY['planets']:
            b, R = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='gray')); ax.add_patch(plt.Circle(p['p'], R, fill=False, ls=':'))
        for r in LAY.get('refl', []):
            c, s_ = np.cos(r['ang']), np.sin(r['ang']); h = r['len']/2; ax.plot([r['p'][0]-c*h, r['p'][0]+c*h], [r['p'][1]-s_*h, r['p'][1]+s_*h], 'c-', lw=3)
        ax.add_patch(plt.Circle(LAY['G'], 26, color='g', alpha=.5))
        if LAY.get('star'): ax.add_patch(plt.Circle(LAY['star'], 16, color='y', alpha=.6))
        for ln in LAY.get('lens', []):
            from matplotlib.patches import Ellipse
            ax.add_patch(Ellipse(ln['p'], 2*ln['radii'][0], 2*ln['radii'][1], fill=False, color='m'))
        for k, an in enumerate(sys.argv[3:]):
            A, N = map(int, an.split(',')); o = S.run(LAY, [A], [A+N], L=0, maxf=2400, trace=True)
            X = [t[0][0] for t in o['tr']]; Y = [t[1][0] for t in o['tr']]; e = int(o['fr'][0]) or len(X)
            col = 'C%d' % k; ax.plot(X[:e], Y[:e], col, lw=1, label='%s %s' % (an, CODE.get(int(o['res'][0]))))
            ax.plot(X[A], Y[A], col+'o'); ax.plot(X[min(A+N, e-1)], Y[min(A+N, e-1)], col+'x', ms=10)
        ax.legend(); fig.savefig(sys.argv[2], dpi=60); sys.exit()
    As, lens, AA, NN, o = table(trace=True)
    W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    A = AA.ravel(); N = NN.ravel(); rel = np.minimum(A, len(X)-1); idx = np.arange(len(A))
    RX = X[rel, idx].reshape(AA.shape); RY = Y[rel, idx].reshape(AA.shape)
    offs = {k: (table(**kw)[4]['res'] == 1).reshape(AA.shape) for k, kw in (('fire off', dict(ability_on=False)), ('refl off', dict(refl_on=False)), ('grav off', dict(grav=False)))}
    print('idle', one(0, 0), ' hold A0', one(0, F), ' wins', int(W.sum()), 'star', int((W & G).sum()), 'low<70%', int((W & (U < 0.7)).sum()),
          'hold-all wins', int(W[:, F].sum()), *['%s %d' % (k, int(v.sum())) for k, v in offs.items()])
    p0 = LAY['planets'][0]; b0 = S.PLANET[p0['cls']][0]; io = S.run(LAY, [0], [0], L=0, maxf=2400, trace=True)
    IX = np.array([t[0][0] for t in io['tr']]); IY = np.array([t[1][0] for t in io['tr']]); ih = np.nonzero(np.hypot(IX-p0['p'][0], IY-p0['p'][1]) < b0 + 80)[0]
    print('idle heat entry h0', ih[0] if len(ih) else '-', 'at', (round(IX[ih[0]]), round(IY[ih[0]])) if len(ih) else '')
    if W.any():
        cx, cy = RX[W].mean(), RY[W].mean(); d = np.hypot(RX[W]-cx, RY[W]-cy)
        print('push-start center (%d,%d) r50 %.0f r90 %.0f max %.0f' % (cx, cy, np.percentile(d, 50), np.percentile(d, 90), d.max()))
        wa = As[W.any(1)]; print('win A', wa.min(), '..', wa.max(), 'rows', len(wa))
    step = int(os.environ.get('STEP', 5))
    for i in range(0, len(As), step):
        fails = ''.join(CODE.get(int(c), '?')[0] for c in o['res'].reshape(AA.shape)[i][::3])
        print('A=%3d win N %-14s star N %-10s start(first win) %s | %s' % (As[i], runs(lens, W[i] & ~G[i]), runs(lens, W[i] & G[i]),
              '(%d,%d)' % (RX[i][W[i]][0], RY[i][W[i]][0]) if W[i].any() else '-', fails))
