# T96o 무작위 탐색: 사슬 평행 이동 + 굽이(행성 거리 pd·안쪽 각 inw·Goal 프레임 fg·쪽 side·등급 cls) → 흘러가는 줄 새 WIN+끝없음.
#  사용: python t96o_rs.py <seed> <n>   결과 한 줄씩(점수 낮을수록 좋음)
import sys, time, numpy as np, t96o as K, t96o_b as B, t96o_c2 as C2, t96o_filt as F
def cfg(dx, dy, pd, inw, fg, side, cls):
    m = lambda p: (p[0]+dx, p[1]+dy)
    rails = [[m(p) for p in r] for r in (C2.R1, C2.R2, C2.R3, C2.R4)]
    E = rails[3][-1]; e2 = rails[3][-2]; th0 = np.degrees(np.arctan2(E[1]-e2[1], E[0]-e2[0]))
    P = (E[0] - side*np.sin(np.radians(th0))*pd, E[1] + side*np.cos(np.radians(th0))*pd)
    th = th0 + side*inw; rails[3][-2] = (E[0] - 50*np.cos(np.radians(th)), E[1] - 50*np.sin(np.radians(th)))
    c = dict(X1=rails[0][0], rails=rails, ch=[m(cc) for cc in C2.CH], pl=[(P, cls)], G=None, vmax=V)
    l = B.lay(c); R, r0, w, Cn = K.entries(); row = Cn[_REP(Cn)][None]
    o = K.run(l, row, maxf=3000, trace=True); ef = int(o['exit_f'][0])
    if ef < 0 or ef + fg >= len(o['tr']): return None
    G = tuple(int(round(float(o['tr'][ef + fg][i][0]))) for i in (0, 1))
    if not (60 < G[0] < 2340 and 60 < G[1] < 700): return None
    for rr in rails:
        for a, b in zip(rr[:-1], rr[1:]):
            a = np.array(a, float); b = np.array(b, float); t = np.clip(np.dot(np.array(G) - a, b - a) / max(np.dot(b - a, b - a), 1e-9), 0, 1)
            if np.hypot(*(a + t*(b - a) - np.array(G))) < 80: return None
    c['G'] = G; return c
V = float(__import__("os").environ.get("T96O_V", 170))
def _REP(Cn):  # 대표 진입 = 표의 첫 별 줄
    return int(np.argmax(K.entries()[1]['got'][K.entries()[2]]))
def esc(c, AS=np.arange(0, 121, 8), NS=np.array([6, 12, 18, 30])):
    l = B.lay(c); R, r0, w, Cn = K.entries(); row = Cn[_REP(Cn)]
    ef = int(K.run(l, row[None], maxf=4000)['exit_f'][0])
    A = np.repeat(ef + AS, len(NS)); Bn = A + np.tile(NS, len(AS)); n = len(A)
    o = K.S.run(l, np.full(n, row[1]), np.full(n, row[2]), A3=A, B3=Bn, shift=np.full(n, row[0]), maxf=4000)
    return int((o['res'] == 4).sum())
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); out = []
    for i in range(n):
        p = (int(rng.integers(-60, 260)), int(rng.integers(-80, 40)), int(rng.choice([70, 80, 90, 100, 110, 125, 140, 155])), int(rng.choice([0, 10, 20, 30, -10])),
             int(rng.choice([60, 80, 100, 120, 140, 160, 180])), int(rng.choice([-1, 1])), int(rng.choice([0, 1])))
        c = cfg(*p)
        if c is None: continue
        s = C2.drift_eval(c)
        if sum(s) > 3: continue
        e = esc(c); out.append((sum(s)*20 - e, s, e, p))
        if time.time() - t0 > 270: break
    out.sort()
    print('evaluated', len(out), '%.0fs' % (time.time()-t0))
    for z in out[:12]: print(z)
