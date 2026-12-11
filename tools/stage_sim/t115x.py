# T115 Stage 65 탐색 도우미(sim28). 배치 = env T115 json 또는 기본. 표 = L(출발 프레임) × N1(출발과 함께) × D2(급유 뒤 기다림) × N2.
import os, sys, json, numpy as np
import sim28 as S
BASE = {"fuel": 0.75, "ship": [100, 780], "v0": [180, 0], "wb": [0, 0, 1600, 900], "vmax": 410,
        "rail": [{"pts": [[220, 780], [420, 750], [560, 640], [680, 560]]}], "charger": [[738, 521]], "planets": []}
_e = os.environ.get('T115', ''); LAY = (json.load(open(_e)) if _e.endswith('.json') else json.loads(_e)) if _e else BASE


def chf(lay, L, N1, **kw):
    """급유 프레임(포대 포함, 둘째 밀기 없음). 급유 없으면 -1."""
    L = np.asarray(L); N1 = np.asarray(N1)
    o = S.run(lay, L, L + N1, L=0, maxf=int(L.max()) + 600, shift=None, **kw) if False else None
    out = np.full(len(L), -1)
    for l in np.unique(L):
        m = L == l
        o = S.run(lay, np.full(m.sum(), l), l + N1[m], L=int(l), maxf=int(l) + 700, **kw)
        out[m] = o['charge_f']
    return out


def tab(lay, Ls, N1s, D2s, N2s, maxf=2400, **kw):
    LL, NN1, DD, NN2 = (v.ravel() for v in np.meshgrid(Ls, N1s, D2s, N2s, indexing='ij'))
    c = chf(lay, LL, NN1, **kw); A2 = np.where(c >= 0, c + 1 + DD, 10**6)
    R = np.zeros(len(LL), int); F = np.zeros(len(LL), int); G = np.zeros(len(LL), bool); U = np.zeros(len(LL))
    for l in np.unique(LL):
        m = LL == l
        o = S.run(lay, np.full(m.sum(), l), l + NN1[m], L=int(l), A2=A2[m], B2=A2[m] + NN2[m], maxf=int(l) + maxf, **kw)
        R[m] = o['res']; F[m] = o['fr'] - l; G[m] = o['got']; U[m] = o['used']
    sh = (len(Ls), len(N1s), len(D2s), len(N2s))
    return R.reshape(sh), F.reshape(sh), G.reshape(sh), U.reshape(sh), c.reshape(sh)


def traces(lay, runs, maxf=900):
    out = []
    for (L, N1, D2, N2) in runs:
        c = chf(lay, np.array([L]), np.array([N1]))[0]; a2 = c + 1 + D2 if c >= 0 else 10**6
        o = S.run(lay, [L], [L + N1], L=L, A2=np.array([a2]), B2=np.array([a2 + N2]), maxf=L + maxf, trace=True)
        X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']]); e = int(o['fr'][0]) - L
        out.append((X[:e+1], Y[:e+1], int(o['res'][0]), e, int(c)))
    return out


def plot(lay, runs, fn, W=None, H=900):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    W = W or lay['wb'][2]
    fig, ax = plt.subplots(figsize=(W/100, H/100)); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect('equal')
    for p in lay.get('planets', []):
        b, Rr = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='gray')); ax.add_patch(plt.Circle(p['p'], Rr, fill=False, ls=':'))
        if p.get('ab') == 'blue':
            d = np.radians(p['dir']); ax.plot([p['p'][0], p['p'][0] + np.cos(d)*Rr*S.BLUE_REACH], [p['p'][1], p['p'][1] + np.sin(d)*Rr*S.BLUE_REACH], 'c', lw=6, alpha=.4)
    for r in lay.get('rail', []): ax.plot(*np.array(r['pts']).T, 'b--')
    for c in lay.get('charger', []): ax.add_patch(plt.Circle(c, 20, color='lime'))
    for t in lay.get('turret', []):
        a = np.radians(t['aim']); ax.plot([t['p'][0], t['p'][0] + np.cos(a)*t['reach']], [t['p'][1], t['p'][1] + np.sin(a)*t['reach']], 'r' if t['kind'] == 'laser' else 'm', lw=2, alpha=.6)
    for w in lay.get('wind', []):
        import matplotlib.patches as mp
        ax.add_patch(mp.Rectangle((w['p'][0]-w['size'][0]/2, w['p'][1]-w['size'][1]/2), *w['size'], angle=w.get('ang', 0), rotation_point='center', alpha=.2))
    for r in lay.get('refl', []):
        u = np.array([np.cos(r['ang']), np.sin(r['ang'])])*r['len']/2; ax.plot([r['p'][0]-u[0], r['p'][0]+u[0]], [r['p'][1]-u[1], r['p'][1]+u[1]], color='k', lw=3)
    if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], lay.get('GR', 26), color='g', alpha=.4))
    if lay.get('fin'): ax.add_patch(plt.Circle(lay['fin']['p'], lay['fin']['r'], color='y', fill=False))
    if lay.get('star'): ax.add_patch(plt.Circle(lay['star'], 16, color='y'))
    for k, (X, Y, r, e, c) in enumerate(traces(lay, runs)):
        ax.plot(X, Y, 'C%d' % (k % 10), lw=1, label=f'{runs[k]} r{r} f{e} c{c}')
    ax.legend(fontsize=6, loc='lower right'); ax.grid(alpha=.3); fig.savefig(fn, dpi=60)


if __name__ == '__main__':
    runs = [tuple(map(int, a.split(','))) for a in sys.argv[2:]]
    plot(LAY, runs, sys.argv[1])


def showmap(lay, L=0, D2s=(0, 12, 24, 40), NST=3, **kw):
    nf = int(round(lay['fuel']*60)); N1s = np.arange(0, nf + 1, NST); N2s = np.arange(0, nf + 1, NST)
    R, F, G, U, Cf = tab(lay, np.array([L]), N1s, np.array(D2s), N2s, **kw)
    for d in range(len(D2s)):
        print(f'D2 {D2s[d]}  rows N1, cols N2 0..{nf} step {NST}')
        for a in range(len(N1s)):
            print(f'{N1s[a]:4d} c{Cf[0, a, d, 0]:4d}', ''.join('S' if (R[0, a, d, j] == 1 and G[0, a, d, j]) else ('W' if R[0, a, d, j] == 1 else '.:-x#=+*%&@!?$~*'[min(int(R[0, a, d, j]), 15)]) for j in range(len(N2s))))
    return R
