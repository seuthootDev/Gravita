# T142c 배치 그림: python t142c_plot.py <json> L A1 N1 G N2 [out.png]
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim36, t142c_g as S
l = json.load(open(sys.argv[1])); L, A1, N1, G, N2 = map(int, sys.argv[2:7]); out = sys.argv[7] if len(sys.argv) > 7 else '_t142c.png'
q, xy = S.tr(l, L, A1, N1, G, N2, maxf=1800); print('res', q['res'][0], 'fr', q['fr'][0], 'cloud_f', q['cloud_f'][0], 'wind_f', q['wind_f'][0], 'fuel', round(float(q['fuel'][0]), 3))
fig, ax = plt.subplots(figsize=(14.4, 7.56)); ax.set_xlim(0, 1440); ax.set_ylim(756, 0); ax.set_aspect('equal')
ax.plot(xy[:, 0], xy[:, 1], 'k-', lw=1); B = A1 + N1
for a, b, c in ((A1, B, 'r'), (B + G, B + G + N2, 'm')): ax.plot(xy[a:b, 0], xy[a:b, 1], c, lw=3)
for p in l['planets']: ax.add_patch(plt.Circle(p['p'], 50, color='b', alpha=.5))
for s in l['storm']:
    o = s['orbit']; ax.add_patch(plt.Circle(o[:2], o[2], fill=False, ls='--')); 
    for f in (L + B, L + B + 40, L + B + 80): ax.add_patch(plt.Circle(sim36.storm_xy(s, f), 34, color='pink', alpha=.5)); ax.text(*sim36.storm_xy(s, f), str(f - L))
for t in l['turret']:
    a = np.radians(t['aim']); ax.plot([t['p'][0], t['p'][0] + np.cos(a)*t['reach']], [t['p'][1], t['p'][1] + np.sin(a)*t['reach']], 'r:', lw=4)
for p in l['pulsar']: ax.add_patch(plt.Circle(p['p'], 20, color='c')); ax.add_patch(plt.Circle(p['p'], 200, fill=False, color='c'))
for w in l['wind']:
    import matplotlib.transforms as T
    r_ = plt.Rectangle((w['p'][0] - w['size'][0]/2, w['p'][1] - w['size'][1]/2), *w['size'], color='y', alpha=.4,
                       transform=T.Affine2D().rotate_deg_around(*w['p'], w['ang']) + ax.transData); ax.add_patch(r_)
for c in l['clouds']:
    R = c['r']*sim36.NEBULA_SCALE
    for f, al in ((L, .15), (L + B, .3)): ax.add_patch(plt.Circle(S.neb_xy(c, f), R, color='indigo', alpha=al))
ax.add_patch(plt.Circle(l['G'], 26, color='g')); 
if l.get('star'): ax.plot(*l['star'], 'y*', ms=20)
ax.plot(*l['ship'], 'k^'); plt.savefig(out, dpi=60, bbox_inches='tight')
