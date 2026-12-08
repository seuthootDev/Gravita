# T51 궤적 그림(PNG는 저장소 밖 임시 폴더에): python t51plot.py <배치> <out.png> "a1,n1,d;..."   (출발 뒤 A1, 첫 추진 N1, 출구 뒤 d, 남은 연료 끝까지 꾹)
import os, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim12 as S, t51c
t51c.setup(sys.argv[1], **({"fuel": float(os.environ["FUEL"])} if os.environ.get("FUEL") else {})); L = t51c.LAY; LF = t51c.LF; F = t51c.F
fig, ax = plt.subplots(figsize=(14, 6.2)); ax.set_xlim(0, 1728); ax.set_ylim(756, 0); ax.set_aspect('equal'); ax.set_facecolor('#0b0b1a')
for p in L['planets']:
    b, R = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], R, fill=False, color='#5577ff', lw=0.6)); ax.add_patch(plt.Circle(p['p'], b, color='#5577ff'))
for c in L.get('clouds', []): ax.add_patch(plt.Circle(c['p'], c['r'], color='gray', alpha=0.35))
for w in L['worm']: ax.add_patch(plt.Circle(w['p'], 22, color='#cc66ff'))
ax.add_patch(plt.Circle(L['G'], 26, color='#44ff88'))
if L.get('star'): ax.add_patch(plt.Circle(L['star'], 16, color='yellow'))
for k, s in enumerate(sys.argv[3].split(';')):
    a, n, d = [int(v) for v in s.split(',')]
    w = t51c.warpf(np.array([LF+a]), np.array([LF+a+n]))[0][0]
    T = [LF+a, LF+a+n, w+d, w+d+F-n]
    o = S.run(L, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF+2400, trace=True)
    X = [t[0][0] for t in o['tr']]; Y = [t[1][0] for t in o['tr']]; e = o['fr'][0]-LF if o['fr'][0] else len(X)
    ln, = ax.plot(X[:e], Y[:e], lw=1, label='%s %s %.1fs got=%s' % (s, t51c.CODE[int(o['res'][0])], (o['fr'][0]-LF)/60, bool(o['got'][0])))
    for f0, f1 in ((T[0], T[1]), (T[2], T[3])):
        ax.plot(X[f0-LF:min(f1-LF, e)], Y[f0-LF:min(f1-LF, e)], lw=3, color=ln.get_color())
ax.legend(fontsize=7, loc='lower left'); fig.savefig(sys.argv[2], dpi=70, bbox_inches='tight')
