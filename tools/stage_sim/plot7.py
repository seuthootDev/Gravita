# 궤적 PNG: python plot7.py '<layout json>' out.png '[[L,A,B],...]' [moon=1]
# 각 궤적 끝에서 30프레임마다 달 위치를 같은 색 점으로 찍는다.
import sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim7 import run, moon_pos
d = json.loads(sys.argv[1]); sols = json.loads(sys.argv[3]); moon = len(sys.argv) < 5 or sys.argv[4] == '1'
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
P = d['planet']; M = d['moon']
ax.add_patch(plt.Circle(P['p'], P['b'], color='tan')); ax.add_patch(plt.Circle(P['p'], P['r'], fill=False, ls='--'))
ax.add_patch(plt.Circle(M['c'], M['R'], fill=False, ls=':', color='gray'))
if d.get('G'): ax.add_patch(plt.Circle(d['G'], 26, color='g'))
if d.get('star'): ax.plot(*d['star'], 'y*', ms=14)
ax.plot(*d['ship'], 'bo'); ax.add_patch(plt.Rectangle((690, 570), 438, 62, fill=False, color='r'))
for L, A, B in sols:
    res, fr, fuel, got, tr = run(d, [L], [A], [B], moon=moon, maxf=2400, trace=True)
    n = fr[0] or len(tr); xs = [t[0][0] for t in tr[:n]]; ys = [t[1][0] for t in tr[:n]]
    ln, = ax.plot(xs, ys, label=f"L{L} [{A},{B}] {'.WPMO'[res[0]]} f={fr[0]} used={(d['fuel']-fuel[0])/d['fuel']:.2f} star={got[0]}")
    for f in range(L, L+n, 30):
        mx, my = moon_pos(M, f); ax.plot(mx, my, '.', color=ln.get_color(), ms=5)
    mx, my = moon_pos(M, L); ax.plot(mx, my, 'o', color=ln.get_color(), ms=12, mfc='none')
ax.legend(fontsize=7); fig.savefig(sys.argv[2], dpi=60)
