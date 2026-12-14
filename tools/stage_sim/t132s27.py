# T132s Stage 27 별 해법 여유 폭 넓히기(sim23, 두 번 밀기: 첫 밀기 A0·N0 → 반사판 튕김 → 둘째 밀기 끝까지 꾹).
#  python t132s27.py chk [json 변경]       저장 해법 sim 결과(엔진: 기본 WIN 522, 별 WIN 943 star)
#  python t132s27.py tab [json 변경]       A0(출발 뒤) × N0 × d(튕김 뒤) 표, 둘째 = 끝까지 꾹 → _tmp/t132s27_tab.npz
#  python t132s27.py best star|base        로버스트 흉내(A0·N0 = A1 ±8 다시 맞춤, A1 고정) 폭 큰 칸
#  python t132s27.py one a0,n0,A1          한 칸 폭
import sys, json, numpy as np, sim23 as S
LF = 30; F = 102
LAY = dict(ship=(188, 474), v0=(101, -54), vmax=250.0, fuel=1.7, wb=(0, 0, 1728, 756), margin=160, G=(1368, 300), star=(1240, 228),
           planets=[dict(p=(736, 305), cls=0, ab='fire'), dict(p=(1252, 419), cls=1, ab='mag', spin=1)],
           refl=[dict(p=(929, 584), ang=0.75, len=140.0)])
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
def lay_of(ch):
    lay = dict(LAY)
    for k, v in ch.items(): lay[k] = tuple(v) if isinstance(v, list) else v
    return lay
def one(T, lay=LAY):
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF + 2400)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), int(o['bounce_f'][0]), round(float(o['used'][0]), 3)
AR = np.arange(0, 151); NR = np.arange(56, 90); DR = np.arange(-5, 100)
def table(lay):
    AA, NN = np.meshgrid(AR, NR, indexing='ij')
    o = S.run(lay, LF + AA.ravel(), LF + AA.ravel() + NN.ravel(), L=LF, maxf=LF + 900); bf = o['bounce_f'].reshape(AA.shape)
    A, N, D = (x.ravel() for x in np.meshgrid(AR, NR, DR, indexing='ij'))
    ia = A - AR[0]; ik = N - NR[0]; b = bf[ia, ik]
    A0 = LF + A; B0 = A0 + N; A1 = b + D; B1 = A1 + F
    W = np.zeros(A0.size, bool); G = np.zeros(A0.size, bool); U = np.zeros(A0.size)
    for s in range(0, A0.size, 60000):
        sl = slice(s, s + 60000)
        r = S.run(lay, A0[sl], B0[sl], A2=A1[sl], B2=B1[sl], L=LF, maxf=LF + 2400)
        W[sl] = (r['res'] == 1) & (b[sl] >= 0); G[sl] = r['got']; U[sl] = r['used']
    sh = (len(AR), len(NR), len(DR))
    return bf, W.reshape(sh), (W & G).reshape(sh), U.reshape(sh)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def widths(M, bf, i, k, A1):
    def at(i2, k2, a1):
        if not (0 <= i2 < len(AR) and 0 <= k2 < len(NR)) or bf[i2, k2] < 0: return False
        j = a1 - bf[i2, k2] - DR[0]
        return 0 <= j < len(DR) and M[i2, k2, j]
    if not at(i, k, A1): return (0, 0, 0)
    wa0 = run_(lambda s: any(at(i + s, k, A1 + s + t) for t in range(-8, 9)))
    wn0 = run_(lambda s: any(at(i, k + s, A1 + s + t) for t in range(-8, 9)))
    wa1 = run_(lambda s: at(i, k, A1 + s))
    return wa0, wn0, wa1
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'chk':
        lay = lay_of(json.loads(sys.argv[2])) if len(sys.argv) > 2 else LAY
        for T in ([60, 126, 358, 378], [66, 130, 374, 412], [0, 0, 0, 0]): print(T, one(T, lay))
    if cmd == 'tab':
        ch = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        bf, W, St, U = table(lay_of(ch)); np.savez('../../_tmp/t132s27_tab.npz', bf=bf, W=W, St=St, U=U)
        print('wins', int(W.sum()), 'stars', int(St.sum()))
    if cmd in ('best', 'one'):
        z = np.load('../../_tmp/t132s27_tab.npz'); bf, W, St = z['bf'], z['W'], z['St']
        if cmd == 'one':
            a0, n0, A1 = (int(v) for v in sys.argv[2].split(','))
            i = a0 - LF - AR[0]; k = n0 - NR[0]
            print('base', widths(W, bf, i, k, A1), 'star', widths(St, bf, i, k, A1)); sys.exit()
        M = St if sys.argv[2] == 'star' else W
        res = []
        for i, k, j in zip(*np.where(M)):
            A1 = int(bf[i, k] + DR[j]); w = widths(M, bf, i, k, A1)
            res.append((min(w), w, int(AR[i]) + LF, int(NR[k]), A1, int(DR[j])))
        res.sort(key=lambda r: (-r[0], r[2]))
        print(len(res), 'cells; >=6:', sum(r[0] >= 6 for r in res))
        for r in res[:25]: print(r)
