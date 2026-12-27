# T162d 피날레 후보 평면도 + 넓은 진입 묶음 확인. python t162d_fplot.py <json> <i> [out.png]
import sys, json, math, numpy as np, t162d_fin as F, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
b = json.load(open(sys.argv[1]))[int(sys.argv[2])]; b['E'] = (tuple(b['E'][0]), b['E'][1], b['E'][2]); els = [(k, e) for k, e in b['els']]; G = b['_g']['G']
(ex, ey), th, sp = b['E']; n = (-math.sin(th), math.cos(th)); W = []
for dn in np.linspace(-15, 15, 7):
    for da in np.linspace(-6, 6, 5):
        for ds in (-40, 0, 40): W.append(((ex + n[0]*dn, ey + n[1]*dn), th + math.radians(da), sp + ds))
R = F.fly(b, W, els, maxf=2200, G=G); ok = np.array([r[0] == 1 for r in R]); frs = np.array([r[1] for r in R])[ok]
print('wide', len(W), 'goal', round(ok.mean(), 3), 'fr', frs.min() if ok.any() else None, frs.max() if ok.any() else None, b['_g'])
fig, ax = plt.subplots(figsize=(14, 5)); ax.set_xlim(0, 2800); ax.set_ylim(1000, 0); ax.set_aspect('equal'); ax.set_facecolor('#0b0b14')
for (res, fr, T), o in zip(R, ok): ax.plot(T[:, 0], T[:, 1], color='#ffd040' if o else '#ff4040', lw=.5, alpha=.6)
T = R[0][2]; ax.plot(T[::60, 0], T[::60, 1], 'w.', ms=3)
kk = min((b['FU']*60 + len(T)*b['RATE'])/3600, b['KM']); C = F.C
for kz, col in ((len(T)*0, '#804020'), (len(T), '#ff8040')):
    k = min((b['FU']*60 + kz*b['RATE'])/3600, b['KM']); ax.add_patch(plt.Circle(C, 24 + 126*k, color=col, alpha=.5)); ax.add_patch(plt.Circle(C, 390 + 710*k, fill=False, ec=col, ls='--'))
for k, e in els:
    k = e.get('_k', k)
    if k == 'R':
        L = e['len']*1.25/2; ux, uy = math.cos(e['ang'])*L, math.sin(e['ang'])*L; ax.plot([e['p'][0]-ux, e['p'][0]+ux], [e['p'][1]-uy, e['p'][1]+uy], color='#80e0ff', lw=3)
    else:
        a = math.radians(e['ang']); ax.add_patch(matplotlib.patches.Rectangle((e['p'][0] - e['size'][0]/2, e['p'][1] - e['size'][1]/2), e['size'][0], e['size'][1], angle=e['ang'], rotation_point='center', fc='#ff8040', alpha=.35))
ax.add_patch(plt.Circle(G, 26, color='#40ff80')); ax.axvline(1700, color='#444', ls=':')
ax.set_title(f"{sys.argv[1]}[{sys.argv[2]}] VF {b['VF']} RATE {b['RATE']} KM {b['KM']} fr {b['_g']['fr']} vg {b['_g']['vg']} wide {ok.mean():.2f}", color='k')
if len(sys.argv) > 3: plt.savefig(sys.argv[3], dpi=70, bbox_inches='tight')
