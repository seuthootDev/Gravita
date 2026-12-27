# T162d 층 3 평면도: 지도 요소 + 정석 해법(노랑) + 같은 조작 ▲ 없이(빨강)·웜홀 없이(회색). python t162d_l3plot.py <png>
import sys, json, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from t162d_g3s import *
S = json.load(open('t162d_L3.json')); FIN['FU'] = S['fin']['FU']; l = S['l3']; L, A, N = S['sol3']
fig, ax = plt.subplots(figsize=(14, 5)); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect('equal'); ax.set_facecolor('#0b0e1a')
for kw, c, lw in ((dict(worm=False), '#888888', 1), (dict(tri=False), '#ff5050', 1), ({}, '#ffd400', 2)):
    q = runX(lay3(l, **kw), [[L], [A], [N]], 1600, trace=True); x, y = q['X'][:, 0], q['Y'][:, 0]
    j = np.nonzero(np.hypot(np.diff(x), np.diff(y)) > 30)[0]; x = x.copy(); x[j + 1] = np.nan; ax.plot(x, y, color=c, lw=lw)
ax.add_patch(plt.Circle(C, 24 + 126*(l['A3']/60), color='#a0a0ff', alpha=.5)); ax.text(C[0], C[1] - 40, 'collapse', color='w', ha='center')
lay = lay3(l)
for r_ in lay['refl']:
    a = r_['ang']; h = r_['len']*1.25/2; ax.plot([r_['p'][0] - h*math.cos(a), r_['p'][0] + h*math.cos(a)], [r_['p'][1] - h*math.sin(a), r_['p'][1] + h*math.sin(a)], color='#7fdfff', lw=3)
for w_ in lay['wind']:
    ax.add_patch(matplotlib.patches.Rectangle((w_['p'][0] - w_['size'][0]/2, w_['p'][1] - w_['size'][1]/2), *w_['size'], angle=w_['ang'], rotation_point='center', color='#ff9a30', alpha=.35))
sun = l['L3']['sun'][0]['p']; ax.add_patch(plt.Circle(sun, 112, color='#5aa0ff', alpha=.8)); ax.text(sun[0], sun[1], 'tidal giant', color='w', ha='center')
fy = l['L3']['planets'][0]['p']; ax.add_patch(plt.Circle(fy, 50, color='#552266')); ax.text(fy[0], fy[1] + 80, 'black sprite', color='w', ha='center')
for k, (w_, nm) in enumerate(zip(l['L3']['worm'], ['in', 'A', 'B', 'C'])): ax.add_patch(plt.Circle(w_['p'], 22, fill=False, color='#c070ff', lw=2)); ax.text(w_['p'][0] + 26, w_['p'][1], nm, color='#c070ff')
pl = L1['planets'][0]['p']; ax.add_patch(plt.Circle(pl, 50, color='#888')); ax.add_patch(plt.Circle(ENT[0], 30, fill=False, color='w', ls='--')); ax.plot(*GF, 'g*', ms=18); ax.plot(*L1['ship'], 'w^', ms=10)
ax.set_title(f'Stage 150 layer 3 — L {L} A {A} N {N} (yellow), same input without ▲ (red) / without wormhole (grey)', color='k'); fig.savefig(sys.argv[1], dpi=80, bbox_inches='tight'); print('ok')
