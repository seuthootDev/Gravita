# T92 Stage 51 손 배치 그림: 블루 Small이 출발 직선 위(끄면 끌려 충돌), 빔이 아래로 밀어 마그네타 영역 쪽으로 → 바깥으로 꺾여 위로.
#  사용: T92='<json>' python t92h.py <L> <out.png> "A:N,A:N,..."   (A = 출발 뒤 밀기 시작 프레임, N = 길이)
import os, sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim20 import run
from sim9 import PLANET
from t92g import with_phase, with_item
LAY = json.loads(os.environ['T92']); L = int(sys.argv[1])
AN = [tuple(int(v) for v in s.split(':')) for s in sys.argv[3].split(',')]
A = np.array([a for a, _ in AN]); N = np.array([b for _, b in AN])
fig, ax = plt.subplots(figsize=(11.52, 6.48), dpi=80); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for p in LAY['planets']:
    b, r = PLANET[p['cls']][:2]; c = 'm' if p['ab'] == 'magnetar' else 'b'
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':', color=c))
    if p['ab'] == 'magnetar': ax.add_patch(plt.Circle(p['p'], b + 60, fill=False, color='m'))
    if p['ab'] == 'blue':
        d = np.radians(p['dir']); ax.plot([p['p'][0] + b*np.cos(d), p['p'][0] + 0.6*r*np.cos(d)], [p['p'][1] + b*np.sin(d), p['p'][1] + 0.6*r*np.sin(d)], 'c-', lw=8, alpha=.5)
for k in ('G', 'star'):
    if LAY.get(k): ax.add_patch(plt.Circle(LAY[k], 26 if k == 'G' else 14, color='g' if k == 'G' else 'y'))
cm = plt.get_cmap('viridis')
for tag, lay, ls in (('on', LAY, '-'), ('blueoff', with_item(LAY, 1, 'ability_off'), ':'), ('mgoff', with_item(LAY, 0, 'ability_off'), '--')):
    if tag != 'on' and os.environ.get('ONLY'): continue
    o = run(with_phase(lay, L), A, A + N, L=0, maxf=1300, trace=True)
    for j in range(len(A)):
        P = np.array([(t[0][j], t[1][j]) for t in o['tr']])[:max(1, int(o['fr'][j]) or len(o['tr']))]
        ax.plot(P[:, 0], P[:, 1], ls, color=cm(j/max(1, len(A) - 1)), lw=1)
        if tag == 'on': ax.text(P[-1, 0], P[-1, 1], f'{A[j]}:{N[j]}:{int(o["res"][j])}', fontsize=7)
        if tag == 'on':
            s = A[j]; e = A[j] + N[j]
            if N[j] and e < len(P): ax.plot(P[s:e, 0], P[s:e, 1], color='r', lw=2.5, alpha=.5)
    if tag == 'on': print('res', list(o['res']), 'fr', list(o['fr']), 'mgr_f', list(o['mgr_f']))
ax.add_patch(plt.Rectangle((0, 0), 1152, 648, fill=False)); plt.savefig(sys.argv[2], bbox_inches='tight')
