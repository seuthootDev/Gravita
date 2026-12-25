# T156e 퍼즐 그림: python t156e_plot.py <json> <i> <png> — 실선 = 해법, 점선 = 밀기 2 뺌, 파선 = 밀기 1 뺌
import sys, json, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, t156e_g as g, sim42 as S42
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; f, ax = plt.subplots(figsize=(14, 7.6)); ax.set_facecolor('#0b1020')
C = lambda p, r, c, **k: ax.add_patch(plt.Circle(p, r, color=c, **k))
for i, p in enumerate(l['planets']): C(p['p'], S42.PLANET[p['cls']][0], '#e0a040' if p.get('ab') else '#8090c0'); ax.text(*p['p'], 'sprite' if p.get('ab') else 'L(gun)', color='w', ha='center')
sp = l['sun'][0]['p']; C(sp, 112, '#60a0ff'); C(sp, 112*1.6, '#60a0ff', fill=False, ls=':'); ax.text(*sp, 'blue giant', color='w', ha='center')
for t in l['turret']:
    c = {'laser': '#ff5050', 'freeze': '#80e0ff', 'gun': '#c080ff'}[t['kind']]; a = math.radians(t['aim']); e = np.array(t['p']) + t['reach']*np.array([math.cos(a), math.sin(a)])
    ax.plot(*zip(t['p'], e), color=c, alpha=.5); ax.plot(*t['p'], 's', color=c, ms=9); ax.text(t['p'][0], t['p'][1] - 14, t['kind'], color=c, ha='center')
rf = l['refl'][0]; a = rf['ang']; d = rf['len']/2*np.array([math.cos(a), math.sin(a)]); ax.plot(*zip(np.array(rf['p']) - d, np.array(rf['p']) + d), color='#ffd060', lw=4)
c = l['cs']; ax.axvline(c['x'], color='#a0ffa0', alpha=.3, ls='--'); ax.text(c['x'], 20, 'comets', color='#a0ffa0')
C(l['G'], 26, '#40ff80', fill=False, lw=2); ax.text(l['G'][0], l['G'][1] + 40, 'G (rail entry, v>=435)', color='#40ff80', ha='center')
for SS, st, lb in ((S, '-', 'solution'), (S[:4] + [0], ':', 'no push 2'), ([S[0], 0, 0, S[1] + S[2] + S[3], S[4]], '--', 'no push 1')):
    q, T = g.xy(l, SS); ax.plot(T[:, 0], T[:, 1], st, color='w', lw=1.5, label=f'{lb} res {q["res"][0]}')
    a1, b1 = SS[1], SS[1] + SS[2]; a2 = b1 + SS[3]
    if SS[2]: ax.plot(T[a1:b1, 0], T[a1:b1, 1], color='#ff9040', lw=4)
    if SS[4]: ax.plot(T[a2:a2 + SS[4], 0], T[a2:a2 + SS[4], 1], color='#ff9040', lw=4)
ax.plot(*l['ship'], 'w^', ms=10); ax.set_xlim(0, g.W); ax.set_ylim(g.H, 0); ax.set_aspect('equal'); ax.legend(loc='lower left'); ax.set_title(f'Stage 145 puzzle {sys.argv[1]}[{sys.argv[2]}] S={S}')
plt.tight_layout(); plt.savefig(sys.argv[3], dpi=80)
