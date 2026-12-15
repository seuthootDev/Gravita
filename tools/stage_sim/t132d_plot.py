# 궤적 그림: python t132d_plot.py out.png "k,L,A,N;k,L,A,N;..."  (k=-9 → main1 tess: L,A,N = 방 밀기 코어+A)
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import importlib, sim33 as S, t132d_lay as Y
def draw(ax, lay, f=0):
    for p in lay.get('planets', []):
        if p['p'][0] > 1200: continue
        ax.add_patch(plt.Circle(p['p'], 30 if p['cls']==1 else 20, color={'frb':'c','giant':'m'}.get(p.get('ab'),'gray')))
    for r in lay.get('rail', []): q = np.array(r['pts']); ax.plot(q[:,0], q[:,1], 'y-', lw=4)
    for w in lay.get('wind', []):
        a = np.radians(w['ang']); c, s = np.cos(a), np.sin(a); L, Wd = w['size'][0]/2, w['size'][1]/2
        cs = np.array([[L,Wd],[L,-Wd],[-L,-Wd],[-L,Wd],[L,Wd]]); R = np.array([[c,-s],[s,c]]); q = cs@R.T + w['p']; ax.plot(q[:,0], q[:,1], 'orange')
    for r in lay.get('refl', []):
        ux, uy = np.cos(r['ang'])*r['len']/2, np.sin(r['ang'])*r['len']/2; ax.plot([r['p'][0]-ux, r['p'][0]+ux], [r['p'][1]-uy, r['p'][1]+uy], 'r-', lw=3)
    for s_ in lay.get('storm', []):
        cx, cy, R, w, ph = s_['orbit']; ax.add_patch(plt.Circle((cx, cy), R, fill=False, ls=':', color='purple'))
        for t in range(0, 600, 60): ax.add_patch(plt.Circle((cx+R*np.cos(ph+w*t/60), cy+R*np.sin(ph+w*t/60)), s_['r'], fill=False, color='purple', alpha=0.3))
    if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], 26, color='g'))
    if lay.get('tess'): ax.add_patch(plt.Circle(lay['tess']['hole'][0], 24, color='orange'))
def main():
    out = sys.argv[1]; runs = [tuple(int(v) for v in s.split(',')) for s in sys.argv[2].split(';')]
    fig, ax = plt.subplots(figsize=(11.5, 6.5)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
    lay0 = Y.main2(Y.ANSWER); lay0['star'] = Y.STAR; draw(ax, lay0); ax.add_patch(plt.Circle(Y.STAR, 10, color='gold'))
    for k, L, A, N in runs:
        lay = Y.main2(k) if k >= 0 else Y.main1(room=False)
        o = S.run(lay, [L+A], [L+A+N], L=L, maxf=1500, trace=True)
        xy = np.array([[t[0][0], t[1][0]] for t in o['tr']])
        ax.plot(xy[:,0], xy[:,1], '-', lw=1, label='k%d L%d A%d N%d %s fr%d' % (k, L, A, N, o['res'][0], o['fr'][0]))
    ax.legend(fontsize=7); fig.savefig(out, dpi=60, bbox_inches='tight')
main()
