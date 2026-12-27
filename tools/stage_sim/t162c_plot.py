# T162c 층 2 평면도(시뮬) -> docs/screenshots/T162c-stage150-l2.png. python t162c_plot.py
import json, math, numpy as np, warnings, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sim44 as M, t162b_g as G, t162c_g as g
warnings.simplefilter('ignore')
D = json.load(open('t162c_L2.json')); l2 = D['l2']; C = D['l1']['collapse']['p']
def tr(lay, L, A=0, N=0, maxf=900):
    q = M.run(lay, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); e = (int(q['fr'][0]) - L) if q['res'][0] > 0 else len(q['tr'])
    return np.array([(a[0][0], a[1][0]) for a in q['tr'][:e]]), int(q['res'][0])
fig, ax = plt.subplots(figsize=(14, 5.4)); ax.set_facecolor('#0b0f1e'); ax.set_xlim(0, 2800); ax.set_ylim(1000, 0); ax.set_aspect('equal')
co = dict(M.COLLAPSE, **D['l1']['collapse']); lim = co['limit']
for age, ls in ((l2['age2'], '--'), (l2['age2'] + D['core_f2']/60, ':')):
    k = age/lim; ax.add_patch(plt.Circle(C, co['r0'] + (co['r1'] - co['r0'])*k if 'r1' in co else 300, fill=False, ec='orange', ls=ls, lw=1))
    ax.add_patch(plt.Circle(C, co['body0'] + (co['body1'] - co['body0'])*k, color='k', ec='orange'))
L, A, N = D['sol2'][:3]
T1, _ = tr(G.lay_of(D['l1']), D['sol1'][0]); ax.plot(T1[:, 0], T1[:, 1], color='#5aa9ff', lw=1, alpha=.5, label='layer 1 base (L %d)' % D['sol1'][0])
T0, r0 = tr(g.lay2(l2), L); ax.plot(T0[:, 0], T0[:, 1], color='#888', lw=1, ls='--', label='layer 2 idle (res %d)' % r0)
EAn = dict(l2, EA=None); Tn, rn = tr(g.lay2(EAn, ans=False), L, A, N); ax.plot(Tn[:, 0], Tn[:, 1], color='#ff6060', lw=1, ls='--', label='layer 2 base push, no ● (res %d)' % rn)
T2, r2 = tr(g.lay2(l2), L, A, N); ax.plot(T2[:, 0], T2[:, 1], color='#7dffa0', lw=2, label='layer 2 base L%d A%d N%d (res %d)' % (L, A, N, r2))
ax.plot(T2[A:A + N, 0], T2[A:A + N, 1], color='yellow', lw=3)
hb = l2['HB']; pf = l2['pull2']*60; cf = D['core_f2']; s = min(cf/pf, 1)**2
ax.plot([hb[0], C[0]], [hb[1], C[1]], color='orange', ls=':', lw=1); ax.plot(*hb, 'o', mfc='none', mec='orange', ms=14)
ax.plot(hb[0] + (C[0] - hb[0])*s, hb[1] + (C[1] - hb[1])*s, 'o', color='orange', ms=10, label='door B at catch (f %d)' % cf)
for e in D['elemsA']:
    for r in e.get('refl', []):
        a = r['ang']; d = np.array([math.cos(a), math.sin(a)])*r['len']*1.25/2; p = np.array(r['p']); ax.plot(*zip(p - d, p + d), color='white', lw=3)
    for w in e.get('wind', []): ax.add_patch(plt.Rectangle((w['p'][0] - w['size'][1]/2, w['p'][1] - w['size'][0]/2), w['size'][1], w['size'][0], fc='none', ec='#ff9a3c'))
    for w in e.get('worm', []): ax.plot(*w['p'], 'o', mfc='none', mec='#c080ff', ms=9)
for c in D['l1']['planets']: ax.add_patch(plt.Circle(c['p'], M.PLANET[c['cls']][0], color='#4a7'))
ax.plot(*D['l1']['ship'], '^', color='w', ms=9); ax.plot(*D['l1']['HA'], 's', mfc='none', mec='#ffb0b0', ms=12)
ax.axvline(1700, color='#334', lw=1); ax.text(1720, 60, 'layer 3 / finale (T162d)', color='#668')
ax.legend(loc='lower right', fontsize=8, facecolor='#1a2030', labelcolor='w'); ax.set_title('Stage 150 layer 2 (age0 %.0fs, pull %.0fs, tank %.2fs)' % (l2['age2'], l2['pull2'], l2['fu2']))
plt.tight_layout(); plt.savefig('../../docs/screenshots/T162c-stage150-l2.png', dpi=80); print('saved')
