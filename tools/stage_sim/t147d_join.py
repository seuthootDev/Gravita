# T147d 본 맵 1 × 방 잇기(t142h_join 틀): 방 밀기 = 코어 + RA부터 r0. 달 위상 s를 훑어 창·띠를 고른다. python t147d_join.py <방 번호>
import sys, json, numpy as np, sim40, t137h_join as J, t147d_g as g, t147d_m as m, t147d_fast as fast
RA = 20; TF = 72; A1 = np.arange(0, 16); N1 = np.arange(28, 73)
def rl(W, ax, wrap=False):
    M = np.moveaxis(W, ax, 0).astype(int); n = M.shape[0]
    if wrap: M = np.concatenate([M, M, M])
    F = np.zeros_like(M); B = np.zeros_like(M)
    for k in range(M.shape[0]): F[k] = M[k]*((F[k-1] if k else 0) + 1)
    for k in range(M.shape[0]-1, -1, -1): B[k] = M[k]*((B[k+1] if k < M.shape[0]-1 else 0) + 1)
    R = np.where(M > 0, F + B - 1, 0); R = R[n:2*n] if wrap else R
    return np.moveaxis(R, 0, ax)
if __name__ == '__main__':
    h = sorted([json.loads(x.split(' ', 2)[2]) for x in open('_t147d_room.txt') if x.startswith('HIT')], key=lambda d: -d['nw'])
    c = json.load(open('t147d_c.json')); l = g.lay(c, 1); l['fuel'] = 1.2; a, n = g.mk(A1, N1)
    o = [fast.run(l, a, n, Ls, 900) for Ls in np.array_split(np.arange(240), 8)]; W = (np.concatenate([q['res'] for q in o]) == 17).reshape(240, len(A1), len(N1)); C = np.concatenate([q['core_f'] for q in o]).reshape(W.shape) + np.arange(240)[:, None, None]
    print('core cells', W.sum(), 'w %.3f' % W.any((1, 2)).mean(), 'N', N1[W.any((0, 1))].min(), N1[W.any((0, 1))].max(), 'coreE', np.percentile(C[W], [0, 25, 50, 75, 100]))
    # 강화 TGF 섬광 잠김(120f)이 방까지 이어짐: 코어 + RA에 아직 잠긴 칸은 뺀다
    LK = np.full(W.shape, -1); q = c['tg']; r_ = {0: 40, 1: 50, 2: 62}[q['cls']] + 135
    for L in range(240):
        if not W[L].any(): continue
        o = fast.run(l, a, n, np.array([L]), 560, trace=True); X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); t = np.arange(X.shape[0])[:, None]
        fl = ((t + L + int(round(q['ph']*60))) % 240 < 12) & (np.hypot(X - q['p'][0], Y - q['p'][1]) < r_) & (t <= o['core_f'][None]); LK[L] = np.where(fl.any(0), L + X.shape[0] - 1 - np.argmax(fl[::-1], 0) + 120, -1).reshape(W.shape[1:])
    bad = W & (LK > C + RA); print('locked into room', bad.sum(), 'of', W.sum(), 'L', np.flatnonzero(bad.any((1, 2)))[[0, -1]]); W0 = W; W = W & ~bad; print('free w %.3f' % W.any((1, 2)).mean(), ''.join('#' if x else '.' for x in W.any((1, 2))[::4]))
    np.savez('_t147d_m1.npz', W=W, C=C, LK=LK); Ns = np.arange(0, 45)
    for ri, d in enumerate(h[:3]):
        d['cfg']['moons'] = [dict(cls=d['cfg']['mcls'], R=d['cfg']['R'], w=d['cfg']['w'], ph=d['cfg']['ph'])]; T = np.full((240, len(Ns)), -1); lay = J.pt_lay(d, 0); lay['fuel'] = 45/60
        for E in range(0, 240):
            q = sim40.run(lay, E + RA + 0*Ns, E + RA + Ns, L=E, maxf=E + 900); T[E] = np.where(q['res'] == 16, q['pt'], -1)
        best = []; Li, Ai, Ni = np.nonzero(W); rem = TF - N1[Ni]
        for s in range(0, 240, 10):
            E = (C[Li, Ai, Ni] + s) % 240; ok = np.zeros(W.shape[0], bool); D = (T[E] == 2) & (Ns[None] <= rem[:, None]) & (Ns[None] > 0); hit = D.any(1); ok[Li[hit]] = True; idle = int((T[E, 0] == 2).sum())
            if idle: continue
            sc = 0
            for r0 in range(4, 32, 4):   # 칸(L, A, N) 띠
                O = np.zeros(W.shape, bool); O[Li, Ai, Ni] = D[:, r0]
                if not O.any(): continue
                S = np.minimum(np.minimum(rl(O, 0, True), rl(O, 1) + 0), rl(O, 2)); f = int(np.argmax(S)); i = np.unravel_index(f, S.shape); row = T[(C[i] + s) % 240] == 2; k = r0
                while k and row[k-1]: k -= 1
                k2 = r0
                while k2 < 44 and row[k2+1]: k2 += 1
                b = min(int(S[i]), k2-k+1)
                if b > sc: sc = b; who = (int(i[0]), int(A1[i[1]]), int(N1[i[2]]), int(C[i]), r0, (int(rl(O, 0, True)[i]), int(rl(O, 1)[i]), int(rl(O, 2)[i]), k2-k+1))
            if sc: best.append((sc, round(float(ok.mean()), 3), round(float(hit.mean()), 2), s, who))
        best.sort(reverse=True); print('room', ri, 'pts', [int((T == p).sum()) for p in (0, 1, 2)]); [print('   ', b, flush=True) for b in best[:4]]; json.dump(d, open(f'_t147d_room{ri}.json', 'w'))
