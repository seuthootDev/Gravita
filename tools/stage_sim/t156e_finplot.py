# T156e 피날레 후보 그림: python t156e_finplot.py <json> <i> <png>  (상자 맞춤 회전 rot 적용, 실선 = 길 들어오는 속력 v+100,
# 점선 = 반사판 1 뺌(갇혀 계속 돎)·자기꼬리 행성 뺌)
import sys, json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import t156e_fin as F
b = json.load(open(sys.argv[1]))[int(sys.argv[2])]; G = tuple(b['G']); n = b['n']
ca, sa = math.cos(math.radians(b['rot'])), math.sin(math.radians(b['rot'])); Rm = np.array([[ca, -sa], [sa, ca]])
def T(P): return np.atleast_2d(P) @ Rm
fig, ax = plt.subplots(figsize=(10, 7)); ax.set_facecolor('#0b1020')
for lab, kw, st in (('base', dict(dvs=100 - F.VIN), '-'), ('no refl1', dict(dvs=100 - F.VIN, refl=(1,)), ':'), ('no mag', dict(dvs=100 - F.VIN, mag=False), '--')):
    c, fr, X = F.path(F.lay(b, G=G if lab == 'base' else None, **kw), n + 10 if lab == 'base' else n + 150)
    P = T(X[:, :2]); ax.plot(P[:, 0], P[:, 1], st, lw=1.6 if lab == 'base' else .8, label=f'{lab} res {c}', color={'base': '#ffd54a', 'no refl1': '#7aa2ff', 'no mag': '#ff7a7a'}[lab])
for rr, st in ((390, ':'), (180, '-')):
    t = np.linspace(0, 2*np.pi, 200); C = T(np.c_[rr*np.cos(t), rr*np.sin(t)]); ax.plot(C[:, 0], C[:, 1], st, color='#b07aff', lw=.8)
o = T((0, 0))[0]; ax.plot(*o, 'o', color='#b07aff', ms=10)
for q in b['refl']:
    u = np.array([math.cos(q['ang']), math.sin(q['ang'])])*q['len']/2; S = T(np.array([np.array(q['p']) - u, np.array(q['p']) + u])); ax.plot(S[:, 0], S[:, 1], color='#6ef0ff', lw=3)
m = T(b['mag']['p'])[0]; ax.plot(*m, 'o', color='#4ad991', ms=14)
a = math.radians(-b['tilt']); u = np.array([math.cos(a), math.sin(a)]); E = np.array([0., -b['r']]); Rl = T(np.array([E - F.RL*u, E])); ax.plot(Rl[:, 0], Rl[:, 1], color='white', lw=3)
g = T(G)[0]; ax.plot(*g, '*', color='white', ms=16)
ax.set_aspect('equal'); ax.invert_yaxis(); ax.legend(loc='lower right', fontsize=8)
ax.set_title(f"Stage 145 finale sim: v {b['v']} box {b['box']} {n}f, rail(white) -> SMBH 1.5 turns -> boost refl x2 (cyan) -> magtail (green) -> Goal", fontsize=9)
plt.savefig(sys.argv[3], dpi=90, bbox_inches='tight')
