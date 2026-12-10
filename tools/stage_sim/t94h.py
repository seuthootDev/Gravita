# T94 Stage 53 배치 그림(t93h 복사, env T94): 마그네타(+60 영역) → 자기장 행성(+90 영역) S자. 링 끔(SGR_STEP→0)으로 경로 다발만 본다.
#  사용: T94='<json>' python t94h.py <out.png> "A:N,A:N,..."  (A = 출발 뒤 밀기 시작, N = 길이). env RING=1이면 링 켜고 L=env L.
import os, sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sim20
from sim20 import run
from sim9 import PLANET
from t92g import with_phase
LAY = json.loads(os.environ['T94'])
if not os.environ.get('RING'): sim20.SGR_STEP = 1e-6
L = int(os.environ.get('L', 0))
AN = [tuple(int(v) for v in s.split(':')) for s in sys.argv[2].split(',')]
A = np.array([a for a, _ in AN]); N = np.array([b for _, b in AN])
fig, ax = plt.subplots(figsize=(11.52, 6.48), dpi=80); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for p in LAY['planets']:
    b, r = PLANET[p['cls']][:2]; c = 'm' if p.get('ab') == 'magnetar' else 'b'
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':', color=c))
    if p.get('ab') in ('magnetar', 'mag'): ax.add_patch(plt.Circle(p['p'], b + (60 if p['ab'] == 'magnetar' else 90), fill=False, color=c))
for w in LAY.get('wind', []):
    a = np.radians(w['ang']); ca, sa = np.cos(a), np.sin(a); hx, hy = w['size'][0]/2, w['size'][1]/2
    P = [(w['p'][0] + ca*u - sa*v, w['p'][1] + sa*u + ca*v) for u, v in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy))]
    ax.plot(*zip(*P), 'c-')
for k in ('G', 'star'):
    if LAY.get(k): ax.add_patch(plt.Circle(LAY[k], 26 if k == 'G' else 14, color='g' if k == 'G' else 'y'))
cm = plt.get_cmap('viridis')
o = run(with_phase(LAY, L), A, A + N, L=0, maxf=1300, trace=True)
for j in range(len(A)):
    P = np.array([(t[0][j], t[1][j]) for t in o['tr']])[:max(1, int(o['fr'][j]) or len(o['tr']))]
    ax.plot(P[:, 0], P[:, 1], '-', color=cm(j/max(1, len(A) - 1)), lw=1)
    ax.text(P[-1, 0], P[-1, 1], f'{A[j]}:{N[j]}:{int(o["res"][j])}', fontsize=7)
    s, e = A[j], A[j] + N[j]
    if N[j] and e < len(P): ax.plot(P[s:e, 0], P[s:e, 1], color='r', lw=2.5, alpha=.5)
print('res', list(o['res']), 'fr', list(o['fr']), 'mgr_f', list(o['mgr_f']), 'wind_f', list(o['wind_f']))
ax.add_patch(plt.Rectangle((0, 0), 1152, 648, fill=False)); plt.savefig(sys.argv[1], bbox_inches='tight')
