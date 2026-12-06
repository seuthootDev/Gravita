# T45 궤적 그림: 구름(회색 원), 행성 몸체·영향권, 방치(검정 파선), WIN 계획 일부(초록, 추진 구간 굵게), 결정 지점(빨강 = 시작, 파랑 = 끝).
# 사용: python t45plot.py "<lay>" <out.png> [A 간격]
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim12 as S
from t45g import evaluate
lay = eval(sys.argv[1]); out = sys.argv[2]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 6
e = evaluate(lay, step)
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
ax.add_patch(plt.Rectangle((0, 0), 370, 100, color='orange', alpha=0.15)); ax.add_patch(plt.Rectangle((688, 480), 440, 152, color='orange', alpha=0.15))
for p in lay['planets']:
    b, r = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='steelblue')); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':'))
for c in lay['clouds']: ax.add_patch(plt.Circle(c['p'], c['r'], color='gray', alpha=0.35))
ax.add_patch(plt.Circle(lay['G'], 44, color='lime', alpha=0.5))
if lay.get('star'): ax.add_patch(plt.Circle(lay['star'], 34, color='gold', alpha=0.5))
idx = np.nonzero(e['W'])[0][::max(1, int(e['W'].sum()) // 40)]
o = S.run(lay, e['A'][idx], e['A'][idx]+e['N'][idx], L=0, maxf=1200, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
for j, k in enumerate(idx):
    n = o['fr'][j]-1; a, b = e['A'][k], e['A'][k]+e['N'][k]
    ax.plot(X[:n, j], Y[:n, j], color='green', lw=0.6, alpha=0.6); ax.plot(X[a:b, j], Y[a:b, j], color='green', lw=2)
    ax.plot(X[max(a-1, 0), j], Y[max(a-1, 0), j], 'r.', ms=4); ax.plot(X[max(b-1, 0), j], Y[max(b-1, 0), j], 'b.', ms=4)
o = S.run(lay, [0], [0], L=0, maxf=1200, trace=True); n = o['fr'][0]-1
ax.plot([t[0][0] for t in o['tr']][:n], [t[1][0] for t in o['tr']][:n], 'k--', lw=1)
ax.plot(*lay['ship'], 'k^'); ax.set_title(str(lay)[:150], fontsize=7); fig.savefig(out, dpi=60)
