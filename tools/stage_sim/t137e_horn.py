# T137e 피날레 = 반사판 깔때기(위로 벌어짐) + 바깥 액체질소 서리.  python t137e_horn.py out.png [params json]
import sys, json, copy, numpy as np, t137e_fin as F
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def seg(a, b, boost=True):
    a = np.array(a, float); b = np.array(b, float); c = (a + b)/2; d = b - a
    return dict(p=(float(c[0]), float(c[1])), ang=float(np.arctan2(d[1], d[0])), len=round(float(np.hypot(*d)), 1), boost=boost, fin=True)
def build(P):
    l = copy.deepcopy(F.l0); l['fin'] = dict(p=tuple(F.G0), r=60.0, vmax=900.0); l.pop('GR', None)
    for a, b in P['walls']: l['refl'].append(seg(a, b))
    for p in P['ln2']: l['planets'].append(dict(p=tuple(p), cls=0, ab='ice', strong=True, fin=True))
    l['G'] = tuple(P['G']); return l
P0 = dict(walls=[((1470, 440), (1420, 250)), ((1420, 250), (1470, 70)), ((1300, 300), (1250, 80))], ln2=[(1560, 300), (1180, 180)], G=(1360, 70))
def evalP(l, sub):
    ok = F.score(l, sub); m = copy.deepcopy(l)
    for r in m['refl']:
        if r.get('fin'): r['boost'] = False
    return ok, F.score(m, sub)
if __name__ == '__main__':
    P = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else P0; l = build(P)
    fig, ax = plt.subplots(figsize=(8, 7.56)); ax.set_xlim(1000, 1728); ax.set_ylim(756, 0); ax.set_aspect('equal'); ax.grid(True)
    for p in l['planets']:
        c = {'fire': 'r', 'ice': 'c', 'magnetar': 'm'}.get(p.get('ab'), 'g'); ax.add_patch(plt.Circle(p['p'], 40, color=c))
        if p.get('ab') == 'ice': ax.add_patch(plt.Circle(p['p'], 130, fill=False, color='c'))
    for r in l['refl']:
        d = np.array([np.cos(r['ang']), np.sin(r['ang'])])*r['len']/2; ax.plot(*np.array([np.array(r['p']) - d, np.array(r['p']) + d]).T, lw=4, color='gold')
    ax.plot(*l['G'], '*', ms=20, color='gold'); ax.add_patch(plt.Circle(l['fin']['p'], 60, fill=False, color='k'))
    for b, col in ((True, 'b'), (False, 'r')):
        m = copy.deepcopy(l)
        for r in m['refl']:
            if r.get('fin'): r['boost'] = b
        for e in F.ent[::60]:
            q = F.run1(m, e, True); xy = F.tr(q); ax.plot(xy[:, 0], xy[:, 1], lw=.7, color=col)
    print('ok/plain', evalP(l, F.ent[::10])); fig.savefig(sys.argv[1], dpi=60, bbox_inches='tight')