# 별 자리 훑기: 표 범위(SA0 × SN0 × SD)를 궤적으로 돌려 12px 격자 별 후보마다 "지나간 판"을 모은 뒤
#  대리 점수(A0×N0 평면에서 별 칸 연속 띠 + 그 칸의 d 띠)로 줄 세움. 상위는 tab → best로 정밀 확인.
#  python t132s27.py star '{"x0":1000,"x1":1500,"y0":120,"y1":660}'
SA = np.arange(10, 120); SN = np.arange(58, 82); SD = np.arange(-5, 70)
def runmax(v):
    best = cur = 0
    for x in v:
        cur = cur + 1 if x else 0; best = max(best, cur)
    return best
if __name__ == '__main__' and sys.argv[1] == 'star':
    import time; t0 = time.time()
    ch = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    x0, x1, y0, y1, g = (int(ch.pop(k, d)) for k, d in (('x0', 1000), ('x1', 1500), ('y0', 120), ('y1', 660), ('g', 12)))
    lay = lay_of(ch); lay['star'] = None
    gx = np.arange(x0, x1, g); gy = np.arange(y0, y1, g); NC = len(gx) * len(gy)
    AA, NN = np.meshgrid(SA, SN, indexing='ij')
    bf = S.run(lay, LF + AA.ravel(), LF + AA.ravel() + NN.ravel(), L=LF, maxf=LF + 900)['bounce_f'].reshape(AA.shape)
    A, N, D = (x.ravel() for x in np.meshgrid(SA, SN, SD, indexing='ij'))
    b = bf[A - SA[0], N - SN[0]]; A0 = LF + A; B0 = A0 + N; A1 = b + D; B1 = A1 + F
    W = np.zeros(A.size, bool); HIT = np.zeros((A.size, NC), bool)
    R = S.STAR_R; offs = [(dx, dy) for dx in range(-3, 4) for dy in range(-3, 4)]
    for s in range(0, A.size, 4000):
        sl = slice(s, s + 4000)
        r = S.run(lay, A0[sl], B0[sl], A2=A1[sl], B2=B1[sl], L=LF, maxf=LF + 1000, trace=True)
        w = (r['res'] == 1) & (b[sl] >= 0); W[sl] = w
        X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
        alive = (np.arange(X.shape[0])[:, None] < (r['fr'] - LF)[None, :]) & w[None, :]
        ti, ri = np.nonzero(alive); px = X[ti, ri]; py = Y[ti, ri]
        ix = np.rint((px - x0) / g).astype(int); iy = np.rint((py - y0) / g).astype(int)
        for dx, dy in offs:
            cx = ix + dx; cy = iy + dy
            ok = (cx >= 0) & (cx < len(gx)) & (cy >= 0) & (cy < len(gy))
            ok[ok] = np.hypot(px[ok] - gx[cx[ok]], py[ok] - gy[cy[ok]]) < R
            HIT[s + ri[ok], cx[ok] * len(gy) + cy[ok]] = True
    sh = (len(SA), len(SN), len(SD)); Wr = W.reshape(sh); res = []
    rb = S.run(lay, [60], [126], A2=np.array([358]), B2=np.array([378]), L=LF, maxf=LF + 1000, trace=True)
    bx = np.array([t[0][0] for t in rb['tr']]); by = np.array([t[1][0] for t in rb['tr']])
    for c in range(NC):
        cxy = (gx[c // len(gy)], gy[c % len(gy)])
        if (np.hypot(bx - cxy[0], by - cxy[1]) < R + 6).any(): continue
        St = (HIT[:, c] & W).reshape(sh)
        if not St.any(): continue
        fr = St.sum() / W.sum()
        if fr > 0.35: continue
        Sany = St.any(2); score = 0
        for i, k in zip(*np.where(Sany)):
            dr = runmax(St[i, k]); ra = 1; rn = 1
            while i + ra < len(SA) and Sany[i + ra, k]: ra += 1
            j = i
            while j - 1 >= 0 and Sany[j - 1, k]: j -= 1
            ra = runmax(Sany[:, k][j:j + 40]) if True else ra
            rn = runmax(Sany[i, :])
            score = max(score, min(dr, runmax(Sany[:, k]), rn))
        res.append((score, round(float(fr), 3), (int(gx[c // len(gy)]), int(gy[c % len(gy)]))))
    res.sort(key=lambda x: (-x[0], abs(x[1] - 0.2)))
    print('W', int(W.sum()), 'cands', len(res), 'time', round(time.time() - t0, 1))
    for x in res[:30]: print(x)
