# T152d Goal 자리 다시: 본 맵 1 길(넓은 격자, Goal 없이)이 안 지나는 칸 중 본 맵 2 이긴 길(Goal 없이 흔든 입력)이 많이 지나는 칸. python t152d_gp.py <in.json> <out.json>
import sys, json, copy, numpy as np, t152d_g as g
d = json.load(open(sys.argv[1])); o, l, S = d[0]; C_, GX, GY = g.C_, g.GX, g.GY
def cover(l, mode, X, only_win=None, r=50):
    tot = np.zeros(GX*GY); 
    for Ls in np.array_split(X[0], max(1, len(X[0])//6)):
        q = g.go(l, g.fl_([Ls] + X[1:]), mode, trace=True); x = np.array([t[0] for t in q['tr']], np.float32)[::2]; y = np.array([t[1] for t in q['tr']], np.float32)[::2]
        f = np.arange(len(x))[:, None]*2; m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < g.W) & (y > 0) & (y < g.H)
        if only_win is not None: m &= np.isin(q['res'], only_win)[None]
        k, e = np.nonzero(m); B = np.zeros((x.shape[1], GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
        D = B.copy()
        for s in range(1, 3): D[:, s:] |= B[:, :-s]; D[:, :-s] |= B[:, s:]; D[:, :, s:] |= B[:, :, :-s]; D[:, :, :-s] |= B[:, :, s:]
        tot += D.reshape(len(Ls), -1, GX*GY).any(1).sum(0) if only_win is None else D.reshape(-1, GX*GY).sum(0)
    return tot
l0 = copy.deepcopy(l); l0['G'] = (-500., -500.); tf = int(round(l['tf']*60)); fu = int(round(l['fuel']*60))
A1 = np.arange(0, 151, 6); N1 = np.arange(2, tf + 1, 3); a, n = [x.ravel() for x in np.meshgrid(A1, N1, indexing='ij')]
m1 = cover(l0, 1, [np.arange(0, g.PER, 6), a, n, a*0, a*0])   # 본 맵 1이 지나는 L 수(칸마다)
A2 = np.arange(0, 151, 4); N2 = np.arange(2, fu + 1, 2); a, n = [x.ravel() for x in np.meshgrid(A2, N2, indexing='ij')]
X2 = [np.arange(0, g.PER, 4), a, n, a*0, a*0]; q0 = g.go(l0, g.fl_(X2), 2); fr2 = q0['res'] == 0
cv = cover(l0, 2, X2, only_win=[0])      # Goal 없이 끝까지 산 길이 지나는 수
idl = cover(l0, 2, [np.arange(0, g.PER, 2), np.zeros(1, int), np.zeros(1, int), np.zeros(1, int), np.zeros(1, int)]) + cover(l0, 0, X2) * 0
v = np.where(m1 == 0, cv, 0); v = np.where(idl > 0, 0, v)
for c in range(len(v)):
    if v[c] > 0 and not g.ok(dict(l, G=g.CC[c])): v[c] = 0
top = np.argsort(-v)[:12]; print([(g.rd(g.CC[c]), int(v[c])) for c in top])
out = []
for c in top[:6]:
    l2 = dict(copy.deepcopy(l), G=g.rd(g.CC[c])); sc = g.score(l2, S); out.append((sc, l2, sc.get('sol', S))); print(g.rd(g.CC[c]), round(sc['s'], 4), sc.get('Lw'), sc.get('m1'), sc.get('band'), flush=True)
out.sort(key=lambda x: -x[0]['s']); json.dump(out, open(sys.argv[2], 'w'))
