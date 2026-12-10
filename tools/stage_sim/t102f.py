# T102 Stage 60 피날레(sim26 + lay['fin'] 속도 상한). 퍼즐 배치(t102c) + 은하수 길(입구 = 퍼즐 G) + 웜홀 2쌍 + 반사판 + 블루 제트 → Goal.
#  사용: python t102f.py [chk|plot out.png "L,A,N ..."|lay]
#   chk: 퍼즐 표(G 반경 38 = 탑승)에서 WIN인 입력이 전체 배치에서 Goal에 닿는 비율(입력 없이 — 추진 구간은 탑승 전에 끝남) + 새 WIN(퍼즐 WIN 아님인데 Goal).
#   env LST·AST·NST(기본 12·2·1), FIN = 피날레 덮어쓰기 json(선택).
import os, sys, json, numpy as np
import sim26 as S
PUZ = {"fuel": 0.5, "ship": [634, 267], "v0": [-24, 245], "wb": [0, 0, 1500, 900],
       "planets": [{"cls": 2, "p": [828, 340]}, {"cls": 0, "p": [504, 379], "ab": "frb", "phase": 1.05},
                   {"cls": 0, "p": [1027, 599], "ab": "magnetar", "spin": -1, "phase": 3.3}], "G": [1000, 225], "GR": 38, "star": [1085, 440]}
FIN = dict(rail=[[1000, 225], [1100, 165], [1230, 125], [1360, 112]], in1=[1470, 110], out1=[1520, 770], off1=[30, 0],
           refl=dict(p=[1780, 770], ang=-45.0, len=110), in2=[1780, 520], out2=[2080, 840], off2=[0, -30],
           blue=dict(p=[1990, 470], dir=-60.0, cls=0), G=[2160, 260], W=2600)
FIN.update(json.loads(os.environ.get('FIN', '{}')))
LST = int(os.environ.get('LST', 12)); AST = int(os.environ.get('AST', 2)); NST = int(os.environ.get('NST', 1))
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 11: 'JET', 14: 'SGR'}


def full(f=FIN):
    lay = json.loads(json.dumps(PUZ))
    lay['wb'] = [0, 0, f['W'], 900]; lay['G'] = f['G']; lay['GR'] = 44.0
    lay['rail'] = [dict(pts=f['rail'])]
    lay['worm'] = [dict(p=f['in1'], partner=1, off=f['off1']), dict(p=f['out1'], partner=0, off=f['off1']),
                   dict(p=f['in2'], partner=3, off=f['off2']), dict(p=f['out2'], partner=2, off=f['off2'])]
    lay['refl'] = [dict(p=r['p'], ang=np.radians(r['ang']), len=r['len']) for r in [f['refl']] + list(f.get('walls', []))]
    b = f['blue']; lay['planets'].append(dict(cls=b['cls'], p=b['p'], ab='blue', dir=b['dir']))
    lay['fin'] = dict(p=f['rail'][0], r=72.0, vmax=float(f.get('vmax', 410.0)))
    return lay


def grid(lay, Ls, As, Ns, **kw):
    AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij')); R = []; G = []
    for L in Ls:
        L = int(L); o = S.run(lay, L + AA, L + AA + NN, L=L, maxf=L + 2400, **kw); R.append(o['res']); G.append(o['got'])
    return np.array(R), np.array(G)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'chk'
    LAY = full()
    if arg == 'lay': print(json.dumps(LAY)); sys.exit()
    if arg == 'plot':
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(FIN['W']/100, 9)); ax.set_xlim(0, FIN['W']); ax.set_ylim(900, 0); ax.set_aspect('equal')
        for p in LAY['planets']:
            b, Rr = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='gray')); ax.add_patch(plt.Circle(p['p'], Rr, fill=False, ls=':'))
            if p.get('ab') == 'blue':
                d = np.radians(p['dir']); ax.plot([p['p'][0], p['p'][0] + np.cos(d)*Rr*S.BLUE_REACH], [p['p'][1], p['p'][1] + np.sin(d)*Rr*S.BLUE_REACH], 'c', lw=6, alpha=.4)
        for w in LAY['worm']: ax.add_patch(plt.Circle(w['p'], 22, color='orange', fill=False))
        for r in LAY['refl']:
            u = np.array([np.cos(r['ang']), np.sin(r['ang'])])*r['len']/2; ax.plot([r['p'][0]-u[0], r['p'][0]+u[0]], [r['p'][1]-u[1], r['p'][1]+u[1]], color='k', lw=3)
        ax.plot(*np.array(FIN['rail']).T, 'b--'); ax.add_patch(plt.Circle(LAY['G'], 26, color='g', alpha=.5)); ax.add_patch(plt.Circle(PUZ['star'], 16, color='y'))
        for kk, an in enumerate(sys.argv[3:]):
            L, A, N = map(int, an.split(',')); o = S.run(LAY, [L + A], [L + A + N], L=L, maxf=L + 2400, trace=True)
            X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']]); e = int(o['fr'][0]) - L or len(X)
            jump = np.r_[False, np.hypot(np.diff(X[:e]), np.diff(Y[:e])) > 60]; X = X[:e].copy(); Y = Y[:e].copy(); X[jump] = np.nan
            ax.plot(X, Y, 'C%d' % kk, lw=1, label='%s %s fr%d' % (an, CODE.get(int(o['res'][0])), int(o['fr'][0]) - L))
        ax.legend(fontsize=7); fig.savefig(sys.argv[2], dpi=50); sys.exit()
    nf = int(round(PUZ['fuel']*60)); Ls = np.arange(0, 900, LST); As = np.arange(0, 101, AST); Ns = np.arange(0, nf + 1, NST)
    Rp, Gp = grid(PUZ, Ls, As, Ns); Rf, Gf = grid(LAY, Ls, As, Ns)
    pw = Rp == 1; fw = Rf == 1
    print('퍼즐 WIN', int(pw.sum()), '→ 피날레 Goal', int((pw & fw).sum()), f'{(pw & fw).sum()/max(1, pw.sum()):.3f}', '| 새 WIN', int((fw & ~pw).sum()),
          '| 별 퍼즐', int((pw & Gp).sum()), '→ Goal', int((pw & fw & Gf).sum()))
    print('퍼즐 WIN의 피날레 결과', {CODE.get(k, k): int(v) for k, v in enumerate(np.bincount(Rf[pw], minlength=15)) if v})
    if (fw & ~pw).any():
        i = np.argwhere((fw & ~pw).reshape(len(Ls), len(As), len(Ns)))[:5]; print('새 WIN 예', [(int(Ls[a]), int(As[b]), int(Ns[c])) for a, b, c in i])
    bad = np.argwhere((pw & ~fw).reshape(len(Ls), len(As), len(Ns)))[:6]; print('Goal 못 간 예', [(int(Ls[a]), int(As[b]), int(Ns[c])) for a, b, c in bad])
