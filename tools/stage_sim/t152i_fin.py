# T152i 넓은 확인: python t152i_fin.py <in.json> [i] — 본 맵 2 창(L 걸음 2 × A 0..150/3 × N 2..탱크/2) · L 띠 ≥ 6 칸 · 본 맵 1 코어 창·Goal 길 · 방치 · 강화 → 원본 비교
import sys, json, copy, numpy as np, t152i_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
def grid(l, mode, Ls=np.arange(0, g.PER, 2), A=np.arange(0, 151, 3), st=2):
    a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, g.tk(l, mode) + 1, st), indexing='ij')]
    return g.go(l, g.fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
def lrun(w):  # 칸마다 L 방향 연속 길이(걸음 2 → 프레임)
    n = w.shape[0]; out = np.zeros(w.shape, int)
    for j in range(w.shape[1]):
        c = w[:, j]
        if not c.any(): continue
        if c.all(): out[:, j] = 2*n; continue
        s0 = int(np.argmin(c)); k = 0
        for i in range(1, n + 1):
            ii = (s0 + i) % n
            if c[ii]: k += 1
            else:
                for b in range(1, k + 1): out[(ii - b) % n, j] = 2*k
                k = 0
    return out
r2 = grid(l, 2); w = r2 == 1; print('S', S, 'fuel', l['fuel'], 'tf', l['tf'], 'vmax', l['vmax'])
print('map2 window %.3f wins %d' % (w.any(1).mean(), w.sum()), 'L runs', ''.join('#' if x else '.' for x in w.any(1)[::2]))
lr = lrun(w); print('cells L band >= 6f: %d (%.1f%% of wins), window with >=6f %.3f, max %d' % ((lr >= 6).sum(), 100*(lr >= 6).sum()/max(1, w.sum()), (lr >= 6).any(1).mean(), lr.max()))
r0 = grid(l, 0); print('no-answer goal', (r0 == 1).sum()); r1 = grid(l, 1); c = r1 == 17
print('map1 core window %.3f cells %d goal %d' % (c.any(1).mean(), c.sum(), (r1 == 1).sum()), ''.join('#' if x else '.' for x in c.any(1)[::2]))
print('idle2', g.idle(l, 2, 1), 'idle1', g.idle(l, 1, 1), 'idle0', g.idle(l, 0, 1))
for nm, l2 in (('laser->orig', g.orig(l, 0)), ('seal->orig', g.orig(l, 1)), ('deploy->orig', g.orig(l, 2)), ('hurricane off', g.off(l, ('storm', 0))), ('tailplanet off', g.off(l, ('planets', 0)))):
    w2 = grid(l2, 2) == 1; print(nm, 'lost %.2f new %.2f win %.3f' % ((w & ~w2).sum()/w.sum(), (w2 & ~w).sum()/w.sum(), w2.any(1).mean()))
c2 = grid(g.orig(l, 1), 1) == 17; print('seal->orig map1 core lost %.2f new %.2f' % ((c & ~c2).sum()/max(1, c.sum()), (c2 & ~c).sum()/max(1, c.sum())))
